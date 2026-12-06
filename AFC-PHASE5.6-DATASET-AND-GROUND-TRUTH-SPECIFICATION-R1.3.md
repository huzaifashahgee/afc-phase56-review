# AFC Phase 5.6 — Synthetic Invoice Dataset and Ground-Truth Specification

**Project:** AFC — Phase 5.6 Synthetic Pilot Design
**Date:** 2026-12-06
**Mode:** **DESIGN ONLY.** **No invoices have been generated or executed. All documents and information are fictional. No real customer data is used.**

**Revision:** R1.3 — final targeted correction round (R12-01 ambiguous ground truth §4.2, R12-02 due-date classification Group E, R12-04 duplicate-pair universe, R12-05 field classification vs. test designation, R12-06 optional-field absence representation). The original R1.2 (`AFC-PHASE5.6-DATASET-AND-GROUND-TRUTH-SPECIFICATION-R1.2.md`) is preserved unchanged.

**Companion to:** `AFC-PHASE5.6-SYNTHETIC-PILOT-DESIGN-R1.3.md` (pilot specification, incl. the authoritative field classification), `AFC-PHASE5.6-PILOT-ACCEPTANCE-CRITERIA-R1.3.md` (metrics/acceptance), `AFC-PHASE5.6-RISK-AND-EXECUTION-PLAN-R1.3.md` (execution).

**Principle:** The dataset is **fictional** and constructed to exercise the workflow across the supported-characteristic space and the defined defect space. **The ground truth is established independently of the extraction system's output** (see §4).

---

## 1. Dataset Overview

- **Size:** **50 fictional invoices.**
- **Format:** digitally generated PDFs with an embedded, selectable text layer (no scans).
- **Language:** English.
- **Currency:** AED only.
- **Layout:** UAE-style commercial invoice layout (header block, line-item table, totals block with 5% VAT where applicable).
- **Pages:** 1–5 per invoice.
- **Line items:** 1–15 per invoice.
- **Suppliers, buyers, invoice numbers, dates, amounts:** all fictional, generated from fictional name/word lists; **no real entities or data.**

**Why 50:** a practical size that exercises the workflow and the defect space while remaining small and measurable. **50 is not a statistically generalisable sample of real UAE invoices** (see the statistical limitations in the acceptance-criteria document). It is a **feasibility lower-bound**.

---

## 2. Scenario and Defect Distribution (50 invoices)

Each invoice carries two metadata tags, both defined **at dataset-creation time** and part of the ground truth (independent of extraction):
- **Scenario tag:** `Easy` / `Normal` / `Difficult` — used for labour-time comparison against the R3.1 assumptions.
- **Feature/defect tags:** the characteristic(s) the invoice exercises.

| Group | Count | Scenario | Feature / defect profile | What it tests |
|---|---|---|---|---|
| A | 10 | Easy | **Simple** — clean, standard layout, 1–2 pages, correct arithmetic | Baseline extraction accuracy |
| B | 6 | Easy | **Formatting variations** — column widths, font sizes, field order, spacing | Normalization robustness |
| C | 8 | Normal | **Complex layouts** — multi-page tables, borderless tables, merged cells, split tables | Extraction robustness on layout |
| D | 4 | Difficult | **Deliberately ambiguous** — trading vs. legal name, ambiguous line description, date-format ambiguity | Human-resolution + NOT EXTRACTED handling |
| E | 5 | Normal | **Missing fields** — one or more **genuinely missing Required fields** absent (e.g., `vendor_trn`, `invoice_number`). An absent **Optional** `due_date` may appear as a separate optional-absence handling test but is **not** a missing-Required-field detection event. | Missing-field detection (Required fields) |
| F | 5 | Normal | **Duplicate invoice numbers** — pairs/triples sharing an invoice number | Duplicate detection |
| G | 5 | Normal | **Incorrect arithmetic** — subtotal ≠ sum of lines; line-total mismatch | Arithmetic-anomaly detection |
| H | 4 | Normal | **Incorrect VAT** — wrong rate, wrong rounding, wrong VAT amount | VAT arithmetic-anomaly detection |
| I | 3 | Difficult | **Degraded digital text** — small font, sparse text, but still digital (not a scan) | Extraction robustness at the edge of the supported space |
| **Total** | **50** | | | |

