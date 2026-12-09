# AFC Stage 1.2 — Phase 4 Pilot Execution Runbook (REVISED)

**Status:** PRE-EXECUTION ONLY — **the pilot has NOT been executed.** This runbook
documents how to execute it. **Do not run the pilot until explicit human
authorization is granted.**

**Approved implementation:** `stage12-pilot-finalreview3/`
(delivered as `AFC-STAGE12-PHASE4-FINAL-REVIEW-3.zip`, SHA-256
`e23567716f7c20f0dc17b48ea95063e3cd8875f3075b35d145a45e9fef519f30`).

> **Convention:** **[VERIFIED]** = checked against the actual environment /
> package on 2026-12-04. **[ASSUMPTION]** = operational expectation not directly
> asserted by the code or environment.

---

## 1. Exact command to execute the pilot

**[VERIFIED]** The runner exposes exactly two CLI arguments: `--confirm-pilot`
and `--stage11-root`. The authorization gate requires `--confirm-pilot`.

```bash
cd /home/user/afc-development/stage12-pilot-finalreview3
../stage12-pilot/.venv/bin/python harness/pilot_runner.py --confirm-pilot
```

Optional Stage 1.1 override (only if the bundled sibling is not used):

```bash
../stage12-pilot/.venv/bin/python harness/pilot_runner.py \
    --confirm-pilot --stage11-root /path/to/stage1.1/source
```

**Without `--confirm-pilot`** the runner prints `AUTHORIZATION REQUIRED`,
returns `{"status": "unauthorized"}`, and exits with code **1** — **[VERIFIED]**
the gate is active and no processing occurs.

Exit codes **[VERIFIED]**: `0` = success (baseline intact, no processing
errors); `1` = unauthorized / blocked (preflight, baseline, outputs) or
post-run baseline drift.

## 2. Execution environment (TASK 1)

### 2.1 Linux workspace and Python virtual environment

**[VERIFIED]**
- Operating system: Linux (`e2b.local`, kernel 6.1.190, x86_64). Workspace root
  `/home/user`.
- Approved project directory exists:
  `/home/user/afc-development/stage12-pilot-finalreview3/`.
- Python virtual environment exists:
  `/home/user/afc-development/stage12-pilot/.venv/bin/python` → **Python 3.13.18**.

**[VERIFIED]** All five declared runtime dependencies import successfully in the
venv: `pdfplumber`, `pypdf`, `openpyxl`, `pydantic`, `jsonschema`.

### 2.2 Workspace persistence between Arena sessions

**[VERIFIED — with a critical caveat]** Regular files under `/home/user`
persist across messages within a session. **However, `.venv` is an excluded
directory name in Arena's workspace snapshots** — meaning the virtual
environment at `stage12-pilot/.venv` is **NOT guaranteed to persist** across
separate Arena sessions. Installed packages, caches, and build artifacts are
also not part of the saved snapshot.

**Operational consequence (blocker to re-check before every run):** Before
executing the pilot in a new session, **confirm the venv still exists and the
dependencies import**. If the venv is gone, recreate it (see §2.4). Do **not**
assume the workspace — and especially the venv — is permanent.

### 2.3 Can generated pilot results be exported and safely retained?

**[VERIFIED]** Yes. The `results/` directory is a normal (non-excluded)
directory, so pilot outputs written under it persist as regular files.
Additionally, results can be packaged on demand for durable retention.

**[VERIFIED — command corrected]** The original fixed-name backup command
(`shutil.make_archive('/home/user/PILOT-RESULTS-BACKUP', ...)`) **silently
overwrites an existing backup** (tested and confirmed). Use the
**timestamped, overwrite-refusing** command below instead:

