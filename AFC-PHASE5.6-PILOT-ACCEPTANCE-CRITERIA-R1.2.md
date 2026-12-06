# AFC Phase 5.6 — Pilot Acceptance Criteria

**Project:** AFC — Phase 5.6 Synthetic Pilot Design
**Date:** 2026-12-06
**Mode:** **DESIGN ONLY.** **No pilot has been executed. No results exist. Thresholds are fixed here, before execution, and must not be changed after seeing results.**

**Companion to:** `AFC-PHASE5.6-SYNTHETIC-PILOT-DESIGN-R1.2.md`, `AFC-PHASE5.6-DATASET-AND-GROUND-TRUTH-SPECIFICATION-R1.2.md`, `AFC-PHASE5.6-RISK-AND-EXECUTION-PLAN-R1.2.md`.

**Revision:** R1.2 — final consolidated correction round (C-01 missing-field/rejection, C-02 field classification, C-03 statistical methodology, C-04 ambiguous scoring, C-05 duplicate-detection metric, C-06 arithmetic-anomaly measurement, C-07 TRN/CSV). The original R1.1 (`AFC-PHASE5.6-PILOT-ACCEPTANCE-CRITERIA-R1.1.md`) is preserved unchanged.

**Statistical note (C-03):** the corpus is **50 fictional invoices**. This is a **feasibility lower-bound**, **not** proof of real-world UAE invoice accuracy or customer demand. The **50 documents are the independent units** for document-level uncertainty; field observations are clustered by document and are **not** treated as independent samples. The **rule of three** is applied at the **document level only** (zero errors in 50 → upper bound ≈ 6%). No statistically unsupported confidence intervals or precision claims are reported (see §2).

---

## 1. The Quality Metrics — definitions

Eight metrics are defined: Metrics 1–7 (the original seven) plus **Metric 8 — Duplicate detection** (added per C-05). Each metric specifies: **numerator, denominator, calculation, measurement unit, acceptance threshold, known limitations.** Field classifications (required / optional / conditional) and states (`PRESENT` / `MISSING` / `AMBIGUOUS` / `NOT_APPLICABLE` / `NOT_EXTRACTED`) follow the authoritative table in the pilot specification (C-02).

Each metric specifies: **numerator, denominator, calculation, measurement unit, acceptance threshold, known limitations.**

### Metric 1 — Document-level accuracy
- **Numerator:** invoices where **all applicable required fields** are correct **after human verification** (optional fields absent are not counted against the document; conditional fields that are `NOT_APPLICABLE` are excluded; correctly-handled `AMBIGUOUS`/`NOT_EXTRACTED` fields are not counted as errors).
- **Denominator:** **all 50 eligible invoices** (C-01). **No invoice is removed from the denominator for a missing `invoice_number` or `vendor_name`** — such invoices remain in the pilot under their `document_id`. Genuinely unsupported documents (rejection-test set) are excluded and reported separately as a rejection count; they are **not** part of the 50.
- **Calculation:** (correct documents) ÷ (50 eligible documents).
- **Unit:** % of documents.
- **Acceptance threshold:** **≥ 95%**.
- **Known limitations:** a document can be "correct" yet still have subtle field-level issues that were caught and fixed; small-sample sensitivity (rule-of-three: zero document-level errors in 50 → upper bound ≈ 6% error, not 3%).

### Metric 2 — Field-level accuracy (final, after human review) — WITH CLUSTERING
- **Numerator:** fields correctly extracted **and** verified against ground truth. (Ambiguous fields correctly recorded as `AMBIGUOUS`/`NOT EXTRACTED` are scored per §4.4 of the ground-truth specification, not as correct/incorrect extraction.)
- **Denominator:** total field observations evaluated (≈ 750, varying with line counts; **the exact count is recorded from the ground truth**).
- **Calculation:** (correct fields) ÷ (total fields).
- **Unit:** % of fields.
- **Acceptance threshold:** **≥ 99%**.
- **Reported in three forms (all retained):**
  1. **Raw field-level accuracy** — at the **field-observation level** (correct fields ÷ total fields). This is the raw, per-field figure.
  2. **Per-document field accuracy** — the field accuracy computed **per document** (correct fields ÷ total fields within each document), then the per-document figures are summarised (e.g., mean / median across documents, weighting each document equally). This controls for documents with more lines.
  3. **Document-level accuracy** — see Metric 1 (all fields correct in a document).

