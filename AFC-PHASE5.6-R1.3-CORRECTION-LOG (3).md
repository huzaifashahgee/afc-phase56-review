# AFC Phase 5.6 — R1.3 Correction Log

**Project:** AFC — Phase 5.6 Synthetic Pilot Design
**Revision:** R1.3 — Final Targeted Correction Round
**Authority:** ChatGPT — Managing Director (independent audit); Owner (final authority); Arena (executor)
**Date:** 2026-12-06
**Mode:** **DOCUMENTATION CORRECTIONS ONLY.** No invoices generated, no pilot executed, no code written, no installs, no Drive/GitHub changes, no baseline changes. **Execution authorization: NOT GRANTED.**

**Baseline:** Phase 5.6 R1.2 (all six R1.2 deliverables preserved unchanged).
**Scope preserved:** service hypothesis, commercial scope, frozen Phase 5.5 R3.1 financial assumptions, Phase 4 baseline, 50-invoice dataset, group totals.

This log identifies each R12-01 through R12-07 finding, the original defect, the exact correction, the documents/sections changed, and how it was verified. Historical C-01 through C-07 corrections are preserved at the end.

---

## R12-01 — Ambiguous ground truth (CRITICAL) — CLOSED

**Original defect:** Dataset §4.2 stated that rendering invoices from ground truth "removes source-document ambiguity so the ground truth is unambiguous." This contradicted Group D, §4.4, and the ambiguity-handling procedure, which deliberately preserve genuinely ambiguous source information. Risk Plan Risk 9 stated "Ground truth defines single correct resolution for ambiguous cases" — incorrect.

**Exact correction:**
- **Dataset §4.2 rewritten** to distinguish **ordinary determinate fields** (ground truth defines the correct value; the PDF is rendered to represent that value; the second reviewer verifies the rendered PDF matches the ground truth) from **deliberately ambiguous fields** (ground truth explicitly records the field as `AMBIGUOUS`/`NOT_EXTRACTED` per the scoring rules; the PDF must genuinely preserve the intended ambiguity; the author must not create an artificial definitive answer; the second reviewer independently verifies that no single correct value can be established from the source document; the reviewer records the reason and outcome). *(Dataset §4.2)*
- **Risk Plan Risk 9 corrected** to require **preservation and independent verification of genuine ambiguity**, NOT a single correct resolution. *(Execution plan §4, Risk 9)*
- **Pilot design §3.6 ambiguity row** strengthened to reference the second-reviewer verification of genuine ambiguity. *(Pilot design §3.6)*
- **Acceptance criteria** confirm correct ambiguity handling is scored separately from ordinary extraction accuracy (Metric 2). *(Acceptance criteria Metric 2)*
- The independent-review requirement is **not weakened** — it is extended to verify genuine ambiguity.

**Verification:** Read Dataset §4.2 (ordinary vs. deliberately ambiguous fields, second-reviewer verification of no-single-correct-value); Risk 9 (preservation + independent verification); Pilot design §3.6; Acceptance criteria Metric 2. Grep confirmed "single correct resolution" removed from Risk 9; §4.2 no longer claims rendering removes ambiguity.

---

## R12-02 — Due-date classification (HIGH) — CLOSED

**Original defect:** `due_date` is Optional in the authoritative field table, but Dataset Group E described missing required fields using "TRN, invoice number, due date, etc.," and the Pilot Design described `due_date` as a missing-field test target while stating its absence is not an extraction failure — mixing the concepts of missing-field test target, authoritative classification, and actual missing-Required-field detection opportunity.

**Exact correction:**
- **Dataset Group E** reworded to explicitly identify **genuinely missing Required fields** (e.g., `vendor_trn`, `invoice_number`); an absent Optional `due_date` may be a separate optional-absence handling test but is **not** a missing-Required-field detection event. *(Dataset §2, Group E)*
- **Dataset defect-targeted counts** clarified the three-way distinction: (1) missing-field test target, (2) authoritative classification, (3) actual missing-Required-field detection opportunity. *(Dataset §2)*
- **Pilot design §3.1** "Missing-field test designation" paragraph rewritten to state: `vendor_trn`/`invoice_number` are Required; `due_date`/`payment_terms` are Optional; optional absence does not inflate missing-Required-field detection metrics. *(Pilot design §3.1)*
- **Acceptance criteria Metric 3** clarified as missing-**Required**-field detection; Optional absence (`OPTIONAL_ABSENT`) excluded and does not inflate the metric. *(Acceptance criteria Metric 3)*
- **50-invoice dataset size and group totals unchanged.**

**Verification:** Read Dataset §2 Group E and defect-targeted counts; Pilot design §3.1; Acceptance criteria Metric 3. Grep confirmed Group E no longer lists `due_date` among required missing fields; the Required/Optional distinction is explicit.

---

## R12-03 — Effective sample size and statistical methodology (HIGH) — CLOSED