```bash
cd /home/user/afc-development/stage12-pilot-finalreview3
# Timestamped destination; refuse if it already exists (never overwrite):
DEST="/home/user/PILOT-RESULTS-BACKUP-$(date -u +%Y%m%dT%H%M%SZ)"
if [ -e "$DEST.zip" ]; then
  echo "REFUSE: $DEST.zip already exists — refusing to overwrite existing backup."
  exit 1
fi
python3 -c "import shutil,sys; shutil.make_archive(sys.argv[1],'zip',root_dir='.',base_dir='results')" "$DEST"
echo "Backup created: $DEST.zip"
```

**[VERIFIED]** This command: creates a uniquely-named archive; **refuses to
overwrite** an existing backup (exit 1 on collision, original left intact);
archive contents extract and match the source files. **[ASSUMPTION]** Retain
the resulting ZIP in `/home/user` (persisted) or copy it further (e.g. to
Google Drive) for long-term retention outside the workspace.

### 2.4 Independent restore if the workspace disappears

**[VERIFIED]** The approved ZIP is self-contained for restoration:
- `AFC-STAGE12-PHASE4-FINAL-REVIEW-3.zip` is present at `/home/user/`,
  SHA-256 `e23567716f7c20f0dc17b48ea95063e3cd8875f3075b35d145a45e9fef519f30`.
- The ZIP bundles the full Stage 1.1 source (`stage1-1-source/afc_invoice/`),
  `requirements.txt`, and `requirements-lock.txt`.
- The ZIP **excludes** the venv and all caches (by design).

**Restore procedure (if workspace or venv is lost):**
```bash
# 1. Restore the project from the approved ZIP into a fresh location:
mkdir -p /home/user/afc-restored && cd /home/user/afc-restored
unzip -q /home/user/AFC-STAGE12-PHASE4-FINAL-REVIEW-3.zip
cd stage12-pilot

# 2. Recreate the virtual environment and install dependencies:
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt   # runtime + test deps; see note below

# 3. Verify the environment (no pilot yet):
.venv/bin/python harness/validate_ground_truth.py   # expect exit 0, 50/50
```
**[VERIFIED — corrected]** The documented restore originally used
`pip install -r requirements-lock.txt`, which **FAILS** with
`ResolutionImpossible`: the lock file pins `Pygments==2.2.0`, but
`pytest==9.2.0` requires `pygments>=2.15` (and 2.2.0 has no matching
distribution). **Use `requirements.txt` instead** — it does not pin the
conflicting `pygments`, so pip resolves it (to 2.21.0) and all runtime
dependencies install cleanly. The pilot only needs the five runtime deps
(pdfplumber, pypdf, openpyxl, pydantic, jsonschema); pytest/reportlab install
harmlessly. **[VERIFIED]** The corrected restore was tested end-to-end: venv
created, `requirements.txt` installed (exit 0), validator ran 50/50 (exit 0).

**[VERIFIED]** The runner resolves the bundled `stage1-1-source/` sibling
automatically, so no `PYTHONPATH` or pre-installed `afc_invoice` is needed
after restore. **[ASSUMPTION]** Restore requires a working `python3` (≥3.13)
and network access to PyPI for `pip install`.

## 3. Working directory and required dependencies

**[VERIFIED]** The runner resolves all paths absolutely from
`ROOT = Path(__file__).resolve().parent.parent` (= the `stage12-pilot/`
directory), so the current working directory does not affect path resolution.
**Recommended CWD:** `stage12-pilot/` (i.e. `stage12-pilot-finalreview3/`).

**Runtime dependencies** (`requirements.txt`) **[VERIFIED]**:

| Dependency | Version | Purpose |
|---|---|---|
| pdfplumber | 0.11.11 | PDF text extraction |
| pypdf | 7.3.0 | PDF reading |
| openpyxl | 3.1.5 | Excel export |
| pydantic | 2.14.4 | Stage 1.1 models |
| jsonschema | 4.26.0 | GT schema validation (preflight) |

`reportlab` and `pytest` are **test/fixture-only** and **not** required to run
the pilot. **[VERIFIED]** `requirements-lock.txt` pins all transitive deps for
reproducible venv recreation.

## 4. Input PDF location and confirmation of 50 files

