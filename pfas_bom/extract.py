"""Extract text from PDFs and BOM for PFAS scanning."""

import re
from pathlib import Path
from typing import Optional

import pdfplumber
import pandas as pd


def extract_pdf_text(pdf_path: Path) -> dict[int, str]:
    """Extract text per page from PDF. Returns {page_num: text}."""
    result = {}
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages, start=1):
                text = page.extract_text()
                result[i] = text or ""
    except Exception:
        result[1] = ""
    return result


def extract_bom_text(df: pd.DataFrame) -> str:
    """Extract searchable text from BOM columns (description, material, etc.)."""
    cols = ["component_name", "material", "part_number", "component_id"]
    available = [c for c in cols if c in df.columns]
    if not available:
        return ""
    return "\n".join(df[available].astype(str).agg(" ".join, axis=1).tolist())


def extract_all_documents(input_dir: Path) -> dict:
    """
    Extract text from all PDFs and return structured data.
    Returns: {filepath: {page: text}}
    """
    extracted = {}
    for pdf_path in sorted(input_dir.glob("*.pdf")):
        extracted[str(pdf_path.name)] = extract_pdf_text(pdf_path)
    return extracted


def get_document_text_for_component(
    extracted: dict,
    component_id: str,
    part_number: str,
    supplier: str,
    material: str,
) -> list[tuple[str, int, str]]:
    """
    Get relevant document text for a component.
    Returns list of (evidence_file, page, text) - linkage is simplified;
    full linkage_method/linkage_confidence would require part number matching in PDFs.
    """
    results = []
    part_lower = str(part_number).lower()
    supplier_lower = str(supplier).lower()
    material_lower = str(material).lower()

    for filename, pages in extracted.items():
        for page_num, text in pages.items():
            if not text:
                continue
            text_lower = text.lower()
            # Simple linkage: direct part match > supplier+material > material class
            if part_lower and part_lower in text_lower:
                results.append((filename, page_num, text))
            elif supplier_lower and supplier_lower in text_lower and (material_lower in text_lower or "pfas" in text_lower or "fluor" in text_lower):
                results.append((filename, page_num, text))
            elif material_lower and material_lower in text_lower:
                results.append((filename, page_num, text))
            else:
                # Include all PDFs for now - linkage_confidence will be low
                results.append((filename, page_num, text))
    return results
