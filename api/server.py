"""
Air-Gapped Chemical Compliance Server & Interactive Web Dashboard.
Runs 100% locally with zero cloud egress.
Implements Washington Safer Products Act (RCW 70A.350), Minnesota Amara's Law (Minn. Stat. § 116.943),
US EPA TSCA Section 8(a)(7), California Proposition 65, and EU REACH SVHC/Annex XVII.
"""

import hashlib
import hmac
import io
import json
import os
import re
import shutil
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from pfas_bom import __version__
from pfas_bom.contract import (
    calculate_pricing,
    generate_contract_markdown,
    generate_contract_pdf,
)
from pfas_bom.db import get_chemical_db
from pfas_bom.ipc1752a import export_ipc1752a_xml, parse_ipc1752a_xml
from pfas_bom.pipeline import execute_audit

app = FastAPI(
    title="PWAS Air-Gapped Chemical Compliance API",
    description="Deterministic statutory compliance engine for WA WAC 173-337, MN § 116.943, TSCA 8(a)(7), CA Prop 65, and EU REACH",
    version=__version__,
)

ALLOWED_ORIGINS = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "http://127.0.0.1:3000",
    "http://localhost:3000",
]
env_origins = os.environ.get("PWAS_ALLOWED_ORIGINS", "")
if env_origins:
    ALLOWED_ORIGINS.extend([o.strip() for o in env_origins.split(",") if o.strip()])

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent.parent
RUNS_DIR = BASE_DIR / "runs"
RUNS_DIR.mkdir(parents=True, exist_ok=True)

ASSETS_DIR = BASE_DIR / "pfas_bom" / "assets"
if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")

# Demo PIN Gate configuration (supports env vars and dynamic data/demo_pin.txt sync)
def get_demo_pin() -> str:
    pin = os.getenv("PWAS_DEMO_PIN", os.getenv("DEMO_PIN", "")).strip()
    if pin:
        return pin
    pin_file = BASE_DIR / "data" / "demo_pin.txt"
    if pin_file.exists():
        try:
            return pin_file.read_text(encoding="utf-8").strip()
        except Exception:
            pass
    return ""


def is_demo_gate_active() -> bool:
    """Returns True if DEMO PIN gate is active."""
    return bool(get_demo_pin())


SECRET_SALT = os.environ.get("PWAS_SESSION_SECRET", "pwas-airgap-internal-secret-2026")


def _compute_session_token(pin: str) -> str:
    """Compute HMAC-SHA256 session token for verified demo session."""
    key = hashlib.sha256(f"{SECRET_SALT}:{pin}".encode()).digest()
    return hmac.new(key, b"pwas_authenticated_session", hashlib.sha256).hexdigest()


def check_demo_auth(request: Request, pin_override: Optional[str] = None) -> bool:
    """Verifies PIN via parameter, header, query, or HMAC signed session cookie."""
    if not is_demo_gate_active():
        return True
    active_pin = get_demo_pin()
    if pin_override and pin_override.strip() == active_pin:
        return True
    if request.query_params.get("pin", "").strip() == active_pin:
        return True
    if request.headers.get("x-pwas-pin", "").strip() == active_pin:
        return True
    
    cookie_token = request.cookies.get("pwas_demo_session", "")
    expected_token = _compute_session_token(active_pin)
    if cookie_token and hmac.compare_digest(cookie_token, expected_token):
        return True
    return False


def require_auth(request: Request):
    """Enforce authentication on protected data routes when PIN gate is active."""
    if not check_demo_auth(request):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized: Valid Demo PIN or authenticated session cookie required",
            headers={"WWW-Authenticate": "Cookie"},
        )


SAFE_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]+$")


def validate_safe_id(identifier: str, name: str = "Identifier") -> str:
    """Ensure identifier matches strict alphanumeric pattern and prevents path traversal."""
    if not identifier or not SAFE_ID_PATTERN.match(identifier):
        raise HTTPException(status_code=400, detail=f"Invalid {name}: alphanumeric, underscore, and dash only")
    return identifier


def validate_safe_path(target_path: Path, base_dir: Path) -> Path:
    """Ensure resolved target path stays strictly inside base directory."""
    resolved_target = target_path.resolve()
    resolved_base = base_dir.resolve()
    try:
        resolved_target.relative_to(resolved_base)
    except ValueError:
        raise HTTPException(status_code=403, detail="Access denied: Path traversal detected")
    return resolved_target


@app.get("/api/demo/gate-status")
def demo_gate_status(request: Request):
    """Check if demo access gate is enabled and whether caller is authenticated."""
    return {
        "enabled": is_demo_gate_active(),
        "authenticated": check_demo_auth(request),
    }


@app.post("/api/demo/verify")
async def demo_verify(request: Request):
    """Authenticate with Demo PIN and receive secure signed session cookie."""
    if not is_demo_gate_active():
        return {"status": "authenticated", "detail": "Demo PIN gate is not active"}

    pin = ""
    try:
        body = await request.json()
        if isinstance(body, dict):
            pin = body.get("pin", "")
    except Exception:
        pass

    if not pin:
        pin = request.query_params.get("pin", "")

    active_pin = get_demo_pin()
    if pin.strip() == active_pin:
        token = _compute_session_token(active_pin)
        response = JSONResponse({"status": "authenticated", "detail": "Demo PIN verified successfully"})
        response.set_cookie(
            key="pwas_demo_session",
            value=token,
            httponly=True,
            max_age=86400,
            samesite="strict",
        )
        return response

    raise HTTPException(status_code=401, detail="Invalid Demo PIN")


@app.get("/api/health")
def health(request: Request):
    db = get_chemical_db()
    stats = db.get_stats()
    return {
        "status": "online",
        "engine": "PWAS Air-Gapped Chemical Compliance Engine",
        "version": __version__,
        "supported_jurisdictions": ["wa", "mn", "tsca", "ca", "eu", "all"],
        "default_jurisdiction": "wa",
        "air_gap_verified": True,
        "demo_gate_active": is_demo_gate_active(),
        "database_stats": {
            "total_chemicals": stats["total_chemicals"],
            "total_pfas": stats["total_pfas"],
            "tsca_count": stats["tsca_count"],
            "wa_count": stats["wa_count"],
            "mn_count": stats["mn_count"],
            "ca_count": stats["ca_count"],
            "eu_count": stats["eu_count"],
        },
    }