- **Known limitations — CLUSTERING and statistical uncertainty (correction A):**
  - Fields within a single invoice are **not independent** — they share the document's layout, extraction context, and mapping decisions, so errors are **correlated within a document**. This **cluster correlation determines the statistical uncertainty** of field-level accuracy.
  - **Do NOT automatically assume the effective sample size equals 50.** The effective sample size depends on the **intra-cluster correlation** and the within-cluster vs. between-cluster distribution of errors. It is **bounded above by the number of clusters (50 documents)** but is **not fixed** at 50: if errors are highly correlated within a document, the effective size is lower; if errors are largely independent within a document, it approaches the field-observation count. The effective sample size is **estimated** (e.g., via a design-effect / cluster-robust approach) from the observed data, **not assumed**.
  - **Do NOT apply the rule of three indiscriminately to field-level metrics.** The rule of three (3 ÷ n) is appropriate only for **independent** binary observations. Field-level observations are **clustered**, so applying 3 ÷ 750 (the naive field count) would **overstate precision**. The rule of three is applied at the **document level** (where documents are the natural independent units): zero document-level errors in 50 → upper bound ≈ 3 ÷ 50 ≈ 6%.
  - **Report uncertainty only where the available sample supports a defensible calculation.** Where the cluster structure or sample size does not support a reliable interval (e.g., too few clusters, or the observed error pattern is too sparse), the uncertainty is **disclosed as not reliably estimable** and reported as a **descriptive range**, not a precise confidence interval. A small, clustered, synthetic corpus **cannot** support over-precise field-level claims.
  - **Do not confuse 50 documents with the number of independently observed fields.** All three forms (raw, per-document, document-level) are reported; conclusions about uncertainty rely on the **cluster-aware** treatment above, and precision claims are bounded by what the sample supports.

### Metric 3 — Missing-field detection
- **Numerator:** required fields correctly identified as **MISSING** when genuinely absent from the source (correctly flagged as missing).
- **Denominator:** total required fields that are **genuinely missing** from the source (defined in the ground truth).
- **Calculation:** (correctly-detected missing fields) ÷ (total genuinely-missing fields).
- **Unit:** % of genuinely-missing fields.
- **Acceptance threshold:** **100%**.
- **Known limitations:** depends on a well-defined required-field list; a field absent but not on the required list is outside scope. **Correctly identifying a missing field counts as successful detection, not a failure.**

### Metric 4 — Arithmetic anomaly detection (validation-check opportunities)

**Measurement unit (C-06):** the **individual validation-check opportunity** — one application of one arithmetic validation check to one value. A **validation-check opportunity** is the act of running one arithmetic check (V5 line-total, V6 subtotal, V7 VAT amount, V8 grand-total) against one applicable value on one invoice. Each such opportunity is a distinct, countable unit. **Invoice counts, field counts and validation-check counts are never mixed in a single denominator.**

**Four distinct value sets (preserved, C-06):**
1. **Printed invoice arithmetic** — the values as printed on the invoice (source truth, preserved even if incorrect).
2. **Independently recalculated arithmetic** — the values recomputed from the line items (the arithmetic reference).
3. **Expected synthetic anomaly flags** — the checks the ground truth says **should** be flagged (where printed ≠ recalculated).
4. **System-detected anomalies** — the checks the system actually flagged.

**TP / FP / FN / TN assignment (per validation-check opportunity):**
- **TP (true positive):** a check applied to a value that **is genuinely anomalous** (printed ≠ recalculated; ground truth expects a flag) and the system **correctly flagged** it.
- **FN (false negative):** a check applied to a value that **is genuinely anomalous** and the system **failed to flag** it.
- **FP (false positive):** a check applied to a value that **is genuinely correct** (printed = recalculated; no expected flag) and the system **incorrectly flagged** it.
- **TN (true negative):** a check applied to a value that **is genuinely correct** and the system **correctly did not flag** it.

**Calculations:**
- **Recall = TP ÷ (TP + FN)** — the proportion of genuinely anomalous checks that were detected.
- **False Positive Rate = FP ÷ (FP + TN)** — the proportion of genuinely correct checks that were wrongly flagged.

