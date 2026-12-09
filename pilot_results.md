# Stage 1.2 Phase 4 — Pilot Scoring Summary

## Overview
- Total invoices: 50
- In-scope: 49
- Out-of-scope: 1
- Scored in-scope: 49
- Processing errors: 0
- Processing coverage: 49 / 49 (1.0000 (100.00%))


## Seven Metrics (overall, in-scope)

| Metric | Matched | Denominator | Rate |
|--------|---------|-------------|------|
| M1 Normal extraction accuracy | 572 | 656 | 0.8720 (87.20%) |
| M2 Missing-field detection | 78 | 78 | 1.0000 (100.00%) |
| M3 Ambiguity detection | 1 | 1 | 1.0000 (100.00%) |
| M4 Line-item accuracy (cells) | 1403 | 1568 | 0.8948 (89.48%) |
| M4 Line-count accuracy | 49 | 49 | 1.0000 (100.00%) |
| M4 Line-order accuracy | 49 | 49 | 1.0000 (100.00%) |
| M5 Financial validation accuracy | 425 | 442 | 0.9615 (96.15%) |

## M6 False-PASS (two separate rates, never combined)

- **Rate A (false validation PASS):** 0 / 442 = 0.0000 (0.00%)
- **Rate B (invented-value):** 0 / 78 = 0.0000 (0.00%)
- **Invented-zero (reported separately):** 0 / 78 = 0.0000 (0.00%)

## Out-of-Scope (M7)

- Robustness pass: 1 / 1 — ALL PASS

## Date-value accuracy: 0.8947 (89.47%)
## Review-miss count: 0

## Per-Category

| Category | M1 | M2 | M4 | M5 | Rate A | Rate B |
|----------|----|----|----|----|--------|--------|
| alternative_layout | 0.8440 (84.40%) | 1.0000 (100.00%) | 0.8459 (84.59%) | 0.8404 (84.04%) | 0.0000 (0.00%) | 0.0000 (0.00%) |
| automotive_repair | 0.8091 (80.91%) | 1.0000 (100.00%) | 0.9925 (99.25%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) |
| incomplete_ambiguous_inconsistent | 0.9256 (92.56%) | 1.0000 (100.00%) | 0.8750 (87.50%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) |
| standard | 0.8828 (88.28%) | 1.0000 (100.00%) | 0.8684 (86.84%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) |
| vat_discount_variation | 0.8921 (89.21%) | 1.0000 (100.00%) | 0.8618 (86.18%) | 0.9773 (97.73%) | 0.0000 (0.00%) | 0.0000 (0.00%) |

## Per-Invoice Detail

