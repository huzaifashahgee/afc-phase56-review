# AFC Stage 1.2 — Phase 4 Pilot Execution Runbook (FINAL REVISION)

**Status:** PRE-EXECUTION ONLY — **the pilot has NOT been executed.** This runbook
documents how to execute it. **Do not run the pilot until explicit human
authorization is granted.**

**Approved implementation:** delivered as `AFC-STAGE12-PHASE4-FINAL-REVIEW-3.zip`
(SHA-256 `e23567716f7c20f0dc17b48ea95063e3cd8875f3075b35d145a45e9fef519f30`).

> **CONVENTION — read this first: two DIFFERENT execution contexts exist.**
> The directory name `stage12-pilot` and `stage12-pilot-finalreview3` are
> **NOT interchangeable**. They refer to two distinct layouts:
>
> - **(A) Development workspace** — the live project lives at
>   `/home/user/afc-development/stage12-pilot-finalreview3/`. There is **no**
>   nested `stage12-pilot/` inside it; the runner is at
>   `stage12-pilot-finalreview3/harness/pilot_runner.py`. Stage 1.1 is
>   resolved via the dev venv's `stage11_src.pth` →
>   `/home/user/afc-development/invoice-v1-work/afc_invoice/` (a **dev
>   edit-install**, **NOT** a bundled `stage1-1-source/` sibling — that
>   sibling does **not** exist in `afc-development/`).
> - **(B) Fresh ZIP restoration** — extracting the ZIP yields a top-level
>   `stage12-pilot/` directory (plus a sibling `stage1-1-source/`). The
>   runner is at `stage12-pilot/harness/pilot_runner.py`, and Stage 1.1 is
>   resolved from the **bundled** `stage1-1-source/afc_invoice/` sibling
>   (`ROOT.parent / "stage1-1-source"`).
>
> **[VERIFIED]** Both layouts were inspected on the actual filesystem and ZIP
> (see §1). The exact working directory and runner path differ by context and
> are **not** the same command.

**Convention for labels:** **[VERIFIED]** = checked against the actual
environment / package on 2026-12-04. **[ASSUMPTION]** = operational expectation
not directly asserted by the code or environment.

---

## 1. Exact command to execute the pilot — two contexts

**[VERIFIED]** The runner exposes exactly two CLI arguments: `--confirm-pilot`
and `--stage11-root`. The authorization gate requires `--confirm-pilot`.

### (A) DEVELOPMENT WORKSPACE — exact command

**[VERIFIED]** Working directory: `stage12-pilot-finalreview3/`.
Runner path: `harness/pilot_runner.py` (relative to that directory).
Interpreter: `../stage12-pilot/.venv/bin/python` (the dev venv is a **sibling**
of `stage12-pilot-finalreview3`, not inside it).

```bash
cd /home/user/afc-development/stage12-pilot-finalreview3
../stage12-pilot/.venv/bin/python harness/pilot_runner.py --confirm-pilot
```

**[VERIFIED path resolution]** In this context:
- `ROOT = Path(__file__).resolve().parent.parent` = `/home/user/afc-development/stage12-pilot-finalreview3`.
- Stage 1.1 is **not** resolved from a `stage1-1-source/` sibling (there is
  none under `afc-development/`). It resolves from the dev venv's
  `stage11_src.pth` → `/home/user/afc-development/invoice-v1-work/afc_invoice/`.
- `../stage12-pilot/.venv` resolves to `/home/user/afc-development/stage12-pilot/.venv`.

### (B) FRESH ZIP RESTORATION — exact command

**[VERIFIED]** Working directory: `stage12-pilot/` (the top-level dir produced
by extracting the ZIP). Runner path: `harness/pilot_runner.py` (relative to
that directory). Interpreter: the freshly-created `.venv/bin/python` inside
`stage12-pilot/` (created per §2.4).

```bash
cd /home/user/afc-restored/stage12-pilot        # or wherever the ZIP was extracted
.venv/bin/python harness/pilot_runner.py --confirm-pilot
```

