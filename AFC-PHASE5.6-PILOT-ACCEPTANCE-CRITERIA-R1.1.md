# AFC Phase 5.6 — Pilot Acceptance Criteria

**Project:** AFC — Phase 5.6 Synthetic Pilot Design
**Date:** 2026-12-06
**Mode:** **DESIGN ONLY.** **No pilot has been executed. No results exist. Thresholds are fixed here, before execution, and must not be changed after seeing results.**

**Companion to:** `AFC-PHASE5.6-SYNTHETIC-PILOT-DESIGN-R1.1.md`, `AFC-PHASE5.6-DATASET-AND-GROUND-TRUTH-SPECIFICATION-R1.1.md`, `AFC-PHASE5.6-RISK-AND-EXECUTION-PLAN-R1.1.md`.

**Revision:** R1.1 — final correction round (statistical treatment & clustering, false-positive rate formula, VAT validation, ambiguous-outcome scoring). The original R1 (`AFC-PHASE5.6-PILOT-ACCEPTANCE-CRITERIA.md`) is preserved unchanged.

**Statistical note:** the corpus is **50 fictional invoices**. This is a **feasibility lower-bound**, **not** proof of real-world UAE invoice accuracy or customer demand. The **rule of three** (3 ÷ n) gives the approximate 95% upper bound on an error rate when zero errors are observed in **n independent** observations — it is applied at the **document level** only. **Clustering determines the statistical uncertainty of field-level metrics** (see §2); the effective sample size is estimated, **not assumed** to equal 50, and uncertainty is reported only where the sample supports a defensible calculation.

---

## 1. The Seven Quality Metrics — definitions

Each metric specifies: **numerator, denominator, calculation, measurement unit, acceptance threshold, known limitations.**

### Metric 1 — Document-level accuracy
- **Numerator:** invoices where **all** supported required fields are correct **after human verification**.
- **Denominator:** total invoices processed (50, minus any correctly-rejected unsupported documents, which are reported separately).
- **Calculation:** (correct documents) ÷ (total processed documents).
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

### Metric 4 — Arithmetic anomaly detection
- **Numerator:** invoices/fields with a genuine arithmetic inconsistency (subtotal ≠ sum of lines; line-total mismatch; VAT amount ≠ subtotal × rate; VAT rate deviates from the configured expected rate; grand-total mismatch) that are **correctly flagged** as anomalous.
- **Denominator:** total invoices/fields that contain a **genuine** arithmetic anomaly (defined in the ground truth).
- **Calculation:** (correctly-flagged anomalies) ÷ (total genuine anomalies).
- **Unit:** % of genuine anomalies.
- **Acceptance threshold:** **100%**.
- **Known limitations:** depends on the arithmetic rules defined for the scenario; **correctly flagging an inconsistent invoice counts as successful detection, not a failure.** This measures **arithmetic consistency detection**, **not** tax/legal correctness. **VAT anomalies are detected against the configured expected VAT rate for the synthetic test case** (a dataset-designer parameter); a deviation is flagged as a test-data arithmetic anomaly. **The system does NOT determine, assert, or infer actual legal VAT treatment** — a flagged VAT deviation is a test expectation mismatch for human review, not a legal or tax conclusion (see the VAT validation design note in the pilot specification).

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

---

## 2. Clustering — summary treatment (correction A)

Fields are **clustered by document**. Cluster correlation determines the statistical uncertainty of field-level metrics.

| Level | Observations | Treatment | Use |
|---|---|---|---|
| Document-level | 50 documents | Independent units; **rule-of-three applies**: zero errors in 50 → upper bound ≈ 3 ÷ 50 ≈ **6%** | **Primary** confidence for document-level accuracy |
| Field-level — **raw** | ~750 fields | Reported as a raw descriptive rate. **Rule of three NOT applied** (fields are not independent). | Transparency / descriptive |
| Field-level — **per-document** | 50 documents | Per-document field accuracy summarised across documents; uncertainty depends on cluster correlation. | Controls for document line-count |
| Field-level — **cluster-aware** | 50 document-clusters | Effective sample size **estimated** (design effect / cluster-robust), **bounded above by 50**, **not fixed** at 50. | **Used for conclusions about uncertainty** |

**Key principles (correction A):**
- **Cluster correlation determines statistical uncertainty.** Field-level uncertainty is a function of the within-document error correlation, not simply the field count.
- **The effective sample size is NOT assumed to equal 50.** It is **estimated** from the data and is bounded above by the number of clusters (50). Depending on the intra-cluster correlation, it can be lower than 50.
- **The rule of three is NOT applied indiscriminately to field-level metrics.** It is applied only where observations are independent — i.e., at the **document level**. Applying 3 ÷ 750 to field observations would overstate precision.
- **Uncertainty is reported only where the sample supports a defensible calculation.** Where the cluster structure or sparse errors do not support a reliable interval, uncertainty is disclosed as **not reliably estimable** and reported as a descriptive range — **not** a precise confidence interval.