**Aggregation across invoices:** TP, FP, FN and TN are summed **across all validation-check opportunities across all 50 invoices** to compute the overall Recall and FPR. Results are also reported **per check type** (V5, V6, V7, V8) and **per scenario** where informative. The overall figures use the validation-check opportunity as the unit — **not** invoice counts or field counts.

**Acceptance threshold:** **Recall = 100%** (all genuine arithmetic anomalies must be detected); **FPR ≤ 2%**.

**Known limitations:** depends on the arithmetic rules defined for the scenario. **Correctly flagging an anomalous check counts as successful detection, not a failure.** This measures **arithmetic consistency detection**, **not** tax/legal correctness. **VAT anomalies are detected against the configured expected VAT rate for the synthetic test case** (a dataset-designer parameter); a deviation is flagged as a test-data arithmetic anomaly. **The system does NOT determine, assert, or infer actual legal VAT treatment** — a flagged VAT deviation is a test expectation mismatch for human review, not a legal or tax conclusion. **The pipeline never overwrites an incorrect printed amount with the calculated amount**; the printed value is the source truth and the calculated value is the reference only.

### Metric 5 — False-positive rate (corrected definition)

**Formula:** **FPR = FP ÷ (FP + TN)**

**Definitions:**
- **FP (false positive):** **correct source information incorrectly flagged.** The source is actually correct, but the system raised a flag (flagged as missing, anomalous, or error) on it.
- **TN (true negative):** **correct source information correctly left unflagged.** The source is actually correct, and the system did **not** raise a flag on it.
- **(FP + TN)** is therefore the **total correct source information** evaluated (the set of correct items). The denominator is **not** all items — it is the correct-items subset.

**Calculation:** FPR = (correct items incorrectly flagged) ÷ (correct items incorrectly flagged **plus** correct items correctly left unflagged) = FP ÷ (FP + TN).
**Unit:** % of correct source information.
**Acceptance threshold:** **≤ 2%**.

**How FPR is measured for each detection type (correction B):**
- **Missing-field detection:** consider only the **required fields that are genuinely present** in the source (the correct-information subset). A field that is present but incorrectly flagged as `MISSING` is an **FP**. A present field correctly left unflagged is a **TN**. FPR_missing = FP_missing ÷ (FP_missing + TN_missing).
- **Arithmetic-anomaly detection:** consider only the invoices/fields with **genuinely correct arithmetic** (no real inconsistency). An arithmetic check that is correct but **incorrectly flagged** as anomalous is an **FP**. A correct arithmetic case correctly left unflagged is a **TN**. FPR_arith = FP_arith ÷ (FP_arith + TN_arith).
- (The same FP/TN logic applies to duplicate detection and VAT-deviation detection where relevant: correct items that are wrongly flagged are FPs; correct items correctly unflagged are TNs.)

**Known limitations:** over-flagging inflates review workload without improving correctness; depends on rule tuning. Excessive false positives waste human-verification time. **The FPR is computed over correct source information only** — items that are genuinely incorrect/absent and correctly flagged are true positives (not part of this metric). The formula **FP ÷ (FP + TN)** must not be confused with **FP ÷ all items** (which would mix true positives into the denominator and understate the false-positive rate).

### Metric 6 — Human verification coverage
- **Numerator:** fields that underwent human verification.
- **Denominator:** total fields delivered.
- **Calculation:** (verified fields) ÷ (total delivered fields).
- **Unit:** % of fields.
- **Acceptance threshold:** **100%**.
- **Known limitations:** **coverage is NOT accuracy** — 100% coverage means every field was reviewed, not that every field is correct (errors can remain after review, see Metric 7).

### Metric 7 — Post-review errors
- **Numerator:** fields that remain incorrect **after** human verification (errors surviving review).
- **Denominator:** total fields evaluated after review.
- **Calculation:** (post-review incorrect fields) ÷ (total fields).
- **Unit:** % of fields.
- **Acceptance threshold:** **0% for critical fields** (vendor, invoice_number, grand_total, vat_amount); **≤ 1% overall**.
- **Known limitations:** directly measures residual error the verification layer did not catch. The **gap between pre-review (automated) and post-review (final) accuracy** is the value the human-verification layer adds and must be reported.

