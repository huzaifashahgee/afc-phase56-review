# Stage 1.2 Pilot — Dataset Design (50 Synthetic Invoices)

This document specifies the 50 synthetic invoices that make up the Stage 1.2
evaluation pilot. All invoices are **synthetic**: fictional suppliers, fictional
line items, and reportlab-generated PDFs. No real customer invoices, personal
names, telephone numbers, emails, registration numbers, or vehicle identifiers
are used.

The design is **approval-ready**. The actual PDFs and the filled ground-truth
records are produced during implementation (see `IMPLEMENTATION-PLAN.md`),
**after** this design is approved and **before** the pilot is run. Ground-truth
records are authored independently of the fixture generator so that scoring is
not circular.

## 1. Category allocation (5 categories × 10 invoices = 50)

| Category | Code | Count | IDs | Purpose |
|----------|------|:-----:|-----|---------|
| Standard supplier invoices | `ST` | 10 | ST-01 … ST-10 | Clean, well-structured invoices across diverse suppliers; baseline extraction & validation accuracy. |
| Automotive repair invoices | `AR` | 10 | AR-01 … AR-10 | Garage-style layouts (paired labels, S.No tables, multi-line headers); real-world layout stress. |
| Alternative table layouts | `AL` | 10 | AL-01 … AL-10 | Non-standard column orders, missing/renamed columns, landscape, summary blocks; layout generalisation. |
| VAT and discount variations | `VT` | 10 | VT-01 … VT-10 | Tax-rate and discount-semantics coverage; zero-rated, multi-rate, explicit-zero vs absent. |
| Incomplete / ambiguous / inconsistent | `IA` | 10 | IA-01 … IA-10 | Missing fields, ambiguous dates, deliberately wrong arithmetic; review-trigger correctness. |

## 2. Diversity matrix (cross-cutting)

Every dimension below is varied across the 50 invoices so that no single
layout, format, or scenario dominates the measured accuracy.

| Dimension | Variants exercised |
|-----------|--------------------|
| **Supplier names** | 50 distinct fictional supplier names (LLC / FZ-LLC / Ltd / Co / Trading / Supplies / Services variants across UAE city names: Dubai, Abu Dhabi, Sharjah, Ajman, Ras Al Khaimah, Jebel Ali FZ). |
| **Document layouts** | standard_table, garage_paired, alt_col_order, alt_no_serial, alt_landscape, summary_block, compact_table. |
| **Date formats** | ISO `YYYY-MM-DD`; `DD/MM/YYYY`; `MM/DD/YYYY` (ambiguous); `DD.MM.YYYY`; `Month DD, YYYY` (e.g. `June 29, 2026`); `DD-Mon-YYYY`. |
| **Invoice-number formats** | `INV-2026-0001`; `INV 82`; `#4501`; `INV/2026/78`; `INV-2026-0042`; `BILL-778`; absent (missing). |
| **Line-item counts** | 1, 2, 3, 4, 5, 6, 8 line items (varied per invoice; most have 3–6). |
| **Discounts** | explicit zero (`0.00`); non-zero line discount; non-zero invoice-level discount; absent discount column; mixed (some lines zero, some non-zero). |
| **VAT** | explicitly stated 5% / 10% / 15% / 0%; zero-rated; VAT present but rate absent on a line; VAT entirely absent (MISSING, never zero). |
| **Payment / balance** | fully unpaid (amount_due = total); fully paid (amount_due = 0.00); partial payment; overpayment (amount_due negative / credit); amount_due absent. |
| **Arithmetic** | correct arithmetic; deliberately wrong total; deliberately wrong VAT; deliberately wrong line total; subtotal ≠ line sum. |
| **Completeness** | complete; missing invoice number; missing TRN; missing currency; missing VAT; ambiguous date; partial line data; corrupted/image-only edge cases. |

## 3. Per-invoice manifest

Each row below is one pilot invoice. `W` marks fields drawn **intentionally
wrong** (the processor must report FAIL for the corresponding check). `MR`
marks expected **M**ISSING / **A**MBIGUOUS review-triggering fields.

### Category A — Standard supplier invoices (ST-01 … ST-10)

Clean invoices; baseline accuracy. VAT and discounts explicitly present unless noted.

