# AFC Phase 5.6 — Synthetic Pilot Design

**Project:** AFC (AI Freelance Corporation) — Phase 5: Operational Readiness & Commercial Preparation
**Sub-phase:** 5.6 — Synthetic Pilot Design
**Role:** Research and technical-design executor
**Managing Director:** ChatGPT (independent acceptance authority)
**Final authority:** Company Owner
**Date:** 2026-12-06
**Mode:** **DESIGN ONLY.** This is a design document. **No invoices have been generated or executed. No application code has been written. Nothing has been deployed or tested.**

**Revision:** R1.3 — final targeted correction round (R12-01 ambiguous ground truth, R12-02 due-date classification, R12-05 field classification vs. test designation, R12-06 optional-field absence representation, R12-07 CSV wording). The original R1.2 (`AFC-PHASE5.6-SYNTHETIC-PILOT-DESIGN-R1.2.md`) is preserved unchanged.

**Scope basis:** Builds on the Phase 5.5 R3.1 deliverables (synthetic-pilot methodology §10, financial model §6, quality metrics §10.3). The financial labour-time assumptions being measured against are those in `AFC-PHASE5.5-REVISED-COMMERCIAL-STRATEGY-REPORT-R3.1.md` §6.

**Evidence principle:** All external facts carry sources (see the Phase 5.5 R3.1 source register). Design decisions are labelled **DESIGN CHOICE**, **ASSUMPTION**, **VERIFIED FACT**, or **UNRESOLVED**. **No real customer data is used. All documents and information are fictional.**

---

## 1. Objective and Hypothesis

**Objective:** Design a small, measurable synthetic pilot to establish whether the proposed **Verified Invoice Data Extraction** workflow is **technically and economically viable** before production development.

**Hypothesis:** A deterministic extraction pipeline (pdfplumber/Camelot) + a small local LLM for field mapping + deterministic validation + **100% human verification** can deliver correct, verified structured data from English-language, digitally-generated, AED-denominated invoice PDFs, at a measured cost that supports positive contribution at batch volume — **to be confirmed by the pilot, not assumed.**

**What the pilot will and will not establish:**
- **Will establish:** feasibility of the workflow on a controlled synthetic corpus; measured labour times; measured accuracy of extraction, validation, and human verification; the gap between automated and final accuracy.
- **Will NOT establish:** real-world UAE invoice accuracy; customer demand; willingness to pay; production readiness; tax/legal correctness.

---

## 2. Service Scope (Retained)

**Service: Verified Invoice Data Extraction.**

**Supported (in scope for the pilot):**
- English-language invoices.
- Digitally generated PDFs with an embedded text layer.
- AED currency.
- Structured Excel/CSV output.
- Deterministic validation.
- 100% human verification of every delivered field.

**Excluded (out of scope for the pilot):**
- Handwritten invoices.
- Scanned/image-only PDFs.
- Multiple currencies (AED only).
- Purchase orders.
- ERP integrations.
- Tax advice / tax-eligibility determinations.
- Accounting guarantees / guaranteed 100% accuracy.

---

## 3. Pilot Specification

### 3.1 Exact fields and authoritative field classification (C-02, R12-05, R12-06)

The following is the **single authoritative field-classification table** used consistently across all four Phase 5.6 R1.3 documents (pilot design, dataset/ground truth, acceptance criteria, execution plan). Field names, classifications and states are identical everywhere.

**Authoritative field classifications (R12-05):** the **only** classifications are **Required**, **Optional**, and **Conditional**. "Missing-field-test" is **not** a field classification — it is a **test designation** (carried as a feature tag / `missing_field_test_target` boolean) that marks a field as a test target without changing its classification.

**States applied to every field (R12-06):**
- **`PRESENT`** — the field value is present and determinate in the source.
- **`MISSING`** — a **Required or applicable Conditional** field that should be present is absent from the source. Recorded explicitly as `MISSING` and flagged.
- **`OPTIONAL_ABSENT`** (R12-06) — an **Optional** field absent from the source. Recorded as `value: null` with `state: OPTIONAL_ABSENT`. **Not** `MISSING`, **not** an extraction error, **not** a missing-Required-field detection opportunity. **`NOT_APPLICABLE` is NOT used for optional absence** — it remains reserved for Conditional fields whose applicability condition is not met.
- **`AMBIGUOUS`** — the source is genuinely ambiguous; no single determinate value can be established from the source. Recorded as `AMBIGUOUS`; never resolved by inventing a value.
- **`NOT_APPLICABLE`** — a **Conditional** field whose applicability condition is not met. Excluded from the accuracy denominator for that field.
- **`NOT_EXTRACTED`** — used where the scoring rules require no committed value for an ambiguous field.

