# AFC Phase 5.6 — Pilot Acceptance Criteria

**Project:** AFC — Phase 5.6 Synthetic Pilot Design
**Date:** 2026-12-06
**Mode:** **DESIGN ONLY.** **No pilot has been executed. No results exist. Thresholds are fixed here, before execution, and must not be changed after seeing results.**

**Companion to:** `AFC-PHASE5.6-SYNTHETIC-PILOT-DESIGN-R1.3.md`, `AFC-PHASE5.6-DATASET-AND-GROUND-TRUTH-SPECIFICATION-R1.3.md`, `AFC-PHASE5.6-RISK-AND-EXECUTION-PLAN-R1.3.md`.

**Revision:** R1.3 — final targeted correction round (R12-01 ambiguous scoring, R12-02 due-date classification, R12-03 effective-sample-size methodology, R12-04 duplicate-pair universe, R12-05 field classification, R12-06 optional-field absence). The original R1.2 (`AFC-PHASE5.6-PILOT-ACCEPTANCE-CRITERIA-R1.2.md`) is preserved unchanged.

**Statistical note (C-03, R12-03):** the corpus is **50 fictional invoices**. This is a **feasibility lower-bound**, **not** proof of real-world UAE invoice accuracy or customer demand. The **50 documents are the independent document clusters** for document-level inference; field observations are **nested within documents** and are **not** treated as independent samples. The **rule of three** is applied at the **document level only** (zero errors in 50 → upper bound ≈ 6%). No statistically unsupported confidence intervals or precision claims are reported (see §2).

---

## 1. The Quality Metrics — definitions

Eight metrics are defined: Metrics 1–7 (the original seven) plus **Metric 8 — Duplicate detection** (added per C-05). Each metric specifies: **numerator, denominator, calculation, measurement unit, acceptance threshold, known limitations.**

**Field classifications and states (C-02, R12-05, R12-06):** the **only authoritative field classifications** are **Required / Optional / Conditional** ("missing-field-test" is a test designation, not a classification). Field states are `PRESENT` / `MISSING` / `OPTIONAL_ABSENT` / `AMBIGUOUS` / `NOT_APPLICABLE` / `NOT_EXTRACTED`, following the authoritative table in the pilot specification. **`OPTIONAL_ABSENT`** denotes an Optional field absent from the source (value: null) — it is **not** `MISSING`, **not** an extraction error, and **not** a missing-Required-field detection opportunity.

### Metric 1 — Document-level accuracy
- **Numerator:** invoices where **all applicable required fields** are correct **after human verification** (Optional fields that are `OPTIONAL_ABSENT` are not counted against the document and do not reduce accuracy; Optional fields `PRESENT` and correct are successes; conditional fields that are `NOT_APPLICABLE` are excluded; correctly-handled `AMBIGUOUS`/`NOT_EXTRACTED` fields are not counted as errors).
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

- **Known limitations — CLUSTERING and statistical uncertainty (C-03, R12-03):**
  - Fields within a single invoice are **not independent** — they share the document's layout, extraction context, and mapping decisions, so errors are **correlated within a document**. Field observations are **nested within** the 50 document clusters. This **cluster correlation determines the statistical uncertainty** of field-level accuracy.
  - **There are 50 independent document clusters for document-level inference.** Field observations are nested within documents and **must not automatically be treated as independent observations**.
  - **Do NOT assume the field-level effective sample size equals 50.** The 50 is the number of document clusters, **not** a field-level effective sample size.
  - **Do NOT assume the field-level effective sample size equals the total number of field observations (~750).** Fields are clustered, so the effective sample size is **not** the raw field count.
  - **Do NOT claim that 50 is a universal mathematical upper bound for the field-level effective sample size.** The field-level effective sample size depends on the within-document error correlation and is **not** bounded by a simple fixed number; it is **not** assumed or invented. If field-level uncertainty is estimated, a **defensible cluster-aware method** (e.g., design-effect / cluster-robust) is used, with the **assumptions and method stated explicitly**.
  - **Do NOT apply the rule of three indiscriminately to field-level metrics.** The rule of three (3 ÷ n) is appropriate only for **independent** binary observations. Field-level observations are **clustered**, so applying 3 ÷ 750 (the naive field count) would **overstate precision**. The rule of three is applied at the **document level** (where the 50 documents are the independent units): zero document-level errors in 50 → upper bound ≈ 3 ÷ 50 ≈ 6%.
  - **Report uncertainty only where the data supports a defensible calculation.** If the data does not support a defensible uncertainty estimate, **report descriptive results without claiming an unsupported confidence interval.** A small, clustered, synthetic corpus **cannot** support over-precise field-level claims.
  - **Do not confuse 50 documents with the number of independently observed fields.** All three forms (raw, per-document, document-level) are reported; conclusions about uncertainty rely on the **cluster-aware** treatment above, and precision claims are bounded by what the sample supports. **No effective sample size is invented.**

