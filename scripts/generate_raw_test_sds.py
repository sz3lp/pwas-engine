"""
Generate 3 realistic, dirty, non-standard industrial test PDFs in PWAS/data/raw_test_sds/:
1. parker_fkm_seal_sds.pdf: Multi-page fluoroelastomer compound SDS with multi-column tables, CAS numbers, and ranges.
2. trade_secret_proprietary_sds.pdf: Chemical SDS with redacted CAS numbers, proprietary trade-secret claims, and ranges.
3. complex_mdds_declaration.pdf: Complex hardware material declaration with multi-column table layout, <0.1%, ppm, and mixed formatting.
"""

from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "raw_test_sds"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
styles = getSampleStyleSheet()

# -------------------------------------------------------------------------
# PDF 1: Parker Hannifin FKM Fluoroelastomer Compound SDS
# -------------------------------------------------------------------------
doc1_path = OUTPUT_DIR / "parker_fkm_seal_sds.pdf"
doc1 = SimpleDocTemplate(str(doc1_path), pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
story1 = []

story1.append(Paragraph("<b>PARKER HANNIFIN CORPORATION - SAFETY DATA SHEET</b>", styles["Heading2"]))
story1.append(Paragraph("<b>SECTION 1: IDENTIFICATION</b><br/>Product: Fluoroelastomer Resilient O-Ring Seal (Compound V0747-75)<br/>Manufacturer: Parker Hannifin O-Ring & Engineered Seals Division", styles["Normal"]))
story1.append(Spacer(1, 10))
story1.append(Paragraph("<b>SECTION 2: HAZARDS IDENTIFICATION</b><br/>Solid elastomeric article. Thermal decomposition above 200 C evolves toxic gases including hydrogen fluoride.", styles["Normal"]))
story1.append(Spacer(1, 10))
story1.append(Paragraph("<b>SECTION 3: COMPOSITION / INFORMATION ON INGREDIENTS</b>", styles["Heading3"]))

table_data1 = [
    ["Chemical / Component Name", "CAS Number", "EINECS #", "Weight % Range", "GHS Classification"],
    ["Vinylidene fluoride-hexafluoropropene polymer", "9011-17-0", "Polymer", "60.0 - 75.0 %", "Not classified"],
    ["Polytetrafluoroethylene (PTFE resin)", "9002-84-0", "Polymer", "10.0 - 20.0 %", "Not classified"],
    ["Carbon black (furnace)", "1333-86-4", "215-609-9", "5.0 - 15.0 %", "Carc. 2 (H351)"],
    ["Calcium hydroxide", "1305-62-0", "215-137-3", "1.0 - 5.0 %", "Skin Irrit. 2 (H315)"],
    ["Bisphenol AF crosslinker", "1478-61-1", "216-036-7", "0.5 - 2.0 %", "Eye Irrit. 2 (H319)"],
]
t1 = Table(table_data1, colWidths=[180, 75, 65, 95, 125])
t1.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2d3748')),
    ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
    ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ('FONTSIZE', (0,0), (-1,-1), 8),
    ('TOPPADDING', (0,0), (-1,-1), 4),
    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
]))
story1.append(t1)
story1.append(Spacer(1, 15))
story1.append(Paragraph("<b>SECTION 15: REGULATORY INFORMATION</b><br/>TSCA: All ingredients are listed on or exempt from TSCA Inventory. Washington Ecology WAC 173-337 Notice: Product contains intentionally added fluoropolymers.", styles["Normal"]))
doc1.build(story1)
print(f"[+] Built {doc1_path.name}")