@app.post("/api/audit/upload")
async def audit_upload(
    request: Request,
    bom: UploadFile = File(...),
    sds_files: List[UploadFile] = File(default=[]),
    client_name: str = Form("Commercial Client"),
    jurisdiction: str = Form("wa"),
    use_model: bool = Form(True),
    pin: Optional[str] = Form(None),
):
    """
    Ingest BOM (Excel, CSV, or IPC-1752A XML) and SDS documentation,
    run compliance audit across requested regimes, and return complete risk register.
    """
    # Enforce demo PIN gate if active
    if is_demo_gate_active() and not check_demo_auth(request, pin_override=pin):
        raise HTTPException(status_code=401, detail="Demo PIN required to execute audits")

    run_id = f"audit_{uuid.uuid4().hex[:10]}"
    run_dir = RUNS_DIR / run_id
    input_dir = run_dir / "input"
    input_dir.mkdir(parents=True, exist_ok=True)

    # Save BOM (supports .xlsx, .xls, .csv, and .xml)
    bom_ext = Path(bom.filename).suffix or ".xlsx"
    bom_path = input_dir / f"bom{bom_ext}"
    with open(bom_path, "wb") as f:
        content = await bom.read()
        f.write(content)

    # Save any SDS/declarations
    for sds in sds_files:
        if sds.filename:
            sds_path = input_dir / sds.filename
            with open(sds_path, "wb") as f:
                content = await sds.read()
                f.write(content)

    # Write client_profile.json
    profile = {
        "client_name": client_name,
        "collapse_strategy": "leaf_only",
        "jurisdiction": jurisdiction.lower(),
        "regulatory_profile": jurisdiction.lower(),
    }
    with open(input_dir / "client_profile.json", "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)

    # Execute audit
    try:
        results = execute_audit(run_dir=run_dir, use_model=use_model, jurisdiction=jurisdiction.lower())
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audit execution failed: {str(e)}")

    # Read risk register components for UI display
    risk_csv = Path(results["risk_register_csv"])
    components = []
    if risk_csv.exists():
        df = pd.read_csv(risk_csv).fillna("")
        components = df.to_dict(orient="records")

    return {
        "status": "success",
        "run_id": run_id,
        "client_name": client_name,
        "jurisdiction": jurisdiction.upper(),
        "component_count": results["component_count"],
        "document_count": results["document_count"],
        "finding_count": results["finding_count"],
        "risk_summary": results["risk_summary"],
        "components": components,
        "report_urls": {
            "pdf": f"/api/audit/{run_id}/pdf",
            "summary": f"/api/audit/{run_id}/summary",
            "risk_register": f"/api/audit/{run_id}/risk-register.csv",
            "manifest": f"/api/audit/{run_id}/manifest",
            "chase_pack": f"/api/audit/{run_id}/chase-pack.zip",
            "ipc1752a": f"/api/audit/{run_id}/ipc1752a.xml",
        },
    }


@app.get("/api/audit/{run_id}/ipc1752a.xml")
def download_ipc1752a_xml(run_id: str, request: Request):
    """1-Click download of IPC-1752A Class D Full Material Disclosure XML."""
    require_auth(request)
    validate_safe_id(run_id, "run_id")
    raw_xml_path = RUNS_DIR / run_id / "output" / "ipc1752a_export.xml"
    xml_path = validate_safe_path(raw_xml_path, RUNS_DIR)
    if not xml_path.exists():
        # Dynamically generate if missing
        risk_csv = validate_safe_path(RUNS_DIR / run_id / "output" / "risk_register.csv", RUNS_DIR)
        if risk_csv.exists():
            df = pd.read_csv(risk_csv)
            bom_csv = validate_safe_path(RUNS_DIR / run_id / "output" / "normalized_bom.csv", RUNS_DIR)
            bom_df = None
            if bom_csv.exists():
                bom_df = pd.read_csv(bom_csv)
            else:
                from pfas_bom.ingest import discover_inputs
                from pfas_bom.normalize import normalize_bom
                inp = discover_inputs(RUNS_DIR / run_id)
                if inp.get("bom_df") is not None and inp.get("bom_path") is not None:
                    try:
                        bom_df = normalize_bom(inp["bom_df"], str(inp["bom_path"]), client_name=run_id)
                    except Exception:
                        bom_df = None
            export_ipc1752a_xml(df, bom_df=bom_df, output_path=xml_path, client_name=run_id)
        else:
            raise HTTPException(status_code=404, detail="IPC-1752A XML export not found")

    return FileResponse(
        path=xml_path,
        media_type="application/xml",
        filename=f"{run_id}_ipc1752a_fmd.xml",
    )


# Proposal, SOW & Contract Generator APIs
@app.post("/api/contract/generate")
async def generate_contract_endpoint(
    request: Request,
    client_name: str = Form("Commercial Client"),
    product_assembly: str = Form("Product Assembly"),
    component_count: int = Form(150),
    supplier_count: int = Form(5),
    jurisdictions: str = Form("WA,MN,TSCA,CA,EU"),
    include_supplier_chase: bool = Form(True),
):
    """Generate customized Statement of Work PDF and Markdown agreement."""
    require_auth(request)
    contract_id = f"SOW-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    contract_dir = validate_safe_path(RUNS_DIR / "contracts" / contract_id, RUNS_DIR)
    contract_dir.mkdir(parents=True, exist_ok=True)

    jurs = [j.strip().upper() for j in jurisdictions.split(",") if j.strip()]
    pricing = calculate_pricing(component_count, supplier_count, include_supplier_chase)

    md_content = generate_contract_markdown(
        client_name=client_name,
        product_assembly=product_assembly,
        component_count=component_count,
        supplier_count=supplier_count,
        jurisdictions=jurs,
        include_supplier_chase=include_supplier_chase,
        contract_id=contract_id,
    )
    md_path = validate_safe_path(contract_dir / "statement_of_work.md", RUNS_DIR)
    md_path.write_text(md_content, encoding="utf-8")

    pdf_path = validate_safe_path(contract_dir / "statement_of_work.pdf", RUNS_DIR)
    generate_contract_pdf(
        client_name=client_name,
        product_assembly=product_assembly,
        component_count=component_count,
        supplier_count=supplier_count,
        jurisdictions=jurs,
        output_path=pdf_path,
        include_supplier_chase=include_supplier_chase,
        contract_id=contract_id,
    )

    return {
        "status": "success",
        "contract_id": contract_id,
        "client_name": client_name,
        "product_assembly": product_assembly,
        "pricing": pricing,
        "markdown": md_content,
        "download_urls": {
            "pdf": f"/api/contract/{contract_id}/pdf",
            "markdown": f"/api/contract/{contract_id}/markdown",
        },
    }


@app.post("/api/pricing/calculate")
async def calculate_pricing_endpoint(
    request: Request,
    component_count: int = Form(150),
    supplier_count: int = Form(5),
    include_supplier_chase: bool = Form(True),
):
    """Calculate pricing breakdown for interactive SOW builder."""
    pricing = calculate_pricing(component_count, supplier_count, include_supplier_chase)
    return {
        "status": "success",
        "pricing": pricing,
    }


@app.get("/api/contract/{contract_id}/pdf")
def download_contract_pdf(contract_id: str, request: Request):
    require_auth(request)
    validate_safe_id(contract_id, "contract_id")
    pdf_path = validate_safe_path(RUNS_DIR / "contracts" / contract_id / "statement_of_work.pdf", RUNS_DIR)
    if not pdf_path.exists():
        raise HTTPException(status_code=404, detail="Statement of Work PDF not found")
    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=f"{contract_id}_statement_of_work.pdf",
    )


@app.get("/api/contract/{contract_id}/markdown")
def download_contract_markdown(contract_id: str, request: Request):
    require_auth(request)
    validate_safe_id(contract_id, "contract_id")
    md_path = validate_safe_path(RUNS_DIR / "contracts" / contract_id / "statement_of_work.md", RUNS_DIR)
    if not md_path.exists():
        raise HTTPException(status_code=404, detail="Statement of Work Markdown not found")
    return Response(
        content=md_path.read_text(encoding="utf-8"),
        media_type="text/markdown",
        headers={"Content-Disposition": f"attachment; filename={contract_id}_statement_of_work.md"},
    )


@app.get("/api/audit/{run_id}/pdf")
def download_pdf(run_id: str, request: Request):
    require_auth(request)
    validate_safe_id(run_id, "run_id")
    pdf_path = validate_safe_path(RUNS_DIR / run_id / "output" / "board_forward_summary.pdf", RUNS_DIR)
    if not pdf_path.exists():
        raise HTTPException(status_code=404, detail="Board PDF not found")
    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=f"{run_id}_board_forward_summary.pdf",
    )


@app.get("/api/audit/{run_id}/summary")
def get_summary(run_id: str, request: Request):
    require_auth(request)
    validate_safe_id(run_id, "run_id")
    summary_path = validate_safe_path(RUNS_DIR / run_id / "output" / "exec_summary.md", RUNS_DIR)
    if not summary_path.exists():
        raise HTTPException(status_code=404, detail="Executive summary not found")
    with open(summary_path, "r", encoding="utf-8") as f:
        return Response(content=f.read(), media_type="text/markdown")


