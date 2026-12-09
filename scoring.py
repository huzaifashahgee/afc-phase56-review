#!/usr/bin/env python3
"""
Stage 1.2 — Phase 4: Pilot Scoring Engine.

Compares a processor's JSON output (parsed into the Stage 1.1
``ProcessingResult`` model) against an independently authored ground-truth
record, and computes the seven documented metrics defined in
``SCORING-METHODOLOGY.md``:

  M1  Normal in-scope extraction accuracy
  M2  Missing-field detection accuracy
  M3  Ambiguity detection accuracy
  M4  Line-item extraction accuracy (+ line-count, line-order sub-metrics)
  M5  Financial validation accuracy
  M6  False-PASS — two separate rates (Rate A, Rate B) + invented-zero
  M7  Out-of-scope processing results (robustness)

This module is a pure scoring engine: it takes a ground-truth record (dict)
and a parsed ``ProcessingResult`` (or an out-of-scope outcome) and returns a
score dict. It does NOT read PDFs, does NOT call ``process_invoice``, does NOT
modify ground truth or Stage 1.1, and does NOT run the pilot.

All denominators exclude out-of-scope tests (IA-10) and excluded fields, per
``SCORING-METHODOLOGY.md`` §6.0. Excluded items are never counted as successes.
"""

from __future__ import annotations

import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Optional

import afc_invoice.models as M

# --------------------------------------------------------------------------- #
# Field definitions
# --------------------------------------------------------------------------- #
TOP_LEVEL_FIELDS = [
    "supplier_name", "supplier_address", "supplier_trn", "invoice_number",
    "invoice_date", "due_date", "currency", "po_number", "subtotal",
    "discount", "vat_amount", "total", "paid_amount", "amount_due",
    "balance_due",
]

MONEY_FIELDS = {
    "subtotal", "discount", "vat_amount", "total", "paid_amount",
    "amount_due", "balance_due",
}

LINE_CELL_FIELDS = [
    "description", "quantity", "unit_price", "discount", "tax_rate",
    "tax_amount", "line_total", "serial_number",
]

# Money fields among line cells (everything except description and serial_number).
LINE_MONEY_CELLS = {
    "quantity", "unit_price", "discount", "tax_rate", "tax_amount",
    "line_total",
}

CHECK_RESULT_PASS = "PASS"
NON_PASS_RESULTS = {"FAIL", "AMBIGUOUS", "SKIPPED", "WARNING"}


# --------------------------------------------------------------------------- #
# Normalisation
# --------------------------------------------------------------------------- #
def normalize_money(value: Any) -> Optional[Decimal]:
    """Normalise a monetary value: strip whitespace and thousands separators,
    return a ``Decimal`` (or ``None``)."""
    if value is None:
        return None
    s = str(value).strip()
    if s == "" or s.lower() in ("none", "null"):
        return None
    s = s.replace(",", "")
    try:
        return Decimal(s)
    except (InvalidOperation, ValueError):
        return None


def normalize_text(value: Any) -> Optional[str]:
    """Normalise a text value: strip leading/trailing whitespace."""
    if value is None:
        return None
    s = str(value).strip()
    return s if s != "" else None


def is_zero(value: Any) -> bool:
    """True if a normalised value is a zero decimal (0, 0.00, ...)."""
    d = normalize_money(value)
    return d is not None and d == Decimal("0")


def values_equal(field_name: str, a: Any, b: Any) -> bool:
    """Compare two values for a given field, using the appropriate normalisation."""
    if field_name in MONEY_FIELDS or field_name in LINE_MONEY_CELLS:
        da, db = normalize_money(a), normalize_money(b)
        return da is not None and db is not None and da == db
    return normalize_text(a) == normalize_text(b)


# --------------------------------------------------------------------------- #
# Expectation derivation (ground-truth -> expected status + value)
# --------------------------------------------------------------------------- #
def derive_top_level_expectation(gt_record: dict, field_name: str):
    """Derive the expected status and value for a top-level field.

    Returns (expected_status, expected_value) or (None, None) when the ground
    truth defines no expectation for the field (not scored).

    Precedence: explicit expected_* arrays first, then non-null value.
    """
    missing = set(gt_record.get("expected_missing_fields", []))
    ambiguous = set(gt_record.get("expected_ambiguous_fields", []))
    not_applicable = set(gt_record.get("expected_not_applicable_fields", []))

    if field_name in not_applicable:
        return "NOT_APPLICABLE", None
    if field_name in ambiguous:
        return "AMBIGUOUS", gt_record.get(field_name)
    if field_name in missing:
        return "MISSING", None
    val = gt_record.get(field_name)
    if val is not None:
        return "EXTRACTED", val
    return None, None


