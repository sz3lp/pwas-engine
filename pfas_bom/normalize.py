"""
BOM normalization and component_id generation.
Supports leaf_only collapse for multi-level BOMs.
"""

import hashlib
from pathlib import Path
from typing import Optional

import pandas as pd

# Column mappings for common BOM headers (case-insensitive)
BOM_COLUMN_ALIASES = {
    "part_number": ["part number", "part no", "partnum", "partnum", "part_no", "p/n"],
    "supplier": ["supplier", "vendor", "manufacturer", "mfr"],
    "component_name": ["component name", "description", "component", "item", "name"],
    "material": ["material", "material type", "composition"],
    "quantity": ["quantity", "qty", "qty per"],
    "unit": ["unit", "uom"],
    "revision": ["revision", "rev", "version"],
    "assembly_parent": ["assembly parent", "parent", "parent_id", "parent part", "bom level"],
}


def _normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Map common BOM column names to canonical names."""
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    mapping = {}
    for canonical, aliases in BOM_COLUMN_ALIASES.items():
        for col in df.columns:
            if col.lower() in [a.lower() for a in aliases] or col.lower() == canonical.lower():
                mapping[col] = canonical
                break
    df = df.rename(columns=mapping)
    return df


def _generate_component_id(client: str, part_number: str, supplier: str, revision: str) -> str:
    """Generate stable 16-char component_id from sha256."""
    key = f"{client}|{part_number}|{supplier}|{revision}"
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def normalize_bom(
    df: pd.DataFrame,
    source_file: str,
    client_name: str = "",
    collapse_strategy: str = "leaf_only",
) -> pd.DataFrame:
    """
    Normalize BOM to canonical schema and generate component_ids.
    collapse_strategy: 'leaf_only' or 'top_level'
    """
    df = _normalize_column_names(df)
    df = df.fillna("")

    # Ensure required columns exist
    for col in ["part_number", "supplier", "component_name", "material", "quantity", "revision"]:
        if col not in df.columns:
            df[col] = ""
    if "unit" not in df.columns:
        df["unit"] = "EA"
    if "assembly_parent" not in df.columns:
        df["assembly_parent_id"] = ""

    # Normalize assembly_parent for leaf_only
    if "assembly_parent" in df.columns:
        df["assembly_parent_id"] = df["assembly_parent"].astype(str)
    else:
        df["assembly_parent_id"] = ""

    # Generate component_id
    df["component_id"] = df.apply(
        lambda r: _generate_component_id(
            client_name,
            str(r.get("part_number", "")),
            str(r.get("supplier", "")),
            str(r.get("revision", "")),
        ),
        axis=1,
    )

    # Build result with canonical columns
    result = pd.DataFrame(
        {
            "component_id": df["component_id"],
            "assembly_parent_id": df["assembly_parent_id"],
            "part_number": df["part_number"].astype(str),
            "supplier": df["supplier"].astype(str),
            "component_name": df["component_name"].astype(str),
            "material": df["material"].astype(str),
            "quantity": df["quantity"].astype(str),
            "unit": df["unit"].astype(str),
            "revision": df["revision"].astype(str),
            "source_file": source_file,
            "row_index": range(len(df)),
        }
    )

    if collapse_strategy == "leaf_only":
        # Leaf-only: keep rows that are NOT assembly parents (i.e. no other row has this as parent)
        parent_ids = set(result["assembly_parent_id"].dropna().astype(str).unique())
        parent_ids.discard("")
        parent_ids.discard("nan")
        if parent_ids:
            # Keep rows whose component_id is not in parent_ids (they are leaves)
            part_ids = set(result["part_number"].astype(str))
            # In a flat BOM, assembly_parent_id is typically empty - keep all
            # For multi-level: leaf = rows that have no children
            child_part_ids = set(result["assembly_parent_id"].astype(str).unique())
            child_part_ids.discard("")
            child_part_ids.discard("nan")
            if child_part_ids:
                # Rows whose part_number is a parent of another row = assemblies
                # Leaf = part_number not in "assembly_parent_id" values
                leaves = result[~result["part_number"].astype(str).isin(child_part_ids)]
                if len(leaves) > 0:
                    result = leaves.reset_index(drop=True)
        # If no parent structure, keep all (flat BOM)

    return result