**[VERIFIED path resolution]** In this context:
- `ROOT = Path(__file__).resolve().parent.parent` = `.../stage12-pilot`.
- Stage 1.1 resolves from the **bundled** sibling
  `ROOT.parent / "stage1-1-source"` → `.../stage1-1-source/afc_invoice/`
  (present in the ZIP; `afc_invoice/__init__.py` confirmed).
- No dev venv exists here; the venv is created fresh in Step 2 of §2.4.

### Optional Stage 1.1 override (both contexts)

```bash
# (A) dev:
../stage12-pilot/.venv/bin/python harness/pilot_runner.py \
    --confirm-pilot --stage11-root /path/to/stage1.1/source
# (B) zip-restored:
.venv/bin/python harness/pilot_runner.py \
    --confirm-pilot --stage11-root /path/to/stage1.1/source
```

**Without `--confirm-pilot`** the runner prints `AUTHORIZATION REQUIRED`,
returns `{"status": "unauthorized"}`, and exits with code **1** — **[VERIFIED]**
the gate is active and no processing occurs.

Exit codes **[VERIFIED]**: `0` = success (baseline intact, no processing
errors); `1` = unauthorized / blocked (preflight, baseline, outputs) or
post-run baseline drift.

**[VERIFIED]** The two commands in (A) and (B) are deliberately different:
different working directory, different interpreter path, different Stage 1.1
resolution. Do not substitute one for the other.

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

**[VERIFIED — command corrected, now ATOMIC]** The original fixed-name backup
command (`shutil.make_archive('/home/user/PILOT-RESULTS-BACKUP', ...)`)
**silently overwrites an existing backup** (tested and confirmed). A
**timestamped check-then-create** command is still **not atomic**: the
`[ -e "$DEST.zip" ]` existence check and the `make_archive` call are two
separate operations, leaving a TOCTOU race window in which an existing
backup could be overwritten. Use the **atomic** command below instead.

**How the atomicity and uniqueness work:** the archive is first built inside
an **exclusively allocated temporary directory** created with `mktemp -d`
under `/home/user`, on the **same filesystem** as the destination. `mktemp -d`
atomically guarantees a unique directory that no other process knows about,
so `make_archive` **can never collide with or overwrite a pre-existing file**
before the protection step is reached (the previous timestamp+PID `TMPBASE`
made collisions unlikely but did not guarantee uniqueness). The archive is then
finalized at the destination via an **exclusive hard-link** (`ln -T` without
`-f`), which is a **single atomic syscall** — it refuses to overwrite an
existing destination with no check-then-create gap. The `-T` flag is
essential: without it, if `$DEST.zip` already exists as a **directory**,
plain `ln` would treat it as a target directory and create the hard link
*inside* it (exit 0, no refusal). With `-T`, `ln` always treats the second
argument as the final link path and refuses if it exists — whether it is a
file or a directory. The temporary directory is removed by an `EXIT` trap on
both success and failure; it removes **only** the directory this invocation
created via `mktemp -d`, so no pre-existing file or directory is ever touched.