def derive_line_cell_expectation(gt_line: dict, layout: str, field_name: str):
    """Derive the expected status and value for a line-item cell (Rule 8).

    Returns (expected_status, expected_value).
    """
    val = gt_line.get(field_name)
    if field_name == "serial_number":
        if val is not None:
            return "EXTRACTED", val
        # null serial_number: NOT_APPLICABLE on no-serial layout, MISSING otherwise
        if layout == "alt_no_serial":
            return "NOT_APPLICABLE", None
        return "MISSING", None
    if val is not None:
        return "EXTRACTED", val
    # null tax_rate / discount / line_total / etc. -> MISSING (never zero)
    return "MISSING", None


# --------------------------------------------------------------------------- #
# Processor-output access helpers
# --------------------------------------------------------------------------- #
def _proc_status(field_obj: Any) -> str:
    """Extract the status string from a Stage 1.1 Field/MoneyField object."""
    return field_obj.status.value


def _proc_value(field_name: str, field_obj: Any) -> Any:
    """Extract the value from a Stage 1.1 Field object, normalised."""
    return field_obj.value


def load_processor_result(json_path: str | Path) -> M.ProcessingResult:
    """Load and validate a processor JSON file into a ``ProcessingResult``.

    Parses via pydantic (proving schema compliance). Raises on invalid JSON or
    schema violation — the caller records the failure explicitly.
    """
    text = Path(json_path).read_text(encoding="utf-8")
    return M.ProcessingResult.model_validate_json(text)


# --------------------------------------------------------------------------- #
# Field-level scoring
# --------------------------------------------------------------------------- #
def score_top_level_field(
    gt_record: dict, field_name: str, processor_invoice: M.InvoiceData
) -> dict:
    """Score a single top-level field. Returns a score dict."""
    expected_status, expected_value = derive_top_level_expectation(gt_record, field_name)

    if expected_status is None:
        return {
            "field": field_name, "applicable": False, "matched": None,
            "expected_status": None, "processor_status": None,
            "expected_value": None, "processor_value": None, "error": None,
        }

    field_obj = getattr(processor_invoice, field_name)
    proc_status = _proc_status(field_obj)
    proc_value = _proc_value(field_name, field_obj)

    matched = False
    error = None

    if expected_status == "EXTRACTED":
        if proc_status == "EXTRACTED" and values_equal(field_name, proc_value, expected_value):
            matched = True
        elif proc_status == "EXTRACTED":
            error = "value_wrong"
        else:
            error = "missing_extraction"
    elif expected_status == "MISSING":
        if proc_status == "MISSING" and (proc_value is None or str(proc_value).strip() == ""):
            matched = True
        elif proc_status == "EXTRACTED":
            # Invented value when MISSING expected.
            error = "invented_zero" if is_zero(proc_value) else "status_wrong"
        else:
            error = "status_wrong"
    elif expected_status == "AMBIGUOUS":
        matched = (proc_status == "AMBIGUOUS")
        if not matched:
            error = "status_wrong"
    elif expected_status == "NOT_APPLICABLE":
        matched = (proc_status == "NOT_APPLICABLE")
        if not matched:
            error = "status_wrong"

    return {
        "field": field_name, "applicable": True, "matched": matched,
        "expected_status": expected_status, "processor_status": proc_status,
        "expected_value": expected_value, "processor_value": proc_value,
        "error": error,
    }


def score_top_level_fields(gt_record: dict, processor_invoice: M.InvoiceData) -> dict:
    """Score all top-level fields for one invoice."""
    scores = [score_top_level_field(gt_record, f, processor_invoice) for f in TOP_LEVEL_FIELDS]
    applicable = [s for s in scores if s["applicable"]]
    mismatches = [s for s in applicable if not s["matched"]]

    expected_extracted = [s for s in applicable if s["expected_status"] == "EXTRACTED"]
    expected_missing = [s for s in applicable if s["expected_status"] == "MISSING"]
    expected_ambiguous = [s for s in applicable if s["expected_status"] == "AMBIGUOUS"]
    expected_na = [s for s in applicable if s["expected_status"] == "NOT_APPLICABLE"]

    invented_zero = [
        s["field"] for s in expected_missing
        if s["processor_status"] == "EXTRACTED" and is_zero(s["processor_value"])
    ]

    return {
        "applicable": len(applicable),
        "matched": sum(1 for s in applicable if s["matched"]),
        "mismatches": mismatches,
        "expected_extracted": len(expected_extracted),
        "expected_extracted_matched": sum(1 for s in expected_extracted if s["matched"]),
        "expected_missing": len(expected_missing),
        "expected_missing_matched": sum(1 for s in expected_missing if s["matched"]),
        "expected_ambiguous": len(expected_ambiguous),
        "expected_ambiguous_matched": sum(1 for s in expected_ambiguous if s["matched"]),
        "expected_not_applicable": len(expected_na),
        "expected_not_applicable_matched": sum(1 for s in expected_na if s["matched"]),
        "invented_zero": invented_zero,
        "invented_value_fields": [
            s["field"] for s in expected_missing if s["processor_status"] == "EXTRACTED"
        ],
        "per_field": scores,
    }


