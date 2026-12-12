PWAS: Chemical Intake Triage & Priority Substance Audit Engine
=============================================================

Context and motivation
----------------------
Washington State Department of Ecology adopted Chapter 173-337 WAC (Safer Products for Washington Act) establishing chemical restrictions and mandatory reporting on intentionally added priority chemicals, effective January 1, 2025, and January 1, 2026. Simultaneously, the US EPA promulgated Toxic Substances Control Act (TSCA) Section 8(a)(7) (40 CFR Part 705), requiring retrospective lookback and electronic reporting on all perfluoroalkyl substances (PFAS) manufactured or imported into the United States since 2011.

Environmental engineering consulting firms (e.g., Landau Associates, Aspect Consulting, Farallon Consulting) and discrete equipment manufacturers in the Pacific Northwest face an immediate operational bottleneck: clients provide multi-level Bills of Materials (BOMs) with hundreds of component line items, corrupted vendor part numbers, and incomplete Safety Data Sheets (SDSs). Senior environmental scientists and toxicologists spend 20 to 40 unbillable administrative hours manually copy-pasting CAS numbers, checking spreadsheet formulas, and drafting repetitive supplier inquiry emails.

PWAS (PFAS Bill of Materials Audit System) automates this mechanical front-end intake triage. It ingests messy multi-tab BOMs, extracts component chemical disclosures from PDFs, deterministically indexes substances against 5,250+ verified priority CAS numbers, generates defensible IPC-1752A Class D exception registers, and auto-drafts individualized supplier inquiry packages.

Goals:
- Ingest client BOM spreadsheets (.xlsx, .csv) and extract declared materials, suppliers, and part numbers in <5 seconds.
- Cross-reference disclosed chemicals against a local SQLite database of 5,250+ CAS Registry Numbers covering WAC 173-337, EPA TSCA 8(a)(7), MN Amara's Law, and EU REACH SVHC with sub-millisecond lookup latency.
- Categorize subcomponents into four standardized regulatory risk tiers: Restricted Exceedance (>1,000 ppm), Medium Risk / Under Evaluation, Data Gap (Missing SDS / Section 3 disclosure), and Compliant (Inorganic Base Metal <10 ppm).
- Auto-generate an authentic, 4-page executive client deliverable (`board_forward_summary.pdf`) adhering to IPC-1752A and Washington Department of Ecology Publication #24-04-015 standards with zero AI hallucinations, zero fake timelines, and zero fake corporate entities.
- Generate automated supplier chase packs partitioned by vendor with pre-filled inquiry letters citing specific statutory reporting requirements and missing chemical disclosures.
- Maintain a cryptographic audit trail (SHA-256) of input data, database versions, and output manifests for 10-year regulatory defensibility under RCW 70A.350.
- Execute 100% locally and air-gapped without external LLM API dependencies, token fees, or cloud transmission of confidential client trade secrets.

Non-goals for first implementation (v1):
- Wet-chemical laboratory assaying or analytical testing (EPA Draft Method 1621/1633). PWAS relies solely on documentation and supplier full material disclosures.
- Direct legal opinions or certified professional engineering stamping under RCW 18.43. Deliverables are explicitly scoped as pre-engineering data intake triage.
- Public cloud hosting, multi-tenant SaaS user authentication, or web payment gateway integration in v1. All compute is local CLI / batch worker.
- Automated ERP bi-directional sync (SAP, Teamcenter, Windchill). V1 accepts exported tabular files and outputs standardized manifests.

Implementation considerations
-----------------------------
- **Air-Gapped Privacy:** Aerospace, defense, and industrial clients treat BOMs as confidential business information (CBI) and trade secrets under TSCA Section 14 and RCW 70A.350.060. The system operates with zero outbound network calls during audit execution.
- **Deterministic Reproducibility:** Regulators require identical outputs from identical inputs. No probabilistic LLM hallucinations are permitted in chemical identification, concentration thresholds, or statutory determinations.
- **Materials Science Domain Rules:** Structural metals (e.g., Aluminum 7075-T6, 4340 Alloy Steel, Titanium Ti-6Al-4V) must be categorized as inorganic compliant materials (<10 ppm) without requiring unnecessary PFAS SDS chasing.
- **Standards Conformance:** Outputs conform to IPC-1752A Class D (Full Material Declaration) and Washington Ecology Publication #24-04-015 reporting pathways.

