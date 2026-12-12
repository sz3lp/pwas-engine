"""
Enterprise SOW (Statement of Work) & Commercial Contract Generator.
Generates legally structured, professional compliance audit agreements
with automated pricing, 48-hour SLA, and air-gapped mutual NDA terms.
Available via CLI, REST API, and interactive Web Dashboard modal.
"""

import argparse
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def calculate_pricing(
    component_count: int,
    supplier_count: int = 0,
    include_supplier_chase: bool = True,
) -> Dict[str, Any]:
    """
    Automated pricing model:
    - $1,500 base (up to 200 components)
    - + $1.50/component over 200
    - + $350 supplier chase add-on
    """
    comp_count = max(0, int(component_count))
    supp_count = max(0, int(supplier_count))
    base_price = 1500.0
    base_components_included = 200
    overage_components = max(0, comp_count - base_components_included)
    component_fee = round(overage_components * 1.50, 2)
    chase_fee = 350.0 if include_supplier_chase else 0.0
    total = round(base_price + component_fee + chase_fee, 2)

    return {
        "base_price": base_price,
        "base_components_included": base_components_included,
        "component_count": comp_count,
        "overage_components": overage_components,
        "component_rate": 1.50,
        "component_fee": component_fee,
        "supplier_count": supp_count,
        "supplier_chase_addon": chase_fee,
        "total_price": total,
    }


def generate_contract_markdown(
    client_name: str,
    product_assembly: str,
    component_count: int,
    supplier_count: int,
    jurisdictions: List[str],
    include_supplier_chase: bool = True,
    contract_id: Optional[str] = None,
) -> str:
    """Generate formal Markdown agreement with 48-hr SLA and mutual NDA terms."""
    if not contract_id:
        contract_id = f"SOW-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    
    pricing = calculate_pricing(component_count, supplier_count, include_supplier_chase)
    jur_text = ", ".join([j.upper() for j in jurisdictions]) if jurisdictions else "WA, MN, TSCA, CA, EU"
    today_str = datetime.now(timezone.utc).strftime("%B %d, %Y")

    md = f"""# STATEMENT OF WORK & CHEMICAL COMPLIANCE ENGAGEMENT AGREEMENT

**Document ID:** {contract_id}  
**Date:** {today_str}  
**Client Entity:** {client_name}  
**Target Product / Assembly:** {product_assembly}  
**Service Provider:** PWAS Air-Gapped Chemical Compliance Practice  

---

## 1. Engagement Overview & Scope of Work
Client engages PWAS to execute a deterministic statutory chemical compliance audit on the Bill of Materials (BOM) and associated technical documentation for **{product_assembly}** ({component_count:,} components across {supplier_count} suppliers).

The scope encompasses multi-regime screening and risk determination against the following statutory authorities:
- **Washington State:** Safer Products for Washington (WAC 173-337 / RCW 70A.350) & Ecology Pub #24-04-015
- **Minnesota:** Amara's Law (Minn. Stat. § 116.943) mandatory PFAS reporting & prohibitions
- **US Federal:** EPA TSCA Section 8(a)(7) PFAS mandatory recordkeeping & reporting rule
- **California:** Safe Drinking Water and Toxic Enforcement Act (Proposition 65) & DTSC Priority List
- **European Union:** REACH Regulation (EC 1907/2006) SVHC Candidate List & Annex XVII Restrictions
- **Target Jurisdictions Selected:** {jur_text}

---

## 2. Deliverables & Acceptance Criteria
Within forty-eight (48) hours of receipt of final client BOM inputs, PWAS will deliver:
1. **3-Page Board-Forward Executive PDF Deliverable:** Algorithmic data screening executive briefing, 5-regime risk breakdown, and statutory exposure matrix.
2. **IPC-1752A Class D XML Declaration Package:** PLM-compatible (Siemens Teamcenter, PTC Windchill) Full Material Disclosure dataset.
3. **Regulatory Filing Manifests:** State-specific declaration spreadsheets configured for WA Ecology PRISM and state portal submission.
4. **Supplier Chase & SFI Remediation Pack:** Pre-drafted chemical inquiry memos and declaration packages for non-compliant or missing supplier disclosures.
5. **Defensible Audit Integrity Log:** SHA-256 cryptographic provenance log indexing all scanned part numbers and database lookup hashes.

---

## 3. Professional Fee Schedule & Terms
Deterministic automated pricing model applied to scope:

| Item | Description | Amount (USD) |
| :--- | :--- | :--- |
| **Base Compliance Audit** | Includes up to 200 components & multi-state statutory screening | ${pricing['base_price']:,.2f} |
| **Component Overage Fee** | {pricing['overage_components']:,} components over 200 at ${pricing['component_rate']:.2f}/component | ${pricing['component_fee']:,.2f} |
| **Supplier Chase Module** | Priority inquiry memo pack & SFI chase workflow for {supplier_count} suppliers | ${pricing['supplier_chase_addon']:,.2f} |
| **TOTAL PROFESSIONAL FEE** | **Fixed-price, air-gapped compliance engagement** | **${pricing['total_price']:,.2f}** |

Payment is due net-30 upon electronic delivery of the completed compliance package.

---

## 4. 48-Hour Turnaround Service Level Agreement (SLA)
PWAS guarantees delivery of all enumerated deliverables within **forty-eight (48) consecutive hours** of confirmed receipt of client technical inputs. In the event of an uncured SLA breach, client receives a twenty percent (20%) credit toward future compliance screenings.

---

## 5. Mutual Non-Disclosure & Air-Gapped Security Protection
1. **Zero Cloud Egress:** Client BOM structures, manufacturer designations, part numbers, and proprietary formulations will be processed entirely on an air-gapped compliance engine with zero external API calls or third-party cloud data transmission.
2. **Proprietary Confidentiality:** Both parties agree that all disclosed technical drawings, compositions, and trade secrets shall be held in strict confidence for a period of five (5) years from disclosure.
3. **Cryptographic Erasure:** Upon project sign-off, client may request full cryptographic deletion of raw working files from local storage.

---

## 6. Execution & Acceptance

**IN WITNESS WHEREOF**, the authorized representatives of the parties have executed this Agreement as of the date first set forth above.

**FOR CLIENT ({client_name.upper()}):**

Signature: _____________________________________________  
Name:      _____________________________________________  
Title:     _____________________________________________  
Date:      _____________________________________________  

**FOR PWAS / PUGET COMPLIANCE:**

Signature: _____________________________________________  
Name:      Authorized Representative  
Title:     Operations Director, Compliance Systems  
Date:      {today_str}  
"""
    return md