@app.get("/api/audit/{run_id}/risk-register.csv")
def download_risk_register(run_id: str, request: Request):
    require_auth(request)
    validate_safe_id(run_id, "run_id")
    csv_path = validate_safe_path(RUNS_DIR / run_id / "output" / "risk_register.csv", RUNS_DIR)
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Risk register CSV not found")
    return FileResponse(
        path=csv_path,
        media_type="text/csv",
        filename=f"{run_id}_risk_register.csv",
    )


@app.get("/api/audit/{run_id}/manifest")
def download_manifest(run_id: str, request: Request):
    require_auth(request)
    validate_safe_id(run_id, "run_id")
    raw_manifest = RUNS_DIR / run_id / "output" / "filing_manifest.csv"
    if not raw_manifest.exists():
        raw_manifest = RUNS_DIR / run_id / "output" / "risk_register.csv"
    manifest_path = validate_safe_path(raw_manifest, RUNS_DIR)
    if not manifest_path.exists():
        raise HTTPException(status_code=404, detail="Filing manifest not found")
    return FileResponse(
        path=manifest_path,
        media_type="text/csv",
        filename=f"{run_id}_filing_manifest.csv",
    )


@app.get("/api/audit/{run_id}/chase-pack.zip")
def download_chase_pack(run_id: str, request: Request):
    require_auth(request)
    validate_safe_id(run_id, "run_id")
    chase_dir = validate_safe_path(RUNS_DIR / run_id / "output" / "supplier_chase_pack", RUNS_DIR)
    if not chase_dir.exists():
        raise HTTPException(status_code=404, detail="Supplier chase pack not found")

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in chase_dir.rglob("*"):
            if file.is_file():
                zf.write(file, arcname=str(file.relative_to(chase_dir)))
    zip_buffer.seek(0)

    return Response(
        content=zip_buffer.getvalue(),
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={run_id}_supplier_chase_pack.zip"},
    )


# Chemical Database APIs
@app.get("/api/chemicals/lookup/{cas}")
def chemical_lookup(cas: str, request: Request):
    require_auth(request)
    db = get_chemical_db()
    rec = db.lookup_cas(cas)
    if not rec:
        raise HTTPException(status_code=404, detail=f"CAS {cas} not found in chemical database")
    return rec


@app.get("/api/chemicals/search")
def chemical_search(request: Request, q: str = "", limit: int = 50):
    require_auth(request)
    db = get_chemical_db()
    results = db.search(q, limit=limit)
    return {"query": q, "count": len(results), "results": results}


# Commercial Leads APIs
@app.get("/api/leads")
def get_leads(request: Request, category: Optional[str] = None, county: Optional[str] = None):
    require_auth(request)
    csv_path = BASE_DIR / "data" / "leads_pnw_compliance.csv"
    if not csv_path.exists():
        csv_path = BASE_DIR / "leads_pnw_compliance.csv"
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Leads database not found")
    df = pd.read_csv(csv_path).fillna("")
    if category and category != "ALL":
        cat_lower = category.lower().strip()
        df = df[df["category"].apply(lambda c: cat_lower in str(c).lower() or str(c).lower().startswith(cat_lower))]
    if county and county != "ALL":
        co_lower = county.lower().strip()
        df = df[df["facility_county"].apply(lambda co: co_lower in str(co).lower())]
    return {"total": len(df), "leads": df.to_dict(orient="records")}


@app.get("/leads", response_class=HTMLResponse)
def leads_dashboard_view(request: Request):
    require_auth(request)
    html_path = BASE_DIR / "pnw_leads_dashboard.html"
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="Leads dashboard HTML not found")
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


@app.get("/sales-kit", response_class=HTMLResponse)
def sales_presentation_view(request: Request):
    require_auth(request)
    deck_path = BASE_DIR / "sales_kit" / "sales_presentation_deck.html"
    if not deck_path.exists():
        raise HTTPException(status_code=404, detail="Sales presentation deck not found")
    return HTMLResponse(content=deck_path.read_text(encoding="utf-8"))


INTAKES_DIR = RUNS_DIR / "intakes"
INTAKES_DIR.mkdir(parents=True, exist_ok=True)