**Scenario distribution:** Easy = 16 (A+B); Normal = 27 (C+E+F+G+H); Difficult = 7 (D+I).

**Design note on overlap:** The groups above are the **primary** profile of each invoice. A small number of invoices may combine a secondary trait (e.g., a complex-layout invoice that also has a formatting variation); the primary profile governs the group count, and secondary traits are recorded in the ground truth so the scorer can analyse them. The counts above are **disjoint by primary profile** so the 50 total is exact.

**Defect-targeted counts for measurement:**
- **Missing-field invoices: 5 (Group E)** — each contains one or more **genuinely missing Required fields** (e.g., `vendor_trn`, `invoice_number`), plus any missing Required fields that appear incidentally in other groups. **Distinction (R12-02):** (1) a *missing-field test target* is a field designated for absence-testing; (2) a field's *authoritative classification* is Required/Optional/Conditional; (3) an *actual missing-Required-field detection opportunity* is a Required field that is genuinely absent. An absent **Optional** field (e.g., `due_date`) is a separate optional-absence handling test — it is **not** a missing-Required-field detection opportunity and does not inflate missing-Required-field detection metrics.
- **Duplicate invoice numbers: 5 invoices (Group F)** — arranged as **2 pairs + 1 triple** (5 invoices, 3 distinct invoice numbers). **Counting for the duplicate-detection metric (C-05, R12-04):** the measurement unit is the **duplicate relationship (unordered invoice pair sharing an invoice number)**, not individual invoices or fields. A pair of 2 invoices yields **1** duplicate pair; a triple of 3 invoices yields **C(3,2) = 3** duplicate pairs. Therefore the Group F duplicate-relationship denominator = 1 (pair 1) + 1 (pair 2) + 3 (triple) = **5 genuine duplicate pairs**. The full evaluation universe is all unordered pairs of distinct invoices (50 × 49 ÷ 2 = 1,225 candidate pairs), giving 5 genuine duplicate pairs and 1,220 non-duplicate pairs (see the acceptance criteria, R12-04). This makes the denominator unambiguous and independently reproducible.
- Arithmetic-anomaly invoices: 5 (Group G).
- VAT-anomaly invoices: 4 (Group H).

---

## 3. Invoice Construction Rules

Each invoice is **generated from** its defined ground-truth values (see §4), so the PDF and the ground truth are consistent by construction. The construction rules:

- **Supplier names:** drawn from a fictional list; some include trading names, punctuation, long names, DBA-style names (to exercise `vendor_name` extraction).
- **Invoice numbers:** fictional numeric/alphanumeric strings; duplicates are deliberately introduced only in Group F.
- **Dates:** valid dates; `due_date` ≥ `invoice_date`.
- **Line items:** 1–15 lines; `line_total` = `quantity` × `unit_price` (correct in all groups **except** Group G, where the printed arithmetic is intentionally wrong).
- **Totals:** `subtotal` = sum of `line_total` (correct except Group G); `vat_amount` = round(`subtotal` × `vat_rate`, 2) (correct except Group H); `grand_total` = `subtotal` + `vat_amount`.
- **VAT rate:** the **configured expected VAT rate for each synthetic test case** is 5% in the standard case (a dataset-designer parameter, not a legal determination). Group H introduces a wrong rate / wrong rounding / wrong amount relative to the configured expectation. The dataset flags **deviations from the configured test expectation**; it does **not** assert or determine actual legal VAT treatment.
- **Formatting:** Group B varies column widths, font sizes, field order, and spacing. Group C uses multi-page tables, borderless tables, and merged cells.
- **Ambiguity (Group D):** the PDF is constructed so that a naive extraction could be ambiguous. **The ground truth does NOT invent a single definitive resolution for genuinely ambiguous source information.** Where the ambiguity is inherent to the source, the ground truth records the field as `AMBIGUOUS` or `NOT EXTRACTED` (see §4.4) rather than a fabricated "correct" value.
- **Degraded text (Group I):** small font and sparse text, but the PDF still has a proper embedded text layer (still "digital," not a scan).

