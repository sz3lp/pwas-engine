"""
Supplier Chase Pack Generation: components.csv + formal inquiry letter per supplier.
Supports Washington WAC 173-337, Minnesota Amara's Law, US EPA TSCA 8(a)(7),
California Prop 65, and unified multi-jurisdictional compliance inquiries.
"""

from pathlib import Path
from typing import Optional

import pandas as pd

from .config import get_regulatory_basis


def _build_email_template(jurisdiction: str, deadline_display: str) -> str:
    """Build formal statutory inquiry template tailored to regulatory regime."""
    j = (jurisdiction or "wa").lower()

    if j == "wa":
        return f"""Subject: URGENT: Washington Safer Products Act (WAC 173-337) Chemical Disclosure Required
Response Requested Within 10 Business Days

Dear Valued Supplier Partner,

Our organization is currently finalizing mandatory statutory reporting and product certification
under the Washington State Safer Products Act (RCW 70A.350 / WAC 173-337).

Reporting & Restriction Schedule: {deadline_display}
Statutory Authority: Washington State Department of Ecology

For the part numbers itemized on the attached declaration schedule, please confirm:
1. Whether any restricted priority chemicals (PFAS, ortho-phthalates, organohalogen flame
   retardants, bisphenols, or alkylphenol ethoxylates) are intentionally added or present.
2. If present: provide exact chemical identity, Chemical Abstracts Service Registry Number (CASRN),
   and weight concentration (ppm / wt%).
3. Functional purpose served by each identified chemical.

Please execute and return this certification on official corporate letterhead within ten (10)
business days of receipt. Unresolved components will undergo mandatory supply-chain escalation.

"""
    elif j == "tsca":
        return f"""Subject: MANDATORY: US EPA TSCA Section 8(a)(7) PFAS Reporting Rule Inquiry
Response Requested Within 10 Business Days

Dear Valued Supplier Partner,

Under federal regulation 40 CFR Part 705 (promulgated pursuant to TSCA Section 8(a)(7),
15 U.S.C. § 2607(a)(7)), our company is subject to mandatory historical reporting requirements
for all manufactured and imported articles containing Per- and Polyfluoroalkyl Substances (PFAS).

Federal Filing Deadline: {deadline_display}
Regulatory Authority: United States Environmental Protection Agency (US EPA)

For each attached part number, please provide formal certification regarding:
1. Whether any PFAS substance (defined under 40 CFR § 705.3 as containing at least one fully
   fluorinated carbon atom) has been incorporated since January 1, 2011.
2. Specific CAS number(s), trade name(s), and structural classification.
3. Quantities supplied and production volume estimates.

Failure to provide verified disclosures may result in federal non-compliance penalties
exceeding $46,989 per day per violation under TSCA Section 16.

"""
    elif j == "ca":
        return f"""Subject: NOTICE: California Proposition 65 & DTSC Safer Consumer Products Certification
Response Requested Within 10 Business Days

Dear Valued Supplier Partner,

To maintain safe harbor compliance under California Health & Safety Code Section 25249.6
(Proposition 65) and California DTSC Safer Consumer Products regulations (22 CCR § 69501),
we require written chemical declarations for the enclosed components.

Response Timeframe: Within 10 business days

Please certify:
1. Whether any component contains chemicals listed under California Proposition 65
   (including specific PFAS, heavy metals, halogenated flame retardants, or plasticizers).
2. For any listed chemical present, provide exact CASRN and anticipated exposure pathways.

"""
    elif j == "eu":
        return f"""Subject: REGULATORY: EU REACH Article 33 SVHC Declaration & Annex XVII Compliance
Response Requested Within 10 Business Days

Dear Valued Supplier Partner,

Pursuant to Article 33(1) of Regulation (EC) No 1907/2006 (REACH), suppliers of articles are
legally obligated to disclose the presence of any Substance of Very High Concern (SVHC) on the
ECHA Candidate List present in a concentration exceeding 0.1% weight by weight (w/w).

Response Timeframe: Within 10 business days

For the attached part numbers, please certify:
1. Complete list of Candidate SVHCs present above 0.1% w/w with CAS number and concentration.
2. Written confirmation that the articles comply with all applicable restrictions under Annex XVII.
3. SCIP dossier numbers (if applicable for EU market distribution).

"""
    elif j == "mn":
        return f"""Subject: Minnesota PFAS Confirmation Required – Response Requested Within 10 Business Days

Dear Valued Supplier Partner,

We are preparing statutory compliance disclosures under Minn. Stat. § 116.943 (Amara's Law).
Reporting deadline: {deadline_display}
Regulatory Authority: Minnesota Pollution Control Agency (MPCA)

For the attached part numbers, please confirm:
1. Whether PFAS are intentionally added as defined under Minn. Stat. § 116.943 subd. 1(l).
2. If yes: specific chemical name and CASRN.
3. Functional purpose served in component.

Please provide written response on company letterhead within 10 business days.
If no response is received, matter will be escalated through corporate procurement.

"""
    else:  # Multi-jurisdictional ("all")
        return f"""Subject: URGENT: Comprehensive Multi-State Chemical Compliance Disclosure Request
Response Requested Within 10 Business Days

Dear Valued Supplier Partner,

Our organization is conducting a mandatory cross-jurisdictional chemical compliance audit across
five primary regulatory regimes:
- Washington Safer Products Act (RCW 70A.350 / WAC 173-337)
- Minnesota Amara's Law (Minn. Stat. § 116.943)
- US EPA TSCA Section 8(a)(7) PFAS Mandatory Reporting (40 CFR Part 705)
- California Proposition 65 & DTSC Priority Products (Cal H&SC § 25249.6)
- EU REACH Article 33 SVHC Disclosure & Annex XVII (Reg EC 1907/2006)

Compliance Schedule: Immediate / Rolling Deadlines ({deadline_display})

For the attached part numbers, please execute formal verification covering:
1. Presence of any PFAS, ortho-phthalate, organohalogen flame retardant, bisphenol, or EU SVHC.
2. Chemical CASRN, specific trade name, and concentration (wt% / ppm).
3. Technical function served by chemical in component assembly.

Please return signed verification on corporate letterhead within ten (10) business days.

"""


