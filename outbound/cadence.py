"""
3-Touch Cadence Sequence Engine for PWAS Outbound Dispatch.
Implements:
- Touch 1 (Day 1): First-pass SDS table scraping & WA Ecology Pub #24-04-015 briefing + sector benchmark PDF.
- Touch 2 (Day 4): Supply Chain Friction & SFI Chase Reduction memo.
- Touch 3 (Day 8): Zero-cost sample extraction offer on 25 parts (Zero Cloud Egress).
"""

from typing import Any, Dict, Optional


def render_touch_1(lead: Dict[str, Any], match: Dict[str, Any]) -> Dict[str, Any]:
    """
    Touch 1: First-Pass SDS Table Scraping & WA Ecology Pub #24-04-015 Briefing
    with matched sector sample data register attached.
    """
    persona = str(lead.get("compliance_persona_name", "Compliance Specialist")).strip()
    first_name = persona.split()[0] if persona else "Team"
    company = str(lead.get("company_name", "Your Organization")).strip()
    city = str(lead.get("facility_city", "Washington")).strip()
    county = str(lead.get("facility_county", "")).strip()
    location_str = f"{city}, {county} County" if county else city
    risk_exp = str(lead.get("wac_173_337_risk_exposure", "supplier chemical documentation")).strip()
    bench_title = match["benchmark_title"]
    pdf_filename = f"{match['benchmark_dir']}_sample_extraction_register.pdf"

    subject = f"First-pass SDS table scraping & WA Ecology Pub #24-04-015 briefing for {company}"

    text_body = f"""Hi {first_name},

When supplier documentation and 40-page SDS PDFs arrive for {company}'s assemblies in {location_str}, technical staff often spend 20 to 30 billable hours manually re-typing chemical tables, hunting CAS numbers, and formatting spreadsheets before anyone can evaluate WAC 173-337 requirements or Washington Department of Ecology guidance under WA Ecology Pub #24-04-015.

We operate a local, air-gapped data extraction pipeline built specifically to eliminate that manual grunt work when structuring Full Material Disclosures (FMD) for teams dealing with {risk_exp}:

1. First-Pass SDS Digitization: Our script extracts messy multi-column tables, substance names, CAS numbers, and concentration ranges directly out of supplier PDFs into a clean, structured Excel register.
2. Proprietary & Trade Secret Flagging: Automatically flags CBI / trade-secret claims without dropping lines, capturing verbatim quote anchors for rapid engineer verification.
3. No Legal Overreach: We do not issue certified legal opinions or PE stamps. We handle the clerical data extraction so your technical specialists and engineers can review clean, structured data in minutes instead of days.

Attached is a sample 3-page extraction register demonstrating how we digitized and normalized a complex {bench_title} in accordance with WA Ecology Pub #24-04-015 guidance.

Would you be open to sending over 2 or 3 of your messiest supplier SDS PDFs this week? We'll run a zero-cost extraction sample so you can see how cleanly it parses into Excel.

Best regards,

Luke P.
Data Automation Specialist | Puget Compliance Engine by FedShredder
Seattle, WA | compliance@fedshredder.com | fedshredder.com/bom

---
To opt out of technical data automation notes, reply with "OPT-OUT" or click: https://fedshredder.com/opt-out
"""

    html_body = f"""<!DOCTYPE html>
<html>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #1e293b; line-height: 1.6; font-size: 14px; max-width: 650px;">
  <p>Hi {first_name},</p>
  
  <p>When supplier documentation and 40-page SDS PDFs arrive for <strong>{company}</strong>'s assemblies in {location_str}, technical staff often spend 20 to 30 billable hours manually re-typing chemical tables, hunting CAS numbers, and formatting spreadsheets before evaluating WAC 173-337 requirements or WA Ecology Pub #24-04-015 guidance.</p>
  
  <p>We operate a local, air-gapped data extraction pipeline built specifically to eliminate that manual grunt work when structuring Full Material Disclosures (FMD) for teams dealing with <em>{risk_exp}</em>:</p>
  
  <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 14px 18px; margin: 16px 0;">
    <strong style="color: #0f172a;">First-Pass Data Digitization Workflow:</strong>
    <ul style="margin: 8px 0 0 0; padding-left: 20px;">
      <li><strong>Automated Table Scraping:</strong> Pulls substance names, CAS numbers, and concentration ranges directly from messy PDFs into Excel.</li>
      <li><strong>Trade Secret & CBI Anchors:</strong> Flags proprietary claims and keeps verbatim quote snippets for instant human review.</li>
      <li><strong>Pure Data Support:</strong> We do not issue legal opinions or PE stamps. We provide the clerical data extraction so your engineers can focus on high-value analysis.</li>
    </ul>
  </div>
  
  <p>Attached is a sample extraction register demonstrating how our pipeline parsed and structured a complex <strong>{bench_title}</strong>.</p>
  
  <p>Would you be open to sending over 2 or 3 of your messiest supplier SDS PDFs this week? We'll run a zero-cost extraction sample so you can see how cleanly it parses into Excel.</p>
  
  <p style="margin-top: 24px;">Best regards,<br/>
  <strong>Luke P.</strong><br/>
  Data Automation Specialist | <em>Puget Compliance Engine by FedShredder</em><br/>
  Seattle, WA | compliance@fedshredder.com | <a href="https://fedshredder.com/bom" style="color: #0891b2;">fedshredder.com/bom</a></p>
  
  <hr style="border: none; border-top: 1px solid #e2e8f0; margin-top: 28px;" />
  <p style="font-size: 11px; color: #64748b;">
    Delivered by Puget Compliance Engine | FedShredder. Sample model: <code>{pdf_filename}</code>.<br/>
    To opt out, reply with "OPT-OUT" or <a href="https://fedshredder.com/opt-out" style="color: #2563eb;">unsubscribe here</a>.
  </p>
</body>
</html>
"""

    return {
        "touch": 1,
        "touch_name": "First-Pass SDS Table Scraping & CAS Extraction",
        "subject": subject,
        "text_body": text_body,
        "html_body": html_body,
        "attachment_path": match["pdf_path"],
        "attachment_name": pdf_filename,
        "day_offset": 0,
    }