### Metric 8 — Duplicate detection (C-05)

**Measurement unit:** the **duplicate relationship** — an **unordered pair of invoices that share the same `invoice_number`**. This is **not** measured at the individual-field level.

**Dataset basis:** the synthetic dataset contains **5 invoices** (Group F) arranged into duplicate relationships: **2 pairs + 1 triple**. Counting the duplicate relationships: a pair of 2 invoices contributes **1** duplicate pair; a triple of 3 invoices contributes **C(3,2) = 3** duplicate pairs. The **denominator of genuine duplicate relationships = 1 + 1 + 3 = 5 duplicate pairs.** This counting makes the denominator unambiguous.

**TP / FP / FN / TN assignment (per duplicate relationship):**
- **TP (true positive):** a genuine duplicate pair (shares an `invoice_number`, per ground truth) that the system **correctly identified** as a duplicate.
- **FN (false negative):** a genuine duplicate pair that the system **failed to identify**.
- **FP (false positive):** a pair of invoices that do **not** share an `invoice_number` (not a genuine duplicate) that the system **incorrectly flagged** as a duplicate.
- **TN (true negative):** a pair of invoices that do **not** share an `invoice_number` that the system **correctly did not flag** as a duplicate.

**Calculations:**
- **Duplicate-detection Recall = TP ÷ (TP + FN)** — the proportion of genuine duplicate pairs detected.
- **Duplicate-detection Precision = TP ÷ (TP + FP)** — the proportion of flagged pairs that are genuine.
- **(FPR = FP ÷ (FP + TN)** may be reported for completeness.)

**Aggregation:** TP, FP, FN, TN are summed across all duplicate relationships. Because the genuine-duplicate denominator is 5, Recall is reported against those 5 pairs.

**Acceptance threshold (set before execution, not altered after results):** **Recall = 100%** (all 5 genuine duplicate pairs must be detected) and **Precision = 100%** (no false duplicate pairs). The threshold is consistent with the synthetic dataset (exact, controlled ground truth) and is **not** adjusted after results are observed.

**Known limitations:** the metric is measured on a small, controlled, synthetic duplicate set (5 relationships); it is a feasibility check, not a general estimate of duplicate-detection performance on real-world invoice populations.

---

## 2. Statistical methodology (C-03)

This is a **50-document feasibility pilot**. The methodology is straightforward and conservative. The **50 documents are the independent units** for document-level uncertainty.

**Fields are clustered by document.** Fields within one invoice are **not independent** — they share the document's layout, extraction context and mapping decisions. Therefore:
- The **~750 field observations are NOT treated as 750 independent samples.**
- The **field-level effective sample size is NOT assumed to equal 50**, and is **NOT assumed to equal the total number of fields.** It lies between these bounds and depends on the within-document error correlation; it is reported **descriptively** with its assumption stated, and is **not** used to claim a precise confidence interval unless the data supports it.
- **No statistically unsupported confidence intervals or precision claims are reported.** Where the sample does not support a defensible interval, the result is reported as a **descriptive figure** with the limitation stated, and no interval is claimed.

**Mandatory reporting (all seven items, C-03):**
1. **Raw field-level accuracy** — correct fields ÷ total field observations (descriptive).
2. **Per-document field accuracy** — field accuracy computed per document, then summarised across the 50 documents.
3. **Document-level accuracy** — documents with all applicable required fields correct ÷ 50 (Metric 1).
4. **Document-level error counts** — the absolute count of documents with ≥ 1 residual error (not just the percentage).
5. **Missing-field detection results** — TP/FN for missing-field detection (Metric 3).
6. **Arithmetic anomaly detection results** — TP/FP/FN/TN, Recall and FPR over validation-check opportunities (Metric 4).
7. **Duplicate detection results** — TP/FP/FN/TN, Recall and Precision over duplicate relationships (Metric 8).

**Rule-of-three interpretation.** The rule of three (3 ÷ n) gives the approximate 95% upper bound on an error rate when **zero** errors are observed in **n independent** observations. It is applied **only at the document level** (where the 50 documents are independent): zero document-level errors in 50 → upper bound ≈ **3 ÷ 50 ≈ 6%** (not 3%). **It is NOT applied to field-level observations**, which are clustered and not independent. **Limitations of the rule of three:** it assumes independent observations, a zero-error result, and a large-n approximation; with only 50 documents it is a rough bound, not a precise interval.