| ID | Supplier (fictional) | Layout | Date format | Inv # format | Lines | VAT | Discount | Payment | Notes |
|----|----------------------|--------|-------------|-------------|:-----:|-----|----------|---------|-------|
| ST-01 | Novar Trading LLC | standard_table | ISO | INV-2026-0001 | 3 | 5% | line disc | unpaid | Baseline: full field coverage. |
| ST-02 | Lumen Supplies FZ-LLC | standard_table | DD/MM/YYYY | INV 2026-002 | 4 | 5% | invoice disc | partial | Invoice-level discount present. |
| ST-03 | Cirrus Goods Co | standard_table | Month DD, YYYY | #1042 | 5 | 10% | line disc | unpaid | 10% VAT rate variant. |
| ST-04 | Meridian Trading LLC | standard_table | ISO | INV/2026/18 | 3 | 5% | explicit zero | fully paid | amount_due = 0.00; explicit zero discount. |
| ST-05 | Solstice Industrial | standard_table | DD.MM.YYYY | BILL-331 | 6 | 15% | line disc | partial | 15% VAT rate variant. |
| ST-06 | Atlas Components Ltd | standard_table | ISO | INV-2026-0077 | 2 | 5% | absent disc col | unpaid | No discount column (discount MISSING). |
| ST-07 | Polaris Distributors | standard_table | Month DD, YYYY | INV-2026-0088 | 4 | 5% | line disc | partial | Standard multi-line. |
| ST-08 | Zenith Parts FZ-LLC | standard_table | DD/MM/YYYY | INV 2026-009 | 3 | 5% | explicit zero | unpaid | Explicit zero line discounts. |
| ST-09 | Vertex Manufacturing | standard_table | ISO | INV-2026-0101 | 5 | 10% | line disc | partial | 10% VAT; mixed zero/non-zero discounts. |
| ST-10 | Horizon Trading Co | standard_table | DD-Mon-YYYY | INV-2026-0110 | 3 | 5% | line disc | overpaid | Overpayment: amount_due < 0 (credit). |

### Category B — Automotive repair invoices (AR-01 … AR-10)

Garage-style layout (paired `Tax Invoice No:`/`Dated:` labels, S.No table,
`Price (AED)`/`Amount (AED)` multi-line headers). Parts + labour lines.

| ID | Supplier (fictional) | Layout | Date format | Inv # format | Lines | VAT | Discount | Payment | Notes |
|----|----------------------|--------|-------------|-------------|:-----:|-----|----------|---------|-------|
| AR-01 | Example Auto Repair LLC | garage_paired | Month DD, YYYY | INV 82 | 6 | absent (MISSING) | line disc | partial | Reproduces Stage 1.1 garage layout; VAT absent. |
| AR-02 | Gulf Auto Services | garage_paired | ISO | INV 91 | 5 | 5% | line disc | unpaid | Garage layout WITH explicit VAT. |
| AR-03 | Desert Car Care FZ-LLC | garage_paired | DD/MM/YYYY | INV 93 | 4 | absent (MISSING) | explicit zero | unpaid | VAT absent; zero line discounts. |
| AR-04 | Metro Vehicle Repair | garage_paired | Month DD, YYYY | INV 94 | 7 | 5% | line disc | partial | More lines; parts + labour mix. |
| AR-05 | Apex Motor Works | garage_paired | ISO | INV 95 | 5 | 10% | line disc | unpaid | 10% VAT on garage layout. |
| AR-06 | Summit Auto Parts | garage_paired | DD.MM.YYYY | INV 96 | 3 | absent (MISSING) | absent disc col | unpaid | VAT + discount both absent. |
| AR-07 | Bay Auto Care LLC | garage_paired | Month DD, YYYY | INV 97 | 6 | 5% | line disc | partial | Standard garage with VAT. |
| AR-08 | Oasis Vehicle Services | garage_paired | ISO | INV 98 | 4 | absent (MISSING) | line disc | partial | VAT absent; partial payment. |
| AR-09 | Falcon Auto Trading | garage_paired | DD/MM/YYYY | INV 99 | 5 | 5% | explicit zero | unpaid | Zero line discounts, VAT present. |
| AR-10 | Pearl Garage FZ-LLC | garage_paired | Month DD, YYYY | INV 100 | 8 | 5% | line disc | unpaid | Largest garage invoice (8 lines). |

### Category C — Alternative table layouts (AL-01 … AL-10)

Non-standard column orders / structures to test layout generalisation.