def generate_chase_pack(
    risk_register: pd.DataFrame,
    normalized_bom: pd.DataFrame,
    output_dir: Path,
    jurisdiction: str = "wa",
) -> Path:
    """
    Generate per-supplier chase packs: components.csv + email_draft.txt.
    Returns path to chase pack directory.
    """
    chase_dir = output_dir / "supplier_chase_pack"
    chase_dir.mkdir(parents=True, exist_ok=True)

    reg = get_regulatory_basis(jurisdiction)
    deadline = reg.get("reporting_deadline_display", reg.get("reporting_deadline", "Rolling 2026 Deadlines"))
    email_template = _build_email_template(jurisdiction, deadline)

    # Merge with BOM for supplier, part_number, component_name
    merged = risk_register.merge(
        normalized_bom[["component_id", "part_number", "component_name", "supplier"]],
        on="component_id",
        how="left",
    )

    # Focus on declaration_required, high, medium, unknown for chase
    chase = merged[
        merged["risk_level"].isin(["declaration_required", "high", "medium", "unknown"])
    ].copy()
    chase["missing_items"] = chase.apply(
        lambda r: "Full SDS & CAS Disclosure" if r["risk_level"] == "high" else "Signed Chemical Declaration",
        axis=1,
    )

    suppliers = chase["supplier"].dropna().unique()
    for supplier in suppliers:
        if not str(supplier).strip():
            continue
        safe_name = "".join(c if c.isalnum() or c in " -_" else "_" for c in str(supplier))[:50]
        supp_dir = chase_dir / safe_name
        supp_dir.mkdir(exist_ok=True)

        supp_df = chase[chase["supplier"] == supplier][
            ["component_id", "part_number", "component_name", "risk_level", "missing_items"]
        ]
        supp_df.to_csv(supp_dir / "components.csv", index=False)

        with open(supp_dir / "email_draft.txt", "w", encoding="utf-8") as f:
            f.write(email_template)
            f.write("Part numbers requiring formal confirmation:\n")
            for pn in supp_df["part_number"].unique():
                f.write(f"  - {pn}\n")

    return chase_dir
