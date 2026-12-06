# AFC Phase 5.6 — R1.2 Cross-Document Consistency Matrix

**Project:** AFC — Phase 5.6 Synthetic Pilot Design
**Revision:** R1.2 — Final Consolidated Correction Round
**Date:** 2026-12-06
**Purpose:** Demonstrate that the four R1.2 documents agree on every required topic. Each row identifies the topic, the agreed position, and the relevant section in each affected document. **No document introduces a conflicting definition or threshold.**

**Documents referenced:**
- **D1** = `AFC-PHASE5.6-SYNTHETIC-PILOT-DESIGN-R1.2.md`
- **D2** = `AFC-PHASE5.6-DATASET-AND-GROUND-TRUTH-SPECIFICATION-R1.2.md`
- **D3** = `AFC-PHASE5.6-PILOT-ACCEPTANCE-CRITERIA-R1.2.md`
- **D4** = `AFC-PHASE5.6-RISK-AND-EXECUTION-PLAN-R1.2.md`

---

| # | Topic | Agreed position | D1 | D2 | D3 | D4 |
|---|---|---|---|---|---|---|
| 1 | **50-invoice dataset** | 50 fictional invoices, all eligible, all in scope and denominators. | §1, §3.4 | §1, §2 | Metric 1 | B4, C1 |
| 2 | **Field names & classifications** | Single authoritative table: Required / Optional / Conditional / Missing-field-test; identical field names everywhere. | §3.1 | §4.3 | §1 intro | B1, C2 |
| 3 | **Missing/ambiguous/not-applicable states** | `PRESENT`, `MISSING`, `AMBIGUOUS`, `NOT_APPLICABLE`, `NOT_EXTRACTED`; identical representation and scoring. | §3.1, §3.6 | §4.3, §4.4 | Metric 1, Metric 2 | B1, B3 |
| 4 | **Document eligibility & rejection** | Rejection only for genuinely unsupported/unreadable docs; missing invoice-number/vendor-name does NOT reject; rejection tests = separate supplementary set. | §3.4 | §3 | Metric 1, §3.1 | B4, C1 |
| 5 | **`document_id` vs `invoice_number`** | `document_id` is unique internal identity, distinct from extracted `invoice_number`. | §3.1, §3.4 | §4.3 | Metric 1 | C1 |
| 6 | **Ground-truth procedure** | Authored before extraction; second reviewer verifies; stored separate from extraction; scorer compares. | §3.6 | §4.1, §4.2 | Metric 2 | B1–B4 |
| 7 | **Ambiguity handling** | Preserve genuine ambiguity; second reviewer confirms; `AMBIGUOUS`/`NOT_EXTRACTED`; never invent; scored separately from extraction errors. | §3.6 | §4.4 | Metric 2 | B1, B3 |
| 8 | **Printed vs calculated arithmetic** | Printed values = source truth (preserved even if incorrect); calculated = reference; never overwrite printed with calculated. | §3.6 | §3, §4.3, §4.4 | Metric 4 | (evidence §5) |
| 9 | **Duplicate detection** | Metric 8; unit = duplicate relationship (pair); TP/FP/FN/TN; Recall & Precision; triple = 3 pairs; denominator = 5; threshold Recall=100%, Precision=100%. | §3.6 (V9) | §2, §4.3 | Metric 8, §3.2 | C5, D1 |
| 10 | **Arithmetic anomaly measurement** | Unit = validation-check opportunity; Recall = TP/(TP+FN); FPR = FP/(FP+TN); no mixed denominators; four value sets preserved. | §3.5 (V5–V8) | §3, §4.3 | Metric 4, §3.2 | C5, D1 |
| 11 | **Statistical methodology** | 50 documents = independent units; ~750 fields NOT 750 independent samples; ESS not assumed = 50 nor = field count; no unsupported CIs; rule-of-three at document level only; mandatory 7-item reporting. | (referenced) | §4.5 | §2 | D1 |
| 12 | **Acceptance thresholds** | Fixed before execution; not altered after results. Doc-level ≥95%; field-level ≥99%; missing-field 100%; arith Recall 100%/FPR ≤2%; duplicate Recall/Precision 100%; coverage 100%; post-review 0% critical/≤1%. | §3.5 | (dataset supports) | §1, §3, §4 | (pre-registered) |
| 13 | **Labour measurement** | Three separate measurements: human active labour / automated processing time / total elapsed; only human labour enters cost; no double-counting. | §5 | (supports) | §3.5 | C1, D2, §5 |
| 14 | **Commercial assumptions** | Frozen Phase 5.5 R3.1; unchanged; failures reported honestly, not re-thresholded. | §5.3 | (supports) | §3.5 | D3 |
| 15 | **TRN** | Synthetic 15-digit format check only; no legal validity/registration/compliance claim. | §3.1, V4 | §4.3 | §1 intro, Metric 4 | (pre-req) |
| 16 | **CSV exports** | Two normalized CSVs: `invoices.csv` (one row/invoice) and `line_items.csv` (one row/line, linked by `document_id`); consistent with Excel. | §3.2 | (supports) | §3.4 | C4, §5 |
| 17 | **Execution boundaries** | DESIGN ONLY; preflight + owner authorization required; no execution authorized. | §6 | §6 | §4 | §1, §6 |
| 18 | **Evidence requirements** | Raw evidence retained for every step; no fabrication. | §3.6 | §4.2 | §3.4 | §5 |
| 19 | **Stop conditions** | STOP if environment/prereq/authorization not met; no workaround. | §6 | §6 | §4 | §6 |
| 20 | **Environment history** | Owner WSL2 + model files established in Phase 4; Arena access NOT established; Arena ≠ owner env; preflight required. | §6 | §6 | (supports) | A1, §2, §7 |
| 21 | **Phase 4 F-02** | Drive backup/restore verification remains an OPEN item, not marked complete. | (not applicable) | (not applicable) | (not applicable) | §2, §7 |

---

## Consistency result

**All 21 topics are consistent across the four R1.2 documents.** No conflicting definition, field name, state, threshold, denominator, or procedure was introduced by any document. Where a topic is not directly owned by a document, the document is marked "(supports)" or "(referenced)" and is consistent with the authoritative treatment in the owning document.

**Cross-checks performed (per the final self-audit):**
- Field names and classifications identical in D1 §3.1 and D2 §4.3. ✅
- States (`PRESENT`/`MISSING`/`AMBIGUOUS`/`NOT_APPLICABLE`/`NOT_EXTRACTED`) identical across D1, D2, D3. ✅
- Rejection rules (C-01) consistent in D1 §3.4, D2 §3, D3 Metric 1/§3.1, D4 B4/C1. ✅
- Duplicate-detection unit and threshold (C-05) consistent in D2 §2, D3 Metric 8. ✅
- Arithmetic-anomaly unit and formulas (C-06) consistent in D3 Metric 4, D1 V5–V8, D2 §3. ✅
- Statistical methodology (C-03) consistent in D3 §2, D2 §4.5, D4 D1. ✅
- CSV schemas (C-07) consistent in D1 §3.2, D3 §3.4, D4 C4. ✅
- Labour-time three-way measurement consistent in D1 §5, D3 §3.5, D4 C1/D2. ✅
- Commercial assumptions frozen (R3.1) consistent in D1 §5.3, D3 §3.5, D4 D3. ✅
- Environment history and F-02 open item consistent in D1 §6, D4 A1/§2/§7. ✅

**Status:** CONSISTENCY VERIFIED — awaiting Managing Director independent acceptance. **Not MD-accepted.** No execution authorized.