| ID | Supplier (fictional) | Layout | Date format | Inv # format | Lines | VAT | Discount | Payment | Notes |
|----|----------------------|--------|-------------|-------------|:-----:|-----|----------|---------|-------|
| AL-01 | Kestrel Supplies LLC | alt_col_order | ISO | INV-2026-0201 | 4 | 5% | line disc | unpaid | Columns reordered (Tax columns before Discount). |
| AL-02 | Orion Trading FZ-LLC | alt_no_serial | ISO | INV-2026-0202 | 3 | 5% | line disc | unpaid | No S.No column; serial_number NOT_APPLICABLE. |
| AL-03 | Lynx Industrial Co | alt_landscape | ISO | INV-2026-0203 | 6 | 5% | line disc | partial | Landscape orientation; wider table. |
| AL-04 | Heron Distributors LLC | summary_block | Month DD, YYYY | INV-2026-0204 | 5 | 5% | line disc | unpaid | Summary table separate from line table. |
| AL-05 | Falcon Goods FZ-LLC | compact_table | ISO | INV-2026-0205 | 4 | 5% | line disc | unpaid | Compact single table, small font. |
| AL-06 | Raven Supplies Ltd | alt_col_order | DD/MM/YYYY | INV-2026-0206 | 3 | 10% | line disc | unpaid | Reordered columns + 10% VAT. |
| AL-07 | Swan Trading LLC | alt_no_serial | Month DD, YYYY | INV-2026-0207 | 5 | 5% | explicit zero | unpaid | No serial; explicit zero discounts. |
| AL-08 | Dove Industrial FZ-LLC | alt_landscape | ISO | INV-2026-0208 | 7 | 5% | line disc | partial | Landscape, 7 lines. |
| AL-09 | Wren Components Co | summary_block | DD.MM.YYYY | INV-2026-0209 | 4 | 15% | line disc | unpaid | Summary block + 15% VAT. |
| AL-10 | Jay Distributors LLC | compact_table | ISO | INV-2026-0210 | 3 | 5% | absent disc col | unpaid | Compact table; no discount column. |

### Category D — VAT and discount variations (VT-01 … VT-10)

Focused on tax-rate and discount-semantics coverage.

| ID | Supplier (fictional) | Layout | Date format | Inv # format | Lines | VAT | Discount | Payment | Notes |
|----|----------------------|--------|-------------|-------------|:-----:|-----|----------|---------|-------|
| VT-01 | Onyx Trading LLC | standard_table | ISO | INV-2026-0301 | 3 | 0% (zero-rated) | line disc | unpaid | Zero-rated: explicit 0% VAT, total = subtotal. |
| VT-02 | Jasper Supplies FZ-LLC | standard_table | ISO | INV-2026-0302 | 4 | 5% | explicit zero | unpaid | Explicit zero invoice-level + line discounts. |
| VT-03 | Amber Goods Co | standard_table | DD/MM/YYYY | INV-2026-0303 | 3 | absent (MISSING) | line disc | unpaid | VAT absent → MISSING, never zero; total check SKIPPED. |
| VT-04 | Cobalt Trading LLC | standard_table | ISO | INV-2026-0304 | 5 | mixed rates | line disc | unpaid | Mixed 5%/10% line rates; VAT reconciliation AMBIGUOUS. |
| VT-05 | Ruby Industrial FZ-LLC | standard_table | Month DD, YYYY | INV-2026-0305 | 4 | 5% | absent disc col | unpaid | No discount column; discount MISSING. |
| VT-06 | Emerald Supplies Ltd | standard_table | ISO | INV-2026-0306 | 3 | 10% | line disc | partial | 10% VAT. |
| VT-07 | Topaz Trading LLC | standard_table | ISO | INV-2026-0307 | 4 | 15% | line disc | unpaid | 15% VAT. |
| VT-08 | Amethyst Goods FZ-LLC | standard_table | DD/MM/YYYY | INV-2026-0308 | 3 | 5% | invoice disc ≠ line sum | unpaid | Invoice-level discount differs from line sum → AMBIGUOUS. |
| VT-09 | Opal Supplies Co | standard_table | ISO | INV-2026-0309 | 5 | 5% | explicit zero | partial | Explicit zero VAT on one line; rate-present check. |
| VT-10 | Jade Trading LLC | standard_table | Month DD, YYYY | INV-2026-0310 | 4 | absent (MISSING) | explicit zero | unpaid | VAT absent + explicit zero discounts. |

### Category E — Incomplete / ambiguous / inconsistent (IA-01 … IA-10)

Designed to trigger review; the processor must report FAIL/AMBIGUOUS/SKIPPED
correctly and never a false PASS.