**Uncertainty estimates.** If any uncertainty estimate is included, its **assumptions and limitations are stated explicitly** (the independence assumption, the zero-error assumption, the cluster structure, and the small-sample caveat). No precision claim is made that the 50-document synthetic corpus cannot support. This is a **known limitation**, disclosed in every result report.

---

## 3. Acceptance Criteria — five separated categories

### 3.1 Technical success
The pilot is technically successful if:
- The pipeline runs **end-to-end** on all **50 eligible invoices** without crashing or unrecoverable failure.
- **Rejection rules** work: any unsupported-case test documents (the **supplementary rejection test set**, separate from the 50) are correctly rejected with a logged reason.
- Every eligible invoice is processed to a delivered output; genuinely unsupported documents are correctly rejected — **no silent failures**. A missing `invoice_number` or `vendor_name` does **not** cause rejection or removal from the 50 (C-01).
- The output schema (all sheets/sections, plus the two CSV exports) is produced for every processed invoice.

**Threshold:** 100% of the 50 eligible invoices processed to completion; 0 unhandled failures.

### 3.2 Extraction quality
- **Document-level accuracy** (Metric 1): **≥ 95%**.
- **Field-level accuracy** (Metric 2): **≥ 99%** (reported raw, per-document, and at document level; cluster-aware uncertainty per §2).
- **Missing-field detection** (Metric 3): **100%**.
- **Arithmetic anomaly detection** (Metric 4): **Recall = 100%; FPR ≤ 2%** (over validation-check opportunities).
- **Duplicate detection** (Metric 8): **Recall = 100%; Precision = 100%**.
- **False-positive rate** (Metric 5): **≤ 2%**, computed as **FPR = FP ÷ (FP + TN)** over correct source information (FP = correct source info incorrectly flagged; TN = correct source info correctly left unflagged). Measured separately for missing-field and arithmetic-anomaly detection.

**Interpretation:** if any extraction-quality threshold is not met, the relevant layer (extraction, mapping, validation rules, or schema) is redesigned and the pilot **re-run**. Thresholds are **not** adjusted to obtain a pass.

### 3.3 Human-review effectiveness
- **Human verification coverage** (Metric 6): **100%** (no field skips review).
- **Post-review errors** (Metric 7): **0% critical; ≤ 1% overall**.
- **Automated-vs-final accuracy gap**: reported (automated accuracy before review vs. final accuracy after review). No fixed threshold — the gap is **informational** (it quantifies the value of the human layer).

**Interpretation:** if coverage is <100%, the workflow is non-compliant and must be fixed before any real-data consideration. If post-review critical errors are >0, the verification workflow/schema must be hardened.

### 3.4 Delivery quality
- **Output schema completeness:** all required Excel sheets/sections **and the two CSV exports** (`invoices.csv`, `line_items.csv`) present for every invoice (C-07).
- **Manifest completeness:** every document has a manifest entry with SHA-256, page count, scenario tag, and status.
- **Audit trail:** every field has a QA-log entry (extracted value, verified value, reviewer, timestamp, outcome).
- **Delivery integrity:** the delivered `.xlsx` and both `.csv` files open correctly, are consistent with one another, and match the verified values.

**Threshold:** 100% manifest and QA-log completeness; delivered files open and match verified values.

### 3.5 Economic viability
Using **measured** labour times (not the R3.1 estimates):
- **Measured per-document cost** (per scenario): recomputed from measured times × a notional labour rate.
- **Contribution at batch size 10** (Normal scenario): **positive** (contribution > 0) at the measured times and the modelled price.
- **Net revenue per labour hour** (Fiverr, batch 10): **≥ $15/hr** (notional floor, consistent with the R3.1 model).
- **Comparison to R3.1 assumptions:** measured per-document times reported against the R3.1 assumptions (0.22/0.51/0.95 hr); material variances flagged.

**Interpretation:** if economic thresholds are not met at measured times, the service scope, pricing model, or batch requirement must be re-evaluated (re-scope, not re-threshold).

---

## 4. Overall GO / CHANGE / NO-GO decision