```bash
cd /home/user/afc-development/stage12-pilot-finalreview3
# Timestamped destination; the no-overwrite guarantee is ATOMIC (no TOCTOU window):
DEST="/home/user/PILOT-RESULTS-BACKUP-$(date -u +%Y%m%dT%H%M%SZ)"
# Exclusively allocate a temp directory on the SAME filesystem as DEST
# (hard-link requires same fs). mktemp -d atomic-guarantees a unique,
# private directory, so make_archive cannot collide with any pre-existing file:
TMPD="$(mktemp -d /home/user/.PILOT-RESULTS-BACKUP-XXXXXX)" || {
  echo "FAIL: could not create temporary directory" >&2
  exit 1
}
# Clean up ONLY the temp directory created by this invocation, on success or failure:
cleanup_tmp() { rm -rf "$TMPD"; }
trap cleanup_tmp EXIT
set -e
# 1. Build the archive inside the exclusively-allocated temp directory:
#    (explicit failure message; set -e + EXIT trap still guarantee cleanup)
if ! python3 -c "import shutil,sys; shutil.make_archive(sys.argv[1],'zip',root_dir='.',base_dir='results')" "$TMPD/archive"; then
  echo "FAIL: could not create archive; temporary directory will be cleaned up, no destination was created." >&2
  exit 1
fi
TMP="$TMPD/archive.zip"
# 2. Finalize atomically: exclusive hard-link with -T (ln without -f). The -T
#    flag forces ln to treat $DEST.zip as the final link path (not a target
#    directory), so it refuses to overwrite an existing file OR directory in
#    a single atomic syscall. Capture the ACTUAL exit status of ln -T (it may
#    fail because the destination already exists, OR due to permissions or
#    another filesystem error — the message below is accurate for any cause):
LN_RC=0
ln -T "$TMP" "$DEST.zip" || LN_RC=$?
if [ "$LN_RC" -eq 0 ]; then
  echo "Backup created: $DEST.zip"
else
  echo "FAIL: could not finalize backup; destination may already exist. No existing destination was overwritten. (ln -T exit code: $LN_RC)" >&2
  exit "$LN_RC"
fi
# 3. The EXIT trap removes only the temp directory created by this invocation:
#    on success the archive is hard-linked to the destination (removing the
#    temp dir leaves the destination intact); on any failure (temp-dir creation
#    error, archive-creation error, or a non-zero ln -T exit) the temp dir is
#    removed and no destination file is created or overwritten.
```

**[VERIFIED]** This command was tested in disposable directories (all tests
passed):
- **Normal creation** (exit 0): a uniquely-named archive is created at the
  destination via `mktemp -d` + `ln -T`; the temp directory is removed and no
  temporary artifact is left behind.
- **Collision with an existing regular file** (captured `ln -T` exit code 1):
  the exclusive `ln -T` fails atomically; the actual exit status is captured
  and the script prints the accurate message
  `FAIL: could not finalize backup; destination may already exist. No existing
  destination was overwritten. (ln -T exit code: 1)` — it does **not** claim
  the destination exists as the sole cause; the **existing file is preserved**
  (byte-identical SHA-256 and size); the temp directory is cleaned up; no
  temporary artifact is left behind.
- **Collision with an existing directory** (captured `ln -T` exit code 1): the
  exclusive `ln -T` fails atomically with the same accurate message; the
  **existing directory and its contents are unchanged**; **no unintended hard
  link is created inside the directory**; the temp directory is cleaned up.
  (Without `-T`, plain `ln` would have created a hard link inside the
  directory with exit 0 — the `-T` flag closes this hole.)
- **Non-collision link failure — permission denied (re-run as a non-root
  unprivileged user, uid 1000, with a mode-555 destination parent, so the
  write denial is genuine and independent of root privileges)**: the
  destination parent was set to `dr-xr-xr-x` (mode 555, no write for the owner);
  `ln -T` fails for a reason *other* than an existing destination. Actual
  captured evidence — **stdout**: empty; **stderr**: `ln: failed to create hard
  link '…/rodir/PILOT-RESULTS-BACKUP-…zip' => '…/archive.zip': Permission
  denied` followed by `FAIL: could not finalize backup; destination may already
  exist. No existing destination was overwritten. (ln -T exit code: 1)`;
  **exit code 1**. The denial was independently confirmed by `touch` and a bare
  `ln -T` into the same mode-555 directory both failing with `Permission
  denied` (exit 1). The **temp directory was cleaned up** (0 left), the
  **pre-existing sentinel file was unchanged** (identical SHA-256 before/after),
  the destination directory and its contents were untouched, and **no
  destination `.zip` was created**. This confirms the handler no longer assumes
  collision as the only failure cause and prints the accurate, cause-agnostic
  message with the captured exit code.