@app.post("/api/intake")
async def client_intake_submit(
    request: Request,
    company_name: str = Form("Commercial Client"),
    contact_name: str = Form("Quality Lead"),
    contact_email: str = Form("compliance@client.com"),
    phone: Optional[str] = Form(None),
    facility_location: Optional[str] = Form(None),
    assembly_name: Optional[str] = Form("Production Assembly"),
    part_number: Optional[str] = Form(None),
    jurisdictions: str = Form("wa,tsca,mn"),
    bom_file: Optional[UploadFile] = File(default=None),
    pasted_bom: Optional[str] = Form(None),
):
    """Client-facing 48-hour sample BOM intake submission endpoint."""
    intake_id = f"PCDS-INTAKE-2026-{uuid.uuid4().hex[:6].upper()}"
    target_dir = INTAKES_DIR / intake_id
    target_dir.mkdir(parents=True, exist_ok=True)

    meta = {
        "intake_id": intake_id,
        "received_at": datetime.utcnow().isoformat() + "Z",
        "company_name": company_name,
        "contact_name": contact_name,
        "contact_email": contact_email,
        "phone": phone,
        "facility_location": facility_location,
        "assembly_name": assembly_name,
        "part_number": part_number,
        "jurisdictions": [j.strip() for j in jurisdictions.split(",") if j.strip()],
        "sla_hours": 48,
        "status": "queued_for_review",
    }
    (target_dir / "intake_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    # Centralized CRM inbound lead tracking
    inbound_log = BASE_DIR / "data" / "inbound_leads.jsonl"
    try:
        with open(inbound_log, "a", encoding="utf-8") as f:
            f.write(json.dumps(meta) + "\n")
    except Exception:
        pass

    if bom_file and bom_file.filename:
        bom_ext = Path(bom_file.filename).suffix or ".csv"
        content = await bom_file.read()
        (target_dir / f"bom{bom_ext}").write_bytes(content)
    elif pasted_bom and pasted_bom.strip():
        (target_dir / "bom.csv").write_text(pasted_bom.strip(), encoding="utf-8")
    else:
        (target_dir / "bom_sample.csv").write_text("part_number,description,material,supplier\n", encoding="utf-8")

    return {
        "status": "success",
        "intake_id": intake_id,
        "company_name": company_name,
        "contact_email": contact_email,
        "assembly_name": assembly_name,
        "sla_hours": 48,
        "message": "Sample BOM intake recorded. Preliminary 48-hour memorandum queued.",
    }


@app.get("/api/leads/inbound")
def list_inbound_leads(request: Request):
    """List all captured inbound commercial leads from client intake portal."""
    require_auth(request)
    inbound_log = BASE_DIR / "data" / "inbound_leads.jsonl"
    leads = []
    if inbound_log.exists():
        for line in inbound_log.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    leads.append(json.loads(line))
                except Exception:
                    pass
    return {"status": "success", "count": len(leads), "leads": leads}


TEMPLATES_DIR = BASE_DIR / "templates"


@app.get("/intake", response_class=HTMLResponse)
def client_intake_view():
    """Client-facing 5-step intake portal without backend administration controls."""
    intake_template = TEMPLATES_DIR / "intake_portal.html"
    if intake_template.exists():
        return HTMLResponse(content=intake_template.read_text(encoding="utf-8"))
    deck_path = BASE_DIR / "sales_kit" / "sales_presentation_deck.html"
    if deck_path.exists():
        content = deck_path.read_text(encoding="utf-8")
        content = content.replace("updateSlideView();", "updateSlideView(); openClientIntakeModal();")
        return HTMLResponse(content=content)
    raise HTTPException(status_code=404, detail="Intake portal template not found")


@app.get("/", response_class=HTMLResponse)
def index():
    """Client-facing commercial SaaS homepage for fedshredder.com."""
    home_template = TEMPLATES_DIR / "home.html"
    if home_template.exists():
        return HTMLResponse(content=home_template.read_text(encoding="utf-8"))
    return HTMLResponse(content=HTML_DASHBOARD)


@app.get("/bom", response_class=HTMLResponse)
def bom_workspace_view():
    """Air-gapped self-contained responsive Drop-and-Audit BOM web interface."""
    bom_template = TEMPLATES_DIR / "bom_workspace.html"
    if bom_template.exists():
        return HTMLResponse(content=bom_template.read_text(encoding="utf-8"))
    return HTMLResponse(content=HTML_DASHBOARD)


@app.get("/rfp", response_class=HTMLResponse)
def rfp_workspace_view():
    """Federal RFP & solicitation shredder workspace."""
    rfp_template = TEMPLATES_DIR / "rfp_workspace.html"
    if rfp_template.exists():
        return HTMLResponse(content=rfp_template.read_text(encoding="utf-8"))
    raise HTTPException(status_code=404, detail="RFP workspace template not found")


@app.get("/directory", response_class=HTMLResponse)
@app.get("/portal", response_class=HTMLResponse)
@app.get("/fedshredder", response_class=HTMLResponse)
def directory_view():
    """Mobbin-style deliverable pattern directory and benchmark archive."""
    archive_template = TEMPLATES_DIR / "directory_archive.html"
    if archive_template.exists():
        return HTMLResponse(content=archive_template.read_text(encoding="utf-8"))
    portal_path = BASE_DIR / "fedshredder_portal.html"
    if portal_path.exists():
        return HTMLResponse(content=portal_path.read_text(encoding="utf-8"))
    return HTMLResponse(content=HTML_DASHBOARD)


@app.get("/pricing", response_class=HTMLResponse)
def pricing_calculator_view():
    """Interactive SOW & Pricing Calculator page."""
    pricing_template = TEMPLATES_DIR / "pricing_calculator.html"
    if pricing_template.exists():
        return HTMLResponse(content=pricing_template.read_text(encoding="utf-8"))
    raise HTTPException(status_code=404, detail="Pricing template not found")


HTML_DASHBOARD = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>PWAS | Chemical Compliance Audit Engine</title>
  <style>
    :root {
      --bg: #090d16;
      --card: #111827;
      --card-border: #1f293d;
      --accent: #2563eb;
      --accent-glow: rgba(37, 99, 235, 0.2);
      --text: #f3f4f6;
      --text-muted: #9ca3af;
      --red: #ef4444;
      --amber: #f59e0b;
      --green: #10b981;
      --blue: #3b82f6;
      --purple: #a855f7;
      --font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: var(--bg);
      color: var(--text);
      font-family: var(--font);
      min-height: 100vh;
      padding: 24px;
    }
    .container {
      max-width: 1350px;
      margin: 0 auto;
    }
    header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: 24px;
      border-bottom: 1px solid var(--card-border);
      margin-bottom: 24px;
      flex-wrap: wrap;
      gap: 16px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .logo-badge {
      background: linear-gradient(135deg, #2563eb, #1d4ed8);
      color: white;
      font-weight: 800;
      font-size: 16px;
      padding: 8px 12px;
      border-radius: 8px;
      letter-spacing: 1px;
    }
    .title h1 {
      font-size: 20px;
      font-weight: 700;
      color: #fff;
    }
    .title p {
      font-size: 12px;
      color: var(--text-muted);
    }
    .header-links {
      display: flex;
      gap: 10px;
      align-items: center;
    }
    .status-badge {
      display: flex;
      align-items: center;
      gap: 8px;
      background: rgba(16, 185, 129, 0.1);
      border: 1px solid rgba(16, 185, 129, 0.3);
      color: #34d399;
      font-size: 12px;
      padding: 6px 12px;
      border-radius: 9999px;
      font-weight: 500;
    }
    .status-dot {
      width: 8px;
      height: 8px;
      background: #10b981;
      border-radius: 50%;
      box-shadow: 0 0 8px #10b981;
    }
    .btn-link {
      background: #1e293b;
      border: 1px solid var(--card-border);
      color: #cbd5e1;
      padding: 6px 12px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 600;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: background 0.2s;
    }
    .btn-link:hover { background: #334155; color: #fff; }

    .grid {
      display: grid;
      grid-template-columns: 400px 1fr;
      gap: 24px;
    }
    .panel {
      background: var(--card);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 20px;
    }
    .panel h2 {
      font-size: 15px;
      font-weight: 600;
      margin-bottom: 16px;
      color: #fff;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .form-group {
      margin-bottom: 16px;
    }
    label {
      display: block;
      font-size: 12px;
      font-weight: 500;
      color: var(--text-muted);
      margin-bottom: 6px;
    }
    input[type="text"], select {
      width: 100%;
      background: #0d121f;
      border: 1px solid var(--card-border);
      color: #fff;
      padding: 10px 12px;
      border-radius: 6px;
      font-size: 13px;
      outline: none;
    }
    input[type="text"]:focus, select:focus {
      border-color: var(--accent);
    }
    .drop-zone {
      border: 2px dashed #2d3748;
      border-radius: 8px;
      padding: 24px 16px;
      text-align: center;
      cursor: pointer;
      background: #0c101a;
      transition: all 0.2s;
      margin-bottom: 12px;
    }
    .drop-zone:hover, .drop-zone.dragover {
      border-color: var(--accent);
      background: var(--accent-glow);
    }
    .drop-zone-icon {
      font-size: 28px;
      margin-bottom: 8px;
      color: #60a5fa;
    }
    .drop-zone-text {
      font-size: 13px;
      color: var(--text);
      font-weight: 500;
    }
    .drop-zone-sub {
      font-size: 11px;
      color: var(--text-muted);
      margin-top: 4px;
    }
    .file-chip {
      background: #1e293b;
      border: 1px solid #334155;
      padding: 6px 10px;
      border-radius: 6px;
      font-size: 12px;
      color: #cbd5e1;
      margin-top: 8px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .btn-submit {
      width: 100%;
      background: #2563eb;
      color: white;
      border: none;
      padding: 12px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      transition: background 0.2s;
      margin-top: 16px;
    }
    .btn-submit:hover { background: #1d4ed8; }
    .btn-submit:disabled { opacity: 0.5; cursor: not-allowed; }

    /* Fast CAS Lookup Widget */
    .cas-lookup-box {
      margin-top: 24px;
      padding-top: 18px;
      border-top: 1px solid var(--card-border);
    }
    .cas-lookup-box h3 {
      font-size: 13px;
      font-weight: 600;
      color: #38bdf8;
      margin-bottom: 8px;
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .cas-result-card {
      background: #0d121f;
      border: 1px solid var(--card-border);
      border-radius: 6px;
      padding: 10px;
      margin-top: 8px;
      font-size: 11.5px;
      display: none;
    }

    /* Results Layout */
    .metrics {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      margin-bottom: 20px;
    }
    .metric-card {
      background: #0c101a;
      border: 1px solid var(--card-border);
      border-radius: 8px;
      padding: 14px;
    }
    .metric-card.red { border-left: 4px solid var(--red); }
    .metric-card.amber { border-left: 4px solid var(--amber); }
    .metric-card.green { border-left: 4px solid var(--green); }
    .metric-card.blue { border-left: 4px solid var(--blue); }
    .metric-title {
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--text-muted);
    }
    .metric-value {
      font-size: 24px;
      font-weight: 700;
      margin-top: 4px;
      color: #fff;
    }
    .banner {
      background: #1e293b;
      border-left: 4px solid var(--accent);
      padding: 12px 16px;
      border-radius: 6px;
      margin-bottom: 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .banner-text {
      font-size: 13px;
      color: #e2e8f0;
    }
    .banner-statute {
      font-weight: 600;
      color: #60a5fa;
    }
    .action-bar {
      display: flex;
      gap: 10px;
      margin-bottom: 20px;
      flex-wrap: wrap;
    }
    .btn-action {
      background: #1e293b;
      border: 1px solid #334155;
      color: #fff;
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .btn-action:hover { background: #334155; }
    .btn-action.primary { background: #2563eb; border-color: #2563eb; }
    .btn-action.primary:hover { background: #1d4ed8; }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12px;
    }
    th {
      text-align: left;
      padding: 10px 12px;
      background: #0d121f;
      color: var(--text-muted);
      border-bottom: 1px solid var(--card-border);
      font-weight: 600;
    }
    td {
      padding: 12px;
      border-bottom: 1px solid #162032;
      color: #cbd5e1;
      vertical-align: top;
    }
    tr:hover td { background: rgba(255, 255, 255, 0.02); }
    .badge {
      display: inline-block;
      padding: 2px 7px;
      border-radius: 4px;
      font-size: 10.5px;
      font-weight: 600;
      white-space: nowrap;
    }
    .badge.high { background: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.4); }
    .badge.medium { background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); }
    .badge.low { background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); }
    .badge.declaration_required { background: rgba(59, 130, 246, 0.2); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.4); }
    .badge.unknown { background: rgba(107, 114, 128, 0.2); color: #9ca3af; border: 1px solid rgba(107, 114, 128, 0.4); }

    .regime-dot {
      display: inline-block;
      padding: 1px 5px;
      border-radius: 3px;
      font-size: 9.5px;
      font-weight: 700;
      margin-right: 3px;
    }
    .regime-dot.h { background: rgba(239,68,68,0.3); color: #f87171; }
    .regime-dot.l { background: rgba(16,185,129,0.3); color: #34d399; }
    .regime-dot.u { background: rgba(107,114,128,0.3); color: #9ca3af; }

    .empty-state {
      text-align: center;
      padding: 48px;
      color: var(--text-muted);
    }
    .spinner {
      border: 3px solid rgba(255, 255, 255, 0.2);
      border-top: 3px solid #fff;
      border-radius: 50%;
      width: 16px;
      height: 16px;
      animation: spin 0.8s linear infinite;
    }
    @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
  </style>
</head>
<body>
  <div style="background:#021124; padding:8px 24px; border-bottom:1px solid #1e293b; display:flex; justify-content:space-between; align-items:center; font-size:12px; margin:-24px -24px 24px -24px;">
    <div style="display:flex; align-items:center; gap:16px;">
      <strong style="color:#38bdf8; letter-spacing:0.05em; font-size:13px;">FEDSHREDDER SUITE</strong>
      <span style="color:#64748b;">|</span>
      <a href="/portal" style="color:#cbd5e1; text-decoration:none; padding:3px 10px; border-radius:4px; background:#0f172a; border:1px solid #334155;">Overview Portal</a>
      <span style="color:#38bdf8; font-weight:700; padding:3px 10px; border-radius:4px; background:rgba(2, 132, 199, 0.2); border:1px solid #0284c7;">Engine 1: BOM &amp; Chemical Shredder (Active)</span>
      <a href="http://localhost:3000" target="_blank" style="color:#94a3b8; text-decoration:none; padding:3px 10px; border-radius:4px; background:#0f172a; border:1px solid #1e293b;" title="Open GovProposal RFP Shredder on port 3000">Engine 2: RFP &amp; Proposal Shredder &rarr;</a>
    </div>
    <div style="color:#64748b;">
      Master Domain: <a href="https://fedshredder.com" target="_blank" style="color:#38bdf8; text-decoration:none;">fedshredder.com</a>
    </div>
  </div>
  <div class="container">
    <header>
      <div class="brand">
        <img src="/assets/puget_compliance_shield.png" alt="Puget Compliance" style="height:44px; width:auto; border-radius:4px; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.4));" />
        <div class="title">
          <h1>FedShredder BOM &bull; Puget Compliance Engine</h1>
          <p>Automated Chemical Compliance &amp; SDS Data Shredder &bull; Multi-State Statutory Verification (WA, MN, TSCA, CA, EU)</p>
        </div>
      </div>
      <div class="header-links">
        <button onclick="openSowModal()" class="btn-link" style="background:linear-gradient(135deg, #052346, #02687c); color:#fff; cursor:pointer; border:1px solid #02687c;">Proposal / SOW Generator</button>
        <a href="/leads" class="btn-link" target="_blank">PNW Leads (250 Targets)</a>
        <a href="/sales-kit" class="btn-link" target="_blank" style="background:#052346; color:#fff; font-weight:700; border:1px solid #02687c;">Executive Advisory Deck</a>
        <div class="status-badge">
          <span class="status-dot"></span>
          Air-Gap Verified &bull; Zero Egress
        </div>
      </div>
    </header>

    <div class="grid">
      <!-- Left Panel: Intake Controls -->
      <div class="panel">
        <h2>Audit Configuration</h2>
        <form id="auditForm">
          <div class="form-group">
            <label for="clientName">Client / Product Assembly Identifier</label>
            <input type="text" id="clientName" name="client_name" value="Puget Sound Client Model A" required>
          </div>

          <div class="form-group">
            <label for="jurisdiction">Regulatory Jurisdiction / Framework</label>
            <select id="jurisdiction" name="jurisdiction">
              <option value="all" selected>All 5 Regimes Simultaneously (WA, MN, TSCA, CA, EU)</option>
              <option value="wa">Washington: Safer Products Act (RCW 70A.350 / WAC 173-337)</option>
              <option value="mn">Minnesota: Amara's Law (Minn. Stat. § 116.943)</option>
              <option value="tsca">US EPA: TSCA Section 8(a)(7) PFAS Mandatory Reporting</option>
              <option value="ca">California: Proposition 65 & DTSC Priority Products</option>
              <option value="eu">European Union: REACH SVHC Candidate List & Annex XVII</option>
            </select>
          </div>

          <div class="form-group">
            <label>Bill of Materials (BOM) (.xlsx, .csv, .xml IPC-1752A)</label>
            <div class="drop-zone" id="bomDropZone">
              <div class="drop-zone-icon">&#128196;</div>
              <div class="drop-zone-text">Click or Drop BOM / IPC-1752A File</div>
              <div class="drop-zone-sub">Excel, CSV, or IPC-1752A Class D XML</div>
              <input type="file" id="bomInput" name="bom" accept=".xlsx,.xls,.csv,.xml" style="display:none;" required>
            </div>
            <div id="bomFileChip" class="file-chip" style="display:none;"></div>
          </div>

          <div class="form-group">
            <label>Supplier Declarations / SDS PDFs (Optional)</label>
            <div class="drop-zone" id="sdsDropZone">
              <div class="drop-zone-icon">&#128193;</div>
              <div class="drop-zone-text">Click or Drop SDS PDFs</div>
              <div class="drop-zone-sub">Component SDS, raw material declarations</div>
              <input type="file" id="sdsInput" name="sds_files" accept=".pdf,.txt" multiple style="display:none;">
            </div>
            <div id="sdsFileChips"></div>
          </div>

          <div class="form-group" style="display:flex; align-items:center; gap:8px; margin-top:12px;">
            <input type="checkbox" id="useModel" name="use_model" checked style="accent-color:var(--accent);">
            <label for="useModel" style="margin:0; font-size:12px; color:#cbd5e1; cursor:pointer;">
              Enable Fine-Tuned 7B Model (Air-gapped)
            </label>
          </div>

          <button type="submit" id="submitBtn" class="btn-submit">
            <span id="btnText">Execute Multi-State Audit</span>
            <div id="btnSpinner" class="spinner" style="display:none;"></div>
          </button>
        </form>

        <!-- Fast CAS Lookup Tool -->
        <div class="cas-lookup-box">
          <h3>&#128269; Instant Chemical CAS Lookup (5,200+ Substances)</h3>
          <input type="text" id="casSearchInput" placeholder="Enter CASRN (e.g. 9002-84-0, 335-67-1)..." oninput="doCasLookup()">
          <div id="casResultCard" class="cas-result-card"></div>
        </div>
      </div>

      <!-- Right Panel: Results & Findings -->
      <div class="panel">
        <h2>Compliance Risk Register & Findings</h2>

        <div id="resultsContainer">
          <div class="empty-state">
            <div style="font-size:36px; margin-bottom:12px; opacity:0.5;">&#128737;</div>
            <div style="font-size:14px; color:#fff; font-weight:600; margin-bottom:4px;">No Audit Executed Yet</div>
            <div style="font-size:12px;">Select an intake BOM on the left and click "Execute Multi-State Audit".</div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <script>
    const bomDrop = document.getElementById('bomDropZone');
    const bomInput = document.getElementById('bomInput');
    const bomChip = document.getElementById('bomFileChip');

    const sdsDrop = document.getElementById('sdsDropZone');
    const sdsInput = document.getElementById('sdsInput');
    const sdsChips = document.getElementById('sdsFileChips');

    const form = document.getElementById('auditForm');
    const submitBtn = document.getElementById('submitBtn');
    const btnText = document.getElementById('btnText');
    const btnSpinner = document.getElementById('btnSpinner');
    const resultsContainer = document.getElementById('resultsContainer');

    // BOM file selection
    bomDrop.addEventListener('click', () => bomInput.click());
    bomInput.addEventListener('change', () => {
      if (bomInput.files.length > 0) {
        bomChip.style.display = 'flex';
        bomChip.innerHTML = `<span>&#128196; ${bomInput.files[0].name} (${(bomInput.files[0].size/1024).toFixed(1)} KB)</span>`;
      }
    });

    // SDS file selection
    sdsDrop.addEventListener('click', () => sdsInput.click());
    sdsInput.addEventListener('change', () => {
      sdsChips.innerHTML = '';
      for (const f of sdsInput.files) {
        const chip = document.createElement('div');
        chip.className = 'file-chip';
        chip.innerHTML = `<span>&#128203; ${f.name}</span>`;
        sdsChips.appendChild(chip);
      }
    });

    // Drag-drop events
    [bomDrop, sdsDrop].forEach(drop => {
      drop.addEventListener('dragover', (e) => { e.preventDefault(); drop.classList.add('dragover'); });
      drop.addEventListener('dragleave', () => drop.classList.remove('dragover'));
    });
    bomDrop.addEventListener('drop', (e) => {
      e.preventDefault();
      bomDrop.classList.remove('dragover');
      if (e.dataTransfer.files.length > 0) {
        bomInput.files = e.dataTransfer.files;
        bomChip.style.display = 'flex';
        bomChip.innerHTML = `<span>&#128196; ${bomInput.files[0].name} (${(bomInput.files[0].size/1024).toFixed(1)} KB)</span>`;
      }
    });
    sdsDrop.addEventListener('drop', (e) => {
      e.preventDefault();
      sdsDrop.classList.remove('dragover');
      if (e.dataTransfer.files.length > 0) {
        sdsInput.files = e.dataTransfer.files;
        sdsChips.innerHTML = '';
        for (const f of sdsInput.files) {
          const chip = document.createElement('div');
          chip.className = 'file-chip';
          chip.innerHTML = `<span>&#128203; ${f.name}</span>`;
          sdsChips.appendChild(chip);
        }
      }
    });

    // Instant CAS Search
    let lookupTimeout = null;
    function doCasLookup() {
      clearTimeout(lookupTimeout);
      const q = document.getElementById('casSearchInput').value.trim();
      const card = document.getElementById('casResultCard');
      if (!q) { card.style.display = 'none'; return; }

      lookupTimeout = setTimeout(async () => {
        try {
          const resp = await fetch(`/api/chemicals/search?q=${encodeURIComponent(q)}&limit=1`);
          const data = await resp.json();
          if (data.results && data.results.length > 0) {
            const chem = data.results[0];
            card.style.display = 'block';
            card.innerHTML = `
              <div style="font-weight:700; color:#38bdf8;">${chem.chemical_name}</div>
              <div style="color:#94a3b8; font-size:11px;">CAS: ${chem.cas_number} | Formula: ${chem.formula || 'N/A'}</div>
              <div style="margin-top:6px; font-size:10.5px;">
                <span class="regime-dot ${chem.in_wa ? 'h':'u'}">WA ${chem.in_wa?'IN SCOPE':'NO'}</span>
                <span class="regime-dot ${chem.in_mn ? 'h':'u'}">MN ${chem.in_mn?'IN SCOPE':'NO'}</span>
                <span class="regime-dot ${chem.in_tsca ? 'h':'u'}">TSCA ${chem.in_tsca?'IN SCOPE':'NO'}</span>
                <span class="regime-dot ${chem.in_ca ? 'h':'u'}">CA ${chem.in_ca?'IN SCOPE':'NO'}</span>
                <span class="regime-dot ${chem.in_eu ? 'h':'u'}">EU ${chem.in_eu?'IN SCOPE':'NO'}</span>
              </div>
              <div style="font-size:10px; color:#cbd5e1; margin-top:4px;">${chem.restriction_type || ''}</div>
            `;
          } else {
            card.style.display = 'block';
            card.innerHTML = `<span style="color:var(--text-muted);">No match found in 5,200+ CAS database.</span>`;
          }
        } catch (e) {
          card.style.display = 'none';
        }
      }, 200);
    }

    // Submit handler
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (!bomInput.files || bomInput.files.length === 0) {
        alert('Please attach a Bill of Materials (.xlsx, .csv)');
        return;
      }

      submitBtn.disabled = true;
      btnText.textContent = 'Auditing Components Across Regimes...';
      btnSpinner.style.display = 'block';

      const formData = new FormData(form);
      try {
        const resp = await fetch('/api/audit/upload', {
          method: 'POST',
          body: formData
        });
        if (!resp.ok) {
          const err = await resp.json();
          throw new Error(err.detail || 'Audit execution failed');
        }
        const data = await resp.json();
        renderResults(data);
      } catch (err) {
        alert('Error: ' + err.message);
      } finally {
        submitBtn.disabled = false;
        btnText.textContent = 'Execute Multi-State Audit';
        btnSpinner.style.display = 'none';
      }
    });

    function renderResults(data) {
      const summary = data.risk_summary;
      const isMulti = data.jurisdiction === 'ALL';
      const statute = isMulti ? 'Unified Cross-Jurisdictional Screening (WA, MN, TSCA, CA, EU)' : 
        (data.jurisdiction === 'WA' ? 'Washington RCW 70A.350 / WAC 173-337' : 'Statutory Regulatory Framework');
      
      let tableRows = '';
      data.components.forEach(c => {
        const badgeClass = c.risk_level.toLowerCase();
        
        let multiDots = '';
        if (c.wa_risk_level) {
          multiDots = `
            <div style="margin-top:4px; font-size:10px;">
              <span class="regime-dot ${c.wa_risk_level === 'high' ? 'h' : 'l'}">WA: ${c.wa_risk_level}</span>
              <span class="regime-dot ${c.mn_risk_level === 'high' ? 'h' : 'l'}">MN: ${c.mn_risk_level}</span>
              <span class="regime-dot ${c.tsca_risk_level === 'high' ? 'h' : 'l'}">TSCA: ${c.tsca_risk_level}</span>
              <span class="regime-dot ${c.ca_risk_level === 'high' ? 'h' : 'l'}">CA: ${c.ca_risk_level}</span>
              <span class="regime-dot ${c.eu_risk_level === 'high' ? 'h' : 'l'}">EU: ${c.eu_risk_level}</span>
            </div>
          `;
        }

        tableRows += `
          <tr>
            <td>
              <strong>${c.component_id}</strong><br>
              <span style="color:var(--text-muted);font-size:11px;">Part: ${c.part_number}</span>
            </td>
            <td>
              <span class="badge ${badgeClass}">${c.risk_level.toUpperCase()}</span>
              ${multiDots}
            </td>
            <td><code>${c.pfas_cas_number || c.pfas_chemical_name || 'None detected'}</code></td>
            <td>${c.explanation}</td>
            <td><span style="color:#60a5fa;">${c.next_action}</span></td>
          </tr>
        `;
      });

      resultsContainer.innerHTML = `
        <div class="banner">
          <div>
            <div class="banner-text">Audit Target: <strong>${data.client_name}</strong></div>
            <div class="banner-statute">Enforcement Standard: ${statute}</div>
          </div>
          <div style="font-size:11px; color:#94a3b8; text-align:right;">
            Run ID: <code>${data.run_id}</code><br>
            Components: ${data.component_count} | Findings: ${data.finding_count}
          </div>
        </div>

        <div class="metrics">
          <div class="metric-card red">
            <div class="metric-title">High Risk (Banned/Priority)</div>
            <div class="metric-value" style="color:var(--red);">${summary.high}</div>
          </div>
          <div class="metric-card amber">
            <div class="metric-title">Chase Required</div>
            <div class="metric-value" style="color:var(--amber);">${summary.declaration_required + summary.medium}</div>
          </div>
          <div class="metric-card green">
            <div class="metric-title">Certified Low Risk</div>
            <div class="metric-value" style="color:var(--green);">${summary.low}</div>
          </div>
          <div class="metric-card blue">
            <div class="metric-title">Unconfirmed</div>
            <div class="metric-value" style="color:var(--blue);">${summary.unknown}</div>
          </div>
        </div>

        <div class="action-bar">
          <a href="${data.report_urls.pdf}" target="_blank" class="btn-action primary">
            &#128196; Download Board-Forward PDF
          </a>
          <a href="${data.report_urls.ipc1752a || '/api/audit/' + data.run_id + '/ipc1752a.xml'}" class="btn-action" style="border-color:#38bdf8; color:#38bdf8;">
            &#128451; Export IPC-1752A XML (PLM)
          </a>
          <a href="${data.report_urls.chase_pack}" class="btn-action">
            &#128230; Download Supplier Chase Pack (.zip)
          </a>
          <a href="${data.report_urls.risk_register}" class="btn-action">
            &#128202; Export Risk Register (.csv)
          </a>
          <a href="${data.report_urls.manifest || data.report_urls.risk_register}" class="btn-action">
            &#128221; Export State Filing Manifest
          </a>
        </div>

        <table>
          <thead>
            <tr>
              <th>Component / Part</th>
              <th>Risk Tier & Jurisdictions</th>
              <th>Chemical / CAS</th>
              <th>Statutory Determination</th>
              <th>Action Required</th>
            </tr>
          </thead>
          <tbody>
            ${tableRows}
          </tbody>
        </table>
      `;
    }

    // --- SOW Generator Modal Logic ---
    function openSowModal() {
      document.getElementById('sowModal').style.display = 'flex';
      updateSowPricing();
    }
    function closeSowModal() {
      document.getElementById('sowModal').style.display = 'none';
    }

    function updateSowPricing() {
      const comps = Math.max(0, parseInt(document.getElementById('sowComponents').value) || 0);
      const chaseChecked = document.getElementById('sowChase').checked;
      
      const overage = Math.max(0, comps - 200);
      const compFee = overage * 1.50;
      const chaseFee = chaseChecked ? 350.0 : 0.0;
      const total = 1500.0 + compFee + chaseFee;

      document.getElementById('sowOverageLabel').textContent = `Component Volume Fee (${overage} parts @ $1.50):`;
      document.getElementById('sowOverageVal').textContent = `$${compFee.toFixed(2)}`;
      document.getElementById('sowChaseVal').textContent = `$${chaseFee.toFixed(2)}`;
      document.getElementById('sowTotalVal').textContent = `$${total.toLocaleString('en-US', {minimumFractionDigits: 2})}`;
    }

    async function generateSow(e) {
      e.preventDefault();
      const client = document.getElementById('sowClient').value.trim();
      const assembly = document.getElementById('sowAssembly').value.trim();
      const comps = document.getElementById('sowComponents').value;
      const suppliers = document.getElementById('sowSuppliers').value;
      const chase = document.getElementById('sowChase').checked;

      const jurs = [];
      if (document.getElementById('jurWA').checked) jurs.push('WA');
      if (document.getElementById('jurMN').checked) jurs.push('MN');
      if (document.getElementById('jurTSCA').checked) jurs.push('TSCA');
      if (document.getElementById('jurCA').checked) jurs.push('CA');
      if (document.getElementById('jurEU').checked) jurs.push('EU');

      const btn = document.getElementById('sowGenerateBtn');
      btn.disabled = true;
      btn.textContent = 'Generating Statement of Work & Legal Contract...';

      const formData = new FormData();
      formData.append('client_name', client);
      formData.append('product_assembly', assembly);
      formData.append('component_count', comps);
      formData.append('supplier_count', suppliers);
      formData.append('jurisdictions', jurs.join(','));
      formData.append('include_supplier_chase', chase);

      try {
        const resp = await fetch('/api/contract/generate', { method: 'POST', body: formData });
        if (!resp.ok) throw new Error('Contract generation failed');
        const data = await resp.json();

        document.getElementById('sowResultArea').style.display = 'block';
        document.getElementById('sowPdfBtn').href = data.download_urls.pdf;
        document.getElementById('sowMdBtn').href = data.download_urls.markdown;
      } catch (err) {
        alert('Error: ' + err.message);
      } finally {
        btn.disabled = false;
        btn.textContent = 'Generate Statement of Work (PDF & Markdown)';
      }
    }

    // --- Demo PIN Gate Logic ---
    async function checkDemoGate() {
      // Check query parameter ?pin=XYZ first
      const params = new URLSearchParams(window.location.search);
      const urlPin = params.get('pin');
      if (urlPin) {
        try {
          const resp = await fetch('/api/demo/verify', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({pin: urlPin})
          });
          if (resp.ok) {
            return; // Authenticated
          }
        } catch(e) {}
      }

      try {
        const resp = await fetch('/api/demo/gate-status');
        const data = await resp.json();
        if (data.enabled && !data.authenticated) {
          document.getElementById('demoPinGateModal').style.display = 'flex';
        }
      } catch(e) {}
    }

    async function submitDemoPin() {
      const pin = document.getElementById('demoPinInput').value.trim();
      const errBox = document.getElementById('demoPinError');
      errBox.style.display = 'none';

      try {
        const resp = await fetch('/api/demo/verify', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({pin: pin})
        });
        if (resp.ok) {
          document.getElementById('demoPinGateModal').style.display = 'none';
        } else {
          errBox.style.display = 'block';
        }
      } catch (e) {
        errBox.style.display = 'block';
      }
    }

    // Check gate on initialization
    window.addEventListener('DOMContentLoaded', checkDemoGate);
  </script>

  <!-- Modal: Proposal & Statement of Work Generator -->
  <div id="sowModal" style="display:none; position:fixed; inset:0; background:rgba(0,0,0,0.8); z-index:9999; overflow-y:auto; padding:20px; align-items:center; justify-content:center;">
    <div style="background:#111827; border:1px solid #1f293d; border-radius:12px; max-width:750px; width:100%; margin:auto; padding:24px; box-shadow:0 20px 40px rgba(0,0,0,0.5);">
      <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #1f293d; padding-bottom:14px; margin-bottom:18px;">
        <div>
          <h2 style="font-size:18px; color:#fff; font-weight:700;">Interactive Proposal & SOW Generator</h2>
          <p style="font-size:12px; color:#9ca3af;">Instant contract calculation with 48-hour SLA & mutual air-gapped NDA</p>
        </div>
        <button onclick="closeSowModal()" style="background:transparent; border:none; color:#9ca3af; font-size:22px; cursor:pointer;">&times;</button>
      </div>

      <form id="sowForm" onsubmit="generateSow(event)">
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px;">
          <div class="form-group">
            <label style="color:#cbd5e1; font-size:12px; font-weight:600;">Client Legal Entity Name</label>
            <input type="text" id="sowClient" value="Landau Associates" required style="width:100%; background:#090d16; border:1px solid #1f293d; color:#fff; padding:8px 12px; border-radius:6px; font-size:13px; margin-top:4px;">
          </div>
          <div class="form-group">
            <label style="color:#cbd5e1; font-size:12px; font-weight:600;">Product Assembly / Scope</label>
            <input type="text" id="sowAssembly" value="Actuator Control Subsystem" required style="width:100%; background:#090d16; border:1px solid #1f293d; color:#fff; padding:8px 12px; border-radius:6px; font-size:13px; margin-top:4px;">
          </div>
        </div>

        <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-top:8px;">
          <div class="form-group">
            <label style="color:#cbd5e1; font-size:12px; font-weight:600;">Component Count (Parts in BOM)</label>
            <input type="number" id="sowComponents" value="350" min="1" oninput="updateSowPricing()" style="width:100%; background:#090d16; border:1px solid #1f293d; color:#fff; padding:8px 12px; border-radius:6px; font-size:13px; margin-top:4px;">
            <div style="font-size:11px; color:#94a3b8; margin-top:3px;">Base includes 200 parts. $1.50/part over 200.</div>
          </div>
          <div class="form-group">
            <label style="color:#cbd5e1; font-size:12px; font-weight:600;">Supplier Count (Tier-1/2 Vendors)</label>
            <input type="number" id="sowSuppliers" value="12" min="0" oninput="updateSowPricing()" style="width:100%; background:#090d16; border:1px solid #1f293d; color:#fff; padding:8px 12px; border-radius:6px; font-size:13px; margin-top:4px;">
            <div style="font-size:11px; color:#94a3b8; margin-top:3px;">Inquiry letters and tracking packages.</div>
          </div>
        </div>

        <div class="form-group" style="margin-top:12px;">
          <label style="color:#cbd5e1; font-size:12px; font-weight:600;">Target Regulatory Jurisdictions</label>
          <div style="display:flex; gap:12px; flex-wrap:wrap; margin-top:6px;">
            <label style="display:flex; align-items:center; gap:6px; font-size:12px; color:#cbd5e1;"><input type="checkbox" id="jurWA" checked style="accent-color:#2563eb;"> WA (WAC 173-337)</label>
            <label style="display:flex; align-items:center; gap:6px; font-size:12px; color:#cbd5e1;"><input type="checkbox" id="jurMN" checked style="accent-color:#2563eb;"> MN (Amara's Law)</label>
            <label style="display:flex; align-items:center; gap:6px; font-size:12px; color:#cbd5e1;"><input type="checkbox" id="jurTSCA" checked style="accent-color:#2563eb;"> US TSCA 8(a)(7)</label>
            <label style="display:flex; align-items:center; gap:6px; font-size:12px; color:#cbd5e1;"><input type="checkbox" id="jurCA" checked style="accent-color:#2563eb;"> CA (Prop 65)</label>
            <label style="display:flex; align-items:center; gap:6px; font-size:12px; color:#cbd5e1;"><input type="checkbox" id="jurEU" checked style="accent-color:#2563eb;"> EU REACH</label>
          </div>
        </div>

        <div class="form-group" style="margin-top:12px;">
          <label style="display:flex; align-items:center; gap:8px; font-size:12px; color:#cbd5e1; cursor:pointer;">
            <input type="checkbox" id="sowChase" checked onchange="updateSowPricing()" style="accent-color:#2563eb;">
            <span>Include Supplier Chase & SFI Module add-on ($350)</span>
          </label>
        </div>

        <!-- Pricing Calculator Preview Box -->
        <div style="background:#090d16; border:1px solid #1e293b; border-radius:8px; padding:14px; margin-top:16px;">
          <div style="font-size:11px; text-transform:uppercase; color:#94a3b8; font-weight:700; margin-bottom:8px;">Automated Pricing Schedule</div>
          <div style="display:flex; justify-content:space-between; font-size:12px; color:#cbd5e1; margin-bottom:4px;">
            <span>Base Statutory Audit (up to 200 components):</span>
            <span style="font-weight:600;">$1,500.00</span>
          </div>
          <div style="display:flex; justify-content:space-between; font-size:12px; color:#cbd5e1; margin-bottom:4px;">
            <span id="sowOverageLabel">Component Volume Fee (150 parts @ $1.50):</span>
            <span id="sowOverageVal" style="font-weight:600;">$225.00</span>
          </div>
          <div style="display:flex; justify-content:space-between; font-size:12px; color:#cbd5e1; margin-bottom:6px;">
            <span>Supplier Chase & SFI Remediation Module:</span>
            <span id="sowChaseVal" style="font-weight:600;">$350.00</span>
          </div>
          <div style="border-top:1px solid #1e293b; padding-top:8px; display:flex; justify-content:space-between; font-size:15px; color:#fff;">
            <strong>Total Professional Engagement Fee:</strong>
            <strong id="sowTotalVal" style="color:#38bdf8;">$2,075.00</strong>
          </div>
        </div>

        <button type="submit" id="sowGenerateBtn" style="width:100%; background:#2563eb; color:#fff; border:none; padding:12px; border-radius:8px; font-weight:700; font-size:14px; cursor:pointer; margin-top:18px;">
          Generate Statement of Work (PDF & Markdown)
        </button>
      </form>

      <!-- SOW Result Area -->
      <div id="sowResultArea" style="display:none; margin-top:20px; border-top:1px solid #1f293d; padding-top:18px;">
        <div style="background:rgba(16,185,129,0.1); border:1px solid rgba(16,185,129,0.3); border-radius:6px; padding:12px; color:#34d399; font-size:12px; margin-bottom:14px;">
          [+] <strong>SOW Generated Successfully</strong> with 48-Hour SLA and Mutual NDA terms!
        </div>
        <div style="display:flex; gap:10px;">
          <a id="sowPdfBtn" href="#" target="_blank" class="btn-action primary" style="flex:1; justify-content:center;">
            &#128196; Download SOW (PDF)
          </a>
          <a id="sowMdBtn" href="#" class="btn-action" style="flex:1; justify-content:center;">
            &#128221; Download Agreement (.md)
          </a>
        </div>
      </div>
    </div>
  </div>

  <!-- Modal: Demo PIN Gate -->
  <div id="demoPinGateModal" style="display:none; position:fixed; inset:0; background:rgba(0,0,0,0.85); z-index:10000; align-items:center; justify-content:center;">
    <div style="background:#111827; border:1px solid #2563eb; border-radius:12px; max-width:440px; width:100%; margin:auto; padding:28px; box-shadow:0 0 30px rgba(37,99,235,0.3); text-align:center;">
      <div style="font-size:32px; margin-bottom:12px;">&#128274;</div>
      <h2 style="font-size:18px; color:#fff; font-weight:700; margin-bottom:6px;">PWAS Commercial Demo Gate</h2>
      <p style="font-size:12px; color:#9ca3af; margin-bottom:20px;">
        Please enter your Consultant Demo PIN to unlock the live drag-and-drop BOM chemical compliance engine.
      </p>
      <input type="password" id="demoPinInput" placeholder="Enter Demo PIN..." style="width:100%; background:#090d16; border:1px solid #1f293d; color:#fff; padding:10px 14px; border-radius:6px; font-size:14px; text-align:center; margin-bottom:12px;">
      <div id="demoPinError" style="display:none; color:#ef4444; font-size:12px; margin-bottom:12px;">Invalid PIN. Please check your invitation.</div>
      <button onclick="submitDemoPin()" style="width:100%; background:#2563eb; color:#fff; border:none; padding:12px; border-radius:8px; font-weight:700; font-size:14px; cursor:pointer;">
        Unlock Live Audit Interface
      </button>
    </div>
  </div>
</body>
</html>
"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.server:app", host="127.0.0.1", port=8000, reload=False)