def render_touch_2(lead: Dict[str, Any], match: Dict[str, Any]) -> Dict[str, Any]:
    """
    Touch 2 (Day 4): Supplier Chase Pack & SFI Backlog Cleanup memo.
    """
    persona = str(lead.get("compliance_persona_name", "Compliance Specialist")).strip()
    first_name = persona.split()[0] if persona else "Team"
    company = str(lead.get("company_name", "Your Organization")).strip()
    bench_title = match["benchmark_title"]

    subject = f"Eliminating 75% of supplier chase hours for {company}'s components"

    text_body = f"""Hi {first_name},

Following up on my note regarding first-pass SDS data extraction.

When reviewing assemblies similar to your {bench_title}, the most tedious phase is sorting through incomplete supplier declarations and chasing missing chemical composition data.

Our Supplier Follow-up Initiative (SFI) workflow eliminates up to 75% of manual supplier chase hours:
1. Automated Gap Audit: Immediately scans your existing documentation folder and flags which components have verified CAS numbers vs. which have missing or unconfirmed declarations.
2. 1-Click Supplier Inquiry Drafts: Automatically generates pre-formatted inquiry letters for non-responsive vendors, detailing exactly what CAS or concentration data is needed.

Instead of paying junior engineers $85+/hr to manually copy-paste from PDFs into spreadsheets, we run pilot backlog cleanups for a flat $300 to $500 per assembly.

Are you available for a quick 10-minute screen-share this Thursday or Friday to see how the extraction runs on a live document?

Best regards,

Luke P.
Puget Compliance Engine by FedShredder | Seattle, WA
compliance@fedshredder.com | fedshredder.com/bom

---
To opt out, reply with "OPT-OUT" or click: https://fedshredder.com/opt-out
"""

    html_body = f"""<!DOCTYPE html>
<html>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #1e293b; line-height: 1.6; font-size: 14px; max-width: 650px;">
  <p>Hi {first_name},</p>
  
  <p>Following up on my note regarding first-pass SDS data extraction.</p>
  
  <p>When reviewing assemblies similar to your <strong>{bench_title}</strong>, the most tedious phase is sorting through incomplete supplier declarations and chasing missing chemical composition data.</p>
  
  <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 14px 18px; margin: 16px 0;">
    <strong style="color: #0f172a;">How the Supplier Follow-up Initiative (SFI) Eliminates 75% of Chase Hours:</strong>
    <ul style="margin: 8px 0 0 0; padding-left: 20px;">
      <li><strong>Instant Documentation Gap Audit:</strong> Scans your folder and identifies exactly which parts lack full substance disclosures.</li>
      <li><strong>Automated Inquiry Drafts:</strong> Pre-fills specific technical inquiry letters for unconfirmed suppliers so your team doesn't draft them by hand.</li>
      <li><strong>Flat-Fee Pilot Cleanup:</strong> We process your backlog for a flat $300 to $500 per assembly.</li>
    </ul>
  </div>
  
  <p>Are you available for a quick 10-minute screen-share this Thursday or Friday to see how the extraction runs on a live document?</p>
  
  <p style="margin-top: 24px;">Best regards,<br/>
  <strong>Luke P.</strong><br/>
  Puget Compliance Engine by FedShredder | Seattle, WA<br/>
  compliance@fedshredder.com | <a href="https://fedshredder.com/bom" style="color: #0891b2;">fedshredder.com/bom</a></p>
  
  <hr style="border: none; border-top: 1px solid #e2e8f0; margin-top: 28px;" />
  <p style="font-size: 11px; color: #64748b;">
    Touch 2: Supplier Chase & Backlog Cleanup. Target: {company}.<br/>
    To opt out, reply with "OPT-OUT" or <a href="https://fedshredder.com/opt-out" style="color: #2563eb;">unsubscribe here</a>.
  </p>
</body>
</html>
"""

    return {
        "touch": 2,
        "touch_name": "Supplier Chase & Backlog Cleanup Memo",
        "subject": subject,
        "text_body": text_body,
        "html_body": html_body,
        "attachment_path": None,
        "attachment_name": None,
        "day_offset": 4,
    }