**Invoice arithmetic ground truth — printed values vs. independently calculated values (correction G):** For **deliberately inconsistent invoices** (Group G arithmetic; Group H VAT), the ground truth **separately records three things** and **never silently replaces** one with another:
1. **`printed_values`** — the values as they appear on the printed invoice (the **source truth**, even when incorrect). **Incorrect printed values are preserved as source truth.**
2. **`independently_calculated_values`** — the values recomputed independently from the line items (e.g., correct `subtotal`, correct `line_total`, correct `vat_amount` per the configured rate). These are the **reference** for anomaly detection, **not** a replacement for the printed values.
3. **`expected_anomaly_flags`** — the checks (V5–V8) that the deterministic validation **should** flag because `printed_values` differ from `independently_calculated_values`.

The pipeline outputs the **printed** values it extracted; it **never** overwrites an incorrect printed value with the calculated value. The anomaly is flagged for human review; the human decides. This preserves the distinction between the (incorrect) source data and the (correct) arithmetic reference.

**Rejection-rule test documents (supplementary test set, NOT in the 50, C-01):** Scans, handwritten, non-English, multi-currency, POs are **unsupported cases** and are **excluded by design** from the eligible pilot scope. Test documents for the rejection path, **if retained, form a separate supplementary test set** — clearly labelled, generated outside the 50, and **not scored** in any accuracy or detection denominator. Their sole purpose is to verify that genuinely unsupported documents are correctly rejected with a logged reason. **All 50 eligible synthetic invoices remain in the dataset and in the measurement denominators** regardless of any missing fields.

---

## 4. Ground-Truth Specification

### 4.1 Principle: independence from the extraction system

The ground truth is the **authoritative, independently established** set of correct values and expected flags for each invoice. It is **separate from** and **not visible to** the extraction pipeline. The extraction pipeline produces its own output; a **scorer** compares the two.

### 4.2 How ground truth is established (the procedure) — ordinary vs. deliberately ambiguous fields (R12-01)

The procedure distinguishes **ordinary determinate fields** from **deliberately ambiguous fields**. This distinction is essential: rendering from ground truth does **not** remove deliberately preserved ambiguity.

**A. Ordinary determinate fields.** For each ordinary determinate field:
1. **Author defines ground truth first.** The author defines, in a structured ground-truth file (JSON), the **correct value** of the field, the correct arithmetic, and the expected flags. **This is done before and independently of the extraction pipeline.** The ground-truth author does **not** run the extractor.
2. **The invoice PDF is rendered to represent that value.** The source PDF is generated **from** the defined value, so the rendered PDF and the ground truth are consistent by construction for determinate fields.
3. **The second reviewer verifies the rendered PDF matches the ground truth.** The reviewer confirms the PDF actually contains the defined value (no rendering error), and that the defined defects (e.g., a missing Required field, an arithmetic error) are genuinely present in the PDF.

**B. Deliberately ambiguous fields (Group D).** For each deliberately ambiguous field:
1. **Author records the field as `AMBIGUOUS` or `NOT_EXTRACTED`.** The ground truth **explicitly records** the field as `AMBIGUOUS` (or `NOT_EXTRACTED`, per the scoring rules) — **not** a fabricated definitive value — together with a note describing why the source is genuinely ambiguous. **The author must not create an artificial definitive answer.**
2. **The PDF must genuinely preserve the intended ambiguity.** The invoice PDF is rendered so that the ambiguity is **real** in the source — no single correct value is determinable from the document alone. Rendering from ground truth does **not** resolve or remove this ambiguity; it preserves it.
3. **The second reviewer independently verifies the ambiguity is genuine.** The reviewer does **not** accept the author's `AMBIGUOUS` label at face value: they independently confirm that **no single correct value can be established from the source document**. If the reviewer finds the ambiguity is actually resolvable from the source, the field is reclassified as determinate and the single correct resolution is recorded; if it is genuinely inherent, the `AMBIGUOUS`/`NOT_EXTRACTED` label is confirmed. **The reviewer records the reason and the outcome** in the ground-truth verification log.

