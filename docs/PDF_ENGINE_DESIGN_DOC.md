Component Chemical Screening & Exception Register PDF Generation Engine Design Doc
===================================================================================

Context and motivation
----------------------
Under Washington Department of Ecology Chapter 173-337 WAC (Safer Products for Washington) and EPA TSCA Section 8(a)(7) (40 CFR Part 705), manufacturing clients and regional environmental consulting firms (e.g., Landau Associates, Aspect Consulting, Farallon Consulting) require defensible documentation certifying component-level chemical compliance. 

Early iterations of the PDF generation pipeline produced deliverables that suffered from fatal credibility issues: hallucinated 2024–2025 project timelines, fictional company names ("Puget Compliance Data Systems, Inc."), cursive script signatures, misapplied regulatory concepts (citing Superfund MTCA "Ecology Agreed Orders" on product BOMs), and ReportLab font encoding corruptions (`(cid:127)` bullet symbols). Environmental consulting practice leads and chemical toxicologists immediately identify these artifacts as artificial, non-defensible, and inadmissible for corporate or regulatory audit defense.

This design document specifies the architecture, rendering model, layout geometry, materials classification rules, and verification gates for the authentic **BOM Intake Screening & Chemical Exception Register PDF Engine** (`board_forward_summary.pdf`), modeled directly on real-world industrial compliance deliverables (IPC-1752A Class D Full Material Declarations, Washington Ecology Publication #24-04-015, and Landau Associates engineering submittals).

Goals:
- Generate an authentic, professional 4-page engineering data register PDF (`board_forward_summary.pdf`) from normalized BOMs and chemical findings in <3 seconds.
- Enforce strict layout budgeting: exactly 4 pages with zero text overflow, orphan table headers, or blank trailing pages.
- Lead with high-density data tables and executive metrics rather than generic narrative prose.
- Apply materials science classification rules that automatically categorize structural base metals (Aluminum, Alloy Steel, Titanium, Stainless) as Compliant (<10 ppm) to prevent false-positive supplier chase notices.
- Visually isolate confirmed fluoropolymers (>1,000 ppm) with high-contrast alert styling and direct statutory citations (WAC 173-337-112).
- Dynamically link supplier deficiencies to generated transmittal packs (`SP-01` to `SP-04`) in `output/supplier_chase_pack/`.
- Maintain a cryptographic audit trail (SHA-256) of input BOM files and generated output manifests on Page 4.
- Eliminate all font encoding artifacts: zero `(cid:127)` bullets, clean ASCII characters, and proper typographic leading.

Non-goals for first implementation (v1):
- Dynamic interactive AcroForms / XFA fillable PDF form generation. V1 produces static, read-only audit-ready vector PDFs.
- Direct PDF digital cryptographic signing with X.509 PKI certificates. V1 provides SHA-256 hash digests logged in the document text and accompanying `audit_integrity_log.txt`.
- Multi-page dynamic pagination for BOMs exceeding 40 line items. V1 budgets up to 25 primary subcomponents on Page 2; larger assemblies will be addressed in v2 via multi-page Table 1 continuation schemas.
- Client-side browser canvas rendering. All PDF generation executes server-side via Python ReportLab.

Implementation considerations
-----------------------------
- **Geometry & Printable Width:** Standard US Letter (8.5 x 11 inches = 612 x 792 pt). With 54 pt (0.75 in) left and right margins, the usable printable width is exactly **504 pt**. Top margin is 50 pt; bottom margin is 54 pt. All table column widths must sum exactly to 504 pt.
- **Two-Pass Canvas Execution:** Page numbers ("Page X of Y") require a two-pass canvas (`LandauStyleCanvas` / `AuthenticRegisterCanvas`) that overrides `showPage()` and `save()` to compute `page_count` before drawing headers, footers, and page rules.
- **Font Encoding Constraints:** ReportLab's standard core fonts (`Helvetica`, `Helvetica-Bold`, `Helvetica-Oblique`) use WinAnsiEncoding. Direct unicode bullet characters (`\u2022`) frequently trigger missing glyph errors resulting in `(cid:127)`. All bullets must use standard ASCII hyphens (`-`) or clean HTML entity equivalents within Paragraph flowables.
- **No Third-Party Graphic Dependencies:** All lines, rules, KPI cards, and table borders render using native ReportLab flowables (`HRFlowable`, `Table`, `TableStyle`) and vector canvas primitives, avoiding external raster images that could fail to load or pixelate when printed.

High-level behavior
-------------------
1. Pipeline calls `generate_board_forward_pdf(risk_register, output_path, client_name, normalized_bom, jurisdiction, findings)`.
2. Engine extracts client metadata, facility location, and top-level assembly title from the normalized BOM.
3. Component classification parser iterates through `merged_bom`, cross-referencing material descriptions against `inorganic_keywords` and `comp_evidence` (CAS numbers and disclosed chemical names).
4. KPI metrics are calculated: Total Components, Priority Chemical Hits (>1,000 ppm), Data Gaps (Missing SDS), and Screened Compliant (Inorganic Base Metal).
5. ReportLab `SimpleDocTemplate` builds a flowable story containing:
   - Page 1: Transmittal Header, Assembly Metadata Grid, 4-Box KPI Dashboard, and Executive Triage Narrative.
   - Page 2: Table 1 - Component-Level Chemical Screening & Exception Matrix (10 columns, 504 pt width).
   - Page 3: Table 2 - Supplier Data Gap & Inquiry Transmittal Log (5 columns, 504 pt width) + Action Plan.
   - Page 4: Statutory Framework & Safe Harbors (WAC 173-337-114) + Cryptographic Audit Trail + Attribution Block.
6. Canvas draws standardized running headers and footers across all 4 pages.
7. PDF compiles and writes to disk at `output_path`.

Domain-specific rendering and layout model
------------------------------------------

### Printable Page Budget & Geometry

| Page | Content Scope | Flowables & Tables | Max Height Budget |
| :--- | :--- | :--- | :--- |
| **Page 1** | Transmittal & Executive Triage | Title, HRule, Metadata Table, KPI Grid, Narrative, Legal Notice | 688 pt |
| **Page 2** | Master Screening Matrix | Section Header, Table 1 (up to 15 rows), Footnotes & Acronyms | 688 pt |
| **Page 3** | Supplier Inquiry Log | Section Header, Table 2 (Supplier Chase), Action Plan (3 points) | 688 pt |
| **Page 4** | Statutory Scope & Audit Trail | Regulatory Citations, Audit Manifest Table, Attestation Block | 688 pt |

### Table 1 Column Width Allocation (Total: 504 pt)

```text
+----+------------+----------------------+----------------+------------------+-----------------------+------------+------------+---------------+-------------------------+
|Item| Part Number| Component Description| Supplier       | Declared Material| Chemical Constituent  | CAS Reg #  | Discl. Conc| WAC 173-337   | Triage Action Required  |
|20pt| 48pt       | 56pt                 | 52pt           | 54pt             | 66pt                  | 46pt       | 44pt       | 54pt          | 64pt                    |
+----+------------+----------------------+----------------+------------------+-----------------------+------------+------------+---------------+-------------------------+
```

### Table 2 Column Width Allocation (Total: 504 pt)

```text
+---------------------------+-------------------+-----------------------------------+-------------------+------------------------------------+
| Supplier / Manufacturer   | Affected Part(s)  | Documented Deficiency / Finding   | Statutory Driver  | Generated Transmittal Deliverable  |
| 90pt                      | 85pt              | 125pt                             | 80pt              | 124pt                              |
+---------------------------+-------------------+-----------------------------------+-------------------+------------------------------------+
```

### Component Risk Categorization & Visual Styling

- **Restricted Priority Hits (`high` or confirmed CAS hit):**
  - Background fill: `#fef2f2` (soft red).
  - Status text: Bold Crimson `#991b1b` (`RESTRICTED (>1,000 ppm)`).
  - Triggers: CAS `9002-84-0` (PTFE), CAS `9011-17-0` (Viton/FKM), CAS `375-73-5` (PFBS), or concentration exceeding 1,000 ppm.
- **Data Gaps (`unknown` or `declaration_required` without inorganic match):**
  - Background fill: `#fffbeb` (soft amber).
  - Status text: Bold Amber `#b45309` (`DATA GAP`).
  - Triggers: Non-metallic parts lacking Section 3 formulation or CAS disclosures.
- **Screened Compliant (Inorganic Base Metals):**
  - Background fill: Alternating `#ffffff` and `#f8fafc`.
  - Status text: Slate `#64748b` (`COMPLIANT - Base Metal`).
  - Triggers: Keyword matching in material field (`aluminum`, `steel`, `titanium`, `copper`, `brass`, `iron`, `nickel`, `alloy`, `inorganic`). Concentration set to `<10 ppm` quantitation baseline.

Typography and palette specification
-------------------------------------
- **Primary Color:** `#0f2942` (Deep Industrial Navy) - Headers, table banners, primary rules.
- **Secondary Slate:** `#475569` - Subtitles, metadata labels, footnotes.
- **Alert Crimson:** `#991b1b` - Restricted chemical callouts and high-risk KPI blocks.
- **Warning Amber:** `#b45309` - Data gaps and supplier chase notices.
- **Compliant Teal:** `#0f766e` - Metallic safe harbor passes.
- **Neutral Backgrounds:** `#f8fafc` (metadata/alternating rows), `#f1f5f9` (KPI cards, attribution blocks).
- **Fonts:** Standard Helvetica typography with explicit leading:
  - Document Title: `Helvetica-Bold`, 15 pt, leading 18 pt.
  - Section Headers: `Helvetica-Bold`, 10.5 pt, leading 14 pt.
  - Table Headers: `Helvetica-Bold`, 7 pt, leading 9 pt (White text on `#0f2942`).
  - Table Body Cells: `Helvetica`, 7 pt, leading 9.5 pt.
  - Metadata Labels: `Helvetica-Bold`, 8 pt, leading 11 pt.
  - Footnotes: `Helvetica`, 6.5 pt, leading 8.5 pt.

Error handling and UX
---------------------
- **Empty / Corrupted BOM Input:** If `risk_register` is empty, Table 1 renders a single alert row (`"No component data provided in input"`) and KPIs display 0 across all cards without raising Python exceptions.
- **Missing Supplier Disclosures:** If supplier name is blank, the engine substitutes `"Unspecified External Vendor"` and queues transmittal `SP-01`.
- **String Overflow in Table Cells:** All table cell contents are wrapped in ReportLab `Paragraph` flowables with character truncation safeguards (`[:22]`, `[:24]`) to prevent row height blowouts.
- **Missing Findings CSV:** If `pfas_findings.csv` does not exist on disk, the generator gracefully falls back to direct `risk_register` fields without crashing.

Update cadence / Lifecycle
--------------------------
- The PDF generator executes on-demand whenever `pfas-bom run` or the pipeline `execute_audit()` function is invoked.
- Outputs are written atomically to `<run_dir>/output/board_forward_summary.pdf`.

Future-proofing
---------------
- **Multi-Jurisdiction Header Switching:** The engine reads the `jurisdiction` flag (`wa`, `mn`, `tsca`, `ca`, `eu`). The statutory subtitle dynamically shifts between Washington WAC 173-337, Minnesota Amara's Law, or EPA TSCA 8(a)(7) without layout alteration.
- **Table 1 Continuation Protocol (v2 Preparation):** If an assembly contains >25 components, Table 1 will support multi-page flowable splitting with automatic repeating headers (`repeatRows=1`).

Implementation outline
----------------------
1. **Canvas Implementation:** Define `AuthenticRegisterCanvas` with two-pass header/footer decoration, dynamic title injection, and suppression on Page 1.
2. **Metadata & KPI Block Construction:** Assemble Page 1 transmittal grid and 4-column KPI metric table.
3. **Table 1 Builder:** Implement component row formatting, inorganic material regex matching, and alternating row styling.
4. **Table 2 Supplier Matrix Builder:** Link flagged components to concrete `SP-01` through `SP-04` transmittal deliverable codes.
5. **Statutory & Attestation Page:** Construct Page 4 legal citations, cryptographic checksum table, and developer attribution block.
6. **Pipeline Integration:** Wire generator into `pfas_bom/pipeline.py` and verify across all 10 sector benchmarks.

Testing approach
----------------
- **Visual & Layout Inspection:** Automated extraction with `pdfplumber` verifying page count equals 4 and line counts match expected ranges.
- **Text & Encoding Regression Tests:** Automated assertion verifying absence of `(cid:127)`, `Puget Compliance Data Systems`, `Agreed Order`, or fake 2024–2025 timelines.
- **Material Matching Verification:** Unit test confirming `Aluminum 7075-T6` maps to `COMPLIANT` and `PTFE` maps to `RESTRICTED`.
- **Benchmark Suite Validation:** Batch execution across all 10 sector benchmarks in `PWAS/runs/benchmark_*`.

Acceptance criteria
-------------------
- Generated PDF is strictly 4 pages long (Page count == 4).
- Total width of Table 1 columns equals exactly 504 pt.
- Total width of Table 2 columns equals exactly 504 pt.
- Zero occurrences of `(cid:127)` or corrupted bullet symbols in extracted text.
- Zero occurrences of fictional company names (`Puget Compliance Data Systems`) or fake URLs (`fedshredder.com/bom`).
- Zero occurrences of fabricated historical timelines (`July 2024 to February 2025`).
- Structural metals are labeled `COMPLIANT` with `<10 ppm` concentration.
- Confirmed fluoropolymer parts (`ACT-103`, `ACT-104`, `ACT-105`, `ACT-106`) are highlighted with `RESTRICTED` or `EXCEEDANCE` status.
- Page 4 displays input file SHA-256 hash and developer attribution: `Luke Preble | Chemical Data Intake Systems Specialist | Kirkland, WA`.