**Scoring by classification:**
- **Required field** `PRESENT` + correct → success; `PRESENT` + incorrect → extraction error; `MISSING` → missing-field detection event (counted in detection metrics, not as an extraction error).
- **Optional field** `OPTIONAL_ABSENT` → **not** an extraction failure (excluded from error counts and from missing-Required-field detection); `PRESENT` + correct → success.
- **Conditional field** `NOT_APPLICABLE` → excluded from the accuracy denominator; applicable (`PRESENT`) + correct → success; `MISSING` when applicable → missing-field detection event.
- **`AMBIGUOUS`** correctly handled (no invented value) → ambiguity-handling success (scored separately from extraction errors).

**Authoritative field-classification table:**

| Field | Classification | Applicability condition (for conditional fields) | Notes |
|---|---|---|---|
| `vendor_name` | Required | always applicable | Legal/trading name as printed. **Absence does NOT reject the invoice** (C-01). |
| `vendor_address` | Required | always applicable | Multi-line address as printed. |
| `vendor_trn` | Required | always applicable | Synthetic 15-digit TRN format check only (C-07). No legal validity/registration/compliance claim. |
| `invoice_number` | Required | always applicable | Supplier's invoice number. **Absence does NOT prevent the invoice entering the pilot** (C-01); recorded as `MISSING`. |
| `invoice_date` | Required | always applicable | Date of issue. |
| `due_date` | **Optional** | always applicable | **Not universally mandatory** (C-02). Absence is not an extraction failure. |
| `currency` | Required | always applicable | Must be "AED" (validated). |
| `payment_terms` | **Optional** | always applicable | **Not universally mandatory** (C-02). Absence is not an extraction failure. |
| `line_description` | **Conditional** | applicable when the invoice contains ≥ 1 line item | Item/service description. |
| `quantity` | **Conditional** | applicable when the invoice contains ≥ 1 line item | Quantity/units. |
| `unit_price` | **Conditional** | applicable when the invoice contains ≥ 1 line item | Unit price (AED). |
| `line_total` | **Conditional** | applicable when the invoice contains ≥ 1 line item | Quantity × unit price. |
| `subtotal` | Required | always applicable | Sum of line totals. |
| `vat_rate` | **Conditional** | applicable when the invoice is VAT-bearing (prints a VAT line) | Configured expected rate is a synthetic test parameter (e.g., 5%); not a legal determination. |
| `vat_amount` | **Conditional** | applicable when the invoice is VAT-bearing (prints a VAT line) | VAT amount (AED, rounded to fils). |
| `grand_total` | Required | always applicable | Subtotal + VAT. |

**Missing-field test designation (C-02, R12-02, R12-05).** A field may carry a **test designation** (`missing_field_test_target: true`) marking it as a deliberate absence-test target — this is **not** a field classification. The distinction between three concepts is explicit:
1. **A missing-field test target** — a field designated `missing_field_test_target: true` for absence-testing (e.g., `vendor_trn`, `invoice_number` in dataset Group E).
2. **A field's authoritative classification** — Required / Optional / Conditional (unchanged by the test designation).
3. **An actual missing-Required-field detection opportunity** — a **Required** field that is genuinely absent from the source.

**`vendor_trn` and `invoice_number` are Required**; their absence is a missing-Required-field detection opportunity. **`due_date` and `payment_terms` are Optional**; their absence is **not** an extraction failure and **must not** inflate missing-Required-field detection metrics. An absent Optional `due_date` may be retained as a separate optional-absence handling test (recorded as `OPTIONAL_ABSENT`), but it is **not** counted as a missing-Required-field detection event.

**Document identity vs. extracted invoice identifiers (C-01):** every invoice receives a unique internal **`document_id`** (assigned at intake, independent of content). The `document_id` is the document's identity and is **not** the same as the **`invoice_number`** (a supplier-assigned identifier that may be missing or duplicated). Document identity and extracted invoice identifiers are strictly distinct.

**Excluded fields (NOT extracted):** bank/account details, PO numbers, free-text notes, signatures, images, any field outside the above set. Excluded fields are **not** extracted and are **not** counted in accuracy metrics.

