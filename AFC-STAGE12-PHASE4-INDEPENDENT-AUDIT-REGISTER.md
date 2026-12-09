# AFC Stage 1.2 Phase 4 — Independent Audit Discrepancy Register

**Status:** READ-ONLY AUDIT / ACCEPTANCE HOLD  
**Prepared:** 2026-12-09  
**Scope:** Completed 50-invoice pilot; detailed evidence currently available for five disputed invoices.  
**Rule:** This register is additive. It does not amend source PDFs, ground truth, processor outputs, pilot results, or scoring code.

## Executive decision

The pilot execution completed (49 in-scope invoices, one out-of-scope invoice, zero processing errors). Execution integrity is distinct from evaluation validity. Phase 4 acceptance remains ON HOLD because ground-truth/layout assumptions and extraction/validation mismatches require adjudication.

## Discrepancy register

| ID | Severity | Area | Evidence / affected records | Finding | Required action | Status |
|---|---|---|---|---|---|---|
| AFC-P4-AUD-001 | High | Ground truth / layout | AL-04, AL-05, AL-09, AL-10, VT-04 PDFs and GT | All five reviewed PDFs lack a serial-number column, while GT expects serial values 1..n. | Correct expectations in a separately versioned adjudicated GT; retain original GT unchanged. | Confirmed |
| AFC-P4-AUD-002 | High | Scoring logic | scoring.py derive_line_cell_expectation(); DATASET-DESIGN.md | Serial-number NOT_APPLICABLE is keyed only to layout == alt_no_serial, not actual column presence. | Make layout/column applicability explicit and consistent in dataset specification and scorer; add tests for each layout. | Confirmed |
| AFC-P4-AUD-003 | Medium | Score recalculation | Original M4 1,403/1,568; 21 serial cells in five reviewed PDFs | Excluding only these 21 proven inapplicable cells gives 1,403/1,547 = 90.69%, not the previously stated 90.82%. This is only a partial adjustment; other invoices remain unaudited. | Recompute from all per-cell records after all PDFs/layouts are adjudicated. Preserve original score. | Partial / provisional |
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
2. **Known partial M4 adjustment:** 1,403/1,547 = 90.69%, excluding only 21 serial cells verified in the five source PDFs. Not a final score.
3. **Final adjudicated scorecard:** NOT YET CALCULATED. Requires source review of all 50 PDFs, final GT adjudication, and validator/scorer review.

Do not claim an adjusted M5 or false-PASS rate until every affected validation result has been checked against the validator implementation and the methodology. In particular, the VT-04 arithmetic concern is a ground-truth/methodology conflict requiring source-level confirmation, not yet a proven count of two false PASS results.

## Remaining audit work / exit criteria

- [ ] Inventory all 50 source PDFs and verify their hashes against the pilot manifest.
- [ ] Inspect all PDFs for actual table columns, including serial-number and discount/tax columns.
- [ ] Reconcile all 50 GT records with source evidence; create a new adjudicated GT version without overwriting originals.
- [ ] Inspect Stage 1.1 validator source for line arithmetic, missing inputs, VAT and total reconciliation.
- [ ] Inspect scorer source and add tests for every layout/column applicability rule.
- [ ] Recompute metrics from adjudicated GT and original processor outputs; independently verify denominators.
- [ ] Establish and approve formal acceptance criteria.
- [ ] Only then authorize code corrections and a controlled rerun.

## Preservation / change log

At the time this register was prepared, no source code, original ground truth, PDFs, pilot outputs, or scoring results were modified. This document is a new audit artifact only.
