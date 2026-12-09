# AFC Stage 1.2 Phase 4 — Independent Audit Discrepancy Register

**Status:** READ-ONLY AUDIT / ACCEPTANCE HOLD  
**Prepared:** 2026-12-09  
**Audit addendum:** 2026-12-09 — scorer source review  
**Scope:** Completed 50-invoice pilot; detailed evidence currently available for five disputed invoices.  
**Rule:** This register is additive. It does not amend source PDFs, ground truth, processor outputs, pilot results, or scoring code.

## Executive decision

The pilot execution completed (49 in-scope invoices, one out-of-scope invoice, zero processing errors). Execution integrity is distinct from evaluation validity. Phase 4 acceptance remains ON HOLD because ground-truth/layout assumptions and extraction/validation mismatches require adjudication.

## Discrepancy register

| ID | Severity | Area | Evidence / affected records | Finding | Required action | Status |
|---|---|---|---|---|---|---|
| AFC-P4-AUD-001 | High | Ground truth / layout | AL-04, AL-05, AL-09, AL-10, VT-04 PDFs and GT | All five reviewed PDFs lack a serial-number column, while GT expects serial values 1..n. | Correct expectations in a separately versioned adjudicated GT; retain original GT unchanged. | Confirmed |
| AFC-P4-AUD-002 | High | Scoring logic | scoring.py derive_line_cell_expectation(); DATASET-DESIGN.md | Serial-number NOT_APPLICABLE is keyed only to layout == alt_no_serial, not actual column presence. | Make layout/column applicability explicit and consistent in dataset specification and scorer; add tests for each layout. | Confirmed |
| AFC-P4-AUD-003 | High | Score recalculation / scorer semantics | scoring.py derive_line_cell_expectation(); five reviewed PDFs and GT | The earlier 1,403/1,547 = 90.69% partial adjustment is withdrawn. The five GT files store non-null serial_number values, so the scorer returns EXTRACTED before checking layout. A no-serial layout alone does not exclude these cells. | Recalculate only after creating separately versioned adjudicated GT with serial_number null/NOT_APPLICABLE where source PDFs lack the column, and/or revising scorer to model column presence explicitly. Do not publish an adjusted M4 figure yet. | Confirmed scorer behaviour; adjustment withdrawn |
| AFC-P4-AUD-004 | High | Dataset description / GT | AL-10 PDF; ground_truth_AL-10.json; processor output | PDF has a Disc column with blank cells. GT note says no discount column and expects MISSING; processor reports NOT_APPLICABLE. A blank cell in an existing column is not equivalent to a nonexistent column. | Adjudicate blank-cell policy; correct description and GT note/status expectation separately from processor fix. | Confirmed |
| AFC-P4-AUD-005 | High | Extraction | AL-04, AL-05, AL-09, AL-10, VT-04 | PO numbers and VAT amounts are printed but absent from processor outputs; other missed fields include due date, amount/balance due, tax rates and tax amounts. | Add extraction defect records with source coordinates and test cases; fix only after source implementation review. | Confirmed for five reviewed invoices |
| AFC-P4-AUD-006 | High | Extraction / date mapping | AL-09 | Processor invoice_date resolves to 2026-06-17, the printed due date; GT invoice date is 18.05.2026. | Investigate field-anchor/label association and add regression test. | Confirmed |
| AFC-P4-AUD-007 | High | Validation expectations | AL-05, AL-10 | Line arithmetic checks report FAIL where source values are present but processor missed tax/discount cells. GT expects PASS. Under methodology, missing required inputs should lead to SKIPPED, not a fabricated FAIL. | Reconcile GT expected outcomes with source and method; distinguish extraction failure from arithmetic inconsistency. | Confirmed expectation/method conflict; implementation cause pending |
| AFC-P4-AUD-008 | High | Validation expectations | VT-04 lines 2 and 4 | GT has tax_rate 10, tax_amount null, and line_total equal to pre-tax quantity × unit price. GT expects line arithmetic PASS. Methodology says checks with missing required inputs should be SKIPPED. Detailed validation result reports no line-arithmetic mismatch, implying processor PASS matched GT. | Inspect actual validator source and define whether missing tax amount is a required input. If required, change expected and actual outcome to SKIPPED; never infer a tax amount as zero. | Pending source-code confirmation |
| AFC-P4-AUD-009 | High | Financial validation | AL-04, AL-09, VT-04 | VAT/total checks are SKIPPED where processor VAT extraction is missing, despite some GT expected PASS/AMBIGUOUS. This is consistent with the methodology rule that missing VAT cannot yield PASS; expected outcomes need review. | Adjudicate each check against the written methodology and printed invoice evidence. | Confirmed |
| AFC-P4-AUD-010 | Medium | Acceptance governance | No authoritative Phase 4 acceptance threshold table established in this audit | Previously discussed thresholds are proposals, not approved requirements. | Locate signed/approved criteria or obtain explicit approval before acceptance decision. | Open |

## Five-invoice defect summary

| Invoice | Confirmed points |
|---|---|
| AL-04 | PO-AL04 and VAT 19.60 printed but missed. Invoice date formatting is a separate scoring-methodology issue: raw string comparison expects the drawn string; ISO comparison is separate where supplied. |
| AL-05 | PO-AL05, due date, amount due/balance due and line tax fields missed; four line arithmetic results FAIL despite GT PASS; VAT outcome AMBIGUOUS. |
| AL-09 | Invoice date mapped to due date; PO-AL09 and VAT 93.60 printed but missed. |
| AL-10 | PO-AL10, due date, amount due/balance due and line tax fields missed; blank cells under existing Disc column incorrectly treated NOT_APPLICABLE by processor. |
| VT-04 | PO-VT04 and VAT 16.25 printed but missed; two lines have blank tax amounts and GT expects arithmetic PASS, which conflicts with the written missing-input rule pending validator-source review. |

