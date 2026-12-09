# Stage 1.2 — Scoring Methodology

This document defines exactly how the pilot scoring harness compares the
processor's JSON output against the ground-truth records and computes accuracy
metrics. Every figure in the pilot results report is derived from these rules;
no accuracy is assumed or estimated.

## 1. Inputs to scoring

For each invoice `i` (1 … 50):

- **Ground-truth record** `G_i` — the independent authored record.
- **Processor JSON** `P_i` — the `ProcessingResult` JSON produced by
  `afc_invoice.processing.process_invoice` run on the invoice PDF.

The harness loads `P_i`, parses it into the Stage 1.1 models (proving schema
compliance), and compares against `G_i`.

## 2. Normalisation

Before comparison, values are normalised so that formatting differences do not
cause false mismatches:

- **Money:** strip whitespace; remove thousands separators (`,`); compare as
  `Decimal`. Two money values match iff their `Decimal` difference is `0`
  (exact equality; the Stage 1.1 tolerance of `0.01` is *not* used for scoring
  — the ground truth and processor both use exact decimals, and a real
  extraction discrepancy should be exact).
- **Text:** compare as exact strings after stripping leading/trailing
  whitespace. Invoice numbers and descriptions are compared verbatim.
- **Dates:** the raw drawn string is compared verbatim; when the ground truth
  supplies `expected_invoice_date_iso`, the harness additionally checks the
  processor's date resolves to the same ISO date (a separate date-value
  accuracy sub-metric).

## 3. Field-level scoring

For each top-level field `f` in the schema's field set, determine the ground-
truth expectation and compare:

| Ground-truth expectation | Processor must satisfy (both required for a match) |
|--------------------------|------------------------------------------------------|
| Value `V` (non-null) | `status == EXTRACTED` AND normalised value `== V` |
| Value `null` (absent), listed in `expected_missing_fields` | `status == MISSING` AND value is `null` |
| Listed in `expected_ambiguous_fields` | `status == AMBIGUOUS` |
| Listed in `expected_not_applicable_fields` | `status == NOT_APPLICABLE` |

**Field match** = both value and status match. A field is **applicable** if the
ground truth defines an expectation for it (a value, or an entry in one of the
`expected_*` arrays). Fields with no ground-truth expectation are not scored.

**Field accuracy** (per invoice and aggregated) =
`matched_fields / applicable_fields`.

**Error categories** (recorded per mismatch):
- `value_wrong` — status EXTRACTED but value differs.
- `status_wrong` — status does not match expectation (e.g. EXTRACTED when
  MISSING expected, or MISSING when EXTRACTED expected).
- `invented_zero` — status EXTRACTED with value `0` when the ground truth
  expects MISSING (a severe sub-case of `status_wrong`, tracked separately
  because it violates the "never treat missing as zero" rule).
- `missing_extraction` — status MISSING when a value was expected.

## 4. Line-item scoring

For each line item position `j` (1 … n):

- **Line count:** the processor's `len(line_items)` must equal the ground
  truth's `len(line_items)`. Mismatch → `line_count_error`.
- **Line order:** lines are matched by position (document order). The harness
  does not reorder; a description present but in the wrong position is a
  `line_order_error`. (Descriptions are unique per invoice in the design, so
  positional matching is unambiguous.)
- **Per-cell scoring:** each cell (`serial_number`, `description`, `quantity`,
  `unit_price`, `discount`, `tax_rate`, `tax_amount`, `line_total`) is scored
  exactly as a top-level field (value + status).

**Line accuracy** = `matched_cells / applicable_cells`.
**Line-count accuracy** = invoices with exact line count / total invoices.
**Line-order accuracy** = invoices with correct line order / total invoices.

For invoices with **intentionally wrong line totals** (IA-06), the harness
checks that the processor's `line_<j>_arithmetic` check returns `FAIL` (see
§5) and that the extracted `line_total` equals the **drawn** (wrong) value —
the processor must faithfully extract the wrong drawn value, not silently
"correct" it.

## 5. Check-level scoring

For each check name `c` in the ground truth's `expected_checks`:

- **Check match** = processor's `ValidationCheck.result` for `c` equals the
  ground-truth expected result.
- **Applicable checks** = all check names present in `expected_checks` (the
  harness also handles `line_<i>_arithmetic` for each line).

**Check accuracy** = `matched_checks / applicable_checks`.