**[VERIFIED]** Input PDFs: `pdfs/pilot_<ID>.pdf` — exactly **50 files**.

**[VERIFIED]** The 50 PDF IDs match the 50 ground-truth IDs exactly (set
equality; 0 missing, 0 extra). IDs: `ST-01..ST-10`, `AR-01..AR-10`,
`AL-01..AL-10`, `VT-01..VT-10`, `IA-01..IA-10`.

**[VERIFIED]** `IA-10` is the single out-of-scope, image-only invoice (no
extractable text); the other 49 are in-scope.

## 5. Ground-truth and baseline validation steps

The runner performs these automatically **before** processing any invoice:

1. **Authorization gate** — refuses without `--confirm-pilot`. **[VERIFIED]**
2. **Ground-truth preflight** — launches `harness/validate_ground_truth.py` as
   a self-contained subprocess. Validates schema, the 8 consistency rules,
   independent Decimal arithmetic, single-fault isolation, and AR-VAT
   extraction compatibility. **[VERIFIED]** On failure: `blocked_preflight`,
   abort. Expected: 50/50 pass. **See §6 — this step refreshes two report files.**
3. **Pre-run Stage 1.1 baseline verification** — `verify_stage11_baseline()`
   checks **exactly 33** manifest entries (hash format, uniqueness, file
   presence, hash match) against the resolved Stage 1.1 source. **[VERIFIED]**
   On failure: `blocked_baseline`, abort. Baseline manifest:
   `baselines/STAGE11-BASELINE-SHA256.txt` (packaged).
4. **Post-run baseline verification** — re-runs the same check after scoring;
   result recorded in `baseline_post_run_ok`. **[VERIFIED]**

**Manual pre-flight (optional, read-only):**
```bash
cd /home/user/afc-development/stage12-pilot-finalreview3
../stage12-pilot/.venv/bin/python harness/validate_ground_truth.py   # expect exit 0, 50/50
```

## 6. Report preservation (TASK 2)

**[VERIFIED]** The ground-truth preflight validator
(`harness/validate_ground_truth.py`, run as a subprocess by the runner)
**writes/refreshes two existing report files** in `results/`:

- `results/preflight_report.md`
- `results/arithmetic_report.json`

Because the ground truth is unchanged, the refreshed content is equivalent, but
the **original Phase-2 copies are overwritten**. **[VERIFIED]** Both files
currently exist in `results/`.

**Preservation procedure — perform BEFORE executing the pilot:**

> Do **not** delete, overwrite, or move existing project files except as
> described here. The operation below copies (not moves) the two reports to a
> preservation directory so the preflight refresh does not destroy the
> originals.

```bash
cd /home/user/afc-development/stage12-pilot-finalreview3
# 1. Create a preservation directory (timestamped):
PRESERVE="results/preserved_preflight_$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$PRESERVE"
# 2. Copy (NOT move) the two reports into preservation:
cp -p results/preflight_report.md   "$PRESERVE/preflight_report.md"
cp -p results/arithmetic_report.json "$PRESERVE/arithmetic_report.json"
# 3. Verify the copies exist and are non-empty:
ls -l "$PRESERVE"
```

After the pilot runs, the refreshed reports remain in `results/`, and the
originals are safe in `results/preserved_preflight_<timestamp>/` for audit.

**[ASSUMPTION]** If you prefer, the preservation copy can be placed outside
`results/` (e.g. `/home/user/preflight-preserved/`); the key requirement is to
copy before execution and not rely on the refreshed copies as the originals.

## 7. Output directory and expected generated files

**[VERIFIED]** Outputs are written under `results/`:

| Output | Path | Content |
|---|---|---|
| Run directory | `results/pilot_output_<UTC-timestamp>/` | Fresh, run-specific; created only after collision checks pass |
| Per-invoice JSON | `results/pilot_output_<ts>/pilot_<ID>.json` | Stage 1.1 processor result (one per successfully-processed invoice) |
| Per-invoice XLSX | `results/pilot_output_<ts>/pilot_<ID>.xlsx` | Stage 1.1 processor Excel export (one per successfully-processed invoice) |
| Machine-readable results | `results/pilot_results.json` | Full results: `summary`, `per_invoice`, `processing_outcomes`, `baseline_post_run_ok`, `baseline_post_run_mismatches`, `run_output_dir` |
| Human-readable report | `results/pilot_results.md` | Markdown report with 7 metrics, coverage, review-miss count |