**GO (proceed to controlled service development planning):**
- All five categories meet their thresholds.
- Measured economics support positive contribution at batch volume.
- The automated-vs-final accuracy gap is reported and informative.

**CHANGE (redesign and re-run):**
- Any technical, extraction-quality, human-review, or delivery threshold not met → redesign the relevant layer and **re-run** the pilot.
- Economic thresholds not met → re-scope the service/pricing/batch requirement and re-evaluate.

**NO-GO (abandon or change the service concept):**
- After redesign, thresholds still cannot be met at a positive contribution → abandon or change the service hypothesis.

**Thresholds are fixed before execution and are NOT manipulated after seeing results to obtain a PASS.**

---

## 5. What the Acceptance Criteria Do and Do Not Prove

**Do (when the pilot is executed):**
- Determine whether the workflow is technically and economically viable **on a controlled synthetic corpus**.
- Measure extraction, validation, and human-verification performance and labour times.

**Do NOT:**
- **Do not prove real-world UAE invoice accuracy** (synthetic, constructed corpus; cluster-bounded precision; 50 documents).
- **Do not prove customer demand** (no customer data).
- **Do not prove production readiness** (gated separately).
- **Do not constitute tax/legal correctness** (validation is arithmetic/presence only; VAT checks test arithmetic consistency against the configured expected rate, not legal VAT treatment).

---

## 6. Assumptions and Unresolved Questions

**Assumptions:**
- The thresholds above are appropriate for a feasibility pilot (chosen conservatively and pre-registered).
- The notional labour rate ($15/hr) is a suitable sensitivity anchor for the economic check.
- The clustering treatment (document-level bounding) is the conservative correct approach.

**Unresolved:**
- Whether the measured times will meet the economic thresholds (unknown until execution).
- Whether the pipeline will meet the extraction-quality thresholds on the synthetic corpus (unknown until execution).
- The exact field count per invoice (varies; recorded in ground truth).

---

## 7. Self-Audit

| Check | Result |
|---|---|
| All eight metrics specify numerator/denominator/calculation/unit/threshold/limitations? | **Yes.** §1 (Metrics 1–8). |
| C-01: Metric 1 denominator = all 50 eligible invoices; missing invoice-number/vendor-name does not remove from denominator; rejection tests separate? | **Yes.** Metric 1, §3.1. |
| C-02: field classification and PRESENT/MISSING/AMBIGUOUS/NOT_APPLICABLE states referenced consistently? | **Yes.** §1 intro, Metric 1. |
| C-03: statistical methodology straightforward; 50 documents are independent units; ~750 fields NOT 750 independent samples; ESS not assumed = 50 nor = field count; no unsupported CIs; rule-of-three at document level only; mandatory 7-item reporting list present? | **Yes.** §2. |
| C-04: ambiguous outcomes scored distinctly from extraction errors; no invented answer? | **Yes.** Metric 2, ground-truth spec §4.4. |
| C-05: explicit duplicate-detection metric (Metric 8) with TP/FP/FN/TN, Recall, Precision; triple counted as 3 pairs (denominator = 5); threshold set before execution? | **Yes.** Metric 8. |
| C-06: arithmetic anomaly measured over validation-check opportunities; Recall = TP/(TP+FN); FPR = FP/(FP+TN); no mixed denominators; printed/recalculated/expected/system sets preserved? | **Yes.** Metric 4. |
| C-07: TRN = synthetic 15-digit format only (no legal/compliance claim)? | **Yes.** Metric 4 (VAT note), pilot spec §3.1. |
| False-positive rate defined as FP ÷ (FP + TN); FP/TN defined; measured for missing-field and arithmetic-anomaly detection? | **Yes.** Metric 5. |
| VAT validation distinguishes arithmetic consistency from tax interpretation; uses configured expected rates; no legal VAT claim? | **Yes.** Metric 4, §5. |
| Acceptance criteria separated into five categories? | **Yes.** §3. |
| Thresholds fixed before execution (no post-hoc adjustment)? | **Yes.** §4. |
| No claim the pilot has been executed or the service validated? | **Yes.** |

**Status:** DESIGN COMPLETE — awaiting Managing Director independent review. **Not MD-accepted.** No execution authorized.