# --------------------------------------------------------------------------- #
# Line-item scoring
# --------------------------------------------------------------------------- #
def score_line_items(gt_record: dict, processor_invoice: M.InvoiceData) -> dict:
    """Score line items: count, order, and per-cell."""
    layout = gt_record.get("layout", "")
    gt_lines = gt_record.get("line_items", [])
    proc_lines = processor_invoice.line_items

    line_count_match = len(proc_lines) == len(gt_lines)

    # Per-cell scoring (positional matching — descriptions are unique per invoice).
    applicable_cells = 0
    matched_cells = 0
    cell_mismatches = []
    descriptions_match = True

    # CORRECTION (audit #4): Missing expected lines contribute their expected
    # cells as UNMATCHED cells in the M4 denominator, so extraction accuracy
    # reflects the full expected population rather than only lines the processor
    # happened to emit. Line-count and line-order remain separate metrics.
    n = max(len(gt_lines), len(proc_lines))
    for j in range(n):
        gt_line = gt_lines[j] if j < len(gt_lines) else None
        proc_line = proc_lines[j] if j < len(proc_lines) else None

        if gt_line is None:
            # Extra processor line not in ground truth — not expected, not scored.
            continue

        if proc_line is None:
            # Expected line missing from processor output: count all its expected
            # cells as unmatched (denominator contribution), and mark line-count
            # mismatch. Line-order is only meaningful when counts match.
            for field_name in LINE_CELL_FIELDS:
                exp_status, exp_value = derive_line_cell_expectation(gt_line, layout, field_name)
                if field_name == "serial_number" and exp_status == "NOT_APPLICABLE":
                    continue
                applicable_cells += 1
                cell_mismatches.append({
                    "line": j + 1, "field": field_name,
                    "expected_status": exp_status, "processor_status": None,
                    "expected_value": exp_value, "processor_value": None,
                    "error": "missing_line_cell",
                })
            continue

        for field_name in LINE_CELL_FIELDS:
            exp_status, exp_value = derive_line_cell_expectation(gt_line, layout, field_name)

            # serial_number NOT_APPLICABLE on no-serial layout -> excluded
            if field_name == "serial_number" and exp_status == "NOT_APPLICABLE":
                continue

            proc_field_obj = getattr(proc_line, field_name)
            proc_status = _proc_status(proc_field_obj)
            proc_value = _proc_value(field_name, proc_field_obj)

            applicable_cells += 1
            matched = False
            error = None

            if exp_status == "EXTRACTED":
                if proc_status == "EXTRACTED" and values_equal(field_name, proc_value, exp_value):
                    matched = True
                elif proc_status == "EXTRACTED":
                    error = "value_wrong"
                else:
                    error = "missing_extraction"
            elif exp_status == "MISSING":
                if proc_status == "MISSING" and (proc_value is None or str(proc_value).strip() == ""):
                    matched = True
                elif proc_status == "EXTRACTED":
                    error = "invented_zero" if is_zero(proc_value) else "status_wrong"
                else:
                    error = "status_wrong"
            elif exp_status == "NOT_APPLICABLE":
                matched = (proc_status == "NOT_APPLICABLE")
                if not matched:
                    error = "status_wrong"

            if matched:
                matched_cells += 1
            else:
                cell_mismatches.append({
                    "line": j + 1, "field": field_name,
                    "expected_status": exp_status, "processor_status": proc_status,
                    "expected_value": exp_value, "processor_value": proc_value,
                    "error": error,
                })

            # Line-order check: description must match at this position.
            if field_name == "description" and not matched:
                descriptions_match = False

    # Line-order accuracy: correct if counts match and all descriptions match
    # in positional order.
    line_order_match = line_count_match and descriptions_match

    return {
        "line_count_expected": len(gt_lines),
        "line_count_actual": len(proc_lines),
        "line_count_match": line_count_match,
        "line_order_match": line_order_match,
        "applicable_cells": applicable_cells,
        "matched_cells": matched_cells,
        "mismatches": cell_mismatches,
    }


