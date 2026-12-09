# AFC Stage 1.2 Phase 4 — Disputed Invoice Evidence Bundle

**Generated (UTC):** 2026-12-09
**Collection mode:** READ-ONLY. The pilot was NOT rerun. No source code, ground truth,
PDFs, or existing results were modified, moved, deleted, or overwritten. All files
were copied (`cp -p`) or faithfully extracted as JSON subsets.

## Purpose

This bundle provides standalone evidence for the independent audit of five disputed
invoices from the completed AFC Stage 1.2 Phase 4 50-invoice pilot:

- AL-04, AL-05, AL-09, AL-10 (category: `alternative_layout`)
- VT-04 (category: `vat_discount_variation`)

## Bundle contents

Files are organized by invoice ID. Each invoice folder contains four evidence items:

| File | Description |
|------|-------------|
| `pilot_<ID>.pdf` | Original source PDF used in the pilot |
| `pilot_<ID>.json` | Individual processor output JSON for the invoice |
| `ground_truth_<ID>.json` | Corresponding ground-truth record (extracted from the full GT fixture) |
| `validation_<ID>.json` | Detailed validation results + mismatch information (extracted from `pilot_results.json`) |

### Additional folders

- `scoring_methodology/` — the scoring implementation (`scoring.py`) and the
  methodology documents that define M4 line-item scoring and the exclusion of
  `serial_number`:
  - `SCORING-METHODOLOGY.md` — Section 4 "Line-item scoring"; Metric 4 defines
    `serial_number` as a line cell that is **excluded from the M4 denominator**
    when it is `NOT_APPLICABLE` on a no-serial layout.
  - `DATASET-DESIGN.md` — dataset layout definitions (e.g. `alt_no_serial` layout
    where `serial_number` is `NOT_APPLICABLE`).
  - `scoring.py` — implementation: `derive_line_cell_expectation()` returns
    `NOT_APPLICABLE` for null `serial_number` on `alt_no_serial`; `score_line_items()`
    skips `serial_number` cells whose expected status is `NOT_APPLICABLE`
    (lines ~302, ~317), excluding them from the M4 applicable-cell denominator.
- `reference_sources/` — full original `ground_truth_pilot.json` and
  `pilot_results.json` (byte-identical copies) so auditors can cross-check the
  extracted per-invoice records against the complete originals.

`MANIFEST.txt` lists every collected file with its original location, size, and
SHA-256 hash, plus the verification summary.

## Source-path note (source PDFs)

The task specified the Stage 1.1 source root
(`/home/user/afc-development/invoice-v1-work/`) as the PDF location. That root
contains only the 10 generic Stage 1.1 baseline fixture PDFs — **none** matching
the disputed invoice IDs. The actual Phase 4 pilot source PDFs live in the pilot
workspace at:

`/home/user/afc-development/stage12-pilot-finalreview3/pdfs/pilot_<ID>.pdf`

These are the correct originals used in the pilot run and are included here. This
is documented in `MANIFEST.txt` and is **not** counted as a missing file.

## Verification

- **Byte-identical copies** (5 PDFs + 5 processor JSONs + 3 docs/sources): 15/15, 0 mismatches.
- **Extracted GT records** faithful to the full GT fixture: 5/5, 0 mismatches.
- **Extracted validation details** faithful to the full `pilot_results.json`: 5/5, 0 mismatches.
- **Originals unchanged** after collection: confirmed (read-only).

## What was unavailable

**Nothing.** All five invoices had all four requested evidence items available
(source PDF, processor output JSON, ground-truth record, validation detail).
No file was marked NOT FOUND.

## Integrity

Verify the ZIP with `unzip -t AFC-PHASE4-DISPUTED-INVOICE-EVIDENCE.zip` and compare
each file's SHA-256 against the values recorded in `MANIFEST.txt`.