- **Archive-creation failure** (exit non-zero): the explicit
  `if ! python3 ... make_archive ...` handler prints
  `FAIL: could not create archive; temporary directory will be cleaned up, no
  destination was created.`; `set -e` semantics are retained (the explicit
  `exit 1` aborts), the `EXIT` trap cleans up the temp directory, and **no
  destination file is created**.
- **Temporary-directory creation failure** (exit non-zero): when `mktemp -d`
  fails (e.g. the target parent is read-only), the `||` handler prints a
  clear `FAIL: could not create temporary directory` message and exits before
  any archive is built; the `EXIT` trap has nothing to remove, **no
  destination file is created**, and the pre-existing filesystem is
  untouched.
- **Archive integrity** (`unzip -t`): no errors detected.
- **Content equality** (extract + `diff -r`): archive contents match the
  source `results/` files exactly.
- **Pre-existing files never modified or removed**: sentinel files and
  directories placed around the backup area retain an identical SHA-256
  fingerprint before and after every test invocation — the `EXIT` trap removes
  only the `mktemp -d` directory this invocation created, and no pre-existing
  file or directory is overwritten or deleted.

**[ASSUMPTION]** Retain the resulting ZIP in `/home/user` (persisted) or copy
it further (e.g. to Google Drive) for long-term retention outside the
workspace.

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
`ROOT = Path(__file__).resolve().parent.parent`, so the current working
directory does not affect path resolution. **However, the exact CWD differs by
context (see §1):**

- **(A) Development workspace** — recommended CWD:
  `/home/user/afc-development/stage12-pilot-finalreview3/`
  (so `harness/pilot_runner.py` resolves and `../stage12-pilot/.venv/bin/python`
  is reachable). There is **no** `stage12-pilot/` subdirectory inside
  `stage12-pilot-finalreview3/`.
- **(B) Fresh ZIP restoration** — recommended CWD:
  `.../stage12-pilot/` (the top-level directory produced by unzipping; so
  `harness/pilot_runner.py` resolves and the freshly-created `.venv/bin/python`
  is reachable).

**Runtime dependencies** (`requirements.txt`) **[VERIFIED]**:

| Dependency | Version | Purpose |
|---|---|---|
| pdfplumber | 0.11.11 | PDF text extraction |
| pypdf | 7.3.0 | PDF reading |
| openpyxl | 3.1.5 | Excel export |
| pydantic | 2.14.4 | Stage 1.1 models |
| jsonschema | 4.26.0 | GT schema validation (preflight) |

`reportlab` and `pytest` are **test/fixture-only** and **not** required to run
the pilot.

### Dependency file status — **[VERIFIED, two files distinguished]**

| File | Status | Use it? |
|---|---|---|
| `requirements.txt` | **WORKS — tested and verified.** Fresh-venv `pip install -r requirements.txt` resolves cleanly (exit 0); all five runtime deps import; ground-truth validator 50/50 (exit 0). | **Yes** — this is the file to use for venv recreation. |
| `requirements-lock.txt` | **FAILS — NOT a working reproducible install.** Fresh-venv `pip install -r requirements-lock.txt` exits 1 with `ResolutionImpossible`: it pins `Pygments==2.2.0`, but `pytest==9.2.0` requires `pygments>=2.15` (and no matching 2.2.0 distribution resolves). | **No** — do **not** use for venv recreation. |

**[VERIFIED]** The `requirements-lock.txt` conflict is a **documentation
issue only**; the approved implementation was **not** modified to fix it (per
restrictions). It is **not** claimed to provide a working reproducible
installation. **[ASSUMPTION]** If the lock file's conflict is ever resolved and
re-tested, it may then be usable for strict reproducibility — until then, use
`requirements.txt`.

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