## Scorecard handling

Keep these three views separate:
1. **Original measured scorecard:** M1 87.20%; M2 100%; M3 100% (n=1); M4 89.48%; M5 96.15%; original M6/M7 values unchanged.
2. **M4 adjustment:** WITHDRAWN. Although 21 cells in the five reviewed PDFs are visibly inapplicable, the current scorer still treats the non-null GT serial values as EXTRACTED. No adjusted score is valid until GT/scorer expectations are corrected.
3. **Final adjudicated scorecard:** NOT YET CALCULATED. Requires source review of all 50 PDFs, final GT adjudication, and validator/scorer review.

Do not claim an adjusted M5 or false-PASS rate until every affected validation result has been checked against the validator implementation and the methodology. In particular, the VT-04 arithmetic concern is a ground-truth/methodology conflict requiring source-level confirmation, not yet a proven count of two false PASS results.

## Remaining audit work / exit criteria

- [ ] Inventory all 50 source PDFs and verify their hashes against the pilot manifest.
- [ ] Inspect all PDFs for actual table columns, including serial-number and discount/tax columns.
- [ ] Reconcile all 50 GT records with source evidence; create a new adjudicated GT version without overwriting originals.
- [ ] Inspect Stage 1.1 validator source for line arithmetic, missing inputs, VAT and total reconciliation. The preparation ZIP is present in the repo but has not yet been successfully unpacked through the available connector interface.
- [ ] Inspect scorer source and add tests for every layout/column applicability rule.
- [ ] Recompute metrics from adjudicated GT and original processor outputs; independently verify denominators.
- [ ] Establish and approve formal acceptance criteria.
- [ ] Only then authorize code corrections and a controlled rerun.

## Preservation / change log

At the time this register was prepared, no source code, original ground truth, PDFs, pilot outputs, or scoring results were modified. This document is a new audit artifact only.


## Audit addendum — scorer implementation review (2026-12-09)

The complete committed `scoring.py` was retrieved and inspected. This adds three important findings:

| ID | Severity | Area | Finding | Required action |
|---|---|---|---|---|
| AFC-P4-AUD-011 | High | M4 scorer | `derive_line_cell_expectation()` returns EXTRACTED immediately whenever GT `serial_number` is non-null. It consults `layout == "alt_no_serial"` only when the GT serial value is null. Therefore the five reviewed GT files (which contain serial values) are scored as expected-extracted even though their PDFs have no serial column. Merely changing the layout label will not fix the denominator. | Adjudicate serial values to null/NOT_APPLICABLE for no-column documents, or implement explicit per-column applicability. Add unit tests covering both null and populated GT serial values across layouts. |
| AFC-P4-AUD-012 | High | M6 false-PASS metric | `score_checks()` counts a false PASS only when processor actual result is PASS and GT expected result is non-PASS. If GT incorrectly expects PASS, an unsafe processor PASS is counted as a correct match. Thus M6's reported zero is conditional on GT correctness and cannot independently establish safety. | Validate all expected check outcomes against source PDFs and validator rules before interpreting M6. Add an independent safety assertion for prohibited PASS outcomes when required inputs are missing. |
| AFC-P4-AUD-013 | High | Review-miss metric | `detect_review_miss()` also uses GT expected checks and expected missing/ambiguous fields to decide whether a review trigger should exist. Incorrect GT can suppress detection of a genuine review miss. | Recompute review-miss only after GT adjudication; independently test review-trigger logic with deliberately corrupted GT cases. |

### Correction to the prior partial M4 statement

The 90.69% figure is withdrawn. It was arithmetic over a proposed reduced denominator, but the current scorer's actual expectation derivation shows that non-null serial values remain scored as EXTRACTED regardless of layout. The correct action is to correct the GT/scorer applicability model first, then rerun scoring offline against the preserved processor outputs. No adjusted M4 percentage is currently approved.

### Validation source audit status

The scoring layer is available and its ground-truth dependence is now verified. The Stage 1.1 processor/validator source is not included as a directly browsable source file in the repository tree; it is contained in the committed preparation ZIP. The connector can retrieve the ZIP as base64 text, but this runtime did not successfully unpack it. Therefore the implementation-level handling of missing tax amounts, VAT coverage and total reconciliation remains unverified. The five per-invoice validation JSONs prove observed outputs, not the internal source-code cause.

### Evidence availability limitation

The repository evidence bundle intentionally contains only the five disputed source PDFs (AL-04, AL-05, AL-09, AL-10, VT-04). The MANIFEST and PILOT-EXECUTION-REPORT identify the original pilot workspace at `/home/user/afc-development/stage12-pilot-finalreview3/pdfs/` as containing the full 50-PDF set. Those remaining 45 PDFs are not present as individual files in the connected GitHub repository, and this chat's GitHub connector cannot read that local Arena workspace path. Consequently, the remaining-PDF audit cannot be completed from the current connected evidence. Do not claim all 50 source documents have been inspected. A read-only evidence export of the remaining 45 PDFs (or an accessible archive) is required before that exit criterion can pass.


### Evidence-source clarification

The five-PDF scope is a deliberate disputed-invoice evidence collection, not proof that the other 45 pilot PDFs were deleted or never existed. The execution report and manifest record the original 50-PDF pilot workspace. The current blocker is access: that local workspace is not exposed through the connected GitHub repository. The original 50-PDF source set must be exported read-only from the recorded pilot workspace to complete the full-document audit.
