"""
Core Chemical / Priority Substance Compliance Audit Execution Pipeline.
Decoupled from CLI to allow invocation from CLI, REST API, or background tasks.
Supports all 5 statutory regimes: WA, MN, TSCA, CA, EU, and 'all' multi-screening.
"""

from pathlib import Path
from typing import Any, Dict, Optional
import pandas as pd

from . import __version__
from .bundle import (
    generate_audit_integrity_log,
    generate_board_forward_pdf,
    generate_exec_summary,
    generate_filing_manifests,
    generate_prism_export,
)
from .chase import generate_chase_pack
from .config import get_client_profile
from .extract import extract_all_documents, extract_bom_text
from .ingest import discover_inputs
from .ipc1752a import export_ipc1752a_xml
from .normalize import normalize_bom
from .score import build_findings, build_risk_register
from .model_extractor import LocalComplianceExtractor


def execute_audit(
    run_dir: Path,
    use_model: bool = False,
    model_path: Optional[Path] = None,
    require_review: bool = False,
    jurisdiction: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Execute full chemical compliance audit on a run directory.
    Returns structured results metadata.
    """
    run_dir = Path(run_dir).resolve()
    input_dir = run_dir / "input"
    output_dir = run_dir / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load client profile
    profile = get_client_profile(run_dir)
    client_name = profile.get("client_name", run_dir.name)
    collapse = profile.get("collapse_strategy", "leaf_only")
    
    # Priority for jurisdiction: parameter > profile > default 'wa'
    if jurisdiction is None:
        jurisdiction = profile.get("jurisdiction", "wa")
    jurisdiction = str(jurisdiction).lower()

    # Ingest
    discovered = discover_inputs(run_dir)
    if "error" in discovered:
        raise ValueError(discovered["error"])
    if discovered["bom_df"] is None:
        raise ValueError("No BOM file found in input directory")

    bom_df = discovered["bom_df"]
    bom_path = discovered["bom_path"]
    source_file = bom_path.name if bom_path else "bom"

    # Normalize
    normalized_bom = normalize_bom(bom_df, source_file, client_name, collapse)
    normalized_bom.to_csv(output_dir / "normalized_bom.csv", index=False)

    # Extract
    extracted = extract_all_documents(input_dir)
    bom_text = extract_bom_text(normalized_bom)

    # Local model extractor if enabled
    extractor = None
    if use_model:
        extractor = LocalComplianceExtractor(model_path=str(model_path) if model_path else None)

    # Scan & findings
    findings = build_findings(normalized_bom, extracted, bom_text, model_extractor=extractor)
    findings.to_csv(output_dir / "pfas_findings.csv", index=False)

    # Risk register (multi-jurisdiction aware)
    risk_register = build_risk_register(normalized_bom, findings, jurisdiction=jurisdiction)
    risk_register.to_csv(output_dir / "risk_register.csv", index=False)
    normalized_bom.to_csv(output_dir / "normalized_bom.csv", index=False)

    # Chase pack
    chase_dir = generate_chase_pack(risk_register, normalized_bom, output_dir, jurisdiction=jurisdiction)

    # State-specific filing manifests & PRISM export
    manifest_paths = generate_filing_manifests(risk_register, normalized_bom, output_dir, jurisdiction=jurisdiction)
    product_registry = pd.DataFrame()
    generate_prism_export(risk_register, normalized_bom, product_registry, output_dir / "prism_export.csv")

    # Enterprise IPC-1752A Class D Full Material Disclosure XML export (Teamcenter / Windchill)
    ipc1752a_path = output_dir / "ipc1752a_export.xml"
    export_ipc1752a_xml(
        risk_register,
        bom_df=normalized_bom,
        output_path=ipc1752a_path,
        client_name=client_name,
        assembly_name=f"{client_name} Assembly",
    )

    # Exec summary
    exec_summary_path = output_dir / "exec_summary.md"
    generate_exec_summary(risk_register, normalized_bom, exec_summary_path, client_name, jurisdiction=jurisdiction)

    # Board PDF
    board_pdf_path = output_dir / "board_forward_summary.pdf"
    generate_board_forward_pdf(risk_register, board_pdf_path, client_name, normalized_bom, jurisdiction=jurisdiction, findings=findings)

    # Audit integrity log
    input_files = [discovered["bom_path"]] + discovered["pdf_paths"]
    config_versions = {
        "pfas_terms": "1.0",
        "regulatory_profile": "2.0",
        "regulatory_basis_library": "2.0",
        "chemicals_db": "2.0 (5,250+ CAS)",
        "script_version": __version__,
        "active_jurisdiction": jurisdiction.upper(),
        "ipc1752a_standard": "IPC-1752A Class D FMD (2.0)",
    }
    integrity_path = output_dir / "audit_integrity_log.txt"
    generate_audit_integrity_log(input_files, integrity_path, config_versions)

    # Calculate summary metrics
    risk_summary = {
        "high": int((risk_register["risk_level"] == "high").sum()),
        "medium": int((risk_register["risk_level"] == "medium").sum()),
        "declaration_required": int((risk_register["risk_level"] == "declaration_required").sum()),
        "low": int((risk_register["risk_level"] == "low").sum()),
        "unknown": int((risk_register["risk_level"] == "unknown").sum()),
    }

    return {
        "status": "success",
        "run_id": run_dir.name,
        "client_name": client_name,
        "jurisdiction": jurisdiction,
        "component_count": len(normalized_bom),
        "document_count": len(extracted),
        "finding_count": len(findings),
        "risk_summary": risk_summary,
        "board_forward_pdf": str(board_pdf_path),
        "exec_summary_md": str(exec_summary_path),
        "risk_register_csv": str(output_dir / "risk_register.csv"),
        "ipc1752a_xml": str(ipc1752a_path),
        "audit_integrity_log": str(integrity_path),
        "chase_dir": str(chase_dir),
        "manifest_paths": manifest_paths,
    }