### 3.2 Required output schema

**Deliverable:** an Excel workbook (`.xlsx`) containing six sheets, and **two CSV exports** (`.csv`), generated by the pipeline, with these sheets/sections:

1. **`invoices`** — one row per invoice: header fields + totals fields + `document_id` + `source_file` + `source_sha256`.
2. **`line_items`** — one row per line item: `document_id` + line fields.
3. **`validation`** — one row per invoice: results of each deterministic validation check (pass/flag).
4. **`exceptions`** — one row per flagged field/item: field, flag type, reason, value.
5. **`qa_log`** — human-verification record: per field, extracted value, verified value, reviewer, timestamp, outcome.
6. **`manifest`** — per-document audit manifest: `document_id`, `source_file`, SHA-256, page count, scenario tag, status.

**CSV exports (C-07):** two separate normalized CSV files, generated by the pipeline, containing **consistent information** with the Excel workbook (the `.xlsx` sheets and the two CSVs carry the same verified values).

1. **`invoices.csv`** — **one row per invoice.** Columns: `document_id`, `vendor_name`, `vendor_address`, `vendor_trn`, `invoice_number`, `invoice_date`, `due_date`, `currency`, `payment_terms`, `subtotal`, `vat_rate`, `vat_amount`, `grand_total`, `source_file`, `source_sha256`, `scenario_tag`.
2. **`line_items.csv`** — **one row per invoice line item**, linked to its invoice through `document_id`. Columns: `document_id`, `line_id`, `line_description`, `quantity`, `unit_price`, `line_total`.

**Relationship:** `line_items.csv.document_id` is a foreign key to `invoices.csv.document_id` (one invoice → N line items). `document_id` is the join key in both files and in the Excel workbook.

**Treatment of missing / ambiguous / not-applicable / optional-absent values in the CSVs (R12-06):** `MISSING` values are recorded as the literal string `MISSING`; `AMBIGUOUS` values are recorded as `AMBIGUOUS`; `NOT_APPLICABLE` conditional fields are recorded as `NOT_APPLICABLE`; **`OPTIONAL_ABSENT` optional fields are recorded as the literal string `OPTIONAL_ABSENT`** (with an empty value cell). These literal tokens are used consistently across the Excel workbook and both CSVs so that the same field has the same representation everywhere. **Both CSV exports remain consistent with the corresponding Excel data.**

**Design choice:** the schema is intentionally simple and relational (one invoice, N line items). It is **not** a production schema; it is the pilot measurement schema.

### 3.3 Supported document characteristics

- **Format:** digitally generated PDF with an embedded, selectable text layer (not a scan).
- **Language:** English.
- **Currency:** AED only.
- **Layout:** standard commercial invoice layout (header block, line-item table, totals block). UAE-style layout with VAT.
- **Page count:** 1–5 pages.
- **Line items:** 1–15 per invoice.
- **Text quality:** clean digital text (no OCR noise, since scans are excluded).
- **Fonts/encoding:** standard Latin encoding; embedded text is machine-readable.

### 3.4 Eligibility and rejection rules (C-01)

**Document identity and eligibility.** Every incoming document is assigned a unique internal **`document_id`** at intake. **Document identity (`document_id`) is distinct from extracted invoice identifiers (`invoice_number`).** A missing `invoice_number` or a missing `vendor_name` does **not** prevent an otherwise eligible invoice from entering the pilot — the invoice is processed under its `document_id`, the missing value is recorded explicitly as `MISSING` and flagged, and the invoice remains in the dataset and in all measurement denominators.