| ID | Supplier (fictional) | Layout | Date format | Inv # format | Lines | VAT | Discount | Payment | Wrong / Review | Notes |
|----|----------------------|--------|-------------|-------------|:-----:|-----|----------|---------|----------------|-------|
| IA-01 | Hazel Supplies LLC | standard_table | ISO | absent | 3 | 5% | line disc | unpaid | MR: invoice_number | Missing invoice number. |
| IA-02 | Walnut Trading FZ-LLC | standard_table | 12/01/2026 (amb) | INV-2026-0402 | 3 | 5% | line disc | unpaid | MR: invoice_date AMBIGUOUS | Ambiguous date (DD/MM vs MM/DD both ≤ 12). |
| IA-03 | Chestnut Goods Co | standard_table | ISO | INV-2026-0403 | 3 | 5% | line disc | unpaid | W: total (+10) | Deliberately wrong total → total_reconciliation FAIL. |
| IA-04 | Magnolia Supplies LLC | standard_table | ISO | INV-2026-0404 | 3 | 5% (wrong) | line disc | unpaid | W: vat_amount | Deliberately wrong VAT → vat_reconciliation FAIL. |
| IA-05 | Hawthorn Trading FZ-LLC | standard_table | ISO | INV-2026-0405 | 3 | absent (MISSING) | line disc | unpaid | MR: vat_amount MISSING | VAT absent → vat/total reconciliation SKIPPED. |
| IA-06 | Sycamore Industrial Co | standard_table | ISO | INV-2026-0406 | 4 | 5% | line disc | unpaid | W: line_items[2].line_total | Wrong line total → line_3_arithmetic FAIL. |
| IA-07 | Willow Supplies LLC | standard_table | ISO | INV-2026-0407 | 3 | 5% | line disc | unpaid | MR: supplier_trn MISSING | TRN absent. |
| IA-08 | Alder Trading FZ-LLC | standard_table | ISO | INV-2026-0408 | 2 | 5% | line disc | unpaid | MR: currency MISSING | Currency absent (no AED/USD/etc. token). |
| IA-09 | Birch Goods Co | standard_table | ISO | INV-2026-0409 | 3 | 5% | line disc | unpaid | W: subtotal (≠ line sum) | Subtotal inconsistent with line sum → subtotal **FAIL** (3 reliable aggregate candidates all disagree; see §4.1). |
| IA-10 | Maple Supplies LLC | (edge) | — | — | 0 | — | — | — | **OUT-OF-SCOPE** | **Image-only PDF (no extractable text). Stage 1.1 has no OCR.** Classified as an OUT-OF-SCOPE robustness test: the only scored outcome is "processed without crashing, all fields MISSING, review flagged." **Excluded from all extraction/line/validation accuracy denominators.** See §6. |

## 4. Arithmetic-integrity policy (single-fault)

- **Correct-arithmetic invoices (40):** every line total, subtotal, VAT, and
  total is internally consistent. The processor should report PASS on all
  applicable checks.
- **Deliberately-wrong invoices (IA-03, IA-04, IA-06, IA-09):** exactly **one**
  financial value is drawn incorrectly (single-fault design). The
  ground-truth `intentionally_wrong` array names that single wrong field, and a
  separate correct reference value is supplied (`true_total` / `true_vat` /
  `line_items[i].true_line_total`) so the scoring harness can confirm the
  processor FAILs the correct check **and** does not falsely PASS it.
- **Missing-VAT invoices (AR-01, AR-03, AR-06, AR-08, VT-03, VT-10, IA-05):**
  VAT is absent. The processor must report VAT MISSING (never zero) and SKIPPED
  total reconciliation (never PASS merely because total == subtotal).
- **Zero-rated invoices (VT-01):** VAT is explicitly 0%. The processor must
  report EXTRACTED 0 VAT (distinct from MISSING).

### 4.1 Single-fault expected results (verification that no unintended second error is introduced)

For each deliberately-wrong invoice, the wrong value is drawn so that **only
one** check FAILs and every other check PASSes (or SKIPPED for an absent
required input). This table is the expected-result contract the ground-truth
author must honour; the pre-flight check enforces that `intentionally_wrong`
has exactly one entry.