### Metric 3 — Missing-field detection (missing-Required-field detection, R12-02)
- **Numerator:** **Required** fields correctly identified as **MISSING** when genuinely absent from the source (correctly flagged as missing).
- **Denominator:** total **Required** fields that are **genuinely missing** from the source (defined in the ground truth).
- **Calculation:** (correctly-detected missing Required fields) ÷ (total genuinely-missing Required fields).
- **Unit:** % of genuinely-missing Required fields.
- **Acceptance threshold:** **100%**.
- **Known limitations:** depends on a well-defined Required-field list. **This metric measures missing-Required-field detection only.** An **Optional** field that is absent (`OPTIONAL_ABSENT`) is **not** a missing-field detection opportunity, is **not** counted in this metric's numerator or denominator, and **must not inflate** missing-Required-field detection metrics. **Correctly identifying a missing Required field counts as successful detection, not a failure.**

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

### Metric 8 — Duplicate detection (C-05, R12-04)

**Measurement unit:** the **duplicate relationship** — an **unordered pair of invoices**. This is **not** measured at the individual-field level.

**Evaluation universe (R12-04):** the complete evaluation universe is **all unordered pairs of distinct invoices in the 50-invoice dataset**. Calculation: 50 × 49 ÷ 2 = **1,225 candidate invoice pairs**. The ground truth partitions this universe into:
- **5 genuine duplicate pairs** (the Group F relationships: 2 pairs contribute 1 each, the triple contributes C(3,2) = 3 → 1 + 1 + 3 = **5 genuine duplicate pairs**).
- **1,220 non-duplicate pairs** (1,225 − 5).

This assumes the synthetic corpus contains **no additional duplicate relationships beyond the explicitly defined five**; the dataset ground truth **enforces this assumption** (only Group F invoices share an `invoice_number`). This makes the full universe — and all four counts (TP, FP, FN, TN) — **independently reproducible** by an reviewer from the complete 1,225-pair universe.

**TP / FP / FN / TN assignment (per candidate pair):**
- **TP (true positive):** a **genuine duplicate pair** (shares an `invoice_number`, per ground truth — one of the 5) that the system **correctly identified** as a duplicate.
- **FN (false negative):** a **genuine duplicate pair** (one of the 5) that the system **failed to identify**.
- **FP (false positive):** a **non-duplicate pair** (one of the 1,220) that the system **incorrectly flagged** as a duplicate.
- **TN (true negative):** a **non-duplicate pair** (one of the 1,220) that the system **correctly did not flag** as a duplicate.

**Calculations:**
- **Duplicate-detection Recall = TP ÷ (TP + FN)** — the proportion of the 5 genuine duplicate pairs detected (denominator = 5).
- **Duplicate-detection Precision = TP ÷ (TP + FP)** — the proportion of flagged pairs that are genuine.
- **FPR = FP ÷ (FP + TN)** — the proportion of non-duplicate pairs wrongly flagged (denominator = 1,220).

**Aggregation:** TP, FP, FN, TN are summed across the complete 1,225-pair universe. Recall is reported against the 5 genuine duplicate pairs; FP and TN are reported against the 1,220 non-duplicate pairs.

