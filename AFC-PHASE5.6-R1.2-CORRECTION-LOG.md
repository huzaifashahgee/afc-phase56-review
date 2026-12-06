# AFC Phase 5.6 — R1.2 Correction Log

**Project:** AFC — Phase 5.6 Synthetic Pilot Design
**Revision:** R1.2 — Final Consolidated Correction Round
**Authority:** ChatGPT — Managing Director (independent audit); Owner (final authority)
**Date:** 2026-12-06
**Mode:** **DOCUMENTATION CORRECTIONS ONLY.** No invoices generated, no pilot executed, no code written, no installs, no Drive/GitHub changes, no baseline changes. **Execution authorization: NOT GRANTED.**

**Baseline:** Phase 5.6 R1.1 (all four originals preserved unchanged).
**Scope preserved:** service hypothesis, commercial scope, frozen Phase 5.5 R3.1 financial assumptions, Phase 4 baseline.

This log identifies each C-01 through C-07 finding and explains exactly how it was resolved. Each entry cites the relevant section(s) in the affected R1.2 document(s).

---

## C-01 — Missing invoice fields and document rejection

**Finding:** R1.1 contained a conflict between missing-field test cases (Group E invoices with absent fields) and automatic document rejection — §3.4 listed "Missing the invoice-number or vendor-name entirely (cannot be keyed)" as a rejection reason, which would exclude invoices that the dataset deliberately makes missing-field test cases.

**Resolution:**
- Every synthetic invoice receives a unique internal **`document_id`**, assigned at intake and **distinct from** the extracted `invoice_number` (document identity ≠ extracted invoice identifiers). *(Pilot design §3.1, §3.4)*
- A missing `invoice_number` **does not prevent** the invoice from entering the pilot; a missing `vendor_name` **does not automatically exclude** an otherwise eligible invoice. Both are recorded explicitly as `MISSING` and flagged. *(Pilot design §3.1, §3.4)*
- Rejection is defined **only** for genuinely unsupported or unreadable documents (scan, handwritten, non-English, multi-currency, PO, empty/corrupt/unparseable). *(Pilot design §3.4)*
- **All 50 eligible invoices remain in the dataset and in all measurement denominators** regardless of missing fields. *(Pilot design §3.4; Acceptance criteria Metric 1; Execution plan B4, C1)*
- Unsupported-document rejection tests, if retained, are a **separate supplementary test set** outside the 50, not scored in any denominator. *(Pilot design §3.4; Dataset spec §3; Execution plan B4)*
- Metric 1 denominator corrected to **all 50 eligible invoices** (no rejection subtraction). *(Acceptance criteria Metric 1, §3.1)*

---

## C-02 — Required, optional and conditional fields

**Finding:** R1.1 treated all fields as uniformly "Required" (including `due_date` and `payment_terms`) with no authoritative classification, and did not define `NOT_APPLICABLE` or how absent optional fields are scored.

**Resolution:**
- A **single authoritative field-classification table** was created in the pilot design (§3.1) and is used consistently across all four documents. *(Pilot design §3.1; Dataset spec §4.3 schema; Acceptance criteria §1 intro; Execution plan B1/C2)*
- Classifications: **Required**, **Optional**, **Conditional**, and **Missing-field test fields**. *(Pilot design §3.1)*
- **`due_date` and `payment_terms` are Optional** (not universally mandatory); their absence is **not** an extraction failure. *(Pilot design §3.1)*
- **Conditional fields** state their applicability condition: line-item fields apply when the invoice has ≥ 1 line item; `vat_rate`/`vat_amount` apply when the invoice is VAT-bearing. *(Pilot design §3.1)*
- **States defined and scored:** `PRESENT`, `MISSING`, `AMBIGUOUS`, `NOT_APPLICABLE`, `NOT_EXTRACTED` — with scoring rules per classification (optional-absent = no failure; conditional-`NOT_APPLICABLE` = excluded from denominator; required-`MISSING` = detection event). *(Pilot design §3.1; Acceptance criteria Metric 1)*
- Dataset ground-truth schema and acceptance criteria use **identical** field names, classifications and states. *(Dataset spec §4.3; Acceptance criteria §1)*

---