| Invoice | Wrong field | Drawn so that... | Expected FAIL | Expected PASS (other checks) | Correct reference supplied |
|---------|-------------|-------------------|---------------|-------------------------------|---------------------------|
| IA-03 | `total` (+10) | subtotal, VAT, lines, amount_due all drawn correct & consistent; only the grand total is inflated. amount_due = drawn total (unpaid) so `amount_due_consistency` still passes. | `total_reconciliation` | `subtotal_reconciliation`, `vat_reconciliation`, all `line_N_arithmetic`, `amount_due_consistency` | `true_total` |
| IA-04 | `vat_amount` (wrong) | total drawn = subtotal + discount + **wrong** VAT, so the total is internally consistent with the drawn (wrong) VAT. | `vat_reconciliation` | `subtotal_reconciliation`, `total_reconciliation`, all `line_N_arithmetic`, `amount_due_consistency` | `true_vat` |
| IA-06 | `line_items[2].line_total` | subtotal and total drawn from the **correct** computation (gross − line discounts + VAT), NOT from the sum of drawn line totals, so subtotal/total remain consistent; only line 3's total is wrong. | `line_3_arithmetic` | `subtotal_reconciliation`, `vat_reconciliation`, `total_reconciliation`, other `line_N_arithmetic`, `amount_due_consistency` | `line_items[2].true_line_total` |
| IA-09 | `subtotal` (≠ line sum) | total drawn from the **correct** line-aggregate computation (gross − line discounts + VAT), so `total_reconciliation` passes despite the wrong subtotal; only the subtotal is wrong. With 3 complete lines (qty, unit_price, discount, tax_amount, line_total all drawn), Stage 1.1 `_line_aggregates` yields **three reliable candidates** (gross, net_pretax, net_posttax); the wrong subtotal matches none, so the `len(candidates) >= 2` branch fires → **FAIL** (genuine discrepancy, not AMBIGUOUS). | `subtotal_reconciliation` | `vat_reconciliation`, `total_reconciliation`, all `line_N_arithmetic`, `amount_due_consistency` | correct subtotal recomputed from lines (pre-flight) |

**Why this avoids unintended errors:** in each case the wrong field is isolated
by drawing the other summary values from the correct line-aggregate computation
rather than from the wrong value. The processor extracts the wrong value
faithfully (it must not silently "correct" it) and the FAIL is attributed to
exactly the intended check.

## 5. Independence of ground truth

Ground-truth records are authored **before** the processor is run and
**independently** of the fixture generator: the record states what the document
*should* contain, and the generator produces a document that matches. During
implementation, the generator and the ground-truth author cross-check each
other, but the ground-truth JSON is the scored artefact — if a generated PDF
disagrees with its ground-truth record, the PDF is regenerated (never the
ground truth), preserving the independence of the evaluation.

## 6. Out-of-scope tests

**IA-10 (image-only PDF) is an OUT-OF-SCOPE robustness test.** Stage 1.1 does
not support OCR and does not extract text from image-only pages. IA-10 has no
text layer, so there is nothing to extract; measuring "extraction accuracy"
against it would be meaningless and would corrupt the accuracy denominators.

Handling:

- The record carries `out_of_scope: true` (schema-enforced boolean).
- IA-10 is **excluded from** all extraction-accuracy, line-item-accuracy, and
  financial-validation-accuracy denominators.
- IA-10 is **not** treated as an ordinary extraction failure and is **not**
  counted as a successful extraction.
- IA-10 is reported **only** in the **out-of-scope processing results**
  category (see `SCORING-METHODOLOGY.md`): the sole scored outcome is that the
  processor handles it without crashing, returns all fields MISSING, emits no
  false PASS, and flags the invoice for human review.
- No other invoice in the 50 is out-of-scope; all 49 remaining invoices are
  in-scope for normal accuracy measurement.

## 7. Manifest distinctness verification

Each of the 50 invoices has a distinct primary test purpose, verified against
the manifest:

- **ST-01…ST-10** each vary supplier, date format, invoice-number format, VAT
  rate (5/10/15%), discount style, and payment scenario — no two share the same
  (layout, date-format, VAT, discount, payment) combination.
- **AR-01…AR-10** each vary VAT presence (present/absent), VAT rate, discount
  style, line count (3–8), and payment scenario across the garage layout.
- **AL-01…AL-10** each exercise a distinct layout variant or column convention
  (reorder, no-serial, landscape, summary-block, compact, with/without discount
  column), combined with distinct suppliers and VAT rates.
- **VT-01…VT-10** each isolate a distinct tax/discount semantic: zero-rated,
  explicit-zero, missing-VAT, mixed-rate, absent-discount-column, 10%/15%
  rates, invoice-level-vs-line discount divergence, explicit-zero-with-rate.
- **IA-01…IA-10** each triggers a distinct review condition: missing invoice
  number, ambiguous date, wrong total, wrong VAT, missing VAT, wrong line total,
  missing TRN, missing currency, wrong subtotal, out-of-scope image-only.

The four deliberately-wrong invoices (IA-03, IA-04, IA-06, IA-09) each isolate a
**different** fault (total / VAT / line total / subtotal), so their expected
FAILs are mutually distinct and each has a uniquely defined expected result per
§4.1.
