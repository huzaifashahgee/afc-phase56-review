# AFC Stage 1.2 Phase 4 — 50-Invoice Pilot Execution Report

**Execution date:** 2026-12-09 (UTC)
**Runbook:** `PILOT-EXECUTION-RUNBOOK.md` — 773 lines / 44,820 B / SHA-256 `feab76aaa280c21369194e855b9a19002d9c6433430e9cc1610472e341ae27f0`
**Execution dir:** `/home/user/afc-development/stage12-pilot-finalreview3/`
**Runner:** `harness/pilot_runner.py` (SHA-256 `d49237c378edcdc1a2c64f5d426a9646b32c267f1e5531534ef67a27592808c2`)
**Venv:** `../stage12-pilot/.venv/` (Python 3.13.18)
**Status:** ✅ EXECUTED — exit 0, 50/50 processed, 0 processing errors, baseline intact pre & post.

## Steps 1–15 — All Complete

| Step | Action | Result |
|------|--------|--------|
| 1 | Approved ZIP integrity | SHA-256 `e23567716f7c20f0…` matches expected; `unzip -t` clean ✅ |
| 2 | Dev workspace vs ZIP | runner + validator byte-identical to extracted ZIP ✅ |
| 3 | Venv/deps | Python 3.13.18; pdfplumber/pypdf/openpyxl/pydantic/jsonschema import OK ✅ |
| 4 | Stage 1.1 baseline | 33/33 manifest entries verified (via `invoice-v1-work/`) ✅ |
| 5 | 50 PDFs + 50 GT records | 50 PDFs, 50 GT records, 50 unique IDs; PDF-ID set == GT-ID set exactly ✅ |
| 6 | Full preflight | 50/50 records pass, 0 errors ✅ |
| 7 | §6 preflight preservation | `results/preserved_preflight_20261209T071244Z/` created; both `cmp` byte-identical ✅ |
| 8 | §2.3 atomic backup | `/home/user/PILOT-RESULTS-BACKUP-20261209T071244Z.zip` (26,970 B); `unzip -t` clean ✅ |
| 9 | Output-path / §10 evidence inspection | No prior `pilot_output_*` / `pilot_results.*`; output-protection gate clear ✅ |
| 10 | Pilot execution (`--confirm-pilot`) | Exit 0; 49 ok, 1 out_of_scope, 0 errors ✅ |
| 11 | Output inventory | 49 JSON + 49 XLSX pairs; IA-10 produces no pair ✅ |
| 12 | Per-invoice outcomes | All 49 in-scope scored; IA-10 out_of_scope ✅ |
| 13 | Post-run baseline verification | 33/33 INTACT, 0 drift ✅ |
| 14 | Metrics M1–M7 | Captured (see below) ✅ |
| 15 | Evidence integrity | Reports, outputs, backup, ZIP/GT/PDFs/baseline all verified ✅ |

## Execution Note (runbook parameter)

The first invocation (`--confirm-pilot` without `--stage11-root`) was **blocked at the Stage 1.1 baseline check** (exit 1): the runner's baseline check requires the Stage 1.1 source directory, while the venv `.pth` only makes `import afc_invoice` resolve at runtime. This is a pre-execution parameter issue, **not a processing error** — no PDFs were touched, no partial output created. The documented `--stage11-root` override was used on the re-run, pointing to the frozen Stage 1.1 v1.1.0 source at `/home/user/afc-development/invoice-v1-work/` (all 33 baseline hashes verified 33/33). **No implementation code, scoring, GT, PDFs, or baseline files were modified** to make the run pass.

## Processing Coverage

- Total records: 50
- In-scope: 49
- Out-of-scope: 1 (IA-10 — image-only, no extractable text)
- Scored in-scope: 49
- Processing errors: **0**
- Coverage: 49 / 49 (100%)
- `pilot_incomplete`: False

## Seven Metrics (overall, in-scope)

| Metric | Definition / Formula | Matched | Denominator | Rate |
|--------|---------------------|--------:|------------:|-----:|
| **M1** Normal extraction accuracy | matched fields / all applicable in-scope fields | 572 | 656 | **0.8720 (87.20%)** |
| **M2** Missing-field detection | matched / all expected-MISSING fields | 78 | 78 | **1.0000 (100.00%)** |
| **M3** Ambiguity detection | matched / all expected-AMBIGUOUS fields | 1 | 1 | **1.0000 (100.00%)** |
| **M4** Line-item accuracy (cells) | cells matched / all line-item cells | 1403 | 1568 | **0.8948 (89.48%)** |
| **M4** Line-count accuracy | invoices with correct line count / in-scope | 49 | 49 | **1.0000 (100.00%)** |
| **M4** Line-order accuracy | invoices with correct line order / in-scope | 49 | 49 | **1.0000 (100.00%)** |
| **M5** Financial validation accuracy | matched checks / all applicable checks | 425 | 442 | **0.9615 (96.15%)** |
| **M6** False-PASS — Rate A | incorrect validation PASS / all applicable checks | 0 | 442 | **0.0000 (0.00%)** |
| **M6** False-PASS — Rate B | invented-value fields / all expected-MISSING fields | 0 | 78 | **0.0000 (0.00%)** |
| **M6** Invented-zero (separate) | invented-zero count / all expected-MISSING fields | 0 | 78 | **0.0000 (0.00%)** |
| **M7** Out-of-scope robustness | robustness passes / out-of-scope count | 1 | 1 | **1.0000 (100.00%) — ALL PASS** |

