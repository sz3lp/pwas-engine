"""
Comprehensive Integration Tests for PWAS Air-Gapped Compliance API & Web Interface.
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from fastapi.testclient import TestClient
from api.server import app

client = TestClient(app)

def test_api_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "online"
    assert "wa" in data["supported_jurisdictions"]
    assert data["air_gap_verified"] is True
    print("[+] test_api_health PASSED")

def test_dashboard_html():
    res = client.get("/")
    assert res.status_code == 200
    assert "PWAS | Chemical Compliance Audit Engine" in res.text
    assert "Washington: Safer Products Act" in res.text
    print("[+] test_dashboard_html PASSED")

def test_audit_upload_and_artifacts():
    sample_bom = Path(__file__).resolve().parent.parent / "runs" / "sample_wa_client" / "input" / "bom_sample.csv"
    assert sample_bom.exists(), f"Sample BOM not found at {sample_bom}"

    with open(sample_bom, "rb") as f:
        files = {
            "bom": ("bom_sample.csv", f, "text/csv")
        }
        data = {
            "client_name": "Test Aerospace Partner",
            "jurisdiction": "wa",
            "use_model": "false",
        }
        res = client.post("/api/audit/upload", files=files, data=data)

    assert res.status_code == 200, f"Upload failed: {res.text}"
    body = res.json()
    run_id = body["run_id"]
    assert body["status"] == "success"
    assert body["component_count"] == 8
    assert body["risk_summary"]["high"] >= 1
    assert len(body["components"]) == 8
    print(f"[+] test_audit_upload PASSED (run_id={run_id})")

    # Test PDF download
    pdf_res = client.get(f"/api/audit/{run_id}/pdf")
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert len(pdf_res.content) > 1000
    print("[+] test_download_pdf PASSED")

    # Test Summary markdown
    sum_res = client.get(f"/api/audit/{run_id}/summary")
    assert sum_res.status_code == 200
    assert "Executive Summary" in sum_res.text or "Washington Safer Products Act" in sum_res.text
    print("[+] test_download_summary PASSED")

    # Test Chase pack zip
    zip_res = client.get(f"/api/audit/{run_id}/chase-pack.zip")
    assert zip_res.status_code == 200
    assert zip_res.headers["content-type"] == "application/zip"
    assert len(zip_res.content) > 100
    print("[+] test_download_chase_pack PASSED")

    # Test Risk register CSV
    csv_res = client.get(f"/api/audit/{run_id}/risk-register.csv")
    assert csv_res.status_code == 200
    assert "component_id,risk_level" in csv_res.text
    print("[+] test_download_risk_register PASSED")

def test_client_intake_portal():
    # 1. Test GET /intake client portal
    res = client.get("/intake")
    assert res.status_code == 200
    assert "Sample BOM Intake Form" in res.text
    assert "openClientIntakeModal" in res.text
    print("[+] test_client_intake_get PASSED")

    # 2. Test POST /api/intake submission
    intake_data = {
        "company_name": "Cascade Aerospace LLC",
        "contact_name": "Sarah Jenkins",
        "contact_email": "sjenkins@cascade-aero.com",
        "facility_location": "Kent, WA",
        "assembly_name": "Hydraulic Servo Cylinder",
        "part_number": "CFS-7700",
        "jurisdictions": "wa,tsca,mn",
        "pasted_bom": "8741-SEAL, Hydraulic Ring, PTFE, Parker\n6204-SEAL, O-Ring, Viton, Greene Tweed\n",
    }
    post_res = client.post("/api/intake", data=intake_data)
    assert post_res.status_code == 200
    body = post_res.json()
    assert body["status"] == "success"
    assert "PCDS-INTAKE-2026-" in body["intake_id"]
    assert body["company_name"] == "Cascade Aerospace LLC"
    assert body["sla_hours"] == 48
    print(f"[+] test_client_intake_post PASSED (intake_id={body['intake_id']})")

if __name__ == "__main__":
    test_api_health()
    test_dashboard_html()
    test_audit_upload_and_artifacts()
    test_client_intake_portal()
    print("\nALL API INTEGRATION TESTS PASSED!")
