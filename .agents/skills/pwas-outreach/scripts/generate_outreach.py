import csv
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

LEADS_CSV = r"C:\Users\lukep\PWAS\leads_pnw_compliance.csv"
OUTPUT_DIR = r"C:\Users\lukep\PWAS\outbound_ready"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def humanize_email(company, name, title, focus, raw_pitch=""):
    first_name = name.split()[0] if name else "there"
    
    # Template adhering to Rob Snyder outcome-first + Anti-AI standards
    subject = f"WAC 173-337 & TSCA 8(a)(7) chemical audits for {company}"
    
    body = f"""Hi {first_name},

I know {company} manages industrial product and environmental compliance across the Northwest.

With converging reporting deadlines under Washington's Safer Products Act (WAC 173-337) and EPA's TSCA 8(a)(7) rule, BOM-level chemical screening usually takes 40 to 60 billable hours per client when done by hand.

We built an air-gapped compliance engine that cross-references client BOMs against 5,200+ indexed CAS numbers in seconds. It outputs complete Board-Forward summary PDFs, supplier chase packs, and WA Ecology filing manifests.

Regional practices white-label this to deliver $2,500 compliance assessments with zero manual CAS cross-referencing.

If you have a client BOM with unverified parts, send me 15 sample lines. I will run them for free so you can inspect the defensibility log yourself.

Best,
Luke Preble
Puget Compliance Group
"""
    return subject, body

def main():
    if not os.path.exists(LEADS_CSV):
        print(f"Error: {LEADS_CSV} not found.")
        return

    with open(LEADS_CSV, 'r', encoding='utf-8') as f:
        reader = list(csv.DictReader(f))

    print(f"Loaded {len(reader)} leads. Generating top 10 prioritized outreach drafts...\n")
    
    top_10 = reader[:10]
    for idx, lead in enumerate(top_10, 1):
        company = lead.get('company_name', '').strip()
        contact = lead.get('compliance_persona_name', '').strip()
        title = lead.get('compliance_persona_title', '').strip()
        focus = lead.get('statutory_regimes_affected', '').strip()
        city = lead.get('facility_city', '').strip()
        
        subj, body = humanize_email(company, contact, title, focus)
        
        safe_company = "".join(c if c.isalnum() else "_" for c in company).strip("_")
        out_file = os.path.join(OUTPUT_DIR, f"{idx:02d}_{safe_company.lower()}.txt")
        with open(out_file, 'w', encoding='utf-8') as out:
            out.write(f"TO: {contact} <{title}> at {company} ({city}, WA)\n")
            out.write(f"SUBJECT: {subj}\n\n")
            out.write(body)
            
        print(f"[{idx:02d}] Ready: {company} ({contact} - {title}) -> {os.path.basename(out_file)}")

    print(f"\nAll 10 tailored emails written to: {OUTPUT_DIR}")

if __name__ == '__main__':
    main()