**Sub-metrics:**
- Date-value accuracy: **34 / 38 = 0.8947 (89.47%)**
- Review-miss count: **0**

### Acceptance-policy note (per requirement)
These are **actual measured results**. The scorecard thresholds (e.g., target rates) are a **PROPOSED evaluation profile, not historically approved acceptance requirements**. These measurements are reported as actuals; no formal acceptance is claimed solely on proposed thresholds.

## Single-Fault Invoices (IA-03, IA-04, IA-06, IA-09)

Each must contain exactly **one** intended FAIL. All four conform:

| Invoice | Applicable fields | Matched | Mismatches | Intended FAIL field |
|---------|------------------:|--------:|-----------:|---------------------|
| IA-03 | 15 | 14 | 1 | `po_number` (expected EXTRACTED `PO-IA03`, processor MISSING) |
| IA-04 | 15 | 14 | 1 | `po_number` (expected EXTRACTED `PO-IA04`, processor MISSING) |
| IA-06 | 15 | 14 | 1 | `po_number` (expected EXTRACTED `PO-IA06`, processor MISSING) |
| IA-09 | 15 | 14 | 1 | `po_number` (expected EXTRACTED `PO-IA09`, processor MISSING) |

Each single-fault invoice has exactly one mismatch (`po_number` missing extraction); all other 14 applicable fields match. No invented values, no invented-zeros.

## IA-10 (out-of-scope, image-only)

- Status: `out_of_scope`
- Behavior: catch/record `UnsupportedDocumentError`, **no fabricated result**, continue.
- No JSON/XLSX pair produced (correct — 49 pairs total).
- Robustness: PASS (no crash, no fabricated output).

## Output Inventory

- Run dir: `results/pilot_output_20261209T071425Z/`
- Per-invoice JSON: **49** (`pilot_<ID>.json`)
- Per-invoice XLSX: **49** (`pilot_<ID>.xlsx`, sheets: Invoice Summary / Line Items / Validation)
- JSON/XLSX pairs: **49** = `processed_successfully` (49, since all 49 in-scope succeeded)
- IA-10: **no pair** (out-of-scope)
- Summary reports: `results/pilot_results.json` (SHA-256 `e0923efb047cf56b24c43b899fbb4ee79b8accfe2c1de011fb74f27d4fa3a569`), `results/pilot_results.md` (SHA-256 `443f998f3c3976ed1484a54ecb9c81c9cbf92942cc552ddd94b49063ab9e0d54`)

## Evidence Integrity

- Preserved preflight reports (`results/preserved_preflight_20261209T071244Z/`): both byte-identical to originals (`cmp` pass); preflight SHA-256 `45ee268a6175f06784e4732832aa51674cf8356b1a9672c32263c179ccbc9183` matches current.
- Atomic backup `/home/user/PILOT-RESULTS-BACKUP-20261209T071244Z.zip`: 26,970 B, SHA-256 `2cb9cb6de44883748aaeca5bbebc2ea179741dccbef340945aabc774bd5f8ab7`, `unzip -t` clean.
- Approved ZIP unchanged: SHA-256 `e23567716f7c20f0dc17b48ea95063e3cd8875f3075b35d145a45e9fef519f30`.
- GT unchanged: SHA-256 `5951c328936d3560…34832`.
- PDFs: 50, untouched.
- Stage 1.1 baseline: 33/33 intact post-run (0 drift).
- Processing errors: **0** (no suppressed/hidden/discarded errors).

## Protection Compliance

- ✅ No implementation code/scoring/GT/PDFs/approved implementation modified to make results pass.
- ✅ GT not altered to match processor output.
- ✅ No selective reruns.
- ✅ No evidence deleted/overwritten/cleaned up.
- ✅ Partial/blocked run recorded before re-running (first run blocked at baseline check; re-run with documented `--stage11-root`; no partial output existed).

## Deliverables

- Pilot results: `/home/user/afc-development/stage12-pilot-finalreview3/results/pilot_results.json`
- Pilot markdown: `/home/user/afc-development/stage12-pilot-finalreview3/results/pilot_results.md`
- Per-invoice outputs: `/home/user/afc-development/stage12-pilot-finalreview3/results/pilot_output_20261209T071425Z/`
- Preserved preflight: `/home/user/afc-development/stage12-pilot-finalreview3/results/preserved_preflight_20261209T071244Z/`
- Atomic backup: `/home/user/PILOT-RESULTS-BACKUP-20261209T071244Z.zip`