**[VERIFIED]** The runner prints the run directory and the two report paths at
the output-protection step.

**[VERIFIED]** Output protection: a run is **blocked** if
`results/pilot_results.json`, `results/pilot_results.md`, or the computed
run directory already exist. The run directory name is timestamped
(`%Y%m%dT%H%M%SZ`), so a new run creates a fresh directory.

## 8. How processing failures, missing fields, and review flags are recorded

**Processing failures** **[VERIFIED]:**
- Each invoice outcome has a `status`: `ok`, `out_of_scope`, or
  `processing_error` (plus `out_of_scope_unexpected_success` /
  `out_of_scope_error` edge cases for IA-10).
- `processing_error` records `exception_type`, `exception_message`, and
  `traceback`. Failed invoices are **not** silently dropped: they appear in
  `processing_outcomes` and as a `processing_error` per-invoice score.
- The summary includes `processing_coverage` =
  `{in_scope_total, processed_successfully, processing_errors, coverage_rate}`
  and a `pilot_incomplete` flag (`True` if any in-scope error). The Markdown
  report emits a **"⚠️ PILOT INCOMPLETE"** warning.

**Missing fields** **[VERIFIED]:**
- Per-invoice `fields` score records `applicable`, `matched`, and a
  `mismatches` list (each mismatch names the field, expected status, and
  observed status).
- Missing expected lines contribute their cells as unmatched in the M4
  (line-item) denominator.

**Review flags** **[VERIFIED]:**
- In-scope invoices: a per-invoice `review_miss` boolean — `True` when the GT
  has a specific problem condition (a non-PASS expected check **or** an
  expected missing/ambiguous field) but the processor surfaced **no** non-PASS
  check **and no** MISSING/AMBIGUOUS field. Summary records `review_miss_count`.