## C-03 — Statistical methodology

**Finding:** R1.1's §2 contained contradictory effective-sample-size statements (the field-level effective sample size was both "bounded by 50" and "estimated, not fixed at 50," creating ambiguity), and the methodology was over-precise for a 50-document feasibility pilot.

**Resolution:**
- §2 rewritten as a **straightforward, conservative methodology** suitable for a 50-document feasibility pilot. *(Acceptance criteria §2)*
- The **50 documents are the independent units** for document-level uncertainty. *(Acceptance criteria §2)*
- **The ~750 field observations are NOT treated as 750 independent samples.** *(Acceptance criteria §2; Dataset spec §4.5)*
- **Field-level effective sample size is NOT assumed to equal 50, nor to equal the total number of fields.** It is reported descriptively with assumptions stated; no over-precise claim. *(Acceptance criteria §2)*
- **No statistically unsupported confidence intervals or precision claims** are reported; unsupported results are reported as descriptive figures with limitations stated. *(Acceptance criteria §2)*
- **Mandatory seven-item reporting** defined: (1) raw field-level accuracy, (2) per-document field accuracy, (3) document-level accuracy, (4) document-level error counts, (5) missing-field detection results, (6) arithmetic anomaly detection results, (7) duplicate detection results. *(Acceptance criteria §2; Execution plan D1)*
- **Rule-of-three** applied at the **document level only** (zero errors in 50 → upper bound ≈ 3 ÷ 50 ≈ 6%), with limitations stated; **not** applied to field-level observations. *(Acceptance criteria §2)*

---

## C-04 — Ambiguous source information and ground truth

**Finding:** R1.1's dataset specification (§4.4) and execution plan (B3) were not fully aligned on how ambiguous invoices are authored, reviewed, stored and scored; the second reviewer's role in confirming genuine ambiguity was not explicit.

**Resolution:**
- The ground-truth specification §4.4 now explains **exactly how an ambiguous invoice is authored, reviewed, stored and scored** in a four-step procedure. *(Dataset spec §4.4)*
- **Ground truth preserves the genuine ambiguity** present in the source invoice (does not resolve it away). *(Dataset spec §4.4)*
- The **second reviewer independently verifies that ambiguous information is genuinely ambiguous** (not resolvable from the source) before the `AMBIGUOUS`/`NOT_EXTRACTED` label is confirmed. *(Dataset spec §4.4 step 2; Execution plan B3)*
- **Never invent a definitive answer**; use `AMBIGUOUS` or `NOT_EXTRACTED` where appropriate. *(Dataset spec §4.4; Pilot design §3.6)*
- **Correct ambiguity handling is scored separately from extraction errors** (extraction error vs. correctly-handled ambiguity vs. forbidden invented resolution). *(Dataset spec §4.4; Acceptance criteria Metric 2)*
- **Printed source values are preserved separately from independent calculations** and **never overwritten** with the calculated amount in the source-value record. *(Dataset spec §3, §4.3, §4.4; Pilot design §3.6; Acceptance criteria Metric 4)*

---

## C-05 — Duplicate detection acceptance metric

**Finding:** R1.1 had no explicit duplicate-detection acceptance metric, even though the dataset includes five invoices in duplicate relationships (Group F).

**Resolution:**
- A new **Metric 8 — Duplicate detection** was added to the acceptance criteria. *(Acceptance criteria §1 Metric 8, §3.2)*
- **Measurement unit:** the **duplicate relationship** (unordered invoice pair sharing an `invoice_number`), **not** individual extracted fields. *(Acceptance criteria Metric 8)*
- **TP, FP, FN, TN** defined per duplicate relationship. *(Acceptance criteria Metric 8)*
- **Duplicate-detection Recall = TP ÷ (TP + FN)** and **Precision = TP ÷ (TP + FP)** defined. *(Acceptance criteria Metric 8)*
- **Triple-duplicate counting explained:** the Group F triple (3 invoices) contributes C(3,2) = **3** duplicate pairs; the two pairs contribute 1 each; **denominator = 5 genuine duplicate pairs** (unambiguous). *(Dataset spec §2; Acceptance criteria Metric 8)*
- **Acceptance threshold set before execution:** Recall = 100%, Precision = 100%; **not altered after results.** *(Acceptance criteria Metric 8, §4)*
- Ground-truth schema records `duplicate_relationships` (each entry is one unordered duplicate pair). *(Dataset spec §4.3)*