def render_touch_3(lead: Dict[str, Any], match: Dict[str, Any]) -> Dict[str, Any]:
    """
    Touch 3 (Day 8): 15-Minute Free Sample Extraction Offer on 25 parts.
    """
    persona = str(lead.get("compliance_persona_name", "Compliance Specialist")).strip()
    first_name = persona.split()[0] if persona else "Team"
    company = str(lead.get("company_name", "Your Organization")).strip()

    subject = f"Zero-cost sample SDS table extraction on 25 parts for {company}"

    text_body = f"""Hi {first_name},

I know how demanding your schedule is.

To demonstrate our table scraping and CAS extraction accuracy without any budget commitment, we would like to offer {company} a zero-cost sample extraction on up to 25 components:

- Send: A 25-part BOM excerpt along with whatever supplier SDS PDFs or declaration sheets you currently have.
- Zero Cloud Egress: All files are processed locally on dedicated offline hardware with zero cloud storage, zero vendor retention, and complete air-gapped security under mutual NDA.
- You Receive (24 Hours): A clean, standardized Excel register mapping each component to its homogeneous material, extracted chemical names, CAS numbers, concentration ranges, and verbatim quote anchors.

If you have a messy supplier folder you've been dreading re-typing, reply directly with the files or drop me a note.

Would you be open to testing this on 25 parts this week?

Best regards,

Luke P.
Puget Compliance Engine by FedShredder | Seattle, WA
compliance@fedshredder.com | fedshredder.com/bom

---
To opt out, reply with "OPT-OUT" or click: https://fedshredder.com/opt-out
"""

    html_body = f"""<!DOCTYPE html>
<html>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #1e293b; line-height: 1.6; font-size: 14px; max-width: 650px;">
  <p>Hi {first_name},</p>
  
  <p>I know how demanding your schedule is.</p>
  
  <p>To demonstrate our table scraping and CAS extraction accuracy without any budget commitment, we would like to offer <strong>{company}</strong> a zero-cost sample extraction on up to 25 components:</p>
  
  <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 14px 18px; margin: 16px 0;">
    <strong style="color: #0f172a;">Sample 25-Part Extraction Details:</strong>
    <ul style="margin: 8px 0 0 0; padding-left: 20px;">
      <li><strong>Input:</strong> Send a 25-part BOM excerpt and any supplier SDS PDFs.</li>
      <li><strong>Zero Cloud Egress:</strong> All processing is done locally on dedicated hardware under mutual NDA.</li>
      <li><strong>24-Hour Return:</strong> A clean Excel spreadsheet with extracted CAS numbers, concentrations, and verbatim quote anchors.</li>
    </ul>
  </div>
  
  <p>If you have a messy supplier folder you've been dreading re-typing, reply directly with the files or drop me a note.</p>
  
  <p>Would you be open to testing this on 25 parts this week?</p>
  
  <p style="margin-top: 24px;">Best regards,<br/>
  <strong>Luke P.</strong><br/>
  Puget Compliance Engine by FedShredder | Seattle, WA<br/>
  compliance@fedshredder.com | <a href="https://fedshredder.com/bom" style="color: #0891b2;">fedshredder.com/bom</a></p>
  
  <hr style="border: none; border-top: 1px solid #e2e8f0; margin-top: 28px;" />
  <p style="font-size: 11px; color: #64748b;">
    Touch 3: Free 25-Part Sample Extraction Offer. Lead: {company}.<br/>
    To opt out, reply with "OPT-OUT" or <a href="https://fedshredder.com/opt-out" style="color: #2563eb;">unsubscribe here</a>.
  </p>
</body>
</html>
"""

    return {
        "touch": 3,
        "touch_name": "Free 25-Part Sample Extraction Offer",
        "subject": subject,
        "text_body": text_body,
        "html_body": html_body,
        "attachment_path": None,
        "attachment_name": None,
        "day_offset": 8,
    }


def render_touch(touch: int, lead: Dict[str, Any], match: Dict[str, Any]) -> Dict[str, Any]:
    """Render requested touch (1, 2, or 3) for the specified lead and benchmark match."""
    if touch == 1:
        return render_touch_1(lead, match)
    elif touch == 2:
        return render_touch_2(lead, match)
    elif touch == 3:
        return render_touch_3(lead, match)
    else:
        raise ValueError(f"Invalid touch number {touch}. Expected 1, 2, or 3.")