- Out-of-scope (IA-10): `review_flagged` is recorded as `None` ("not
  demonstrated by the processor"); `review_flag_demonstrated=False`;
  `robustness_pass = graceful and no_false_pass`. No review flag is fabricated.

## 9. How to verify the results after execution

**[VERIFIED]** Check:

1. **Exit code** `0` (success) or `1` (blocked/drift). Non-zero warrants
   inspection of the blocked status and stderr.
2. **Console summary:** `Processed: 50 | ok: N | out_of_scope: 1 | errors: M`
   and a final line — `PILOT EXECUTION COMPLETE (baseline intact, no
   processing errors)` or the ⚠️ variants.
3. **`results/pilot_results.json`**: confirm `summary.metrics` has all seven
   metrics (M1–M7), `summary.processing_coverage` (expect
   `in_scope_total=49`, `processed_successfully=49−M`, `processing_errors=M`,
   `coverage_rate`), `summary.pilot_incomplete`, and
   `summary.review_miss_count`.
4. **`results/pilot_results.md`**: human-readable; confirm the seven metrics,
   the PILOT INCOMPLETE warning (if any errors), and the review-miss count.
5. **`results/pilot_output_<ts>/`**: expect 49 `pilot_<ID>.json` +
   `pilot_<ID>.xlsx` pairs (49 in-scope invoices); IA-10 produces no files
   (it raises `UnsupportedDocumentError` and is recorded as `out_of_scope`).
6. **`baseline_post_run_ok`** in the JSON must be `true` (Stage 1.1 unchanged
   after the run).

**[ASSUMPTION]** Expected in-scope count is 49 (50 minus IA-10). Confirm the
actual `ok` count matches after the run.

## 10. Interrupted run recovery (TASK 3 — REWRITTEN)

**Principles (mandatory):**
- **Never automatically delete** previous outputs.
- **Never overwrite** previous reports.
- **Preserve interrupted run directories.**
- **Inspect before recovering.**

**[VERIFIED]** Output protection blocks a new run only if
`results/pilot_results.json`, `results/pilot_results.md`, or the computed run
directory already exist. The run directory is timestamped, so a new run never
collides with an old run directory — **the two top-level `pilot_results.*`
files are the only blockers.**

### Step 1 — STOP and inspect the interrupted run (do not delete anything)

1. Identify the interrupted run directory: `results/pilot_output_<timestamp>/`
   (the most recent one).
2. Inspect how far the run got:
   ```bash
   cd /home/user/afc-development/stage12-pilot-finalreview3/results
   # List the run dir and count processed invoices:
   ls -1t pilot_output_*/ | head
   for d in pilot_output_*; do echo "$d: $(ls -1 "$d" | wc -l) files"; done
   # Inspect the (possibly partial) results, if any:
   head -40 pilot_results.md 2>/dev/null
   python3 -c "import json;d=json.load(open('pilot_results.json'));print('summary:',d.get('summary',{}).get('metrics',{}).keys());print('outcomes:',len(d.get('processing_outcomes',[])))" 2>/dev/null
   ```
3. Determine the failure mode from the console/log (blocked, error, crash,
   interruption) and whether `pilot_results.json`/`.md` were written.

### Step 2 — Preserve all evidence (move, never delete; never suppress errors)

Create a **timestamped** preservation directory and **move** (relocate, not
delete) the two blocker files there. This clears the output-protection blocker
while preserving every byte of evidence. The interrupted run directory stays in
place (it is **not** a blocker) and is preserved.

**[VERIFIED — procedure revised and tested]** The revised procedure:
- **refuses to use an already-existing preservation directory** (exit 1);
- **checks that each file exists before moving** (skips absent files with a
  report, does not error);
- **checks and reports the result of every move** (no `2>/dev/null` silent
  suppression — a failed move aborts with a non-zero exit);
- **preserves the original run directory** (untouched unless you explicitly
  move it);
- **never silently suppresses errors**.

```bash
cd /home/user/afc-development/stage12-pilot-finalreview3/results
PRESERVE="recovered_interrupted_$(date -u +%Y%m%dT%H%M%SZ)"

# (a) Refuse to use an already-existing preservation directory:
if [ -e "$PRESERVE" ]; then
  echo "REFUSE: preservation directory '$PRESERVE' already exists — refusing to overwrite."
  exit 1
fi
mkdir -p "$PRESERVE" || { echo "FAIL: could not create '$PRESERVE'"; exit 1; }
echo "Preservation directory: $PRESERVE"

# (b) Move each blocker file — check existence, report result, abort on failure:
for f in pilot_results.json pilot_results.md; do
  if [ -e "$f" ]; then
    if mv -v "$f" "$PRESERVE/$f"; then
      echo "  ✅ moved $f -> $PRESERVE/$f"
    else
      echo "  ❌ FAILED to move $f -> $PRESERVE/$f"
      exit 1
    fi
  else
    echo "  (skip: $f not present — gate already clear for this file)"
  fi
done

# (c) Confirm evidence preserved (the run directory is NOT touched here):
ls -l "$PRESERVE"
```

**Why move instead of delete?** Moving relocates the files to a preservation
location (evidence retained) and simultaneously clears the blocker so a new run
can proceed. Deleting would destroy evidence. Copying alone would **not** clear
the blocker. The previous version used `mv ... 2>/dev/null`, which **silently
suppressed errors** — the revised version removes that and reports/aborts on any
failure. **[VERIFIED]** Tested with disposable dummy files: normal recovery
(exit 0, both files moved, run dir preserved), destination collision (exit 1,
refuses), and missing-file case (graceful skip, exit 0).

### Step 3 — Safely prepare a new run (without destroying previous evidence)

After Step 2, no `pilot_results.json`/`.md` remain at the top level, so the
output-protection gate is clear. Re-execute the pilot:

```bash
cd /home/user/afc-development/stage12-pilot-finalreview3
../stage12-pilot/.venv/bin/python harness/pilot_runner.py --confirm-pilot
```

The new run creates a **fresh** timestamped run directory and **new**
`pilot_results.*` files. The preserved evidence from the interrupted run remains
in `results/recovered_interrupted_<timestamp>/` (and the original run directory
is untouched unless you explicitly moved it in Step 2).

### Step 4 — Verify and reconcile

- Confirm the new run's exit code, console summary, and `pilot_results.json`.
- Reconcile the new run against the preserved interrupted-run evidence to
  understand any difference (e.g., which invoices failed before vs. now).
- Re-verify `baseline_post_run_ok=true`.

**[ASSUMPTION]** If the interruption was caused by a persistent fault (e.g. a
bad PDF or a Stage 1.1 issue), re-running may reproduce it; inspect the
preserved traceback first.

## 11. Does the runner support a smaller pilot subset?

**No. [VERIFIED]** The runner loads **all** records from
`fixtures/ground_truth_pilot.json` and iterates every record unconditionally.
It exposes **no** CLI option to limit, select, or subset invoices — the only
arguments are `--confirm-pilot` and `--stage11-root`. A subset pilot would
require code modification, which is **out of scope** and must not be attempted
without a change request.

## 12. Remaining operational risks and prerequisites

**[VERIFIED prerequisites:**
- Explicit human authorization to pass `--confirm-pilot`.
- The Stage 1.1 source must be resolvable: bundled `stage1-1-source/` sibling
  (ZIP) **or** `--stage11-root` / `AFC_STAGE11_ROOT`.
- The venv with the five runtime dependencies must be available **in the
  current session** — recreate it per §2.4 if it was lost with a prior session.
- `results/` must be writable.

**[VERIFIED risks / guards:**
- **Authorization gate** is the primary guard — without `--confirm-pilot` the
  pilot cannot run.
- **Output protection** prevents overwriting prior results.
- **Pre-flight + baseline gates** abort before any PDF is processed if GT or
  Stage 1.1 are invalid.
- **Post-run baseline check** flags any Stage 1.1 drift during the run.

**[ASSUMPTION / operational notes:**
- **Venv persistence:** the venv is **not** guaranteed to persist across Arena
  sessions (§2.2). Re-check or recreate before every run.
- **Runtime:** not yet measured for the full 50-invoice pilot. Expect
  per-invoice PDF extraction + Excel export; budget accordingly.
- **IA-10 behavior:** expected to raise `UnsupportedDocumentError` and be
  recorded as `out_of_scope` (robustness pass). If it instead processes
  successfully, the runner records `out_of_scope_unexpected_success`
  (graceful = False) — investigate manually.
- **Single-fault invoices** (IA-03, IA-04, IA-06, IA-09) are designed to yield
  exactly one FAIL each; verify these in the per-invoice results after the run.
- **Review-miss** figures are a quality signal, not a pass/fail gate; a
  non-zero `review_miss_count` warrants human review.

---

## Final Pre-Execution Checklist

Run these **before** the pilot. All items must be green.

- [ ] **Authorization granted** — explicit human sign-off to pass `--confirm-pilot`.
- [ ] **Venv present in this session** — `stage12-pilot/.venv/bin/python` exists
      and all five deps import (recreate per §2.4 if missing). **[VERIFIED now;
      re-check each session]**
- [ ] **Implementation verified** — approved `stage12-pilot-finalreview3/`
      (FINAL-REVIEW-3 ZIP), not a modified copy.
- [ ] **Authorization gate confirmed active** — running without `--confirm-pilot`
      exits 1 and prints `AUTHORIZATION REQUIRED`. **[VERIFIED]**
- [ ] **No prior pilot execution** — no `pilot_output_*` dirs and no
      `pilot_results.json`/`pilot_results.md` in `results/`. **[VERIFIED]**
- [ ] **50 PDFs present** — `pdfs/` contains exactly 50 `pilot_<ID>.pdf`,
      IDs matching GT. **[VERIFIED]**
- [ ] **Ground truth intact** — 50 records, unique IDs, 1 out_of_scope.
      **[VERIFIED]**
- [ ] **Preflight passes** — `validate_ground_truth.py` exits 0, 50/50.
      **[VERIFIED]**
- [ ] **Baseline passes** — 33/33 Stage 1.1 entries verify against the resolved
      source. **[VERIFIED]**
- [ ] **Preflight reports preserved** — copied to
      `results/preserved_preflight_<timestamp>/` per §6. **(do before run)**
- [ ] **`results/` writable** and preservation directory created.
- [ ] **Exact command ready:**
      `../stage12-pilot/.venv/bin/python harness/pilot_runner.py --confirm-pilot`
- [ ] **Recovery plan ready** — §10 inspection + preservation procedure
      documented for any interruption.
- [ ] **Verification plan ready** — confirm exit 0, `pilot_results.json`
      summary metrics + coverage, `pilot_results.md`, run directory contents
      (49 JSON/XLSX pairs), and `baseline_post_run_ok=true`.

**⛔ STOP — Do not execute until the authorization item above is explicitly
confirmed by a human.**

---

## Change Report (this revision)

This runbook was revised and **operationally verified** against the actual
approved ZIP and package. **No pilot was executed; no project files, source,
ground truth, baseline, or PDFs were modified, deleted, overwritten, or moved.
All tests ran in disposable directories.**

| # | Section | Correction / Verification |
|---|---------|-----------|
| 1 | §2 (Execution environment) | **Verified.** Linux workspace, venv (Python 3.13.18), and all five runtime deps confirmed importable. `.venv` not guaranteed to persist across Arena sessions (excluded snapshot dir). |
| 2 | §2.4 (Restore) — **CORRECTED** | **Tested and fixed.** The documented `pip install -r requirements-lock.txt` **FAILED** (`ResolutionImpossible`: lock pins `Pygments==2.2.0`, but `pytest==9.2.0` requires `pygments>=2.15`). **Smallest correction:** use `pip install -r requirements.txt` (does not pin the conflicting pygments). End-to-end restore test passed: venv created, deps installed (exit 0), validator 50/50 (exit 0). |
| 3 | §2.3 (Backup) — **CORRECTED** | **Tested and fixed.** The original fixed-name `shutil.make_archive` command **silently overwrites** an existing backup (tested). **Replaced** with a timestamped command that **refuses to overwrite** (exit 1 on collision, original intact). Verified: archive created, contents extract and match. |
| 4 | §6 (Report preservation) | **Verified.** Copy-based `cp -p` preservation procedure tested in a disposable dir: copies succeed, originals remain, content matches. |
| 5 | §10 (Recovery) — **REVISED** | **Rewritten and tested.** Removed silent `2>/dev/null` error suppression. Revised procedure: refuses existing preservation dir; checks files exist before moving; reports every move result; aborts on failure; preserves run directories. Tested 3 scenarios (normal, collision, missing-file) — all pass. |
| 6 | §10 (Inspection commands) | **Verified.** Recovery inspection commands (`ls`, `for` loop, `head`, `python3 -c` json read) confirmed working on disposable dummy files. |
| 7 | §1/§5 commands | **Classified** (see verification report): pilot-runner commands NOT TESTED (forbidden); restore/backup/preservation/recovery/validator commands VERIFIED. |
| 8 | Checklist | **Updated** to reference the corrected restore (`requirements.txt`) and safer backup/recovery commands. |
| 9 | Verified/Assumption labels | **Applied throughout** — verified facts vs. assumptions distinguished; every corrected command marked VERIFIED with the actual test result. |

**Unchanged:** execution command, working directory, dependencies, PDF/GT
locations, validation steps, output locations, failure/field/flag recording,
verification steps, subset-support answer (no), and the authorization gate.