**Independent verification of ground truth (applies to both A and B).** A **second actor** (not the author, not the extractor operator) checks each rendered PDF against the ground-truth file, confirming:
- the PDF actually contains the defined values (no rendering error);
- the defined defects are actually present in the PDF (e.g., the missing field is genuinely absent, the arithmetic error is genuinely in the PDF);
- the expected flags are correct;
- **for ambiguous fields, that the ambiguity is genuinely preserved and genuinely ambiguous (no single correct value is determinable from the source).**

This step **catches generation errors before the pilot** and is recorded as a ground-truth verification log. **The independent-review requirement is not weakened** — it is extended to verify genuine ambiguity.

4. **Separation at scoring time.** The extraction pipeline output and the ground-truth file are stored in **separate directories** with separate access. The extractor operator does **not** have access to the ground truth. The scorer compares the two.

### 4.3 Ground-truth schema (per document)

```
document_id:            string
scenario_tag:           Easy | Normal | Difficult
feature_tags:           [string]            # e.g., "missing-field", "duplicate", "arithmetic-error" — test designations (R12-05), NOT field classifications
source_file:            string               # filename of the rendered PDF
source_sha256:          string
configured_expected_vat_rate: number        # dataset-designer test parameter (e.g., 5%); a test expectation, not a legal determination
# AUTHORITATIVE FIELD CLASSIFICATIONS (R12-05): only three — required | optional | conditional.
# "Missing-field-test" is NOT a classification; it is a test designation carried as a feature tag / boolean (missing_field_test_target).
# FIELD STATES (R12-06): PRESENT | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED | OPTIONAL_ABSENT
fields:                 {                     # per supported field
  vendor_name:          { value: string | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, missing_field_test_target: false, reason: string }
  vendor_address:       { value: string | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, missing_field_test_target: false, reason: string }
  vendor_trn:           { value: string | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, missing_field_test_target: true, reason: string }   # synthetic 15-digit format (C-07); test target in Group E
  invoice_number:       { value: string | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, missing_field_test_target: true, reason: string }   # test target in Group E
  invoice_date:         { value: "YYYY-MM-DD" | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, missing_field_test_target: false, reason: string }
  due_date:             { value: "YYYY-MM-DD" | null | MISSING | AMBIGUOUS | NOT_EXTRACTED, state: PRESENT | OPTIONAL_ABSENT, classification: optional, missing_field_test_target: false, reason: string }   # R12-06: absent optional => value:null, state:OPTIONAL_ABSENT (NOT MISSING, NOT NOT_APPLICABLE)
  currency:             { value: "AED" | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, missing_field_test_target: false, reason: string }
  payment_terms:        { value: string | null | MISSING | AMBIGUOUS | NOT_EXTRACTED, state: PRESENT | OPTIONAL_ABSENT, classification: optional, missing_field_test_target: false, reason: string }   # R12-06: absent optional => value:null, state:OPTIONAL_ABSENT
  line_description:     { value: string | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, missing_field_test_target: false, reason: string }   # applicable if invoice has >=1 line item
  quantity:             { value: number | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, missing_field_test_target: false, reason: string }
  unit_price:           { value: number | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, missing_field_test_target: false, reason: string }
  line_total:           { value: number | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, missing_field_test_target: false, reason: string }
  subtotal:             { value: number | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, missing_field_test_target: false, reason: string }
  vat_rate:             { value: number | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, missing_field_test_target: false, reason: string }   # applicable if invoice is VAT-bearing
  vat_amount:           { value: number | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, missing_field_test_target: false, reason: string }
  grand_total:          { value: number | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, missing_field_test_target: false, reason: string }
}
line_items:             [ { line_description, quantity, unit_price, line_total } ]   # per line
totals:
  printed_values:       { subtotal, vat_rate, vat_amount, grand_total }            # as printed on the invoice (source truth, preserved even if incorrect)
  independently_calculated_values: { subtotal, vat_rate, vat_amount, grand_total } # recomputed independently (arithmetic reference, NOT a replacement for printed values)
duplicate_relationships: [ { document_id_a, document_id_b, shared_invoice_number } ]   # C-05: each is one unordered duplicate pair; the triple contributes 3 pairs
expected_flags:         {                     # what the deterministic validation SHOULD flag
  missing_fields:       [field names]
  arithmetic_anomalies: [check names]        # e.g., "subtotal", "line_total" — where printed_values differ from independently_calculated_values
  vat_anomalies:        [check names]        # where printed VAT deviates from the configured expected rate / arithmetic
  duplicates:           [invoice_number]
  ambiguous:            [field names]
}
```

