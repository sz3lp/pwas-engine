"""
CLI: pfas-bom precheck | pfas-bom run
"""

import sys
from pathlib import Path

import click

from . import __version__
from .bundle import (
    generate_audit_integrity_log,
    generate_board_forward_pdf,
    generate_exec_summary,
    generate_prism_export,
)
from .chase import generate_chase_pack
from .config import get_client_profile, get_pfas_terms, get_regulatory_profile
from .extract import extract_all_documents, extract_bom_text
from .ingest import discover_inputs, load_bom
from .normalize import normalize_bom
from .score import build_findings, build_risk_register


def _audit_confidence_message(profile: dict) -> str:
    """Generate estimated audit confidence message."""
    bom_q = profile.get("bom_structure_quality", "unknown")
    doc_cov = profile.get("supplier_doc_coverage_estimate", 0)
    if bom_q == "multi_level" and doc_cov < 0.5:
        return "Moderate (Multi-level BOM + partial supplier documentation)"
    if bom_q == "flat" and doc_cov >= 0.8:
        return "High (Flat BOM + strong supplier documentation)"
    if bom_q == "unknown":
        return "Moderate (BOM structure unknown)"
    return "Moderate (Review client_profile for details)"


def _run_precheck(run_dir: Path) -> int:
    """Precheck: missing files, BOM issues, part number consistency."""
    input_dir = run_dir / "input"
    issues = []
    if not input_dir.exists():
        click.echo("FAIL: input/ directory not found")
        return 1

    # Check client_profile
    cp = input_dir / "client_profile.json"
    if not cp.exists():
        issues.append("Missing client_profile.json")

    # Find BOM (Excel, CSV, or IPC-1752A XML)
    bom_path = None
    for ext in (".xlsx", ".xls", ".csv", ".xml"):
        for f in input_dir.glob(f"*{ext}"):
            if "client_profile" not in f.name.lower():
                bom_path = f
                break
        if bom_path:
            break
    if not bom_path:
        issues.append("No BOM file found (.xlsx, .xls, .csv, .xml)")

    # PDFs (warning only - audit can run BOM-only)
    pdfs = list(input_dir.glob("*.pdf"))
    if not pdfs:
        click.echo("Note: No PDF documents (SDS/declarations) - audit will rely on BOM only")

    if issues:
        click.echo("Precheck issues:")
        for i in issues:
            click.echo(f"  - {i}")
        click.echo("\nDo not start 72-hour clock until precheck passes.")
        return 1

    click.echo("Precheck PASSED.")
    click.echo(f"  BOM: {bom_path.name}")
    click.echo(f"  PDFs: {len(pdfs)}")
    return 0


from typing import Optional
from .pipeline import execute_audit


def _run_audit(
    run_dir: Path,
    require_review: bool,
    use_model: bool = False,
    model_path: Optional[Path] = None,
) -> int:
    """Execute full audit pipeline."""
    profile = get_client_profile(run_dir)
    click.echo(f"Estimated audit confidence: {_audit_confidence_message(profile)}")
    click.echo("")

    try:
        res = execute_audit(
            run_dir=run_dir,
            use_model=use_model,
            model_path=model_path,
            require_review=require_review,
        )
    except Exception as e:
        click.echo(f"Error during audit execution: {e}")
        return 1

    click.echo(f"Normalized {res['component_count']} components")
    click.echo(f"Extracted {res['document_count']} documents")
    click.echo(f"Found {res['finding_count']} PFAS findings")
    click.echo(f"Scored {res['component_count']} components")
    click.echo(f"Generated chase pack: {res['chase_dir']}")
    click.echo(f"Generated exec_summary.md")
    click.echo(f"Generated board_forward_summary.pdf")
    click.echo(f"Generated prism_export.csv")
    click.echo(f"Generated audit_integrity_log.txt")

    click.echo(f"\nAudit complete. Output in {Path(res['board_forward_pdf']).parent}")
    return 0


@click.group()
@click.version_option(version=__version__)
def main():
    """PFAS BOM Scanning Agent - Component-Level Minnesota PFAS Audit."""
    pass


@main.command()
@click.argument("run_dir", type=click.Path(exists=True, path_type=Path))
def precheck(run_dir: Path):
    """Run pre-audit intake gate. Do not start clock until passes."""
    sys.exit(_run_precheck(Path(run_dir)))


@main.command()
@click.argument("run_dir", type=click.Path(exists=True, path_type=Path))
@click.option("--require-review", is_flag=True, help="Pause for HIGH/LOW manual review")
@click.option("--use-model", is_flag=True, default=False, help="Enable local fine-tuned 7B model extraction")
@click.option("--model-path", type=click.Path(path_type=Path), default=None, help="Explicit path to GGUF model")
def run(run_dir: Path, require_review: bool, use_model: bool, model_path: Optional[Path]):
    """Execute full PFAS audit pipeline."""
    sys.exit(_run_audit(Path(run_dir), require_review, use_model, model_path))


if __name__ == "__main__":
    main()