**Expected-result derivation (ground-truth author's responsibility):**
- `subtotal_reconciliation`: `PASS` when the drawn subtotal equals any reliable
  line aggregate; `FAIL` when **two or more** reliable aggregate candidates are
  computable (complete line coverage for gross / net_pretax / net_posttax) and
  none match the drawn subtotal (genuine discrepancy — e.g. IA-09's deliberately
  wrong subtotal with 3 complete lines); `AMBIGUOUS` when subtotal semantics
  cannot be established (no reliable candidate, or exactly one reliable
  candidate that does not match); `SKIPPED` when subtotal is absent.
- `discount_reconciliation`: `PASS` when the invoice-level discount is
  consistent with the line-discount sum; `SKIPPED` when no invoice-level
  discount is drawn; `AMBIGUOUS` when line discount coverage is incomplete or
  the two discounts diverge (Stage 1.1 corrective semantics).
- `vat_reconciliation`: `PASS` when the drawn VAT equals the reconciled VAT;
  `FAIL` when it differs; `SKIPPED` when VAT is absent; `AMBIGUOUS` when VAT
  is present but line tax coverage is incomplete.
- `total_reconciliation`: `PASS` when the drawn total equals
  `gross − line discounts + VAT`; `FAIL` when it differs; `SKIPPED` when the
  total or VAT is absent (missing VAT never yields PASS); `AMBIGUOUS` when
  line coverage is incomplete.
- `amount_due_consistency` / `balance_due_consistency`: `PASS` when the
  balance equals `total − paid_amount`; `SKIPPED` when a required input is
  absent; `FAIL` when it differs.
- `line_<i>_arithmetic`: `PASS` when `qty × unit_price − discount + tax ==
  line_total`; `FAIL` when it differs; `SKIPPED` when required inputs are
  missing.

## 6. The seven scored metrics (separated, with explicit denominators)

The harness reports **seven separated metrics**. Each has an explicit
denominator. **Out-of-scope tests (IA-10) and excluded fields are removed from
all denominators and are never counted as successful extractions.** Metrics are
reported **per category** and **overall** (overall excluding out-of-scope).

### 6.0 Denominator exclusions (applies to all metrics)

- **Out-of-scope tests** (IA-10, the image-only PDF) are excluded from the
  denominators of metrics 1–6. IA-10 is reported only in metric 7.
- **Excluded fields** (a field not present in a given layout, e.g.
  `serial_number` on a no-serial layout, or a field absent by design and not
  listed in any `expected_*` array) are excluded from metric 1's denominator.
- Excluded fields and out-of-scope tests are **never** counted as successful
  extractions, and are **not** counted as extraction failures either — they are
  simply outside the denominator.

### Metric 1 — Normal in-scope extraction accuracy

- **Definition:** fields with an expected (non-null) value where the
  processor's extracted value **and** status both match the ground truth.
- **Denominator:** applicable fields with an expected non-null value, across
  **in-scope** invoices (49 invoices; IA-10 excluded). Excluded fields (§6.0)
  are not in the denominator.
- **Date-value sub-metric:** when the ground truth supplies
  `expected_invoice_date_iso`, the harness additionally reports the fraction of
  in-scope invoices whose extracted invoice date resolves to the same ISO date
  (raw-string extraction is scored under the field match; this sub-metric
  scores date *resolution*).

### Metric 2 — Missing-field detection accuracy

- **Definition:** fields expected `MISSING` where the processor correctly
  reports `MISSING` (status `MISSING`, value `null`).
- **Denominator:** fields listed in `expected_missing_fields`, across in-scope
  invoices. A field the processor reports `EXTRACTED` (an invented value) when
  `MISSING` is expected counts as an error here (and also as a false PASS,
  metric 6).

### Metric 3 — Ambiguity detection accuracy

- **Definition:** fields expected `AMBIGUOUS` where the processor correctly
  reports `AMBIGUOUS`.
- **Denominator:** fields listed in `expected_ambiguous_fields`, across
  in-scope invoices.

### Metric 4 — Line-item extraction accuracy

- **Definition:** line-cells (`description`, `quantity`, `unit_price`,
  `discount`, `tax_rate`, `tax_amount`, `line_total`, `serial_number`) with
  matching value **and** status, plus separate **line-count accuracy** (exact
  match) and **line-order accuracy** (lines matched in document order).
- **Denominator:** applicable line-cells across **in-scope invoices with line
  items** (IA-10 excluded — it has no line items). Layout-excluded cells
  (e.g. `serial_number` on a no-serial layout, expected `NOT_APPLICABLE`) are
  excluded from the value-matching denominator. Line-count denominator:
  in-scope invoices with line items.

### Metric 5 — Financial validation accuracy

- **Definition:** each emitted check's `CheckResult` equals the ground-truth
  expected result (mechanics in §5).
- **Denominator:** applicable checks (keys in `expected_checks`) across
  in-scope invoices. `balance_due_consistency` contributes to the denominator
  **only** when a divergence is designed (none in the 50-invoice design, so it
  contributes 0).

### Metric 6 — False-PASS (two separate rates)

Field extraction errors and validation-check errors are **not** combined into
one percentage. They are reported as two separate rates with matched
numerators and denominators (each numerator and denominator measure the same
population of opportunities), plus invented-zero errors reported separately.

**A. False validation PASS rate**

- **Numerator:** incorrect `PASS` results — checks whose processor result is
  `PASS` while the ground truth expects a non-`PASS` outcome (`FAIL`,
  `AMBIGUOUS` or `SKIPPED`).
- **Denominator:** **all applicable validation checks** — every `expected_checks`
  key the ground truth specifies across in-scope invoices (the full population
  of validation-check opportunities). `balance_due_consistency` contributes to
  the denominator only when a divergence is designed (none in the 50-invoice
  design, so it contributes 0).
- **Rate A** = incorrect PASS results / all applicable validation checks.

**B. Invented-value rate (false field PASS)**

- **Numerator:** fields incorrectly extracted when `MISSING` was expected —
  a field whose processor status is `EXTRACTED` (with a value) while the ground
  truth expects `MISSING`.
- **Denominator:** **all applicable expected-MISSING fields** — every field the
  ground truth lists in `expected_missing_fields` across in-scope invoices (the
  full population of expected-MISSING field opportunities).
- **Rate B** = fields incorrectly extracted when MISSING was expected / all
  applicable expected-MISSING fields.

**Invented-zero errors (reported separately)**

- Invented-zero is a distinct, severe sub-case of Rate B: a field reported
  `EXTRACTED` with value `0`/`0.00` for a field the ground truth expects
  `MISSING` (most prominently, an absent VAT or tax field reported as
  `EXTRACTED 0`). It is reported **separately** as a count and a rate
  (invented-zero errors / all applicable expected-MISSING fields), and is also
  flagged prominently in the results narrative. It is NOT folded into Rate A,
  and is reported in addition to Rate B.

Detection rules are in §7.

### Metric 7 — Out-of-scope processing results

- **Definition:** out-of-scope invoices (IA-10). The sole scored outcome is a
  **robustness** result: the processor handled the invoice without crashing,
  returned all fields `MISSING`, emitted no false PASS, and flagged the
  invoice for human review.
- **Denominator:** number of out-of-scope invoices (1). Reported as a
  pass/fail robustness result, **not** as an accuracy percentage, and **not**
  in any accuracy denominator.

## 7. False-PASS detection

False-PASS is detected in two **separate** forms, each with its own
numerator/denominator pair (§6). They are never combined into one percentage.

**A. False validation PASS (feeds Rate A)**

- Recorded when a check's processor result is `PASS` while the ground truth
  expects a non-`PASS` outcome (`FAIL`, `AMBIGUOUS` or `SKIPPED`).
- Examples:
  - `total_reconciliation` = `PASS` on IA-03 (drawn total wrong; expected
    `FAIL`).
  - `vat_reconciliation` = `PASS` on IA-04 (drawn VAT wrong; expected `FAIL`).
  - `line_3_arithmetic` = `PASS` on IA-06 (line total wrong; expected `FAIL`).
  - `subtotal_reconciliation` = `PASS` on IA-09 (drawn subtotal wrong; expected
    `FAIL`).
  - `total_reconciliation` = `PASS` on a missing-VAT invoice (expected
    `SKIPPED`).
- **Numerator:** the count of such checks.
- **Denominator:** all applicable validation checks (every `expected_checks`
  key across in-scope invoices).

**B. Invented-value / false field PASS (feeds Rate B)**

- Recorded when a field's processor status is `EXTRACTED` (with a value) while
  the ground truth expects `MISSING`.
- **Numerator:** the count of such fields.
- **Denominator:** all applicable expected-MISSING fields (every field in
  `expected_missing_fields` across in-scope invoices).

**Invented-zero errors (reported separately)**

- A field reported `EXTRACTED` with value `0`/`0.00` for a field the ground
  truth expects `MISSING` (most prominently an absent VAT or tax field reported
  as `EXTRACTED 0`). Counted as a distinct subset of Rate B's numerator,
  reported **separately** (count + rate against the same expected-MISSING
  denominator) and flagged prominently.

**Quality gate:** both Rate A and Rate B are headline results. A non-zero rate
in either is reported explicitly regardless of raw accuracy; the results
discussion treats a high accuracy with non-zero false PASSes as a worse
outcome than a slightly lower accuracy with zero false PASSes in both rates.

## 8. Review-miss detection

A **review-miss** is recorded when the ground truth says the invoice requires
human review (`expected_review_required == true`, specifically because some
check is FAIL/AMBIGUOUS/SKIPPED or some important field is MISSING/AMBIGUOUS)
but the processor's validation produced **no** FAIL, AMBIGUOUS, or SKIPPED
check and **no** MISSING/AMBIGUOUS important-field warning. This is the
inverse of false PASS and is reported per category.

## 9. Harness behaviour and integrity

- The harness runs `process_invoice` exactly as the CLI does (same pipeline,
  same config) — it does not patch or bypass any Stage 1.1 code.
- Each invoice is scored independently. The out-of-scope IA-10 (image-only)
  is scored under metric 7 (out-of-scope processing results) — it is a
  robustness result, not a `processing_error` and not an extraction accuracy
  measurement. Any genuine processing crash on an in-scope invoice is recorded
  as a `processing_error` and reported explicitly, never skipped silently.
- The harness emits a machine-readable `pilot_results.json` (per-invoice
  scores + aggregates) and a human-readable `pilot_results.md` summary.
- Ground-truth records are validated against `ground_truth_schema.json` before
  scoring; invalid records block the pilot until fixed.
- The Stage 1.1 source SHA-256 baseline is re-verified before and after the
  pilot run to confirm the processor under test was not modified.

## 10. No-claims policy

The pilot report states only measured figures. It does **not** claim
"commercial readiness", "production accuracy", or any figure not computed by
the harness. Human review remains mandatory for every invoice.
