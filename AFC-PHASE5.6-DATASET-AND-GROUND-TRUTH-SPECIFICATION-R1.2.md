# AFC Phase 5.6 — Synthetic Invoice Dataset and Ground-Truth Specification

**Project:** AFC — Phase 5.6 Synthetic Pilot Design
**Date:** 2026-12-06
**Mode:** **DESIGN ONLY.** **No invoices have been generated or executed. All documents and information are fictional. No real customer data is used.**

**Revision:** R1.2 — final consolidated correction round (C-01 missing-field/rejection, C-02 field classification, C-04 ambiguous ground truth, C-05 duplicate detection, C-07 TRN/CSV). The original R1.1 (`AFC-PHASE5.6-DATASET-AND-GROUND-TRUTH-SPECIFICATION-R1.1.md`) is preserved unchanged.

**Companion to:** `AFC-PHASE5.6-SYNTHETIC-PILOT-DESIGN-R1.2.md` (pilot specification, incl. the authoritative field classification), `AFC-PHASE5.6-PILOT-ACCEPTANCE-CRITERIA-R1.2.md` (metrics/acceptance), `AFC-PHASE5.6-RISK-AND-EXECUTION-PLAN-R1.2.md` (execution).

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
| E | 5 | Normal | **Missing fields** — one or more required fields absent (TRN, invoice number, due date, etc.) | Missing-field detection |
| F | 5 | Normal | **Duplicate invoice numbers** — pairs/triples sharing an invoice number | Duplicate detection |
| G | 5 | Normal | **Incorrect arithmetic** — subtotal ≠ sum of lines; line-total mismatch | Arithmetic-anomaly detection |
| H | 4 | Normal | **Incorrect VAT** — wrong rate, wrong rounding, wrong VAT amount | VAT arithmetic-anomaly detection |
| I | 3 | Difficult | **Degraded digital text** — small font, sparse text, but still digital (not a scan) | Extraction robustness at the edge of the supported space |
| **Total** | **50** | | | |

**Scenario distribution:** Easy = 16 (A+B); Normal = 27 (C+E+F+G+H); Difficult = 7 (D+I).

**Design note on overlap:** The groups above are the **primary** profile of each invoice. A small number of invoices may combine a secondary trait (e.g., a complex-layout invoice that also has a formatting variation); the primary profile governs the group count, and secondary traits are recorded in the ground truth so the scorer can analyse them. The counts above are **disjoint by primary profile** so the 50 total is exact.

**Defect-targeted counts for measurement:**
- Missing-field invoices: 5 (Group E) — plus any missing fields that appear incidentally in other groups.
- Duplicate invoice numbers: 5 invoices (Group F) — arranged as **2 pairs + 1 triple** (5 invoices, 3 distinct invoice numbers). **Counting for the duplicate-detection metric (C-05):** the measurement unit is the **duplicate relationship (unordered invoice pair sharing an invoice number)**, not individual invoices or fields. A pair of 2 invoices yields **1** duplicate pair; a triple of 3 invoices yields **C(3,2) = 3** duplicate pairs. Therefore the Group F duplicate-relationship denominator = 1 (pair 1) + 1 (pair 2) + 3 (triple) = **5 genuine duplicate pairs**. This makes the denominator unambiguous.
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

### 4.2 How ground truth is established (the procedure)

1. **Author defines ground truth first.** For each invoice, the author defines, in a structured ground-truth file (JSON), the correct value of every supported field, the correct arithmetic, and the expected flags. **This is done before and independently of the extraction pipeline.** The ground-truth author does **not** run the extractor.

2. **The invoice PDF is rendered from the ground truth.** The source PDF is generated **from** the defined values, guaranteeing the PDF and ground truth are consistent by construction. (This is a design choice for a synthetic pilot; it removes source-document ambiguity so the ground truth is unambiguous.)

3. **Independent verification of ground truth.** A **second actor** (not the author, not the extractor operator) checks each rendered PDF against the ground-truth file, confirming:
   - the PDF actually contains the defined values (no rendering error);
   - the defined defects are actually present in the PDF (e.g., the missing field is genuinely absent, the arithmetic error is genuinely in the PDF);
   - the expected flags are correct.
   - This step **catches generation errors before the pilot** and is recorded as a ground-truth verification log.

4. **Separation at scoring time.** The extraction pipeline output and the ground-truth file are stored in **separate directories** with separate access. The extractor operator does **not** have access to the ground truth. The scorer compares the two.

### 4.3 Ground-truth schema (per document)

```
document_id:            string
scenario_tag:           Easy | Normal | Difficult
feature_tags:           [string]            # e.g., "missing-field", "duplicate", "arithmetic-error"
source_file:            string               # filename of the rendered PDF
source_sha256:          string
configured_expected_vat_rate: number        # dataset-designer test parameter (e.g., 5%); a test expectation, not a legal determination
fields:                 {                     # per supported field; state ∈ {PRESENT, MISSING, AMBIGUOUS, NOT_APPLICABLE, NOT_EXTRACTED}
  vendor_name:          { value: string | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, reason: string }
  vendor_address:       { value: string | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, reason: string }
  vendor_trn:           { value: string | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, reason: string }   # synthetic 15-digit format (C-07)
  invoice_number:       { value: string | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, reason: string }
  invoice_date:         { value: "YYYY-MM-DD" | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, reason: string }
  due_date:             { value: "YYYY-MM-DD" | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: optional, reason: string }
  currency:             { value: "AED" | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, reason: string }
  payment_terms:        { value: string | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: optional, reason: string }
  line_description:     { value: string | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, reason: string }   # applicable if invoice has >=1 line item
  quantity:             { value: number | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, reason: string }
  unit_price:           { value: number | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, reason: string }
  line_total:           { value: number | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, reason: string }
  subtotal:             { value: number | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, reason: string }
  vat_rate:             { value: number | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, reason: string }   # applicable if invoice is VAT-bearing
  vat_amount:           { value: number | MISSING | AMBIGUOUS | NOT_APPLICABLE | NOT_EXTRACTED, classification: conditional, reason: string }
  grand_total:          { value: number | MISSING | AMBIGUOUS | NOT_EXTRACTED, classification: required, reason: string }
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
| C-02: field classification (required/optional/conditional/missing-field-test) and PRESENT/MISSING/AMBIGUOUS/NOT_APPLICABLE states consistent with the pilot design? | **Yes.** §4.3 schema (matches pilot design §3.1). |
| C-05: duplicate-relationship ground truth recorded; triple counted as 3 pairs (denominator = 5 duplicate pairs)? | **Yes.** §2, §4.3 `duplicate_relationships`. |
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