**Original defect:** Acceptance Criteria Metric 2 stated the field-level effective sample size is "bounded above by the number of clusters (50 documents)" but also "approaches the field-observation count when within-document errors are largely independent" — contradictory statements.

**Exact correction:**
- **Metric 2 known-limitations rewritten** to maintain: 50 independent document clusters for document-level inference; field observations nested within documents; fields not automatically independent; **do not assume field-level ESS equals 50**; **do not assume field-level ESS equals the total field-observation count**; **do not claim 50 is a universal mathematical upper bound** for field-level ESS. *(Acceptance criteria Metric 2)*
- **§2 statistical methodology rewritten**: removed the incorrect "lies between these bounds" claim; ESS estimated only via a defensible cluster-aware method with assumptions stated; **no effective sample size invented**; descriptive results reported without unsupported CIs where data does not support a defensible estimate. *(Acceptance criteria §2)*
- **Mandatory seven-item reporting retained**: raw field-level accuracy, per-document field accuracy, document-level accuracy, document-level error counts, missing-field detection results, arithmetic anomaly detection results, duplicate-detection results. *(Acceptance criteria §2)*
- **Rule-of-three retained** for zero document-level errors across the 50 independent documents only (3 ÷ 50 ≈ 6%), with limitations; **not** applied to the ~750 field observations. *(Acceptance criteria §2)*
- **Dataset §4.5** aligned (50 documents are independent units; ~750 field observations not treated as independent samples). *(Dataset §4.5)*

**Verification:** Read Acceptance criteria Metric 2 and §2; Dataset §4.5. Grep confirmed the contradictory "bounded above by 50" and "approaches the field-observation count" claims removed; the seven-item reporting list present; rule-of-three confined to document level.

---

## R12-04 — Duplicate-detection negative-pair denominator (HIGH) — CLOSED

**Original defect:** The five genuine duplicate relationships were defined correctly, but the complete negative-pair population used for FP and TN was not fully specified.

**Exact correction:**
- **Metric 8 rewritten** to define the evaluation universe as **all unordered pairs of distinct invoices in the 50-invoice dataset**: 50 × 49 ÷ 2 = **1,225 candidate invoice pairs**. The ground truth partitions this into **5 genuine duplicate pairs** and **1,220 non-duplicate pairs**. *(Acceptance criteria Metric 8)*
- **TP/FN/FP/TN** assigned per candidate pair: TP = genuine duplicate pair correctly identified; FN = genuine duplicate pair not identified; FP = non-duplicate pair incorrectly flagged; TN = non-duplicate pair correctly left unflagged. *(Acceptance criteria Metric 8)*
- **Formulas:** Recall = TP ÷ (TP + FN); Precision = TP ÷ (TP + FP); FPR = FP ÷ (FP + TN). *(Acceptance criteria Metric 8)*
- **Assumption enforced:** the synthetic corpus contains no additional duplicate relationships beyond the five; the dataset ground truth enforces this (only Group F invoices share an `invoice_number`). *(Acceptance criteria Metric 8; Dataset §2, §4.3)*
- The two pairs and one triple continue to contribute five genuine duplicate relationships; the full 1,225-pair universe makes all four counts independently reproducible.
- **Existing 100% recall and 100% precision thresholds retained.**

**Verification:** Mathematically verified 50 × 49 ÷ 2 = 1,225; 1,225 − 5 = 1,220. Read Metric 8; confirmed the 1,225-pair universe, the 5/1,220 split, and all four count definitions. Dataset §2 and §4.3 reference the full universe.

---

## R12-05 — Missing-field test classification (MEDIUM) — CLOSED

**Original defect:** The correction log and consistency matrix described four field classifications including "Missing-field-test," which is not a mutually exclusive field classification — it describes the purpose of a test case.

**Exact correction:**
- **Authoritative classifications reduced to three:** Required, Optional, Conditional. *(Pilot design §3.1; Dataset §4.3; Acceptance criteria §1 intro; Execution plan B1)*
- **"Missing-field-test" reclassified as a test designation** carried as a feature tag and the boolean `missing_field_test_target`. It **does not replace or modify** a field's authoritative classification. *(Pilot design §3.1; Dataset §4.3 schema + notes)*
- The distinction (test designation vs. authoritative classification) is clarified throughout. *(All four documents)*
- **Field names and applicability conditions unchanged.**

**Verification:** Read Pilot design §3.1; Dataset §4.3; Acceptance criteria §1 intro. Grep confirmed "missing-field-test" no longer appears as a classification; `missing_field_test_target` boolean present; classifications limited to Required/Optional/Conditional.

---

## R12-06 — Optional-field ground-truth representation (MEDIUM) — CLOSED

**Original defect:** The documents correctly stated that an absent Optional field is not `MISSING`, but the ground-truth schema did not clearly specify an explicit machine-readable representation for optional fields absent from the source.

