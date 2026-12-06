# AFC Phase 5.6 — R1.3 Cross-Document Consistency Matrix

**Project:** AFC — Phase 5.6 Synthetic Pilot Design
**Revision:** R1.3 — Final Targeted Correction Round
**Date:** 2026-12-06
**Purpose:** Demonstrate that the four R1.3 principal documents agree on every required topic, with actual section references inspected in each document. Each row records the agreed position and the relevant section in each affected document. **No document introduces a conflicting definition or threshold.**

**Documents referenced:**
- **D1** = `AFC-PHASE5.6-SYNTHETIC-PILOT-DESIGN-R1.3.md`
- **D2** = `AFC-PHASE5.6-DATASET-AND-GROUND-TRUTH-SPECIFICATION-R1.3.md`
- **D3** = `AFC-PHASE5.6-PILOT-ACCEPTANCE-CRITERIA-R1.3.md`
- **D4** = `AFC-PHASE5.6-RISK-AND-EXECUTION-PLAN-R1.3.md`

---

| # | Topic | Agreed position | D1 | D2 | D3 | D4 |
|---|---|---|---|---|---|---|
| 1 | **Dataset size and eligibility** | 50 fictional invoices, all eligible, all in scope and denominators. | §1, §3.4 | §1, §2 | Metric 1 | B4, C1 |
| 2 | **Document identity vs. invoice number** | `document_id` is unique internal identity, distinct from `invoice_number`. | §3.1, §3.4 | §4.3 | Metric 1 | C1 |
| 3 | **Required / Optional / Conditional classifications** | Only three authoritative classifications (R12-05); "missing-field-test" is a test designation. | §3.1 | §4.3 | §1 intro | B1, C2 |
| 4 | **Field states & optional-field absence** | States: PRESENT/MISSING/OPTIONAL_ABSENT/AMBIGUOUS/NOT_APPLICABLE/NOT_EXTRACTED; `OPTIONAL_ABSENT` = value:null for absent Optional (R12-06). | §3.1, §3.2 | §4.3 + notes | §1 intro, Metric 1, Metric 3 | B1, C4 |
| 5 | **Missing-field test designation** | Test designation (`missing_field_test_target`) ≠ classification; distinguishes test target / classification / detection opportunity (R12-02, R12-05). | §3.1 | §2 Group E, §4.3 | Metric 3 | B1, C2 |
| 6 | **Group E defect definition** | Group E = genuinely missing Required fields; absent Optional `due_date` is a separate optional-absence test, not a missing-Required-field event (R12-02). | §3.1 | §2 Group E, defect counts | Metric 3 | B1, C2 |
| 7 | **Ambiguous ground-truth authoring & second review** | §4.2 distinguishes ordinary determinate vs. deliberately ambiguous fields; second reviewer verifies no single correct value is determinable; never invent (R12-01). | §3.6 | §4.2, §4.4 | Metric 2 | B1, B3, Risk 9 |
| 8 | **Printed vs. independently calculated arithmetic** | Printed = source truth (preserved); calculated = reference; never overwrite. | §3.6 | §3, §4.3, §4.4 | Metric 4 | (evidence §5) |
| 9 | **Duplicate relationship definition** | Unit = unordered invoice pair sharing `invoice_number`; 2 pairs + 1 triple = 5 genuine duplicate pairs. | §3.6 (V9) | §2, §4.3 | Metric 8 | C5, D1 |
| 10 | **Duplicate candidate-pair universe & denominators** | Universe = all 1,225 unordered invoice pairs (50×49÷2); 5 genuine + 1,220 non-duplicate (R12-04). | (supports) | §2, §4.3 | Metric 8 | C5, D1 |
| 11 | **Arithmetic anomaly measurement units & formulas** | Unit = validation-check opportunity; Recall = TP/(TP+FN); FPR = FP/(FP+TN); no mixed denominators. | §3.5 (V5–V8) | §3, §4.3 | Metric 4 | C5, D1 |
| 12 | **Statistical methodology & uncertainty limitations** | 50 document clusters; fields nested, not independent; ESS not assumed = 50 nor = field count; 50 not a universal upper bound; no invented ESS; no unsupported CIs; rule-of-three at document level only (R12-03). | (referenced) | §4.5 | §2, Metric 2 | D1 |
| 13 | **All eight quality metrics** | Metrics 1–8 defined (incl. Metric 8 duplicate detection). | §3.5 | (supports) | §1 (Metrics 1–8) | C5, D1 |
| 14 | **Acceptance thresholds** | Fixed before execution; not altered after results. Doc ≥95%; field ≥99%; missing-Required 100%; arith Recall 100%/FPR ≤2%; duplicate Recall/Precision 100%; coverage 100%; post-review 0% critical/≤1%. | §3.5 | (supports) | §1, §3, §4 | (pre-registered) |
| 15 | **Labour-time measurements** | Three separate: human active labour / automated processing time / total elapsed; only human labour enters cost; no double-counting. | §5 | (supports) | §3.5 | C1, D2, §5 |
| 16 | **Frozen Phase 5.5 R3.1 financial assumptions** | Unchanged; failures reported honestly, not re-thresholded. | §5.3 | (supports) | §3.5 | D3 |
| 17 | **WSL2 vs. Arena environment boundaries** | Owner WSL2 + model files established in Phase 4; Arena access NOT established; Arena ≠ owner env; preflight required. | §6 | §6 | (supports) | A1, §2, §7 |
| 18 | **Licensing prerequisites** | PDF library licensing decision + pinned versions required before build. | §6 | §6 | (supports) | §2, §3 |
| 19 | **Phase 4 F-02 Drive backup/restore status** | Remains an OPEN item, not marked complete. | (n/a) | (n/a) | (n/a) | §2, §7 |
| 20 | **Evidence-retention requirements** | Raw evidence retained for every step; no fabrication. | §3.6 | §4.2 | §3.4 | §5 |
| 21 | **Execution authorization boundaries** | DESIGN ONLY; preflight + owner authorization required; no execution authorized. | §6 | §6 | §4 | §1, §6 |