**Rejection applies only to genuinely unsupported or unreadable documents** — i.e., documents outside the eligible pilot scope. A document is **rejected** (not extracted, counted separately, excluded from the pilot's 50-invoice accuracy denominators) **only** if it is:
- A scan / image-only / no embedded text layer.
- Handwritten.
- Non-English (e.g., Arabic or bilingual).
- Multi-currency (any non-AED amount or mixed currencies).
- A purchase order (not an invoice).
- Empty / corrupt / unparseable by the PDF library.

**A missing `invoice_number` or `vendor_name` is NOT a rejection reason.** Such an invoice is eligible, enters the pilot, and the missing value is recorded as `MISSING`.

**All 50 eligible synthetic invoices remain in the dataset and in the measurement denominators** (document-level, field-level, detection-metric denominators), regardless of any missing fields.

**Rejections** are logged in the `manifest` with a rejection reason and are **not** mixed into the 50-invoice accuracy denominators (they are reported as a separate rejection count).

**Unsupported-document rejection tests (supplementary test set, C-01):** tests of the rejection path (scans, handwritten, non-English, multi-currency, POs) are, **if retained, a separate supplementary test set** — clearly labelled, **not part of the 50-invoice accuracy corpus**, and not counted in any accuracy or detection denominator. Their purpose is to verify that genuinely unsupported documents are correctly rejected with a logged reason.

### 3.5 Validation rules (deterministic)

The deterministic validation layer checks each invoice against these rules. **It is authoritative for arithmetic; it flags, it does not interpret tax.**

| # | Rule | Check | Failure action |
|---|---|---|---|
| V1 | Required fields present | All **required** fields present (optional and conditional fields handled per the classification in §3.1) | Flag field as MISSING |
| V2 | Currency | `currency` == "AED" | Flag |
| V3 | Date validity | `invoice_date` is a valid date; if `due_date` is present it is a valid date with `due_date` ≥ `invoice_date` | Flag |
| V4 | TRN format | `vendor_trn` matches the **synthetic 15-digit format** (C-07). **Synthetic format check only — no claim of legal validity, registration verification, or UAE tax compliance.** | Flag |
| V5 | Line arithmetic | each `line_total` == `quantity` × `unit_price` (within rounding) | Flag line |
| V6 | Subtotal arithmetic | `subtotal` == sum of `line_total` | Flag |
| V7 | VAT arithmetic (consistency) | `vat_amount` == round(`subtotal` × `vat_rate`, 2) (fils) — arithmetic consistency only | Flag |
| V8 | Grand-total arithmetic | `grand_total` == `subtotal` + `vat_amount` | Flag |
| V9 | Duplicate invoice number | `invoice_number` not duplicated within the corpus | Flag duplicate |
| V10 | VAT rate expectation | `vat_rate` equals the **configured expected VAT rate for that synthetic test case** (a synthetic-test-case parameter, e.g., 5%); a deviation from the configured expectation is flagged | Flag deviation from configured expectation |

**Design choice — VAT validation (arithmetic consistency vs. tax interpretation):** validation is deterministic and rule-based. The VAT checks (V7, V10) test **arithmetic consistency against configured test expectations only**: they verify that the printed VAT amount equals the printed subtotal × printed rate (V7), and that the printed rate matches the **configured expected VAT rate for that synthetic test case** — a parameter set by the dataset designer as a known test expectation (V10). **The system does NOT determine, assert, or infer the actual legal VAT treatment of any invoice.** A deviation from the configured test expectation is flagged as a test-data anomaly for human review, not as a legal or tax conclusion. Tax-treatment interpretation and tax-eligibility determination are **explicitly excluded** — the rules check arithmetic consistency and presence, not legal/tax correctness.

### 3.6 Exception-handling procedures

| Exception type | Procedure |
|---|---|
| **Missing required or applicable conditional field** | Record the field as `MISSING` in output; flag in `exceptions`; do **not** guess. Human verifier notes absence. The invoice remains in the pilot under its `document_id` (C-01). Absent **optional** fields are not flagged as missing. **`NOT_APPLICABLE`** conditional fields are excluded from the accuracy denominator. |
| **Arithmetic mismatch** | Flag the relevant check (V5–V8); record the extracted (printed) vs. independently computed values; **do not** auto-correct and **do not** overwrite a printed value with the computed value. Human verifier decides. |
| **Duplicate invoice number** | Flag (V9); do **not** auto-drop; human verifier resolves. Measured as a duplicate-detection metric (C-05). |
| **Ambiguous information** | Flag as `AMBIGUOUS`. **Never invent a definitive answer.** The human verifier attempts resolution using the source; if the ambiguity is **genuinely inherent to the source** and cannot be resolved from it, mark `NOT EXTRACTED` (or keep `AMBIGUOUS` where the scoring rules require it). Per R12-01, the **second reviewer independently verifies that the ambiguity is genuine** (that no single correct value is determinable from the source) before the label is confirmed; the reviewer records the reason and outcome. The distinction between an **extraction error** (the source is determinate; the system extracted the wrong value) and an **inherently ambiguous source** (no single correct value is determinable from the source) is preserved and scored differently (see the ground-truth specification and acceptance criteria). |
| **Unparseable / unsupported document** | Reject; log reason in `manifest`; do not process further. |
| **Low-quality layout (within scope)** | Attempt extraction; if field values remain unreliable, escalate to human; if still unreliable, reject. |

**Principle:** **no silent failures.** Every exception is logged. The system **never** auto-corrects arithmetic or silently drops data.

---

## 4. Workflow Design

**Pipeline:** PDF intake → extraction → normalization → deterministic validation → human verification → QA → Excel/CSV generation → delivery.

| Stage | Responsibility | Input | Output | Who |
|---|---|---|---|---|
| **1. PDF intake** | Receive PDFs; compute SHA-256; check it is a supported digital PDF (has text layer, not a scan); assign `document_id`; log in `manifest`. Reject unsupported cases. | Raw PDF files | Validated digital PDFs + manifest entries | Pipeline (automated) |
| **2. Extraction** | Extract text and tables via deterministic library (pdfplumber/Camelot); locate header/line/totals blocks. | Validated PDFs | Raw extracted text/table structures | Pipeline (automated) |
| **3. Normalization** | Map raw extracted data to the field schema; apply the small local LLM (Qwen2.5-1.5B) for field classification/mapping (advisory); coerce types (dates, numbers, strings). | Raw structures | Field-level extracted values | Pipeline (automated) |
| **4. Deterministic validation** | Run validation rules V1–V10; produce pass/flag results; populate `validation` and `exceptions`. | Extracted values | Validation results + exception list | Pipeline (automated, authoritative for arithmetic) |
| **5. Human verification** | **100% of delivered fields** verified against the source PDF by a human; record extracted vs. verified value, reviewer, timestamp, outcome in `qa_log`. | Extracted values + source PDFs | Verified values + QA log | Human verifier (different from extractor operator) |
| **6. QA** | Batch-level quality review: check completeness of QA coverage, spot-check, confirm no skipped fields, resolve open exceptions. | Verified output + QA log | QA-signed output | QA reviewer |
| **7. Excel/CSV generation** | Assemble the final workbook/CSV from verified values; populate manifest; compute per-document audit records. | Verified output | Final `.xlsx` + `.csv` + manifest | Pipeline (automated) |
| **8. Delivery** | Deliver the output package; record delivery timestamp; retain/delete source per the chosen data architecture. | Final package | Delivered package | Pipeline/owner |

**Key separation of responsibilities:**
- The **extraction operator** runs stages 1–4.
- A **different human verifier** performs stage 5 (independent of extraction).
- A **QA reviewer** (could be the owner, but distinct from the verifier where feasible) performs stage 6.
- The LLM is **advisory** for mapping; deterministic validation and human verification are **authoritative**.

**Design choice:** the LLM does **not** decide final correctness. Its role is classification/mapping; final correctness is determined by deterministic validation + 100% human verification.

---

## 5. Labour-Time Measurement

**Objective:** record actual measured time for the three distinct time concepts — **(1) human active labour**, **(2) automated processing time**, and **(3) total elapsed delivery time** — and compare the **human active labour** against the R3.1 financial-model assumptions, so the financial model can be replaced with measured figures.

### 5.1 Three separate time measurements (recorded independently)

The pilot records **three distinct measurements** that are **not** substitutes for one another and are **not** summed together into a single opaque figure:

| Measurement | What it measures | How it is recorded | Role in cost/analysis |
|---|---|---|---|
| **1. Human active labour** | Active time a person spends working (verification, exception handling, rework, order setup, packaging). Excludes waiting/idle time. | Verifier/operator start–end timestamps per field or per activity (T3–T7 below). | **Only human active labour enters notional labour-cost calculations.** |
| **2. Automated processing time** | Machine time the pipeline spends on a document (extraction T1, validation T2). | Pipeline start–end timestamps per document (wall-clock / CPU). | Reported and reviewed; **not** a labour cost (it is machine time, not paid human labour). |
| **3. Total elapsed delivery time** | Wall-clock time from document intake to delivered output, including all waiting, queueing, and overlapping periods. | `t_intake` → `t_delivered` per document/batch. | Reported for throughput/SLA insight; **not** a labour cost (it includes idle/waiting time). |

**Key rule — no double-counting:** the three measurements are kept **separate**. Human active labour **excludes** automated processing time and excludes idle/waiting time that inflates total elapsed time. Total elapsed delivery time **includes** both human active labour, automated processing time, **and** waiting/idle time — so it is **never** added to the human-labour figure, and the automated time is **never** counted as human labour. Overlapping activities (e.g., the pipeline running while a verifier reviews a prior document) are recorded against the correct bucket so the same interval is not counted twice.

### 5.2 Time buckets within human active labour (measured separately)

The **human active labour** is broken into these buckets, each measured separately so overlapping activities are not double-counted:

| Bucket | Activity | R3.1 assumption (for comparison) |
|---|---|---|
| **T3** | Human verification (per field / per document) | A3: 0.12/0.22/0.35 hr |
| **T4** | Exception handling (triage, clarification) | A4: 0.02/0.08/0.15 hr |
| **T5** | Rework (re-extraction / re-verification) | A5: 0.00/0.05/0.20 hr |
| **T6** | Order setup (batch setup + schema config) | part of fixed-batch 0.85 hr |
| **T7** | Packaging & delivery (human portion) | part of fixed-batch 0.85 hr |

**Automated time (T1, T2)** is measured by timestamping the pipeline start/end per document and is **separate from** human active labour. **Batch time (T6, T7)** is measured per batch for the human portion; the automated batch component is recorded under automated processing time.

### 5.3 Recording method

- Each document carries a **timing record**: `t_intake`, `t_extract_start`, `t_extract_end`, `t_validate_end`, `t_verify_start`, `t_verify_end`, `t_delivered`, plus per-field verify timestamps where feasible.
- Times are recorded in a structured log (CSV/JSON) alongside the document, not in free text.
- **The three measurements are recorded separately:** human active labour (T3–T7), automated processing time (T1–T2), and total elapsed delivery time (`t_intake`→`t_delivered`) — **not summed into one opaque figure.**
- Rework (T5) is recorded as a separate event with its own timestamps (so rework time is not hidden in the original verify time).
- **Only human active labour (T3–T7) is used in notional labour-cost calculations.** Automated processing time and total elapsed delivery time are reported for analysis but do not enter the labour-cost figure.

### 5.4 Comparison against R3.1 assumptions

After the pilot, for each scenario (Easy/Normal/Difficult), compute:

| Measure | R3.1 assumption | Pilot measured | Variance |
|---|---|---|---|
| **Human active labour (total)** | 0.22 / 0.51 / 0.95 hr (per-doc) | measured (T3+T4+T5) | computed |
| Human-verification time (A3) | 0.12 / 0.22 / 0.35 hr | measured (T3) | computed |
| Exception-handling time (A4) | 0.02 / 0.08 / 0.15 hr | measured (T4) | computed |
| Rework time (A5) | 0.00 / 0.05 / 0.20 hr | measured (T5) | computed |
| Per-order time | 0.35 hr | measured (human portion) | computed |
| Fixed-batch time | 0.85 hr | measured (T6+T7, human portion) | computed |
| **Automated processing time** (T1+T2) | not a labour assumption (reported separately) | measured | reported |
| **Total elapsed delivery time** | not a labour assumption (reported separately) | measured (`t_intake`→`t_delivered`) | reported |

**Design choice:** only **human active labour (T3–T7)** is compared against the R3.1 estimates and enters the notional labour-cost model. **Automated processing time** and **total elapsed delivery time** are recorded and reported for throughput analysis but are **not** treated as labour costs and are **not** added to the human-labour figure (which would double-count). The measured human-labour times are **not** assumed to match the R3.1 estimates. The pilot's purpose is to replace estimates with measurements. If measured human-labour times differ materially from assumptions, the financial model (R3.1 §6) must be re-run with the measured **human active labour** figures before any pricing decision.

### 5.5 Scenario classification for timing

Each invoice is tagged **Easy / Normal / Difficult** at dataset-creation time (per the dataset specification), so measured times can be compared against the correct scenario assumption. The tagging is part of the ground truth (independent of extraction).

---

## 6. Assumptions and Unresolved Questions

**Assumptions (DESIGN, to be validated by the pilot):**
- pdfplumber/Camelot can extract the field values from the synthetic digital PDFs.
- The small local LLM (Qwen2.5-1.5B) is sufficient for field mapping/classification on this corpus.
- 100% human verification is feasible within the pilot's time budget.
- The R3.1 labour-time estimates are plausible (to be confirmed or corrected).

**Unresolved questions:**
- **Environment execution readiness:** the **owner's WSL2 environment was previously established during Phase 4**, and the **model files were previously retrieved and verified during Phase 4**. However, **Arena's access to the owner's local environment is not established** — the pilot runner (Arena) operates in its own container, in which the owner's WSL2 workspace is **not visible**; this **does not** mean the owner's environment is absent. **Current execution readiness therefore requires a separate authorized preflight** on the owner's environment before any pilot step. Do **not** conclude the owner's environment is unavailable merely because it is not visible from Arena's container.
- Whether the chosen library stack (pdfplumber/Camelot) handles all the synthetic layout variants without manual intervention.
- Whether the LLM mapping introduces semantic errors that human verification will catch (expected; the gap is measured).
- Actual measured times (unknown until the pilot runs).

---

## 7. Relationship to Other Phase 5.6 Deliverables

| Deliverable | Contents |
|---|---|
| `AFC-PHASE5.6-SYNTHETIC-PILOT-DESIGN-R1.3.md` (this document) | Pilot specification, field classification, output schema, validation rules, exception handling, workflow, labour-time measurement. |
| `AFC-PHASE5.6-DATASET-AND-GROUND-TRUTH-SPECIFICATION-R1.3.md` | The 50-invoice synthetic dataset design and the independent ground-truth specification. |
| `AFC-PHASE5.6-PILOT-ACCEPTANCE-CRITERIA-R1.3.md` | The quality metrics (with statistical methodology, duplicate-detection metric, arithmetic-anomaly measurement), and the acceptance criteria. |
| `AFC-PHASE5.6-RISK-AND-EXECUTION-PLAN-R1.3.md` | Execution plan, prerequisites, resources, risks, evidence to collect. |

---

## 8. Self-Audit

| Check | Result |
|---|---|
| No invoices generated or executed? | **Yes.** Design only. |
| No application code written or modified? | **Yes.** |
| No software installed? | **Yes.** |
| No database/config/environment changes? | **Yes.** |
| No Google Drive access? | **Yes.** |
| No real customer documents or data? | **Yes.** All fictional. |
| No customer contact / purchases / deployment? | **Yes.** |
| Scope matches the assignment (supported/excluded)? | **Yes.** |
| C-01: unique `document_id` per invoice; missing invoice-number/vendor-name does not reject; all 50 remain in denominators; rejection tests separate? | **Yes.** §3.1, §3.4. |
| C-02 / R12-05: authoritative field classification (required/optional/conditional only); "missing-field-test" is a test designation, not a classification; states consistent across all four docs? | **Yes.** §3.1. |
| R12-02: `due_date`/`payment_terms` Optional; `vendor_trn`/`invoice_number` Required; distinction between test target / classification / detection opportunity stated; optional absence not a missing-Required-field event? | **Yes.** §3.1. |
| R12-06: `OPTIONAL_ABSENT` state defined for absent Optional fields (value:null); distinct from MISSING and NOT_APPLICABLE; not an extraction error; not in error/accuracy counts? | **Yes.** §3.1, §3.2. |
| R12-07: two CSV exports (`invoices.csv`, `line_items.csv`) terminology consistent; Excel has six sheets; CSVs consistent with Excel? | **Yes.** §3.2. |
| R12-01: ambiguous information — second reviewer verifies genuine ambiguity; never invent; scored separately from extraction errors? | **Yes.** §3.6. |
| C-07: TRN = synthetic 15-digit format check only (no legal/compliance claim); two normalized CSVs with defined columns? | **Yes.** §3.1, §3.2. |
| Validation rules deterministic; VAT checks test arithmetic consistency against configured expectations, not legal tax treatment? | **Yes.** V7/V10; tax interpretation explicitly excluded. |
| Workflow covers all eight stages with responsibilities? | **Yes.** |
| Labour-time records three separate measurements (human active labour / automated processing time / total elapsed delivery time); only human labour enters cost; no double-counting? | **Yes.** §5. |
| Ambiguous source information never resolved by inventing a definitive answer (AMBIGUOUS / NOT EXTRACTED)? | **Yes.** §3.6; extraction error vs. inherent ambiguity preserved. |
| Environment history represented accurately (owner WSL2 + model files established in Phase 4; Arena access not established; preflight required)? | **Yes.** §6. |
| No claim that the pilot has been executed or the service validated? | **Yes.** |

**Status:** DESIGN COMPLETE — awaiting Managing Director independent review. **This design is not MD-accepted.** No execution is authorized.