---

## C-06 — Arithmetic anomaly measurement

**Finding:** R1.1's Metric 4 mixed invoice counts and field counts in the denominator and did not define the measurement unit precisely.

**Resolution:**
- **Measurement unit:** the **individual validation-check opportunity** — one application of one arithmetic check (V5–V8) to one applicable value on one invoice. *(Acceptance criteria Metric 4)*
- **TP/FP/FN/TN assignment** defined per validation-check opportunity. *(Acceptance criteria Metric 4)*
- **Recall = TP ÷ (TP + FN)** and **False Positive Rate = FP ÷ (FP + TN)**. *(Acceptance criteria Metric 4)*
- **No mixing** of invoice counts, field counts and validation-check counts in one denominator. *(Acceptance criteria Metric 4)*
- **Aggregation** defined: summed across all validation-check opportunities across all 50 invoices; also per check type and per scenario. *(Acceptance criteria Metric 4)*
- **Four value sets preserved distinctly:** printed invoice arithmetic, independently recalculated arithmetic, expected synthetic anomaly flags, system-detected anomalies. *(Acceptance criteria Metric 4; Dataset spec §3, §4.3)*
- Acceptance threshold: **Recall = 100%; FPR ≤ 2%**. *(Acceptance criteria Metric 4, §3.2)*

---

## C-07 — Specification clarifications

**Finding:** R1.1's TRN description and CSV export specification were imprecise.

**Resolution:**
- **TRN** described as a **synthetic 15-digit format** check only. **No claim** of legal validity, actual registration verification, or UAE tax compliance. *(Pilot design §3.1, V4; Dataset spec §4.3; Acceptance criteria §1 intro/Metric 4)*
- **CSV exports** replaced with **two separate normalized CSV files**:
  1. **`invoices.csv`** — one row per invoice (defined columns).
  2. **`line_items.csv`** — one row per invoice line item, linked through `document_id`.
  *(Pilot design §3.2)*
- **Columns, relationships and treatment of missing/ambiguous values** defined; `MISSING`/`AMBIGUOUS`/`NOT_APPLICABLE` recorded as literal tokens consistently across Excel and both CSVs. *(Pilot design §3.2)*
- **Excel workbook and CSV exports must contain consistent information** — enforced in the execution plan (C4) and delivery-quality criterion. *(Pilot design §3.2; Execution plan C4; Acceptance criteria §3.4)*

---

## Commercial model preservation

The frozen Phase 5.5 R3.1 commercial assumptions are unchanged (service scope, pricing, platform fees, withdrawal, labour-rate, batch-size). The pilot measures **human active labour separately** from automated processing time and total elapsed delivery time; **only human active labour enters notional labour cost**; **no double-counting**. Economics are reported against the frozen assumptions; if economics fail, the failure is reported honestly — prices/assumptions are **not** changed retrospectively. *(Pilot design §5; Acceptance criteria §3.5; Execution plan D2, D3)*

## Environment and execution boundaries

Environment history preserved accurately: owner's WSL2 environment established in Phase 4; model files retrieved and verified in Phase 4; **Arena's access to the owner's environment NOT established**; Arena's environment is **not** assumed to be the owner's; actual execution requires a **separate preflight and explicit owner authorization**. The **Phase 4 F-02 Drive backup/restore verification remains recorded as an OPEN item** — not falsely marked complete. *(Pilot design §6; Execution plan A1, §2, §7)*

## Prohibited actions — confirmed not performed

No invoices generated, no pilot executed, no production code written/modified, no software installed, no databases modified, no Google Drive access/modification, no real customer data, no customer/third-party contact, no Fiverr gigs, no external commercial actions, no Phase 4 baseline change, no R1.1 deletion/overwrite, no GitHub upload, no purchases. *(All four documents' self-audits.)*

**Status:** R1.2 CORRECTIONS COMPLETE — awaiting Managing Director independent acceptance. **Not MD-accepted.** No execution authorized.