---

## Consistency audit method and results

Each topic above was checked by **inspecting the actual source sections** in the relevant R1.3 documents (not merely asserting agreement). Specific spot-checks performed:

- **Topic 3 (classifications):** D1 §3.1 lists only Required/Optional/Conditional; "missing-field-test" is a test designation. D2 §4.3 schema uses `classification: required/optional/conditional` + `missing_field_test_target` boolean. D3 §1 intro states the three classifications only. D4 B1 references the same. ✅ Consistent.
- **Topic 4 (states):** `OPTIONAL_ABSENT` appears in D1 §3.1 states and §3.2 CSV treatment; D2 §4.3 schema and notes; D3 §1 intro, Metric 1, Metric 3. `NOT_APPLICABLE` restricted to conditional fields everywhere. ✅ Consistent.
- **Topic 5/6 (test designation & Group E):** D1 §3.1 "Missing-field test designation" paragraph; D2 §2 Group E (genuinely missing Required fields); D3 Metric 3 (missing-Required-field detection only). ✅ Consistent.
- **Topic 7 (ambiguity):** D2 §4.2 (ordinary vs. deliberately ambiguous, second-reviewer verification); D1 §3.6 (second reviewer verifies genuine ambiguity); D4 Risk 9 (preservation + independent verification, no single resolution); D3 Metric 2 (scored separately). ✅ Consistent. No "single correct resolution" claim remains in Risk 9.
- **Topic 10 (duplicate universe):** D3 Metric 8 (1,225 pairs; 5 genuine + 1,220 non-duplicate); D2 §2 (references the full universe); D4 C5/D1 (eight metrics over the universe). ✅ Consistent.
- **Topic 12 (statistics):** D3 §2 and Metric 2 (ESS not assumed = 50 nor = field count; 50 not a universal upper bound; no invented ESS; rule-of-three at document level only); D2 §4.5 (50 documents independent units; ~750 not independent). ✅ Consistent. The contradictory R1.2 statements are removed.
- **Topic 14 (thresholds):** D3 §1/§3/§4 (all thresholds, pre-registered); no threshold differs between documents. ✅ Consistent.
- **Topic 16 (commercial):** D1 §5.3, D3 §3.5, D4 D3 all reference the frozen R3.1 assumptions unchanged. ✅ Consistent.
- **Topic 17/19 (environment & F-02):** D1 §6, D4 A1/§2/§7 (Phase 4 history; F-02 open). ✅ Consistent.

**Result: All 21 topics are consistent across the four R1.3 documents. No contradiction remains.** Where a topic is not directly owned by a document, the document is marked "(supports)" or "(referenced)" and is consistent with the authoritative treatment in the owning document.

**Status:** CONSISTENCY VERIFIED — awaiting Managing Director independent acceptance. **Not MD-accepted.** No execution authorized.