# --------------------------------------------------------------------------- #
# Check-level scoring
# --------------------------------------------------------------------------- #
def score_checks(gt_record: dict, processor_result: M.ProcessingResult) -> dict:
    """Score validation checks against expected_checks."""
    expected_checks = gt_record.get("expected_checks", {})
    proc_checks = {c.name: c.result.value for c in processor_result.validation}

    applicable = 0
    matched = 0
    mismatches = []
    false_pass_checks = []

    for check_name in sorted(expected_checks):
        exp_result = expected_checks[check_name]
        applicable += 1
        act_result = proc_checks.get(check_name)

        if act_result == exp_result:
            matched += 1
        else:
            mismatches.append({
                "check": check_name,
                "expected": exp_result,
                "actual": act_result,
            })
            # False validation PASS: processor reports PASS while expected non-PASS.
            if act_result == CHECK_RESULT_PASS and exp_result in NON_PASS_RESULTS:
                false_pass_checks.append(check_name)

    return {
        "applicable": applicable,
        "matched": matched,
        "mismatches": mismatches,
        "false_pass": false_pass_checks,
        "processor_check_names": sorted(proc_checks.keys()),
    }


# --------------------------------------------------------------------------- #
# Review-miss detection
# --------------------------------------------------------------------------- #
def detect_review_miss(gt_record: dict, processor_result: M.ProcessingResult) -> bool:
    """Detect a review-miss per SCORING-METHODOLOGY.md §8/§9.

    A review-miss occurs when the ground truth requires human review *for a
    specific reason* (some check expected FAIL/AMBIGUOUS/SKIPPED, or some
    important field expected MISSING/AMBIGUOUS) but the processor surfaced NO
    review-triggering signal:
      - no check with result FAIL / AMBIGUOUS / SKIPPED / WARNING, AND
      - no important field (one the ground truth expects MISSING or AMBIGUOUS)
        reported by the processor as MISSING or AMBIGUOUS.

    Invoices whose ground truth has no specific problem condition are not
    review-misses (human review is always required per the Stage 1.1 contract,
    but a review-miss only applies when a problem should have been surfaced).
    """
    if not gt_record.get("expected_review_required", False):
        return False

    expected_checks = gt_record.get("expected_checks", {})
    gt_missing = set(gt_record.get("expected_missing_fields", []))
    gt_ambiguous = set(gt_record.get("expected_ambiguous_fields", []))

    # Ground truth has a specific review-triggering condition?
    gt_has_check_problem = any(
        r in NON_PASS_RESULTS for r in expected_checks.values()
    )
    gt_has_field_problem = bool(gt_missing or gt_ambiguous)
    if not (gt_has_check_problem or gt_has_field_problem):
        # No specific problem condition -> no review-miss applies.
        return False

    # Processor surfaced a review trigger via checks?
    check_results = {c.result.value for c in processor_result.validation}
    has_check_trigger = bool(check_results & NON_PASS_RESULTS)

    # Processor surfaced a review trigger via important-field status?
    invoice = processor_result.invoice
    proc_field_trigger = False
    for f in (gt_missing | gt_ambiguous):
        field_obj = getattr(invoice, f, None)
        if field_obj is not None and field_obj.status.value in ("MISSING", "AMBIGUOUS"):
            proc_field_trigger = True
            break

    # Review-miss = required review but nothing surfaced the reason.
    return not has_check_trigger and not proc_field_trigger


# --------------------------------------------------------------------------- #
# Date-value sub-metric
# --------------------------------------------------------------------------- #
def score_date_value(gt_record: dict, processor_invoice: M.InvoiceData) -> Optional[bool]:
    """Score whether the extracted invoice date resolves to the expected ISO date.

    Returns True/False when ``expected_invoice_date_iso`` is supplied, else None.
    """
    expected_iso = gt_record.get("expected_invoice_date_iso")
    if expected_iso is None:
        return None
    proc_value = processor_invoice.invoice_date.value
    return normalize_text(proc_value) == normalize_text(expected_iso)


# --------------------------------------------------------------------------- #
# Per-invoice scoring
# --------------------------------------------------------------------------- #
def score_invoice(gt_record: dict, processor_result: M.ProcessingResult) -> dict:
    """Score one in-scope invoice: fields, line items, checks, review-miss, date."""
    rid = gt_record["id"]
    invoice = processor_result.invoice

    field_score = score_top_level_fields(gt_record, invoice)
    line_score = score_line_items(gt_record, invoice)
    check_score = score_checks(gt_record, processor_result)
    review_miss = detect_review_miss(gt_record, processor_result)
    date_match = score_date_value(gt_record, invoice)

    return {
        "id": rid,
        "category": gt_record.get("category"),
        "out_of_scope": False,
        "status": "scored",
        "fields": field_score,
        "line_items": line_score,
        "checks": check_score,
        "review_miss": review_miss,
        "date_value_match": date_match,
        "page_count": processor_result.page_count,
        "extractable_text_length": processor_result.extractable_text_length,
    }