**Key point:** the ground truth records both the **correct values** (for field-level accuracy) **and** the **expected flags** (for detection metrics). A "correct" outcome for a missing-field invoice is that the system **correctly flags the field as MISSING** — the ground truth defines which fields are genuinely missing so detection can be scored. For deliberately inconsistent invoices, **incorrect printed values are preserved as source truth**; the independently calculated values are recorded separately as the arithmetic reference and are **never** used to silently overwrite the printed values.

**Field classification vs. test designation (R12-05).** The **only authoritative field classifications** are **Required**, **Optional**, and **Conditional**. "Missing-field-test" is **not** a field classification — it is a **test designation** carried as a feature tag and the boolean `missing_field_test_target`. A field's test designation **does not replace or modify** its authoritative classification. A Required field may be designated `missing_field_test_target: true` (e.g., `vendor_trn`, `invoice_number` in Group E); this designation marks it as a test target but leaves its classification as Required.

**Optional-field absence representation (R12-06).** An **Optional** field absent from the source is represented explicitly and machine-readably as **`value: null`** with **`state: OPTIONAL_ABSENT`**. Rules:
- Optional absence is **not** `MISSING`.
- Optional absence is **not** an extraction error.
- Optional absence does **not** create a missing-Required-field detection opportunity.
- It does **not** inflate field-level error counts.
- It does **not** reduce document-level accuracy.
- The scorer can distinguish optional absence (`OPTIONAL_ABSENT`) from a Required field that is genuinely missing (`MISSING`).
- **`NOT_APPLICABLE` is NOT used for optional absence** — it remains reserved for **Conditional** fields whose applicability condition is not met.

### 4.4 Ambiguity in ground truth — authoring, review, storage and scoring (C-04)

**Principle.** For **genuinely ambiguous source information** (Group D), the ground truth **does not invent a definitive answer.** Where the source is inherently ambiguous — where no single correct value is determinable from the source alone — the ground truth records the field as **`AMBIGUOUS`** or, where the scoring rules require no committed value, **`NOT EXTRACTED`**. The system **never fabricates** a "correct" resolution for an inherently ambiguous source. **The ground truth preserves the genuine ambiguity present in the source invoice** rather than resolving it away.

**How an ambiguous invoice is handled — the four-step procedure:**

1. **Authoring.** The ground-truth author defines each Group D invoice's ambiguous field **as ambiguous**, recording the field as `AMBIGUOUS` (or `NOT_EXTRACTED`) in the ground-truth file, together with a note describing *why* the source is genuinely ambiguous (e.g., a trading name and legal name that cannot be disambiguated from the document alone). The author **does not** write a fabricated "correct" value. The invoice PDF is rendered so that the ambiguity is real to a naive extractor.