# -------------------------------------------------------------------------
# PDF 2: Trade Secret / Proprietary Surfactant SDS (Redacted CAS)
# -------------------------------------------------------------------------
doc2_path = OUTPUT_DIR / "trade_secret_proprietary_sds.pdf"
doc2 = SimpleDocTemplate(str(doc2_path), pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
story2 = []

story2.append(Paragraph("<b>SURF-CHEM SPECIALTIES LLC - SAFETY DATA SHEET</b>", styles["Heading2"]))
story2.append(Paragraph("<b>Product Name: Fluoroflow 420 Aqueous Wetting Agent</b><br/>Revision Date: 2024-03-15 | Formula Code: FF-420-X", styles["Normal"]))
story2.append(Spacer(1, 10))
story2.append(Paragraph("<b>SECTION 3: COMPOSITION / INFORMATION ON INGREDIENTS</b>", styles["Heading3"]))
story2.append(Paragraph("The specific chemical identities and exact percentages are withheld as trade secrets pursuant to OSHA 29 CFR 1910.1200(i) and state trade secret regulations.", styles["Normal"]))
story2.append(Spacer(1, 6))

table_data2 = [
    ["Component Description", "CAS Registry Number", "Concentration (wt %)", "Trade Secret Claim"],
    ["Proprietary Perfluoroalkyl Surfactant", "Trade Secret", "5.0 to 10.0 %", "Active Claim CBI-2023-A"],
    ["Fluorinated Polyether Derivative", "Proprietary", "1.0 - 5.0 %", "Active Claim CBI-2023-B"],
    ["2-Butoxyethanol solvent", "111-76-2", "3 - 7 %", "Disclosed"],
    ["Deionized Water", "7732-18-5", "Balance (75 - 85 %)", "Disclosed"],
]
t2 = Table(table_data2, colWidths=[180, 110, 110, 140])
t2.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1a365d')),
    ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
    ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ('FONTSIZE', (0,0), (-1,-1), 8),
    ('TOPPADDING', (0,0), (-1,-1), 4),
    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
]))
story2.append(t2)
story2.append(Spacer(1, 15))
story2.append(Paragraph("<b>SECTION 15: REGULATORY NOTIFICATIONS</b><br/>Washington State Safer Products Notice: This proprietary preparation contains organofluorine surfactants exceeding 100 ppm total concentration.", styles["Normal"]))
doc2.build(story2)
print(f"[+] Built {doc2_path.name}")

# -------------------------------------------------------------------------
# PDF 3: Complex MDDS Hardware Declaration (< 0.1%, ppm, mixed layout)
# -------------------------------------------------------------------------
doc3_path = OUTPUT_DIR / "complex_mdds_declaration.pdf"
doc3 = SimpleDocTemplate(str(doc3_path), pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
story3 = []

story3.append(Paragraph("<b>GLOBAL CONNECTOR & CABLE CORP - MATERIAL DECLARATION DATA SHEET</b>", styles["Heading2"]))
story3.append(Paragraph("Assembly: Rugged Mil-Spec Connector Cable Sub-assembly (Part # GCC-98214-REV-E)", styles["Normal"]))
story3.append(Spacer(1, 10))

table_data3 = [
    ["Level", "Part Number", "Homogeneous Material", "Substance", "CAS #", "Concentration", "Status"],
    ["1", "GCC-98214", "Pin Shell", "Copper Alloy C36000", "7440-50-8", "96.5 %", "Base Metal"],
    ["2", "GCC-98214-P", "Pin Plating", "Lead (impurity)", "7439-92-1", "< 0.1 %", "Exempt 6c"],
    ["2", "GCC-98214-P", "Pin Plating", "Nickel finish", "7440-02-0", "0.5 - 1.5 %", "Plating"],
    ["1", "GCC-98214-W", "Internal Wire Lead", "Polytetrafluoroethylene (PTFE)", "9002-84-0", "15 - 25 %", "Insulation"],
    ["1", "GCC-98214-W", "Wire Jacket", "Fluorinated ethylene propylene (FEP)", "25067-11-2", "40.0 % wt", "Jacket"],
    ["1", "GCC-98214-S", "Interfacial Seal", "Fluorosilicone Elastomer", "63148-56-1", "70 to 80 %", "Elastomer"],
    ["2", "GCC-98214-S", "Internal Seal Additive", "Perfluoroalkyl substance residual", "Proprietary", "250 ppm", "Residual"],
]
t3 = Table(table_data3, colWidths=[30, 75, 95, 140, 65, 75, 60])
t3.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2c5282')),
    ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
    ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ('FONTSIZE', (0,0), (-1,-1), 7.5),
    ('TOPPADDING', (0,0), (-1,-1), 3),
    ('BOTTOMPADDING', (0,0), (-1,-1), 3),
]))
story3.append(t3)
doc3.build(story3)
print(f"[+] Built {doc3_path.name}")