| ID | Category | Status | M1 | M5 | Rate A | Rate B | Review-miss |
|----|----------|--------|----|----|--------|--------|-------------|
| ST-01 | standard | scored | 0.9286 (92.86%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| ST-02 | standard | scored | 0.8667 (86.67%) | 1.0000 (100.00%) | 0.0000 (0.00%) | n/a (empty denominator) | no |
| ST-03 | standard | scored | 0.7857 (78.57%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| ST-04 | standard | scored | 0.9333 (93.33%) | 1.0000 (100.00%) | 0.0000 (0.00%) | n/a (empty denominator) | no |
| ST-05 | standard | scored | 0.8667 (86.67%) | 1.0000 (100.00%) | 0.0000 (0.00%) | n/a (empty denominator) | no |
| ST-06 | standard | scored | 0.9231 (92.31%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| ST-07 | standard | scored | 0.8667 (86.67%) | 1.0000 (100.00%) | 0.0000 (0.00%) | n/a (empty denominator) | no |
| ST-08 | standard | scored | 0.8571 (85.71%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| ST-09 | standard | scored | 0.9333 (93.33%) | 1.0000 (100.00%) | 0.0000 (0.00%) | n/a (empty denominator) | no |
| ST-10 | standard | scored | 0.8667 (86.67%) | 1.0000 (100.00%) | 0.0000 (0.00%) | n/a (empty denominator) | no |
| AR-01 | automotive_repair | scored | 0.8182 (81.82%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AR-02 | automotive_repair | scored | 0.9091 (90.91%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AR-03 | automotive_repair | scored | 0.8000 (80.00%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AR-04 | automotive_repair | scored | 0.7500 (75.00%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AR-05 | automotive_repair | scored | 0.8182 (81.82%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AR-06 | automotive_repair | scored | 0.6000 (60.00%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AR-07 | automotive_repair | scored | 0.8333 (83.33%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AR-08 | automotive_repair | scored | 0.9091 (90.91%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AR-09 | automotive_repair | scored | 0.8182 (81.82%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AR-10 | automotive_repair | scored | 0.8182 (81.82%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AL-01 | alternative_layout | scored | 0.9286 (92.86%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AL-02 | alternative_layout | scored | 0.9286 (92.86%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AL-03 | alternative_layout | scored | 0.9333 (93.33%) | 1.0000 (100.00%) | 0.0000 (0.00%) | n/a (empty denominator) | no |
| AL-04 | alternative_layout | scored | 0.7857 (78.57%) | 0.8000 (80.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AL-05 | alternative_layout | scored | 0.7143 (71.43%) | 0.3333 (33.33%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AL-06 | alternative_layout | scored | 0.8571 (85.71%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AL-07 | alternative_layout | scored | 0.8571 (85.71%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AL-08 | alternative_layout | scored | 0.9333 (93.33%) | 1.0000 (100.00%) | 0.0000 (0.00%) | n/a (empty denominator) | no |
| AL-09 | alternative_layout | scored | 0.7857 (78.57%) | 0.7778 (77.78%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| AL-10 | alternative_layout | scored | 0.6923 (69.23%) | 0.3750 (37.50%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| VT-01 | vat_discount_variation | scored | 0.9286 (92.86%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| VT-02 | vat_discount_variation | scored | 0.9286 (92.86%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| VT-03 | vat_discount_variation | scored | 0.8462 (84.62%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| VT-04 | vat_discount_variation | scored | 0.8571 (85.71%) | 0.8000 (80.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| VT-05 | vat_discount_variation | scored | 0.8462 (84.62%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| VT-06 | vat_discount_variation | scored | 0.9333 (93.33%) | 1.0000 (100.00%) | 0.0000 (0.00%) | n/a (empty denominator) | no |
| VT-07 | vat_discount_variation | scored | 0.9286 (92.86%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| VT-08 | vat_discount_variation | scored | 0.8571 (85.71%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| VT-09 | vat_discount_variation | scored | 0.9333 (93.33%) | 1.0000 (100.00%) | 0.0000 (0.00%) | n/a (empty denominator) | no |
| VT-10 | vat_discount_variation | scored | 0.8462 (84.62%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| IA-01 | incomplete_ambiguous_inconsistent | scored | 0.9231 (92.31%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| IA-02 | incomplete_ambiguous_inconsistent | scored | 0.9231 (92.31%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| IA-03 | incomplete_ambiguous_inconsistent | scored | 0.9286 (92.86%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| IA-04 | incomplete_ambiguous_inconsistent | scored | 0.9286 (92.86%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| IA-05 | incomplete_ambiguous_inconsistent | scored | 0.9231 (92.31%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| IA-06 | incomplete_ambiguous_inconsistent | scored | 0.9286 (92.86%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| IA-07 | incomplete_ambiguous_inconsistent | scored | 0.9231 (92.31%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| IA-08 | incomplete_ambiguous_inconsistent | scored | 0.9231 (92.31%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| IA-09 | incomplete_ambiguous_inconsistent | scored | 0.9286 (92.86%) | 1.0000 (100.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | no |
| IA-10 | incomplete_ambiguous_inconsistent | out_of_scope | — | — | — | — | — |