def generate_contract_pdf(
    client_name: str,
    product_assembly: str,
    component_count: int,
    supplier_count: int,
    jurisdictions: List[str],
    output_path: Union[str, Path],
    include_supplier_chase: bool = True,
    contract_id: Optional[str] = None,
) -> Path:
    """Generate professional, formal 2-page Statement of Work PDF."""
    if not contract_id:
        contract_id = f"SOW-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pricing = calculate_pricing(component_count, supplier_count, include_supplier_chase)
    today_str = datetime.now(timezone.utc).strftime("%B %d, %Y")
    jur_text = ", ".join([j.upper() for j in jurisdictions]) if jurisdictions else "WA, MN, TSCA, CA, EU"

    NAVY = HexColor("#1e3a8a")
    SLATE = HexColor("#0f172a")
    MUTED = HexColor("#475569")
    LIGHT_BG = HexColor("#f8fafc")
    BORDER = HexColor("#cbd5e1")
    ACCENT = HexColor("#2563eb")

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=NAVY)
    h2 = ParagraphStyle("H2", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=NAVY, spaceBefore=8, spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontName="Helvetica", fontSize=9, leading=13, textColor=SLATE)
    body_bold = ParagraphStyle("BodyB", parent=body, fontName="Helvetica-Bold")
    legal_text = ParagraphStyle("Legal", parent=body, fontSize=8, leading=11, textColor=MUTED)

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36,
    )

    story = []

    # Header Banner
    header_data = [
        [
            Paragraph("<b>PWAS CHEMICAL COMPLIANCE PRACTICE</b><br/><font size=7 color='#64748b'>Air-Gapped Deterministic Statutory Engineering</font>", body),
            Paragraph(f"<b>STATEMENT OF WORK</b><br/><font size=8 color='#2563eb'>Doc ID: {contract_id}</font><br/><font size=7 color='#64748b'>Date: {today_str}</font>", ParagraphStyle("Right", parent=body, alignment=2)),
        ]
    ]
    t_header = Table(header_data, colWidths=[3.5 * inch, 3.5 * inch])
    t_header.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_header)
    story.append(HRFlowable(width="100%", thickness=2, color=NAVY, spaceAfter=10))

    # Engagement Summary Block
    summary_data = [
        [Paragraph("<b>Client Organization:</b>", body_bold), Paragraph(client_name, body),
         Paragraph("<b>Target Assembly:</b>", body_bold), Paragraph(product_assembly, body)],
        [Paragraph("<b>Component Count:</b>", body_bold), Paragraph(f"{pricing['component_count']:,} Items", body),
         Paragraph("<b>Supplier Base:</b>", body_bold), Paragraph(f"{pricing['supplier_count']} Tier-1/2 Vendors", body)],
        [Paragraph("<b>Target Jurisdictions:</b>", body_bold), Paragraph(jur_text, body),
         Paragraph("<b>Guaranteed Turnaround:</b>", body_bold), Paragraph("<b>48 Hours</b> (Defensible SLA)", ParagraphStyle("SLA", parent=body, textColor=HexColor("#16a34a")))],
    ]
    t_summary = Table(summary_data, colWidths=[1.4 * inch, 2.1 * inch, 1.4 * inch, 2.1 * inch])
    t_summary.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 1, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_summary)
    story.append(Spacer(1, 8))

    # Scope & Methodology
    story.append(Paragraph("1. Statutory Scope of Engagement & Air-Gapped Methodology", h2))
    story.append(Paragraph(
        f"PWAS is engaged to deliver an exhaustive, deterministic chemical compliance audit for <b>{client_name}</b> on the <b>{product_assembly}</b> assembly. "
        "Every part is deterministically evaluated against 5,250+ regulated CAS substances across Washington Safer Products Act (WAC 173-337, Ecology Pub #24-04-015), "
        "Minnesota Amara's Law (Minn. Stat. § 116.943), US EPA TSCA Section 8(a)(7), California Prop 65, and EU REACH Annex XVII / SVHC. "
        "All calculations and data operations run in a strictly air-gapped local environment with zero third-party cloud data egress.",
        body
    ))
    story.append(Spacer(1, 8))

    # Deliverables
    story.append(Paragraph("2. Professional Deliverable Suite (Delivered within 48 Hours)", h2))
    deliv_data = [
        [Paragraph("<b>Deliverable Module</b>", body_bold), Paragraph("<b>Format & Specification</b>", body_bold), Paragraph("<b>Enterprise PLM / Regulatory Target</b>", body_bold)],
        [Paragraph("<b>Board-Forward Executive Summary</b>", body), Paragraph("3-Page Executive PDF deliverable and regulatory data summary", body), Paragraph("Board of Directors, Executive Committee, General Counsel", body)],
        [Paragraph("<b>IPC-1752A Class D XML Package</b>", body), Paragraph("Full Material Disclosure (FMD) XML standard", body), Paragraph("Siemens Teamcenter, PTC Windchill, SAP PLM", body)],
        [Paragraph("<b>Regulatory Filing Manifests</b>", body), Paragraph("Multi-regime CSV/Excel state submission templates", body), Paragraph("WA Ecology PRISM, Minnesota MPCA, EPA CDX", body)],
        [Paragraph("<b>Supplier Chase & SFI Remediation</b>", body), Paragraph("Targeted chemical inquiry memos & tracking packs", body), Paragraph("Tier-1/2 Suppliers, Procurement & Quality Teams", body)],
        [Paragraph("<b>Defensible Audit Integrity Log</b>", body), Paragraph("Cryptographic SHA-256 hash log of database lookups", body), Paragraph("Regulatory Enforcement Defense & ISO 14001 Audits", body)],
    ]
    t_deliv = Table(deliv_data, colWidths=[2.2 * inch, 2.6 * inch, 2.2 * inch])
    t_deliv.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#1e293b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#ffffff")),
        ("BOX", (0, 0), (-1, -1), 1, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_deliv)
    story.append(Spacer(1, 8))

    # Pricing Table
    story.append(Paragraph("3. Transparent Professional Fee Schedule", h2))
    price_data = [
        [Paragraph("<b>Item Description</b>", body_bold), Paragraph("<b>Billing Basis</b>", body_bold), Paragraph("<b>Amount (USD)</b>", ParagraphStyle("RightB", parent=body_bold, alignment=2))],
        [Paragraph("<b>Base Compliance Screening</b><br/><font size=7 color='#64748b'>Includes 200 components, 5-state statutory engine, Board PDF</font>", body),
         Paragraph("Fixed Base Tier", body), Paragraph(f"${pricing['base_price']:,.2f}", ParagraphStyle("R1", parent=body, alignment=2))],
        [Paragraph(f"<b>Component Volume Surcharge</b><br/><font size=7 color='#64748b'>{pricing['overage_components']:,} components beyond base 200 included</font>", body),
         Paragraph(f"${pricing['component_rate']:.2f} per part", body), Paragraph(f"${pricing['component_fee']:,.2f}", ParagraphStyle("R2", parent=body, alignment=2))],
        [Paragraph(f"<b>Supplier Chase & SFI Workflow Module</b><br/><font size=7 color='#64748b'>Personalized inquiry packs for {supplier_count} suppliers</font>", body),
         Paragraph("Add-on Module", body), Paragraph(f"${pricing['supplier_chase_addon']:,.2f}", ParagraphStyle("R3", parent=body, alignment=2))],
        [Paragraph("<b>TOTAL ENGAGEMENT INVESTMENT</b>", body_bold), Paragraph("<b>Guaranteed Fixed Cap</b>", body_bold),
         Paragraph(f"<b>${pricing['total_price']:,.2f}</b>", ParagraphStyle("RTotal", parent=body_bold, alignment=2, fontSize=11, textColor=NAVY))],
    ]
    t_price = Table(price_data, colWidths=[3.8 * inch, 1.8 * inch, 1.4 * inch])
    t_price.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT_BG),
        ("BACKGROUND", (0, -1), (-1, -1), HexColor("#eff6ff")),
        ("BOX", (0, 0), (-1, -1), 1, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_price)
    story.append(Spacer(1, 8))

    # Page Break for Legal & Execution
    story.append(PageBreak())

    # Page 2: Terms & Execution
    story.append(Paragraph("4. Service Level Agreement (48-Hour Turnaround)", h2))
    story.append(Paragraph(
        "PWAS guarantees final delivery of all five contract deliverables within <b>forty-eight (48) consecutive hours</b> following confirmed receipt of "
        "client Bill of Materials and available technical disclosures. If PWAS fails to meet the 48-hour delivery SLA due to causes within its operational control, "
        "Client shall automatically receive a <b>20% billing credit</b> applied to the current or subsequent engagement.",
        body
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("5. Mutual Non-Disclosure & Air-Gapped Security Terms", h2))
    story.append(Paragraph(
        "<b>5.1 Air-Gapped Guarantee:</b> All BOM disclosures, component names, supplier identities, and formulation secrets are processed strictly on local, "
        "dedicated compute with zero data transmitted to any external LLM, public API, or third-party cloud infrastructure.<br/>"
        "<b>5.2 Non-Disclosure:</b> Both parties agree that technical drawings, bills of materials, and audit results constitute proprietary Trade Secrets. "
        "PWAS shall maintain confidentiality for a period of five (5) years and shall not use Client data for benchmarking or AI training.<br/>"
        "<b>5.3 Data Erasure:</b> Upon final sign-off, Client may request the permanent cryptographic destruction of all local working artifacts.",
        legal_text
    ))
    story.append(Spacer(1, 10))

    # Dual Signature Execution Block
    story.append(Paragraph("6. Engagement Authorization & Dual Execution", h2))
    sig_data = [
        [
            Paragraph("<b>ACCEPTED AND AGREED FOR CLIENT:</b><br/><br/>"
                      f"<b>Company:</b> {client_name}<br/><br/>"
                      "<b>Signature:</b> __________________________________<br/><br/>"
                      "<b>Printed Name:</b> ______________________________<br/><br/>"
                      "<b>Title:</b> ______________________________________<br/><br/>"
                      f"<b>Date:</b> {today_str}", body),
            Paragraph("<b>AUTHORIZED FOR PWAS / PUGET COMPLIANCE:</b><br/><br/>"
                      "<b>Company:</b> Puget Compliance Data Systems<br/><br/>"
                      "<b>Signature:</b> __________________________________<br/><br/>"
                      "<b>Printed Name:</b> Authorized Representative<br/><br/>"
                      "<b>Title:</b> Operations Director, Compliance Systems<br/><br/>"
                      f"<b>Date:</b> {today_str}", body),
        ]
    ]
    t_sig = Table(sig_data, colWidths=[3.5 * inch, 3.5 * inch])
    t_sig.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 1, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t_sig)
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "This Statement of Work is governed by the laws of the State of Washington. Electronic execution is binding under RCW 19.360.",
        legal_text
    ))

    doc.build(story)
    return output_path