def score_out_of_scope(gt_record: dict, robustness_outcome: dict) -> dict:
    """Score an out-of-scope invoice (IA-10). The sole scored outcome is a
    robustness result (metric 7).

    CORRECTION (audit #6): the review-flag is NOT hard-coded as a pass
    criterion. Stage 1.1's ``process_invoice`` raises
    ``UnsupportedDocumentError`` for an image-only PDF and produces NO
    ``ProcessingResult`` — so the processor cannot demonstrate an explicit
    review flag or "all fields MISSING" (there is no output to read). The
    robustness metric therefore verifies only what the processor can actually
    demonstrate:
      - graceful: the UnsupportedDocumentError was raised and caught (no crash)
      - no_false_pass: no ProcessingResult was fabricated, so no false PASS

    ``review_flagged`` is recorded as ``None`` ("not demonstrated by the
    processor") rather than assumed True. The methodology is revised so the
    metric accurately describes the processor's observable behaviour.
    """
    rid = gt_record["id"]
    graceful = robustness_outcome.get("graceful", False)
    no_false_pass = robustness_outcome.get("no_false_pass", True)
    # Review flag is NOT hard-coded: the processor raises before producing a
    # result, so no explicit review flag is demonstrated.
    review_flagged = robustness_outcome.get("review_flagged")  # may be None

    robustness_pass = graceful and no_false_pass

    return {
        "id": rid,
        "category": gt_record.get("category"),
        "out_of_scope": True,
        "status": "out_of_scope",
        "exception_type": robustness_outcome.get("exception_type"),
        "graceful": graceful,
        "review_flagged": review_flagged,
        "review_flag_demonstrated": review_flagged is True,
        "no_false_pass": no_false_pass,
        "robustness_pass": robustness_pass,
        "methodology_note": (
            "Robustness verified via graceful UnsupportedDocumentError handling "
            "and absence of a fabricated result. Review-flag is not a "
            "processor-demonstrated property for image-only input (no "
            "ProcessingResult is produced)."
        ),
        "fields": {"applicable": 0, "matched": 0, "mismatches": []},
        "line_items": {"applicable_cells": 0, "matched_cells": 0, "mismatches": []},
        "checks": {"applicable": 0, "matched": 0, "mismatches": [], "false_pass": []},
        "review_miss": False,
        "date_value_match": None,
    }


# --------------------------------------------------------------------------- #
# Aggregation
# --------------------------------------------------------------------------- #
def _rate(numerator: int, denominator: int) -> Optional[float]:
    """Compute a rate, returning None for empty denominators."""
    if denominator == 0:
        return None
    return numerator / denominator


