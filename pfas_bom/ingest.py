"""Discover and load input files from a run directory."""

from pathlib import Path
from typing import Optional

import pandas as pd


from .ipc1752a import parse_ipc1752a_xml


def discover_inputs(run_dir: Path) -> dict:
    """
    Discover BOM files, IPC-1752A XML declarations, PDFs, and client profile in run_dir/input/.
    Returns dict with keys: bom_path, bom_df, pdf_paths, client_profile_path.
    """
    input_dir = run_dir / "input"
    if not input_dir.exists():
        return {"error": "input/ directory not found"}

    result = {
        "bom_path": None,
        "bom_df": None,
        "pdf_paths": [],
        "client_profile_path": None,
    }

    # Find BOM (Excel, CSV, or IPC-1752A XML)
    for ext in (".xlsx", ".xls", ".csv", ".xml"):
        for f in input_dir.glob(f"*{ext}"):
            if f.name.startswith("~"):
                continue
            if "client_profile" in f.name.lower():
                continue
            if ext == ".csv":
                result["bom_path"] = f
                result["bom_df"] = pd.read_csv(f)
                break
            elif ext == ".xml":
                result["bom_path"] = f
                result["bom_df"] = parse_ipc1752a_xml(f)
                break
            else:
                result["bom_path"] = f
                result["bom_df"] = pd.read_excel(f)
                break
        if result["bom_path"]:
            break

    # Find PDFs
    result["pdf_paths"] = sorted(input_dir.glob("*.pdf"))

    # Client profile
    cp = input_dir / "client_profile.json"
    if cp.exists():
        result["client_profile_path"] = cp

    return result


def load_bom(path: Path) -> pd.DataFrame:
    """Load BOM from Excel, CSV, or IPC-1752A XML."""
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path)
    elif suffix == ".xml":
        return parse_ipc1752a_xml(path)
    return pd.read_excel(path)

