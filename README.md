# PFAS BOM Scanning Agent

**Component-Level Minnesota PFAS Audit – 72 Hour Turnaround**

Structured data normalization and supplier evidence aggregation to support client-led reporting under Minnesota Statute § 116.943 (Amara's Law).

## Disclaimer

This audit identifies potential PFAS indicators based on supplied documentation. Final reporting determinations remain the responsibility of the manufacturer or brand owner.

## Quick Start

```bash
# Install
pip install -e .

# Precheck (run first – do not start clock until passes)
pfas-bom precheck ./runs/sample_client

# Run audit
pfas-bom run ./runs/sample_client [--require-review]
```

## Input Structure

```
runs/client_name/
├── input/
│   ├── bom.xlsx          # or .csv
│   ├── sds1.pdf          # SDS documents
│   ├── supplier_letter.pdf
│   └── client_profile.json
```

## Outputs

- `normalized_bom.csv` – Canonical BOM with component_ids
- `pfas_findings.csv` – Evidence-level PFAS matches
- `risk_register.csv` – Component risk tiers
- `supplier_chase_pack/` – Per-supplier components + email drafts
- `exec_summary.md` – Filing readiness metrics
- `board_forward_summary.pdf` – 2-page board summary
- `prism_export.csv` – PRISM bridge export
- `audit_integrity_log.txt` – Defensibility record

## Configuration

- `configs/pfas_terms.yml` – PFAS keywords (direct, indirect, negative claims)
- `configs/materials_taxonomy.yml` – UNKNOWN trigger material classes
- `configs/regulatory_profile.yml` – Jurisdiction, field mappings
- `configs/regulatory_basis_library.yml` – Statute refs (MN Amara's Law)

## Risk Tiers

| Level | Condition |
|-------|-----------|
| HIGH | PFAS detected (CAS or explicit chemical name) |
| MEDIUM | Fluoropolymer, PTFE, or functional indicator |
| LOW | Supplier explicitly states no intentionally added PFAS (part-specific) |
| UNKNOWN | No evidence; material class may contain PFAS |
| DECLARATION_REQUIRED | No supplier declaration |

## License

Proprietary. Data Reliance Clause applies: This audit relies exclusively on documentation provided by the client and publicly available supplier materials. No independent laboratory testing or chemical analysis is performed.