def aggregate(per_invoice_scores: list[dict]) -> dict:
    """Aggregate per-invoice scores into the seven metrics + per-category.

    Excludes out-of-scope invoices from metrics 1-6 denominators.
    """
    in_scope = [s for s in per_invoice_scores if not s.get("out_of_scope")]
    out_of_scope = [s for s in per_invoice_scores if s.get("out_of_scope")]
    processing_errors = [s for s in in_scope if s.get("status") == "processing_error"]
    scored = [s for s in in_scope if s.get("status") == "scored"]

    # CORRECTION (audit #3): processing coverage is reported separately, and a
    # pilot with any in-scope processing failure is marked INCOMPLETE so that
    # headline accuracy figures are not misleadingly presented as a complete
    # result. Accuracy metrics are still computed over successfully-scored
    # invoices (never silently inflated by excluding failures from the
    # denominator — the failures are reported explicitly and separately).
    in_scope_total = len(in_scope)
    processing_coverage = {
        "in_scope_total": in_scope_total,
        "processed_successfully": len(scored),
        "processing_errors": len(processing_errors),
        "coverage_rate": _rate(len(scored), in_scope_total),
    }
    pilot_incomplete = len(processing_errors) > 0

    # ---- Metric 1: Normal in-scope extraction accuracy ----
    m1_num = sum(s["fields"]["expected_extracted_matched"] for s in scored)
    m1_den = sum(s["fields"]["expected_extracted"] for s in scored)

    # ---- Metric 2: Missing-field detection accuracy ----
    m2_num = sum(s["fields"]["expected_missing_matched"] for s in scored)
    m2_den = sum(s["fields"]["expected_missing"] for s in scored)

    # ---- Metric 3: Ambiguity detection accuracy ----
    m3_num = sum(s["fields"]["expected_ambiguous_matched"] for s in scored)
    m3_den = sum(s["fields"]["expected_ambiguous"] for s in scored)

    # ---- Metric 4: Line-item extraction accuracy ----
    m4_cells_num = sum(s["line_items"]["matched_cells"] for s in scored)
    m4_cells_den = sum(s["line_items"]["applicable_cells"] for s in scored)
    # line-count accuracy (in-scope invoices with line items)
    with_lines = [s for s in scored if s["line_items"]["line_count_expected"] > 0]
    lc_num = sum(1 for s in with_lines if s["line_items"]["line_count_match"])
    lc_den = len(with_lines)
    # line-order accuracy
    lo_num = sum(1 for s in with_lines if s["line_items"]["line_order_match"])
    lo_den = len(with_lines)

    # ---- Metric 5: Financial validation accuracy ----
    m5_num = sum(s["checks"]["matched"] for s in scored)
    m5_den = sum(s["checks"]["applicable"] for s in scored)

    # ---- Metric 6: False-PASS (two separate rates) ----
    rate_a_num = sum(len(s["checks"]["false_pass"]) for s in scored)
    rate_a_den = m5_den  # all applicable validation checks

    rate_b_num = sum(len(s["fields"]["invented_value_fields"]) for s in scored)
    rate_b_den = m2_den  # all applicable expected-MISSING fields

    invented_zero_count = sum(len(s["fields"]["invented_zero"]) for s in scored)

    # ---- Metric 7: Out-of-scope processing results ----
    m7_pass = sum(1 for s in out_of_scope if s.get("robustness_pass"))
    m7_total = len(out_of_scope)

    # ---- Date-value sub-metric ----
    date_scores = [s["date_value_match"] for s in scored if s["date_value_match"] is not None]
    date_num = sum(1 for d in date_scores if d)
    date_den = len(date_scores)

    # ---- Review-miss ----
    review_miss_count = sum(1 for s in scored if s.get("review_miss"))

    overall = {
        "M1_normal_extraction_accuracy": {
            "matched": m1_num, "denominator": m1_den,
            "rate": _rate(m1_num, m1_den),
        },
        "M2_missing_field_detection": {
            "matched": m2_num, "denominator": m2_den,
            "rate": _rate(m2_num, m2_den),
        },
        "M3_ambiguity_detection": {
            "matched": m3_num, "denominator": m3_den,
            "rate": _rate(m3_num, m3_den),
        },
        "M4_line_item_accuracy": {
            "cells_matched": m4_cells_num, "cells_denominator": m4_cells_den,
            "cells_rate": _rate(m4_cells_num, m4_cells_den),
            "line_count_matched": lc_num, "line_count_denominator": lc_den,
            "line_count_rate": _rate(lc_num, lc_den),
            "line_order_matched": lo_num, "line_order_denominator": lo_den,
            "line_order_rate": _rate(lo_num, lo_den),
        },
        "M5_financial_validation_accuracy": {
            "matched": m5_num, "denominator": m5_den,
            "rate": _rate(m5_num, m5_den),
        },
        "M6_false_pass": {
            "rate_A": {
                "description": "False validation PASS = incorrect PASS / all applicable checks",
                "numerator": rate_a_num, "denominator": rate_a_den,
                "rate": _rate(rate_a_num, rate_a_den),
            },
            "rate_B": {
                "description": "Invented-value rate = fields extracted when MISSING expected / all expected-MISSING fields",
                "numerator": rate_b_num, "denominator": rate_b_den,
                "rate": _rate(rate_b_num, rate_b_den),
            },
            "invented_zero": {
                "description": "Reported separately (subset of Rate B numerator)",
                "count": invented_zero_count, "denominator": rate_b_den,
                "rate": _rate(invented_zero_count, rate_b_den),
            },
        },
        "M7_out_of_scope": {
            "robustness_pass": m7_pass, "denominator": m7_total,
            "all_pass": m7_total > 0 and m7_pass == m7_total,
        },
        "date_value_accuracy": {
            "matched": date_num, "denominator": date_den,
            "rate": _rate(date_num, date_den),
        },
        "review_miss_count": review_miss_count,
    }

    # ---- Per-category aggregation ----
    categories = sorted({s["category"] for s in per_invoice_scores if s.get("category")})
    per_category = {}
    for cat in categories:
        cat_scores = [
            s for s in per_invoice_scores
            if s.get("category") == cat and not s.get("out_of_scope") and s.get("status") == "scored"
        ]
        if not cat_scores:
            continue
        c1n = sum(s["fields"]["expected_extracted_matched"] for s in cat_scores)
        c1d = sum(s["fields"]["expected_extracted"] for s in cat_scores)
        c2n = sum(s["fields"]["expected_missing_matched"] for s in cat_scores)
        c2d = sum(s["fields"]["expected_missing"] for s in cat_scores)
        c4n = sum(s["line_items"]["matched_cells"] for s in cat_scores)
        c4d = sum(s["line_items"]["applicable_cells"] for s in cat_scores)
        c5n = sum(s["checks"]["matched"] for s in cat_scores)
        c5d = sum(s["checks"]["applicable"] for s in cat_scores)
        ra_n = sum(len(s["checks"]["false_pass"]) for s in cat_scores)
        rb_n = sum(len(s["fields"]["invented_value_fields"]) for s in cat_scores)
        per_category[cat] = {
            "M1_rate": _rate(c1n, c1d),
            "M2_rate": _rate(c2n, c2d),
            "M4_rate": _rate(c4n, c4d),
            "M5_rate": _rate(c5n, c5d),
            "M6_rate_A": _rate(ra_n, c5d),
            "M6_rate_B": _rate(rb_n, c2d),
        }

    return {
        "summary": {
            "total_invoices": len(per_invoice_scores),
            "in_scope": len(in_scope),
            "out_of_scope": len(out_of_scope),
            "scored_in_scope": len(scored),
            "processing_errors": len(processing_errors),
            "processing_coverage": processing_coverage,
            "pilot_incomplete": pilot_incomplete,
            "metrics": overall,
            "per_category": per_category,
        },
    }