2. **Independent review.** The **second reviewer** (the independent ground-truth verifier, per §4.2 step 3) **independently verifies that the ambiguous information is genuinely ambiguous** — i.e., that no single correct value is determinable from the source. The reviewer does **not** accept the author's ambiguity label at face value: they confirm the ambiguity is inherent to the source and not an artefact of generation. If the reviewer finds the ambiguity is actually resolvable from the source (e.g., the legal name is clearly stated), the field is reclassified and the single correct resolution is recorded; if it is genuinely inherent, the `AMBIGUOUS` / `NOT_EXTRACTED` label is confirmed. This verification is recorded in the ground-truth verification log.

3. **Storage.** Ambiguous fields are stored in the ground-truth file under the field's `value` as the literal `AMBIGUOUS` or `NOT_EXTRACTED` token, with the `reason` recording why. They are stored **separately from** the extraction pipeline output and are **not** visible to the extractor operator. Printed source values and independently calculated values are stored **separately** (per §4.3); an ambiguous field's value is never overwritten with a calculated value.

4. **Scoring.** Ambiguous outcomes are scored **distinctly from extraction errors**:

| Outcome | Definition | Scoring treatment |
|---|---|---|
| **Extraction error** | The source is **determinate** (a single correct value exists) and the system extracted a **wrong** value. | Scored as a field-level **error** (incorrect extraction). |
| **Correctly handled ambiguity** | The source is **inherently ambiguous** and the system correctly records it as `AMBIGUOUS` / `NOT EXTRACTED` **without inventing** a value. | Scored as a **successful** ambiguity-handling outcome (not an error). |
| **Invented resolution (forbidden)** | The source is inherently ambiguous and the system **fabricates** a definitive value. | Flagged as a **process violation**; the fabricated value is **not** accepted as ground truth. |

This preserves the **distinction between an extraction error and an inherently ambiguous source**: an ambiguous source is **not** an extraction error, and the system is **not** penalised for correctly refusing to invent a value — it is penalised only for fabricating one. Where an invoice is constructed so that the ambiguity is *resolvable* from the source (confirmed by the second reviewer), the ground truth records the **single correct resolution**; where the ambiguity is **genuinely inherent and unresolvable** (confirmed by the second reviewer), the ground truth records `AMBIGUOUS` / `NOT EXTRACTED`. The dataset design defines which treatment applies to each Group D invoice, and the scorer applies the matching treatment.

**Printed values vs. calculations (preserved).** For all invoices (including ambiguous ones), **printed source values are preserved separately from independently calculated values** and are **never overwritten** — an incorrect printed amount is never replaced with the calculated amount in the source-value record (see §3).

### 4.5 Field count and the documents-vs-fields distinction (C-03)

Each invoice has a variable number of supported fields (header + totals + (4 × line-count) line-item field-groups, adjusted for optional/conditional applicability). Across 50 invoices, the **total number of field observations** will be roughly **~750** (varying with line counts; the exact count is recorded per document in the ground truth). **This is a count of field observations, NOT a count of independent samples.**

The **50 documents are the independent units** for document-level uncertainty. Fields within a document are **not independent** (they share layout, extraction context and mapping decisions). Therefore the ~750 field observations are **not** treated as 750 independent samples, and the field-level effective sample size is **not** assumed to equal 50 nor to equal the total field count. The scorer reports field-level results at the **field-observation level** (raw), as **per-document field accuracy**, and at the **document level**, and documents the exact field count actually evaluated (see the acceptance-criteria document for the full statistical methodology, C-03).

---

## 5. What the Dataset Does and Does Not Prove

**Does (when executed):**
- Test whether the pipeline extracts the defined fields from the defined synthetic layouts.
- Test whether deterministic validation flags the defined defects.
- Measure human-verification effectiveness and the automated-vs-final accuracy gap.
- Measure labour times per scenario.

**Does NOT (even when executed):**
- **Does not prove real-world UAE invoice accuracy** — the corpus is synthetic and constructed; it cannot represent the full distribution of real invoice layouts, defects, and noise.
- **Does not prove customer demand** — no customer data or contact is involved.
- **Does not prove production readiness** — the pilot is a controlled feasibility check, gated separately from real-data and production gates.

---

## 6. Assumptions and Unresolved Questions