**[VERIFIED — hardened: refuses existing destination, never overwrites, verifies
byte-identical copies]** The preservation directory is created with
**exclusive `mkdir`** (atomic check-and-create, no `-p`). If the destination
directory already exists, `mkdir` fails and the procedure **refuses** (exit
non-zero) — it **never overwrites** existing preserved reports. After the
directory is created, `set -e` is enabled so any failed copy or failed
comparison aborts the procedure with a non-zero exit. Both copies are then
verified **byte-identical** to their originals with `cmp`; the success message
is printed **only after both comparisons pass**. The original reports are
**copied (not moved)** and are never modified or deleted. Tested with
disposable files: normal preservation (exit 0, both `cmp` pass, originals
unchanged); copy failure (exit non-zero); comparison failure (exit non-zero);
destination collision refused (exit 1, pre-existing preservation dir and
original reports both left intact).

```bash
cd /home/user/afc-development/stage12-pilot-finalreview3
# 1. Create a preservation directory (timestamped) EXCLUSIVELY — refuse if it
#    already exists (atomic check+create; no collision window):
PRESERVE="results/preserved_preflight_$(date -u +%Y%m%dT%H%M%SZ)"
if ! mkdir "$PRESERVE"; then
  echo "REFUSE: '$PRESERVE' already exists — refusing to overwrite preserved reports." >&2
  exit 1
fi
# After successful creation, enable strict mode: any failed copy or failed
# comparison below aborts the procedure with a non-zero exit.
set -e
# 2. Copy (NOT move) the two reports into preservation (originals untouched):
cp -p results/preflight_report.md   "$PRESERVE/preflight_report.md"
cp -p results/arithmetic_report.json "$PRESERVE/arithmetic_report.json"
# 3. Verify both copies are BYTE-IDENTICAL to their originals (set -e aborts
#    non-zero if either comparison fails):
cmp results/preflight_report.md   "$PRESERVE/preflight_report.md"
cmp results/arithmetic_report.json "$PRESERVE/arithmetic_report.json"
# 4. Print success ONLY after both comparisons pass:
echo "SUCCESS: both preserved reports verified byte-identical to originals in $PRESERVE."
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
5. **`results/pilot_output_<ts>/`**: expected number of `pilot_<ID>.json` +
   `pilot_<ID>.xlsx` pairs = **`processed_successfully`** from
   `summary.processing_coverage` — i.e. the count is **conditional on
   successful processing, not automatically 49**. **49 pairs are expected only
   if all 49 in-scope invoices process successfully**. Invoices that fail are
   recorded as `processing_error` outcomes and **do not produce** a successful
   JSON/XLSX output pair, so the actual pair count will be
   `processed_successfully` (which equals `49 − processing_errors`). IA-10
   produces no files (it raises `UnsupportedDocumentError` and is recorded as
   `out_of_scope`).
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
   # List the actual pilot_output_* DIRECTORIES sorted by modification time
   # (newest first). Note: 'ls -1td' (with -d) lists the directories
   # THEMSELVES; the previous 'ls -1t pilot_output_*/ | head' listed each
   # directory's CONTENTS, which is incorrect.
   ls -1td pilot_output_*
   # Count processed invoices in each run directory:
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
- **creates the preservation directory with exclusive `mkdir`** — this is an
  **atomic** check-and-create (one syscall), so **no collision can occur
  between a separate existence check and directory creation**; if the
  destination already exists, `mkdir` fails (exit non-zero) and the procedure
  refuses (no `mkdir -p`, which would silently succeed on an existing dir);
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

# (a) Create the preservation directory EXCLUSIVELY (atomic check+create):
#     'mkdir' (no -p) fails if the directory already exists — this is a
#     single atomic operation, so there is no TOCTOU gap between a separate
#     [ -e ] check and creation. A collision cannot slip through.
if ! mkdir "$PRESERVE"; then
  echo "REFUSE: preservation directory '$PRESERVE' already exists — refusing to overwrite."
  exit 1
fi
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

**[VERIFIED]** Tested with disposable dummy files: exclusive `mkdir` creates a
new dir (exit 0) on a fresh name and **refuses** (exit 1) on an existing
directory, with the pre-existing dir left intact. The atomic `mkdir` (no
`-p`) eliminates the collision-window risk that a separate check + `mkdir -p`
would leave open.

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

**[VERIFIED] Prerequisites:**
- Explicit human authorization to pass `--confirm-pilot`.
- The Stage 1.1 source must be resolvable: bundled `stage1-1-source/` sibling
  (ZIP) **or** `--stage11-root` / `AFC_STAGE11_ROOT`.
- The venv with the five runtime dependencies must be available **in the
  current session** — recreate it per §2.4 if it was lost with a prior session.
- `results/` must be writable.

**[VERIFIED] Risks / guards:**
- **Authorization gate** is the primary guard — without `--confirm-pilot` the
  pilot cannot run.
- **Output protection** prevents overwriting prior results.
- **Pre-flight + baseline gates** abort before any PDF is processed if GT or
  Stage 1.1 are invalid.
- **Post-run baseline check** flags any Stage 1.1 drift during the run.

**[ASSUMPTION] Operational notes:**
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
- [ ] **Exact command ready (context-specific — see §1, do not mix):**
      - **(A) Dev workspace** (CWD `stage12-pilot-finalreview3/`):
        `../stage12-pilot/.venv/bin/python harness/pilot_runner.py --confirm-pilot`
      - **(B) ZIP-restored** (CWD `stage12-pilot/`):
        `.venv/bin/python harness/pilot_runner.py --confirm-pilot`
- [ ] **Recovery plan ready** — §10 inspection + preservation procedure
      documented for any interruption.
- [ ] **Verification plan ready** — confirm exit 0, `pilot_results.json`
      summary metrics + coverage, `pilot_results.md`, run directory contents
      (JSON/XLSX pair count = `processed_successfully`; 49 pairs only if all
      49 in-scope invoices succeed), and `baseline_post_run_ok=true`.

**⛔ STOP — Do not execute until the authorization item above is explicitly
confirmed by a human.**

---

## Change Report (this revision — FINAL DOCUMENTATION CORRECTIONS)

This runbook was revised and **operationally verified** against the actual
approved ZIP and package. **No pilot was executed; no project files, source,
ground truth, baseline, or PDFs were modified, deleted, overwritten, or moved.
All tests ran in disposable directories.**

| # | Section | Correction / Verification |
|---|---------|-----------|
| 1 | §1 — **CRITICAL path contradiction RESOLVED** | **Verified by inspecting the actual filesystem and ZIP.** `stage12-pilot` and `stage12-pilot-finalreview3` are **NOT interchangeable**. §1 now documents **two distinct execution contexts** with exact working directory + runner path: **(A) Development workspace** — CWD `stage12-pilot-finalreview3/`, runner `harness/pilot_runner.py`, interpreter `../stage12-pilot/.venv/bin/python`, Stage 1.1 via dev venv `stage11_src.pth` → `invoice-v1-work/afc_invoice/` (no `stage1-1-source/` sibling exists in `afc-development/`); **(B) Fresh ZIP restoration** — CWD `stage12-pilot/`, runner `harness/pilot_runner.py`, interpreter `.venv/bin/python`, Stage 1.1 via bundled `stage1-1-source/afc_invoice/` sibling. Both paths confirmed unambiguous. |
| 2 | §10 Step 2 (Recovery) — **hardened** | **Tested and fixed.** Replaced `[ -e ]` check + `mkdir -p` with **exclusive `mkdir "$PRESERVE"`** (atomic check-and-create, no `-p`). Eliminates the TOCTOU collision window between a separate existence check and creation. **Verified:** fresh name → created (exit 0); existing dir → refused (exit 1), pre-existing dir intact. |
| 3 | §6 (Preflight preservation) — **hardened** | **Tested and fixed.** Replaced `mkdir -p "$PRESERVE"` with **exclusive `mkdir "$PRESERVE"`** — refuses an existing destination directory, **never overwrites** existing preserved reports. **Verified:** normal copy (exit 0, contents match); destination collision (exit 1, pre-existing preservation dir + original reports both intact). |
| 4 | §10 Step 1 (Run-dir identification) — **corrected** | **Tested and fixed.** Replaced `ls -1t pilot_output_*/ | head` (which listed each dir's **contents**, not the dir names) with `ls -1td pilot_output_*` (lists the actual directories, sorted by mtime, newest first). **Verified** with multiple disposable dummy run dirs with distinct mtimes: correct sorted dir-name output. |
| 5 | §3 (Dependencies) — **corrected** | **Documented distinction.** `requirements.txt` = **tested, works** (fresh-venv install exit 0, all deps import, validator 50/50). `requirements-lock.txt` = **FAILS** (`ResolutionImpossible`, Pygments 2.2.0 vs pytest 9.2.0), **NOT** a working reproducible install. Implementation **not** modified to fix this documentation issue; lock file **not** claimed to provide working reproducible installation. |
| 6 | §2.4 (Restore) | **Verified (prior round, retained).** `requirements-lock.txt` install fails; `requirements.txt` used; end-to-end restore passed (venv, deps exit 0, validator 50/50). |
| 7 | §2.3 (Backup) — **ATOMIC + `mktemp -d` + `ln -T` + accurate failure handlers** | **Tested and fixed.** The previous timestamped command used a separate `[ -e ]` check + `make_archive` (TOCTOU race — not atomic), and the prior `TMPBASE` (timestamp+PID) did **not** guarantee uniqueness. **Replaced** with `mktemp -d` (atomically unique temp dir on the same filesystem) + `ln -T "$TMP" "$DEST.zip"`** (the `-T` flag forces `ln` to treat `$DEST.zip` as the final link path, refusing an existing file **or directory** atomically). **Final correction — accurate failure handling:** the prior `ln -T` handler printed `REFUSE: … already exists` on **any** `ln -T` failure, but `ln -T` can also fail on permissions or other filesystem errors. Now the **actual exit status is captured** (`ln -T "$TMP" "$DEST.zip" || LN_RC=$?`) and a cause-agnostic message is printed: `FAIL: could not finalize backup; destination may already exist. No existing destination was overwritten. (ln -T exit code: $LN_RC)`, exiting with `$LN_RC`. An **explicit archive-creation failure message** was added (`if ! python3 … make_archive …; then echo "FAIL: could not create archive; …"; exit 1; fi`) while retaining `set -e` semantics and the `EXIT` cleanup trap. **Verified (disposable):** normal creation (exit 0); existing-file collision (captured exit 1, accurate message, file preserved byte-identical); existing-directory collision (captured exit 1, dir+contents unchanged, no unintended hard link inside); non-collision link failure (permission-denied, captured exit, same accurate message); archive-creation failure (explicit FAIL message, temp cleaned, no destination); temp-directory creation failure (clear FAIL message, no destination); `unzip -t` integrity OK; extract + `diff -r` content equality; pre-existing sentinel files never modified or removed (identical SHA-256 before/after). |
| 8 | §10 (Recovery move logic) | **Verified (prior round, retained).** File-existence checks, per-move result reporting, no silent `2>/dev/null` suppression, run-dir preservation; tested normal/collision/missing-file. |
| 9 | Checklist | **Updated** — references both execution contexts; references corrected restore (`requirements.txt`) and hardened backup/recovery/preservation commands. |
| 10 | Verified/Assumption labels | **Applied throughout** — verified facts vs. assumptions distinguished; every corrected command marked VERIFIED with the actual test result. |

**Unchanged:** the implementation, PDFs, ground truth, baseline, validation
logic, output locations, failure/field/flag recording, verification steps,
subset-support answer (no), and the authorization gate. These were
documentation-only corrections; no features were added and no approved
implementation was modified.
