"""
PFAS and Priority Chemical scan, statutory SQLite cross-referencing,
findings aggregation, and multi-jurisdictional risk scoring.
Supports WA Safer Products Act, MN Amara's Law, US EPA TSCA 8(a)(7),
California Prop 65, EU REACH SVHC/Annex XVII, and unified multi-regime screening.
"""

import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

from .config import get_materials_taxonomy, get_pfas_terms, get_regulatory_basis
from .db import get_chemical_db, normalize_cas, validate_cas_checksum

# CAS pattern: 2-7 digits, 2 digits, 1 digit
CAS_PATTERN = re.compile(r"\b\d{2,7}-\d{2}-\d\b")
CONTEXT_CHARS = 250

RISK_PRIORITY = {
    "high": 5,
    "medium": 4,
    "declaration_required": 3,
    "unknown": 2,
    "low": 1,
}


def _load_terms():
    terms = get_pfas_terms()
    direct = [t.lower() for t in terms.get("direct", [])]
    indirect = [t.lower() for t in terms.get("indirect", [])]
    negative = [t.lower() for t in terms.get("negative_claims", [])]
    return direct, indirect, negative


def scan_text_for_pfas(text: str) -> list[dict]:
    """
    Scan text for priority chemicals and PFAS indicators with SQLite database validation.
    Returns findings with match_string, match_type, raw_context, confidence, and chemical db metadata.
    """
    if not text or not isinstance(text, str):
        return []
    text_lower = text.lower()
    findings = []
    direct, indirect, negative = _load_terms()
    db = get_chemical_db()

    # 1. CAS numbers with SQLite validation
    for m in CAS_PATTERN.finditer(text):
        cas_candidate = m.group()
        start = max(0, m.start() - CONTEXT_CHARS)
        end = min(len(text), m.end() + CONTEXT_CHARS)
        raw_ctx = text[start:end]

        # Verify CAS check-digit and query chemicals.db
        if validate_cas_checksum(cas_candidate):
            chem_info = db.lookup_cas(cas_candidate)
            findings.append({
                "match_string": cas_candidate,
                "match_type": "cas",
                "raw_context": raw_ctx,
                "confidence": 1.0,
                "chemical_record": chem_info,
            })
        else:
            findings.append({
                "match_string": cas_candidate,
                "match_type": "cas_unverified",
                "raw_context": raw_ctx,
                "confidence": 0.5,
                "chemical_record": None,
            })

    # 2. Direct keywords & Trade names
    for term in direct:
        for m in re.finditer(re.escape(term), text_lower, re.IGNORECASE):
            start = max(0, m.start() - CONTEXT_CHARS)
            end = min(len(text), m.end() + CONTEXT_CHARS)
            matched_term = text[m.start():m.end()]
            
            # Check if this term matches a known chemical or synonym in chemicals.db
            db_matches = db.lookup_synonym(matched_term)
            chem_rec = db_matches[0] if db_matches else None

            findings.append({
                "match_string": matched_term,
                "match_type": "keyword",
                "raw_context": text[start:end],
                "confidence": 0.95,
                "chemical_record": chem_rec,
            })

    # 3. Indirect keywords
    for term in indirect:
        if term in direct:
            continue
        for m in re.finditer(re.escape(term), text_lower, re.IGNORECASE):
            start = max(0, m.start() - CONTEXT_CHARS)
            end = min(len(text), m.end() + CONTEXT_CHARS)
            matched_term = text[m.start():m.end()]
            
            db_matches = db.lookup_synonym(matched_term)
            chem_rec = db_matches[0] if db_matches else None

            findings.append({
                "match_string": matched_term,
                "match_type": "keyword",
                "raw_context": text[start:end],
                "confidence": 0.7,
                "chemical_record": chem_rec,
            })

    # 4. Negative claims
    for term in negative:
        for m in re.finditer(re.escape(term), text_lower, re.IGNORECASE):
            start = max(0, m.start() - CONTEXT_CHARS)
            end = min(len(text), m.end() + CONTEXT_CHARS)
            findings.append({
                "match_string": text[m.start():m.end()],
                "match_type": "negative_claim",
                "raw_context": text[start:end],
                "confidence": 0.9,
                "chemical_record": None,
            })

    return findings