**Conclusion:** a 50-document synthetic corpus **cannot** support over-precise field-level uncertainty claims. Field-level precision claims are bounded by the **cluster-aware** treatment above; the document-level (independent) bound (3 ÷ 50 ≈ 6%) is the defensible anchor. This is a **known limitation**, disclosed in every result report.

---

## 3. Acceptance Criteria — five separated categories

### 3.1 Technical success
The pilot is technically successful if:
- The pipeline runs **end-to-end** on all 50 invoices without crashing or unrecoverable failure.
- **Rejection rules** work: any unsupported-case test documents are correctly rejected with a logged reason (if rejection-test PDFs are included).
- Every invoice either is processed to a delivered output **or** is correctly rejected — **no silent failures**.
- The output schema (all sheets/sections) is produced for every processed invoice.

**Threshold:** 100% of in-scope invoices processed to completion; 0 unhandled failures.

### 3.2 Extraction quality
- **Document-level accuracy** (Metric 1): **≥ 95%**.
- **Field-level accuracy** (Metric 2): **≥ 99%** (cluster-aware interpretation).
- **Missing-field detection** (Metric 3): **100%**.
- **Arithmetic anomaly detection** (Metric 4): **100%**.
- **False-positive rate** (Metric 5): **≤ 2%**, computed as **FPR = FP ÷ (FP + TN)** over correct source information (FP = correct source info incorrectly flagged; TN = correct source info correctly left unflagged). Measured separately for missing-field and arithmetic-anomaly detection.

**Interpretation:** if any extraction-quality threshold is not met, the relevant layer (extraction, mapping, validation rules, or schema) is redesigned and the pilot **re-run**. Thresholds are **not** adjusted to obtain a pass.

### 3.3 Human-review effectiveness
- **Human verification coverage** (Metric 6): **100%** (no field skips review).
- **Post-review errors** (Metric 7): **0% critical; ≤ 1% overall**.
- **Automated-vs-final accuracy gap**: reported (automated accuracy before review vs. final accuracy after review). No fixed threshold — the gap is **informational** (it quantifies the value of the human layer).

**Interpretation:** if coverage is <100%, the workflow is non-compliant and must be fixed before any real-data consideration. If post-review critical errors are >0, the verification workflow/schema must be hardened.

### 3.4 Delivery quality
- **Output schema completeness:** all required sheets/sections present for every invoice.
- **Manifest completeness:** every document has a manifest entry with SHA-256, page count, scenario tag, and status.
- **Audit trail:** every field has a QA-log entry (extracted value, verified value, reviewer, timestamp, outcome).
- **Delivery integrity:** the delivered `.xlsx`/`.csv` opens correctly and matches the verified values.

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
| All seven metrics specify numerator/denominator/calculation/unit/threshold/limitations? | **Yes.** §1. |
| Clustering accounted for in field-level reporting; effective sample size estimated, not assumed = 50; rule of three applied only to independent (document) level? | **Yes.** §1 Metric 2, §2 (correction A). |
| Rule-of-three correctly explained (3/50 ≈ 6%, applied at document level only)? | **Yes.** |
| Documents distinguished from fields; raw / per-document / document-level all retained? | **Yes.** Metric 2. |
| Missing-field / arithmetic thresholds treat detection as success? | **Yes.** Metrics 3 & 4. |
| False-positive rate defined as FP ÷ (FP + TN); FP/TN defined; measured for missing-field and arithmetic-anomaly detection? | **Yes.** Metric 5 (correction B). |
| VAT validation distinguishes arithmetic consistency from tax interpretation; uses configured expected rates; no legal VAT claim? | **Yes.** Metric 4, §5. |
| Ambiguous outcomes scored distinctly from extraction errors (AMBIGUOUS / NOT EXTRACTED; no invented answer)? | **Yes.** Metric 2, ground-truth spec §4.4 (correction D). |
| Acceptance criteria separated into five categories? | **Yes.** §3. |
| Thresholds fixed before execution (no post-hoc adjustment)? | **Yes.** §4. |
| No claim the pilot has been executed or the service validated? | **Yes.** |

**Status:** DESIGN COMPLETE — awaiting Managing Director independent review. **Not MD-accepted.** No execution authorized.