def main():
    parser = argparse.ArgumentParser(description="PWAS Commercial SOW & Contract Generator")
    parser.add_argument("--client", default="Commercial Client", help="Client legal company name")
    parser.add_argument("--assembly", default="Product Assembly", help="Target product assembly name")
    parser.add_argument("--components", type=int, default=150, help="Component count")
    parser.add_argument("--suppliers", type=int, default=5, help="Supplier count")
    parser.add_argument("--jurisdictions", default="WA,MN,TSCA,CA,EU", help="Comma-separated jurisdictions")
    parser.add_argument("--no-chase", action="store_true", help="Exclude supplier chase add-on")
    parser.add_argument("--output-dir", default="./runs/contracts", help="Output directory for generated SOW")
    args = parser.parse_args()

    out_dir = Path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    jurs = [j.strip().upper() for j in args.jurisdictions.split(",") if j.strip()]

    safe_name = "".join(c if c.isalnum() else "_" for c in args.client.lower())
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    contract_id = f"SOW-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"

    md_content = generate_contract_markdown(
        client_name=args.client,
        product_assembly=args.assembly,
        component_count=args.components,
        supplier_count=args.suppliers,
        jurisdictions=jurs,
        include_supplier_chase=not args.no_chase,
        contract_id=contract_id,
    )
    md_path = out_dir / f"SOW_{safe_name}_{timestamp}.md"
    md_path.write_text(md_content, encoding="utf-8")

    pdf_path = out_dir / f"SOW_{safe_name}_{timestamp}.pdf"
    generate_contract_pdf(
        client_name=args.client,
        product_assembly=args.assembly,
        component_count=args.components,
        supplier_count=args.suppliers,
        jurisdictions=jurs,
        output_path=pdf_path,
        include_supplier_chase=not args.no_chase,
        contract_id=contract_id,
    )

    pricing = calculate_pricing(args.components, args.suppliers, not args.no_chase)
    print("=" * 60)
    print("PWAS COMMERCIAL SOW & CONTRACT GENERATED SUCCESSFULLY")
    print("=" * 60)
    print(f"Contract ID:        {contract_id}")
    print(f"Client:             {args.client}")
    print(f"Assembly:           {args.assembly}")
    print(f"Components:         {args.components:,} (Overage: {pricing['overage_components']:,})")
    print(f"Suppliers:          {args.suppliers}")
    print(f"Total Engagement:   ${pricing['total_price']:,.2f}")
    print(f"Markdown SOW:       {md_path}")
    print(f"PDF Deliverable:    {pdf_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