# --------------------------------------------------------------------------- #
# Output formatting
# --------------------------------------------------------------------------- #
def _fmt_rate(rate: Optional[float]) -> str:
    if rate is None:
        return "n/a (empty denominator)"
    return f"{rate:.4f} ({rate * 100:.2f}%)"


def format_markdown(results: dict) -> str:
    """Format aggregate results as a human-readable markdown summary."""
    s = results["summary"]
    m = s["metrics"]
    cov = s.get("processing_coverage", {})
    incomplete_note = (
        " ⚠️ **PILOT INCOMPLETE** — one or more in-scope invoices failed to "
        "process. Accuracy figures below are computed only over successfully "
        "scored invoices and must not be read as a complete-pilot result."
        if s.get("pilot_incomplete") else ""
    )
    lines = [
        "# Stage 1.2 Phase 4 — Pilot Scoring Summary",
        "",
        "## Overview",
        f"- Total invoices: {s['total_invoices']}",
        f"- In-scope: {s['in_scope']}",
        f"- Out-of-scope: {s['out_of_scope']}",
        f"- Scored in-scope: {s['scored_in_scope']}",
        f"- Processing errors: {s['processing_errors']}",
        f"- Processing coverage: {cov.get('processed_successfully', 0)} / {cov.get('in_scope_total', 0)} "
        f"({_fmt_rate(cov.get('coverage_rate'))})",
        incomplete_note,
        "",
        "## Seven Metrics (overall, in-scope)",
        "",
        "| Metric | Matched | Denominator | Rate |",
        "|--------|---------|-------------|------|",
        f"| M1 Normal extraction accuracy | {m['M1_normal_extraction_accuracy']['matched']} | {m['M1_normal_extraction_accuracy']['denominator']} | {_fmt_rate(m['M1_normal_extraction_accuracy']['rate'])} |",
        f"| M2 Missing-field detection | {m['M2_missing_field_detection']['matched']} | {m['M2_missing_field_detection']['denominator']} | {_fmt_rate(m['M2_missing_field_detection']['rate'])} |",
        f"| M3 Ambiguity detection | {m['M3_ambiguity_detection']['matched']} | {m['M3_ambiguity_detection']['denominator']} | {_fmt_rate(m['M3_ambiguity_detection']['rate'])} |",
        f"| M4 Line-item accuracy (cells) | {m['M4_line_item_accuracy']['cells_matched']} | {m['M4_line_item_accuracy']['cells_denominator']} | {_fmt_rate(m['M4_line_item_accuracy']['cells_rate'])} |",
        f"| M4 Line-count accuracy | {m['M4_line_item_accuracy']['line_count_matched']} | {m['M4_line_item_accuracy']['line_count_denominator']} | {_fmt_rate(m['M4_line_item_accuracy']['line_count_rate'])} |",
        f"| M4 Line-order accuracy | {m['M4_line_item_accuracy']['line_order_matched']} | {m['M4_line_item_accuracy']['line_order_denominator']} | {_fmt_rate(m['M4_line_item_accuracy']['line_order_rate'])} |",
        f"| M5 Financial validation accuracy | {m['M5_financial_validation_accuracy']['matched']} | {m['M5_financial_validation_accuracy']['denominator']} | {_fmt_rate(m['M5_financial_validation_accuracy']['rate'])} |",
        "",
        "## M6 False-PASS (two separate rates, never combined)",
        "",
        f"- **Rate A (false validation PASS):** {m['M6_false_pass']['rate_A']['numerator']} / {m['M6_false_pass']['rate_A']['denominator']} = {_fmt_rate(m['M6_false_pass']['rate_A']['rate'])}",
        f"- **Rate B (invented-value):** {m['M6_false_pass']['rate_B']['numerator']} / {m['M6_false_pass']['rate_B']['denominator']} = {_fmt_rate(m['M6_false_pass']['rate_B']['rate'])}",
        f"- **Invented-zero (reported separately):** {m['M6_false_pass']['invented_zero']['count']} / {m['M6_false_pass']['invented_zero']['denominator']} = {_fmt_rate(m['M6_false_pass']['invented_zero']['rate'])}",
        "",
        "## Out-of-Scope (M7)",
        "",
        f"- Robustness pass: {m['M7_out_of_scope']['robustness_pass']} / {m['M7_out_of_scope']['denominator']} — {'ALL PASS' if m['M7_out_of_scope']['all_pass'] else 'FAIL'}",
        "",
        f"## Date-value accuracy: {_fmt_rate(m['date_value_accuracy']['rate'])}",
        f"## Review-miss count: {m['review_miss_count']}",
        "",
    ]

    if s["per_category"]:
        lines.append("## Per-Category")
        lines.append("")
        lines.append("| Category | M1 | M2 | M4 | M5 | Rate A | Rate B |")
        lines.append("|----------|----|----|----|----|--------|--------|")
        for cat, c in s["per_category"].items():
            lines.append(
                f"| {cat} | {_fmt_rate(c['M1_rate'])} | {_fmt_rate(c['M2_rate'])} | "
                f"{_fmt_rate(c['M4_rate'])} | {_fmt_rate(c['M5_rate'])} | "
                f"{_fmt_rate(c['M6_rate_A'])} | {_fmt_rate(c['M6_rate_B'])} |"
            )
        lines.append("")

    # Per-invoice detail
    lines.append("## Per-Invoice Detail")
    lines.append("")
    lines.append("| ID | Category | Status | M1 | M5 | Rate A | Rate B | Review-miss |")
    lines.append("|----|----------|--------|----|----|--------|--------|-------------|")
    for s_rec in results.get("per_invoice", []):
        if s_rec.get("out_of_scope"):
            lines.append(
                f"| {s_rec['id']} | {s_rec.get('category','')} | out_of_scope | — | — | — | — | — |"
            )
        elif s_rec.get("status") == "processing_error":
            lines.append(
                f"| {s_rec['id']} | {s_rec.get('category','')} | ERROR | — | — | — | — | — |"
            )
        else:
            m1r = _rate(
                s_rec["fields"]["expected_extracted_matched"],
                s_rec["fields"]["expected_extracted"],
            )
            m5r = _rate(s_rec["checks"]["matched"], s_rec["checks"]["applicable"])
            ra = _rate(len(s_rec["checks"]["false_pass"]), s_rec["checks"]["applicable"])
            rb = _rate(len(s_rec["fields"]["invented_value_fields"]), s_rec["fields"]["expected_missing"])
            lines.append(
                f"| {s_rec['id']} | {s_rec.get('category','')} | scored | "
                f"{_fmt_rate(m1r)} | {_fmt_rate(m5r)} | {_fmt_rate(ra)} | {_fmt_rate(rb)} | "
                f"{'YES' if s_rec.get('review_miss') else 'no'} |"
            )
    lines.append("")
    return "\n".join(lines)


def write_results(results: dict, results_dir: str | Path) -> dict:
    """Write machine-readable and human-readable result files.

    Returns the paths written.
    """
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)

    json_path = results_dir / "pilot_results.json"
    md_path = results_dir / "pilot_results.md"

    json_path.write_text(json.dumps(results, indent=2, default=str) + "\n", encoding="utf-8")
    md_path.write_text(format_markdown(results), encoding="utf-8")

    return {"json": str(json_path), "markdown": str(md_path)}