**Acceptance threshold (set before execution, not altered after results):** **Recall = 100%** (all 5 genuine duplicate pairs must be detected) and **Precision = 100%** (no false duplicate pairs). The threshold is consistent with the synthetic dataset (exact, controlled ground truth) and is **not** adjusted after results are observed.

**Known limitations:** the metric is measured on a small, controlled, synthetic duplicate set; it is a feasibility check, not a general estimate of duplicate-detection performance on real-world invoice populations.

---

## 2. Statistical methodology (C-03)

This is a **50-document feasibility pilot**. The methodology is straightforward and conservative. The **50 documents are the independent units** for document-level uncertainty.

**Fields are clustered by document.** Fields within one invoice are **not independent** — they share the document's layout, extraction context and mapping decisions. Field observations are **nested within** the 50 document clusters. Therefore:
- The **~750 field observations are NOT treated as 750 independent samples.**
- The **field-level effective sample size is NOT assumed to equal 50** (the number of document clusters), and is **NOT assumed to equal the total number of field observations (~750).** **50 is NOT claimed as a universal mathematical upper bound** for the field-level effective sample size.
- If field-level uncertainty is estimated, a **defensible cluster-aware method** is used, with the **assumptions and the method stated explicitly**. **No effective sample size is invented.**
- **No statistically unsupported confidence intervals or precision claims are reported.** Where the data does not support a defensible uncertainty estimate, **descriptive results are reported without claiming an unsupported confidence interval.**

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
| C-02 / R12-05: field classification (Required/Optional/Conditional only; "missing-field-test" is a test designation) and states (incl. `OPTIONAL_ABSENT`) referenced consistently? | **Yes.** §1 intro, Metric 1. |
| R12-02: Metric 3 measures missing-Required-field detection only; Optional absence (`OPTIONAL_ABSENT`) excluded and does not inflate the metric? | **Yes.** Metric 3. |
| R12-06: `OPTIONAL_ABSENT` state defined; optional absence not MISSING, not an error, not a detection opportunity, does not reduce document accuracy? | **Yes.** §1 intro, Metric 1. |
| C-03 / R12-03: statistical methodology; 50 document clusters; ~750 fields NOT independent; ESS not assumed = 50 nor = field count; **50 NOT claimed as universal upper bound**; no invented ESS; no unsupported CIs; rule-of-three at document level only; mandatory 7-item reporting? | **Yes.** §2, Metric 2. |
| C-04 / R12-01: ambiguous outcomes scored distinctly from extraction errors; no invented answer; correct ambiguity handling scored separately? | **Yes.** Metric 2, ground-truth spec §4.4. |
| C-05 / R12-04: duplicate-detection metric (Metric 8) over the complete 1,225-pair universe; 5 genuine + 1,220 non-duplicate; TP/FP/FN/TN; Recall, Precision, FPR; threshold set before execution? | **Yes.** Metric 8. |
| C-06: arithmetic anomaly measured over validation-check opportunities; Recall = TP/(TP+FN); FPR = FP/(FP+TN); no mixed denominators; printed/recalculated/expected/system sets preserved? | **Yes.** Metric 4. |
| C-07: TRN = synthetic 15-digit format only (no legal/compliance claim)? | **Yes.** Metric 4 (VAT note), pilot spec §3.1. |
| False-positive rate defined as FP ÷ (FP + TN); FP/TN defined; measured for missing-field and arithmetic-anomaly detection? | **Yes.** Metric 5. |
| VAT validation distinguishes arithmetic consistency from tax interpretation; uses configured expected rates; no legal VAT claim? | **Yes.** Metric 4, §5. |
| Acceptance criteria separated into five categories? | **Yes.** §3. |
| Thresholds fixed before execution (no post-hoc adjustment)? | **Yes.** §4. |
| No claim the pilot has been executed or the service validated? | **Yes.** |

**Status:** DESIGN COMPLETE — awaiting Managing Director independent review. **Not MD-accepted.** No execution authorized.