High-level behavior
-------------------
1. User provides a project directory containing `input/bom.xlsx` (or `.csv`) and optional vendor SDS PDFs in `input/sds/`.
2. Pipeline initiates via CLI command: `pfas-bom run ./runs/<project_id> --jurisdiction wa`.
3. Ingestion module normalizes multi-tab BOMs, maps column headers to canonical schemas, and assigns stable SHA-256 component IDs.
4. Document extraction module parses Section 3 composition tables from PDFs, resolving CAS numbers, chemical names, and weight percentages.
5. Scoring engine queries local SQLite registry (`chemicals.db`), comparing disclosed concentrations against statutory thresholds (e.g., 1,000 ppm for WAC 173-337-112).
6. Chase generator isolates non-compliant and data-deficient vendors, creating individualized transmittal folders with pre-filled legal inquiry drafts.
7. Bundle generator renders the 4-page executive engineering register PDF (`board_forward_summary.pdf`), regulatory CSV manifests, and cryptographic hash certificate (`audit_integrity_log.txt`).
8. Execution completes in <10 seconds, logging run summary statistics to stdout.

Data format and validation
--------------------------
- Input BOM Schema:
  - Required columns: `part_number`, `component_name`, `material`, `supplier`.
  - Optional columns: `cas_number`, `chemical_name`, `concentration_wt_pct`, `parent_component_id`.
  - Column matching utilizes fuzzy alias mapping (e.g., `P/N`, `Part #`, `Item No` -> `part_number`).
- Chemical Database Schema (`chemicals.db`):
  - Table: `chemicals` (`cas_number` TEXT PRIMARY KEY, `chemical_name` TEXT, `regulatory_regimes` TEXT, `threshold_ppm` INTEGER, `safe_harbor_flag` BOOLEAN).
  - Indexed on `cas_number` and normalized chemical aliases.

Rendering and output model
--------------------------
- PDF Layout: Strict 4-page ReportLab DocumentTemplate with `AuthenticRegisterCanvas`.
  - Page 1: Transmittal Metadata, KPI Grid, Executive Scope & Triage Summary.
  - Page 2: Table 1 - Component-Level Chemical Screening & Exception Matrix.
  - Page 3: Table 2 - Supplier Data Gap & Inquiry Transmittal Log + Action Plan.
  - Page 4: Statutory Framework & Safe Harbors (WAC 173-337-114) + Cryptographic Audit Trail + Developer Attribution.
- Transmittal Packs: Plain text and tabular CSV per supplier in `output/supplier_chase_pack/<Supplier_Name>/`.

Error handling and UX
---------------------
- Corrupted Spreadsheets: Ingestion module falls back to openpyxl with auto-header row detection if header is offset by notes or empty rows.
- Missing CAS Numbers: Components with vague trade names (e.g., "PTFE", "Viton", "Kynar") trigger heuristic regex pattern matching against indexed chemical family names.
- Ambiguous Concentrations: Ranges (e.g., "60-75%") default to upper bound (75%) for conservative regulatory exceedance evaluation.

Update cadence / Lifecycle
--------------------------
- Regulatory Database Updates: Quarterly indexing of new EPA TSCA Section 8(a)(7) CAS additions, Washington Ecology Cycle 2 priority chemical schedules, and ECHA REACH SVHC updates.
- Execution Lifecycle: On-demand batch execution per client assembly run.

Future-proofing
---------------
- Multi-Jurisdictional Profiles: Configurable statutory basis library (`configs/regulatory_profiles.yaml`) allows switching between WA, MN, TSCA, CA Prop 65, and EU REACH Annex XVII without code modification.
- API Pluggability: Core pipeline (`execute_audit`) is decoupled from CLI, allowing direct invocation from FastAPI REST endpoints or Docker background daemons.

Implementation outline
----------------------
- Phase 1: Core Engine Hardening (Refactored `bundle.py`, eliminated AI hallucinations, verified 4-page authentic register).
- Phase 2: Ingestion & Fuzzy Column Normalization (Auto-detecting multi-tab vendor manifests).
- Phase 3: Automated Supplier Transmittal Dispatch (Pre-packaged email templates + component CSVs).
- Phase 4: Containerized On-Premise Enterprise Packaging (Docker container with volume mounts for client air-gapped deployment).

Testing approach
----------------
- Unit Tests: Test CAS regex parsing, concentration range extraction, and statutory threshold comparisons in `tests/test_enterprise_engine.py`.
- Integration Benchmarks: 10-Sector Industrial Benchmark Suite (`scripts/generate_benchmarks.py`) testing Aerospace, Medical, Marine, EV Battery, and PCB assemblies.
- Visual Verification: Text extraction regression tests verifying zero `(cid:127)` font corruptions and exact 4-page layout compliance.

Acceptance criteria
-------------------
- `pfas-bom run` executes to completion on raw BOM inputs in <10 seconds.
- PDF deliverable strictly maintains 4-page budget with zero overflowing elements or orphan headers.
- All detected fluoropolymers (>1,000 ppm) flag with exact statutory citations (WAC 173-337-112).
- Structural base metals (Aluminum, Steel, Titanium) categorize as Compliant (<10 ppm) without triggering false-positive supplier chase notices.
- Audit integrity certificate contains verified SHA-256 hash matching input and output artifacts.