def _evidence_strength(finding: dict, linkage_method: str) -> int:
    """Evidence strength 0-5 per plan."""
    mt = finding.get("match_type", "")
    if mt in ("cas", "pdf_model_extraction"):
        if linkage_method == "direct_part_match":
            return 5
        if linkage_method == "supplier_material_match":
            return 4
        return 3
    if mt == "keyword":
        s = finding.get("match_string", "").lower()
        if any(x in s for x in ["ptfe", "pfoa", "pfos", "fluoropolymer", "fkm", "viton", "genx", "pfa", "fep"]):
            return 4 if linkage_method == "direct_part_match" else 3
        return 2
    if mt == "negative_claim":
        return 1
    return 0


def _linkage_for_component(
    evidence_file: str,
    part_number: str,
    supplier: str,
    text: str,
) -> tuple[str, float]:
    """Determine linkage_method and linkage_confidence."""
    pl = str(part_number).lower()
    sl = str(supplier).lower()
    tl = text.lower()
    if pl and pl in tl:
        return "direct_part_match", 0.95
    if sl in tl and ("part" in tl or "material" in tl or (pl[:6] in tl if len(pl) >= 6 else False)):
        return "supplier_material_match", 0.7
    return "inferred_by_material_class", 0.3


def build_findings(
    normalized_bom: pd.DataFrame,
    extracted_docs: dict,
    bom_text: str,
    model_extractor: Optional[object] = None,
) -> pd.DataFrame:
    """Build pfas_findings from BOM + extracted PDFs with chemicals.db cross-referencing."""
    rows = []
    finding_seq = 0

    # Scan each BOM row's text (component_name + material)
    for _, comp in normalized_bom.iterrows():
        row_text = " ".join(str(comp.get(c, "")) for c in ["component_name", "material", "part_number"])
        comp_findings = scan_text_for_pfas(row_text)
        for f in comp_findings:
            finding_seq += 1
            chem_rec = f.get("chemical_record") or {}
            rows.append({
                "finding_id": f"F-{comp['component_id']}-{finding_seq}",
                "component_id": comp["component_id"],
                "evidence_type": "bom",
                "evidence_file": "bom",
                "evidence_page": 0,
                "match_string": f["match_string"],
                "match_type": f["match_type"],
                "confidence": f["confidence"],
                "raw_context": f["raw_context"][:500],
                "linkage_confidence": 0.95,
                "linkage_method": "direct_part_match",
                "chemical_name": chem_rec.get("chemical_name", ""),
                "cas_number": chem_rec.get("cas_number", ""),
                "in_tsca": chem_rec.get("in_tsca", 0),
                "in_wa": chem_rec.get("in_wa", 0),
                "in_mn": chem_rec.get("in_mn", 0),
                "in_ca": chem_rec.get("in_ca", 0),
                "in_eu": chem_rec.get("in_eu", 0),
                "citation": chem_rec.get("statutory_citation_wa") or chem_rec.get("statutory_citation_tsca") or "",
            })

    # Scan PDFs - link to components by part/supplier match in text
    for filename, pages in extracted_docs.items():
        for page_num, text in pages.items():
            if not text:
                continue
            doc_findings = scan_text_for_pfas(text)
            for f in doc_findings:
                chem_rec = f.get("chemical_record") or {}
                for _, comp in normalized_bom.iterrows():
                    linkage_method, linkage_conf = _linkage_for_component(
                        filename, comp["part_number"], comp["supplier"], text
                    )
                    if linkage_conf >= 0.5:
                        finding_seq += 1
                        rows.append({
                            "finding_id": f"F-{comp['component_id']}-{finding_seq}",
                            "component_id": comp["component_id"],
                            "evidence_type": "sds" if "sds" in filename.lower() else "declaration" if "declaration" in filename.lower() else "pdf",
                            "evidence_file": filename,
                            "evidence_page": page_num,
                            "match_string": f["match_string"],
                            "match_type": f["match_type"],
                            "confidence": f["confidence"],
                            "raw_context": f["raw_context"][:500],
                            "linkage_confidence": linkage_conf,
                            "linkage_method": linkage_method,
                            "chemical_name": chem_rec.get("chemical_name", ""),
                            "cas_number": chem_rec.get("cas_number", ""),
                            "in_tsca": chem_rec.get("in_tsca", 0),
                            "in_wa": chem_rec.get("in_wa", 0),
                            "in_mn": chem_rec.get("in_mn", 0),
                            "in_ca": chem_rec.get("in_ca", 0),
                            "in_eu": chem_rec.get("in_eu", 0),
                            "citation": chem_rec.get("statutory_citation_wa") or chem_rec.get("statutory_citation_tsca") or "",
                        })

            # If local fine-tuned model extractor is provided
            if model_extractor is not None:
                try:
                    model_items = model_extractor.extract_from_text(text)
                    for item in model_items:
                        chem_cas = item.get("cas_number") or item.get("chemical_name", "")
                        if not chem_cas:
                            continue
                        for _, comp in normalized_bom.iterrows():
                            linkage_method, linkage_conf = _linkage_for_component(
                                filename, comp["part_number"], comp["supplier"], text
                            )
                            if linkage_conf >= 0.5:
                                finding_seq += 1
                                rows.append({
                                    "finding_id": f"F-{comp['component_id']}-{finding_seq}",
                                    "component_id": comp["component_id"],
                                    "evidence_type": "sds" if "sds" in filename.lower() else "declaration" if "declaration" in filename.lower() else "pdf",
                                    "evidence_file": filename,
                                    "evidence_page": page_num,
                                    "match_string": chem_cas,
                                    "match_type": "pdf_model_extraction",
                                    "confidence": 0.98,
                                    "raw_context": str(item.get("verbatim_evidence", ""))[:500] or text[:500],
                                    "linkage_confidence": linkage_conf,
                                    "linkage_method": linkage_method,
                                    "chemical_name": item.get("chemical_name", ""),
                                    "cas_number": item.get("cas_number", ""),
                                    "in_tsca": 1,
                                    "in_wa": 1,
                                    "in_mn": 1,
                                    "in_ca": 0,
                                    "in_eu": 0,
                                    "citation": "Model extracted chemical declaration",
                                })
                except Exception:
                    pass

    return pd.DataFrame(rows) if rows else pd.DataFrame()


