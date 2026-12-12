"""Load and expose configuration from YAML/JSON configs."""

import json
from pathlib import Path

import yaml

# Default config root relative to package
CONFIG_ROOT = Path(__file__).resolve().parent.parent / "configs"


def load_yaml(name: str) -> dict:
    """Load a YAML config file."""
    path = CONFIG_ROOT / name
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_json(path: Path) -> dict:
    """Load a JSON file (supports utf-8-sig for Windows UTF-8 BOM)."""
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)



def get_pfas_terms() -> dict:
    """Load PFAS keyword dictionary."""
    return load_yaml("pfas_terms.yml")


def get_materials_taxonomy() -> dict:
    """Load materials taxonomy for UNKNOWN triggers."""
    return load_yaml("materials_taxonomy.yml")


def get_regulatory_profile() -> dict:
    """Load regulatory profile (jurisdiction, field mappings)."""
    return load_yaml("regulatory_profile.yml")


def get_regulatory_basis(jurisdiction: str = None) -> dict:
    """Load regulatory basis library for given jurisdiction (defaults to regulatory_profile.yml)."""
    if jurisdiction is None:
        profile = get_regulatory_profile()
        jurisdiction = profile.get("jurisdiction", "mn")
    data = load_yaml("regulatory_basis_library.yml")
    basis = dict(data.get(jurisdiction, data.get("mn", {})))
    basis["jurisdiction_code"] = jurisdiction
    return basis



def get_client_profile(run_dir: Path) -> dict:
    """Load client_profile.json from run input directory."""
    path = run_dir / "input" / "client_profile.json"
    if not path.exists():
        return {}
    return load_json(path)