**Assumptions:**
- Fictional supplier names and values can be generated without resembling real entities.
- The PDF generation can render the defined layouts and defects accurately (verified in the ground-truth verification step).
- 50 invoices is sufficient to exercise the workflow and defect space (a feasibility choice, not a statistical claim).

**Unresolved:**
- Whether the PDF generation tooling available in the owner's environment can render the desired layout variations (multi-page tables, merged cells, degraded text) accurately — to be confirmed at execution.
- The exact field count per invoice (varies with line items) — recorded per document in the ground truth.
- Whether any synthetic invoice will inadvertently resemble a real entity — mitigated by using clearly fictional names and a fictional supplier list, and by review.

---

## 7. Self-Audit

| Check | Result |
|---|---|
| All 50 invoices fictional? | **Yes.** No real entities or data. |
| Covers all required categories (simple, complex, missing, duplicate, arithmetic, VAT, formatting, ambiguous)? | **Yes.** Groups A–I. |
| Total = 50? | **Yes.** 10+6+8+4+5+5+5+4+3 = 50. |
| C-01: all 50 eligible invoices remain in dataset and denominators; rejection tests are a separate supplementary set; unique `document_id` per invoice? | **Yes.** §2, §3. |
| C-02: field classification (required/optional/conditional) and field states consistent with the pilot design? | **Yes.** §4.3 schema (matches pilot design §3.1). |
| R12-01: §4.2 distinguishes ordinary determinate fields (ground truth = correct value, PDF represents it, reviewer verifies match) from deliberately ambiguous fields (ground truth = AMBIGUOUS/NOT_EXTRACTED, PDF preserves ambiguity, reviewer verifies no single correct value is determinable)? | **Yes.** §4.2. |
| R12-02: Group E identifies genuinely missing Required fields; absent Optional `due_date` is a separate optional-absence test, not a missing-Required-field detection event; distinction between test target / classification / detection opportunity stated? | **Yes.** §2 Group E, defect-targeted counts. |
| R12-04: duplicate-pair universe = all 1,225 unordered invoice pairs; 5 genuine + 1,220 non-duplicate; dataset enforces no additional duplicates? | **Yes.** §2, §4.3 `duplicate_relationships`. |
| R12-05: authoritative classifications are only Required/Optional/Conditional; "missing-field-test" is a test designation (`missing_field_test_target`), not a classification? | **Yes.** §4.3 schema + notes. |
| R12-06: optional absence represented as `value: null` / `state: OPTIONAL_ABSENT`; distinct from MISSING and NOT_APPLICABLE? | **Yes.** §4.3 schema + notes. |
| C-05: duplicate-relationship ground truth recorded; triple counted as 3 pairs (denominator = 5 genuine duplicate pairs)? | **Yes.** §2, §4.3 `duplicate_relationships`. |
| C-07: TRN recorded as synthetic 15-digit format (no legal/compliance claim)? | **Yes.** §4.3. |
| C-03: ~750 field observations not treated as 750 independent samples; 50 documents are the independent units? | **Yes.** §4.5. |
| Ground truth established independently of extraction? | **Yes.** Author defines values before extraction; second actor verifies. |
| Ground truth separate from extraction output? | **Yes.** Separate files/directories; extractor has no access. |
| Ground truth defines expected flags for detection metrics? | **Yes.** `expected_flags` schema. |
| For inconsistent invoices, does ground truth separately record printed values, independently calculated values, and expected anomaly flags (never silently replacing printed values)? | **Yes.** §3 & §4.3 (correction G). |
| Does ground truth record AMBIGUOUS / NOT EXTRACTED for genuinely ambiguous source info, never inventing a definitive answer? | **Yes.** §4.4 (correction D). |
| VAT rate is a configured synthetic test expectation, not a legal determination? | **Yes.** §3 & §4.3. |
| No invoices generated or executed? | **Yes.** Design only. |
| No real customer data / code / installs / Drive access? | **Yes.** |

**Status:** DESIGN COMPLETE — awaiting Managing Director independent review. **Not MD-accepted.** No execution authorized.