def _is_unknown_material(material: str) -> bool:
    """Check if material class triggers UNKNOWN."""
    tax = get_materials_taxonomy()
    triggers = tax.get("unknown_trigger_classes", [])
    ml = str(material).lower()
    return any(t in ml for t in triggers)


def score_risk(
    component_id: str,
    part_number: str,
    material: str,
    findings: pd.DataFrame,
    jurisdiction: str = "wa",
) -> dict:
    """
    Score chemical compliance risk for one component across 5 statutory regimes:
    WA (WAC 173-337), MN (Amara's Law), TSCA 8(a)(7), CA (Prop 65), and EU (REACH SVHC).
    When jurisdiction is 'all', evaluates all 5 regimes simultaneously.
    """
    jurisdiction = (jurisdiction or "wa").lower()
    comp_findings = findings[findings["component_id"] == component_id] if (len(findings) > 0 and "component_id" in findings.columns) else (findings if len(findings) > 0 else pd.DataFrame())

    pfas_detected = False
    pfas_functional_indicator = False
    intent_status = "not_provided"
    best_evidence_id = ""
    best_strength = 0
    pfas_chemical_name = ""
    pfas_cas_number = ""
    reason_codes = []
    statutory_citations = []

    # Regime-specific detection flags
    regime_detected = {
        "wa": False,
        "mn": False,
        "tsca": False,
        "ca": False,
        "eu": False,
    }

    db = get_chemical_db()

    for _, f in comp_findings.iterrows():
        mt = f.get("match_type", "")
        m_str = str(f.get("match_string", "")).strip()

        if mt in ("cas", "cas_unverified"):
            # Check DB flags against authoritative chemical database
            chem = db.lookup_cas(m_str)
            if chem:
                if chem.get("is_pfas"):
                    pfas_detected = True
                pfas_cas_number = m_str
                reason_codes.append("cas_detected")
                pfas_chemical_name = chem.get("chemical_name", "")
                if chem.get("in_wa"): regime_detected["wa"] = True
                if chem.get("in_mn"): regime_detected["mn"] = True
                if chem.get("in_tsca"): regime_detected["tsca"] = True
                if chem.get("in_ca"): regime_detected["ca"] = True
                if chem.get("in_eu"): regime_detected["eu"] = True

                # Statutory citations ordered with primary jurisdiction first
                ordered_regimes = [jurisdiction] if jurisdiction in ("wa", "mn", "tsca", "ca", "eu") else []
                for r in ["wa", "mn", "tsca", "ca", "eu"]:
                    if r not in ordered_regimes:
                        ordered_regimes.append(r)

                for k in ordered_regimes:
                    c_text = chem.get(f"statutory_citation_{k}")
                    if c_text and c_text not in statutory_citations:
                        statutory_citations.append(c_text)
            else:
                # Chemical CAS is unlisted in the verified statutory database (e.g. water 7732-18-5)
                # Mark as unconfirmed / non-regulated chemical, NEVER high-risk restricted PFAS
                reason_codes.append("unconfirmed_non_regulated_cas")

        elif mt == "pdf_model_extraction":
            pfas_detected = True
            if CAS_PATTERN.search(m_str):
                pfas_cas_number = m_str
            else:
                pfas_chemical_name = m_str
            reason_codes.append("model_extracted_chemical")
            regime_detected["wa"] = True
            regime_detected["mn"] = True
            regime_detected["tsca"] = True

        elif mt == "keyword":
            s = m_str.lower()
            if any(x in s for x in ["ptfe", "pfoa", "pfos", "fluoropolymer", "fluorinated", "fkm", "viton", "pfa", "fep", "genx", "pvdf", "etfe", "thv"]):
                pfas_detected = True
                pfas_chemical_name = m_str
                regime_detected["wa"] = True
                regime_detected["mn"] = True
                regime_detected["tsca"] = True
                # Check DB for trade name/synonym
                db_matches = db.lookup_synonym(m_str)
                if db_matches:
                    top_m = db_matches[0]
                    pfas_cas_number = pfas_cas_number or top_m.get("cas_number", "")
                    if top_m.get("in_wa"): regime_detected["wa"] = True
                    if top_m.get("in_mn"): regime_detected["mn"] = True
                    if top_m.get("in_tsca"): regime_detected["tsca"] = True
                    if top_m.get("in_ca"): regime_detected["ca"] = True
                    if top_m.get("in_eu"): regime_detected["eu"] = True
            else:
                pfas_functional_indicator = True
                reason_codes.append("functional_indicator")

        elif mt == "negative_claim":
            if "no intentionally added" in m_str.lower() or "pfas free" in m_str.lower() or "pfas-free" in m_str.lower():
                intent_status = "declared_no"
                reason_codes.append("negative_claim")

        strength = _evidence_strength(f.to_dict(), f.get("linkage_method", "inferred_by_material_class"))
        if strength > best_strength:
            best_strength = strength
            best_evidence_id = f.get("finding_id", "")

    # Helper to evaluate risk tier for any specific regime
    def _evaluate_regime_tier(reg: str) -> str:
        is_hit = regime_detected.get(reg, False)
        if is_hit:
            return "high"
        if pfas_functional_indicator:
            return "medium"
        if intent_status == "declared_no":
            if best_strength >= 3 and "part" in str(comp_findings["raw_context"].iloc[0] if len(comp_findings) > 0 else "").lower():
                return "low"
            return "declaration_required"
        if intent_status == "not_provided" and _is_unknown_material(material):
            return "unknown"
        return "unknown"

    wa_risk = _evaluate_regime_tier("wa")
    mn_risk = _evaluate_regime_tier("mn")
    tsca_risk = _evaluate_regime_tier("tsca")
    ca_risk = _evaluate_regime_tier("ca")
    eu_risk = _evaluate_regime_tier("eu")

    # Overall composite risk tier
    if jurisdiction == "all":
        # Highest risk priority across all 5 regimes
        tiers = [wa_risk, mn_risk, tsca_risk, ca_risk, eu_risk]
        risk_level = max(tiers, key=lambda t: RISK_PRIORITY.get(t, 0))
    elif jurisdiction in regime_detected:
        risk_level = _evaluate_regime_tier(jurisdiction)
    else:
        risk_level = wa_risk

    # Determine next action & explanation
    if risk_level == "high":
        next_action = "Report CAS / verify statutory exemption"
        explanation = f"Restricted priority chemical detected: {pfas_cas_number or pfas_chemical_name}"
    elif risk_level == "medium":
        next_action = "Obtain supplier chemical disclosure"
        explanation = "Functional indicator (fluoropolymer/coating/treatment) documented"
    elif risk_level == "declaration_required":
        next_action = "Request part-specific statement on letterhead"
        explanation = "Generic negative claim - signed part-specific declaration required"
    elif risk_level == "low":
        next_action = "File with supplier declaration"
        explanation = "Supplier certified no intentionally added priority chemical"
    else:
        risk_level = "unknown"
        next_action = "Issue supplier chemical survey"
        explanation = "No evidence found; material class may contain priority chemicals"

    reg_basis = get_regulatory_basis(jurisdiction if jurisdiction != "all" else "all")
    short_title = reg_basis.get("short_title", "Statutory Compliance Framework")
    statute = reg_basis.get("statute", "Multi-Jurisdiction")
    regulatory_basis = f"{short_title} ({statute}) – restricted chemical requirement"
    
    if statutory_citations:
        regulatory_basis_detail = "; ".join(statutory_citations[:3])
    elif risk_level == "high":
        regulatory_basis_detail = f"{statute} requires reporting or certification of priority chemicals at component level. CAS {pfas_cas_number or pfas_chemical_name} detected."
    else:
        regulatory_basis_detail = f"Subject to verification under {statute}."

    return {
        "component_id": component_id,
        "risk_level": risk_level,
        "confidence": 0.85 if pfas_detected else 0.7,
        "reason_codes": ",".join(reason_codes) if reason_codes else "",
        "pfas_detected": pfas_detected,
        "pfas_functional_indicator": pfas_functional_indicator,
        "supplier_declares_intentionally_added": intent_status != "not_provided",
        "intent_status": intent_status,
        "pfas_chemical_name": pfas_chemical_name,
        "pfas_cas_number": pfas_cas_number,
        "next_action": next_action,
        "explanation": explanation,
        "evidence_trace_id": best_evidence_id,
        "evidence_strength_score": best_strength,
        "regulatory_basis": regulatory_basis,
        "regulatory_basis_detail": regulatory_basis_detail,
        "review_status": "machine_only",
        "reporting_relevance_flag": "in_scope_multi" if jurisdiction == "all" else f"in_scope_{jurisdiction}",
        "wa_risk_level": wa_risk,
        "mn_risk_level": mn_risk,
        "tsca_risk_level": tsca_risk,
        "ca_risk_level": ca_risk,
        "eu_risk_level": eu_risk,
    }


def build_risk_register(
    normalized_bom: pd.DataFrame,
    findings: pd.DataFrame,
    jurisdiction: str = "wa",
) -> pd.DataFrame:
    """Build risk_register from normalized BOM and findings across jurisdictions."""
    components = normalized_bom.drop_duplicates(subset=["component_id"], keep="first")
    rows = []
    for _, comp in components.iterrows():
        row = score_risk(
            comp["component_id"],
            comp["part_number"],
            comp["material"],
            findings,
            jurisdiction=jurisdiction,
        )
        rows.append(row)
    return pd.DataFrame(rows)