**Exact correction:**
- **New state `OPTIONAL_ABSENT` defined** for Optional fields absent from the source, represented as **`value: null`** with **`state: OPTIONAL_ABSENT`**. *(Pilot design §3.1 states; Dataset §4.3 schema + notes; Acceptance criteria §1 intro)*
- **State enumeration updated everywhere:** `PRESENT` / `MISSING` / `OPTIONAL_ABSENT` / `AMBIGUOUS` / `NOT_APPLICABLE` / `NOT_EXTRACTED`. *(Pilot design §3.1; Dataset §4.3; Acceptance criteria §1 intro)*
- **Rules stated:** Optional absence is not `MISSING`; not an extraction error; not a missing-Required-field detection opportunity; does not inflate field-level error counts; does not reduce document-level accuracy; the scorer can distinguish optional absence from a genuinely missing Required field. *(Pilot design §3.1; Dataset §4.3 notes; Acceptance criteria §1 intro, Metric 1, Metric 3)*
- **`NOT_APPLICABLE` not used for optional absence** — remains reserved for Conditional fields whose applicability condition is not met. *(All four documents)*
- **CSV/Excel treatment:** `OPTIONAL_ABSENT` recorded as the literal token in outputs. *(Pilot design §3.2)*

**Verification:** Read Pilot design §3.1 states and §3.2; Dataset §4.3 schema + notes; Acceptance criteria §1 intro, Metric 1, Metric 3. Grep confirmed `OPTIONAL_ABSENT` present in all required locations; `NOT_APPLICABLE` usage restricted to conditional fields.

---

## R12-07 — CSV export wording (LOW) — CLOSED

**Original defect:** Pilot Design §3.2 initially referred to a singular "a CSV export," while the subsequent specification correctly required two normalized CSV files.

**Exact correction:**
- **Pilot design §3.2 deliverable line** changed to "an Excel workbook (`.xlsx`) containing six sheets, and **two CSV exports** (`.csv`)". *(Pilot design §3.2)*
- **Terminology made consistent everywhere:** **two CSV exports** — `invoices.csv` and `line_items.csv`. *(Pilot design §3.2; Execution plan C4, §5; Acceptance criteria §3.4)*
- The Excel workbook continues to contain the six specified sheets; both CSVs remain consistent with the corresponding Excel data. *(Pilot design §3.2; Acceptance criteria §3.4)*
- **Output schema not redesigned.**

**Verification:** Read Pilot design §3.2; Execution plan C4/§5; Acceptance criteria §3.4. Grep confirmed no singular "a CSV export" remaining; "two CSV exports" terminology consistent.

---

## Historical correction history (C-01 through C-07) — preserved

The following corrections from the R1.2 round remain in effect and are preserved unchanged in the R1.3 documents:

- **C-01 — Missing-field/rejection:** unique `document_id`; missing invoice-number/vendor-name does not reject; all 50 in denominators; rejection tests separate. (Pilot design §3.1, §3.4; Dataset §3; Acceptance criteria Metric 1; Execution plan B4, C1)
- **C-02 — Field classification:** authoritative Required/Optional/Conditional table with states. (Pilot design §3.1; Dataset §4.3; Acceptance criteria §1; Execution plan B1, C2)
- **C-03 — Statistical methodology:** 50 documents independent units; clustering; rule-of-three at document level. (Acceptance criteria §2; Dataset §4.5)
- **C-04 — Ambiguous ground truth:** AMBIGUOUS/NOT_EXTRACTED; never invent; scored separately; printed vs calculated preserved. (Dataset §4.4; Pilot design §3.6; Acceptance criteria Metric 2)
- **C-05 — Duplicate detection:** Metric 8; duplicate-relationship unit. (Acceptance criteria Metric 8; Dataset §2, §4.3)
- **C-06 — Arithmetic anomaly:** validation-check opportunity unit; Recall/FPR. (Acceptance criteria Metric 4)
- **C-07 — TRN/CSV:** TRN 15-digit synthetic; two normalized CSVs. (Pilot design §3.1, §3.2; Dataset §4.3)

R12-01 through R12-07 refine and correct the R1.2 package; they do not reverse any C-01 through C-07 correction.

---

## Scope preservation

- 50-invoice dataset unchanged; group counts unchanged (10+6+8+4+5+5+5+4+3 = 50).
- Phase 5.5 R3.1 financial assumptions unchanged.
- Service scope unchanged.
- No pilot executed; no code/application modified; no customer data; no production deployment; no execution authorization granted.
- Phase 4 F-02 Drive backup/restore verification remains an OPEN item.

## Prohibited actions — confirmed not performed

No invoices/PDFs generated, no pilot executed, no production code written/modified, no software installed, no databases modified, no Google Drive access/modification, no real customer data, no customer/third-party contact, no Fiverr gigs, no external commercial actions, no Phase 4 baseline change, no R1.1/R1.2 deletion/overwrite, no GitHub upload, no purchases.

**Status:** R1.3 CORRECTIONS COMPLETE — all seven (R12-01–R12-07) CLOSED. Awaiting Managing Director independent acceptance. **Not MD-accepted.** No execution authorized.
