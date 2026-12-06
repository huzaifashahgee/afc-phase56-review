# AFC Phase 5.6 — Risk and Execution Plan

**Project:** AFC — Phase 5.6 Synthetic Pilot Design
**Date:** 2026-12-06
**Mode:** **DESIGN ONLY.** **This is a plan for eventually running the pilot. The pilot has NOT been executed. No invoices generated, no code written, nothing deployed.**

**Companion to:** `AFC-PHASE5.6-SYNTHETIC-PILOT-DESIGN-R1.3.md`, `AFC-PHASE5.6-DATASET-AND-GROUND-TRUTH-SPECIFICATION-R1.3.md`, `AFC-PHASE5.6-PILOT-ACCEPTANCE-CRITERIA-R1.3.md`.

**Authorization boundary:** DESIGN ONLY. The execution plan below describes what **would** be done **after** the design is accepted and the required authorizations are obtained. **No execution step is authorized by this document.**

**Revision:** R1.3 — final targeted correction round (R12-01 ambiguous ground truth / Risk 9, R12-02 due-date classification, R12-03 statistical methodology, R12-05 field classification, R12-06 optional-field absence, R12-07 CSV wording). The original R1.2 (`AFC-PHASE5.6-RISK-AND-EXECUTION-PLAN-R1.2.md`) is preserved unchanged.

---

## 1. Execution Plan (step-by-step, future)

The pilot is executed **only after** the prerequisites (§2) are met and the Managing Director/Owner authorize execution. Each step records evidence (§5).

### Phase A — Preparation
**A1. Preflight on the owner's environment.** **The owner's WSL2 environment was previously established during Phase 4, and the model files (Qwen2.5-1.5B-Instruct-GGUF) were previously retrieved and verified during Phase 4.** However, **Arena's access to the owner's local environment is NOT established** — the pilot runner (Arena) runs in its own container, in which the owner's WSL2 workspace is **not visible**; **this does not mean the owner's environment is absent.** Current execution readiness therefore requires a **separate authorized preflight** on the owner's environment (confirming the workspace `~/afc-development/workspace`, the Python environment, the libraries, and the model weights are still present and functional **there**). **The preflight must be performed on the owner's environment, not inferred from Arena's container.** If the preflight cannot be completed on the owner's environment, STOP (do not create a substitute or conclude the environment is unavailable from Arena's view alone).
**A2. Create a dev copy.** Copy the frozen v2.3.3 baseline into the dev workspace. **Do not modify the baseline.**
**A3. Resolve the licensing decision.** Document the decision on the PDF library stack (pdfplumber/Camelot) and the PyMuPDF AGPL/commercial question. Pin exact library versions.
**A4. Build the extraction pipeline (dev copy only).** Implement the intake → extraction → normalization → validation stages per the pilot design. No production changes.
**A5. Prepare the ground-truth authoring tooling.** Tooling to author the ground-truth JSON and render the synthetic PDFs (fictional data only).

### Phase B — Dataset and ground truth construction
**B1. Author the ground truth.** The author defines the 50 invoices' correct values, expected flags, field classifications (Required/Optional/Conditional only; "missing-field-test" is a test designation, R12-05), optional-field absence as `OPTIONAL_ABSENT` (R12-06), and — for Group D — the **ambiguous fields recorded as `AMBIGUOUS`/`NOT_EXTRACTED`** (never a fabricated value), in the ground-truth JSON, **before** the extraction pipeline runs on them (C-04, R12-01, R12-05, R12-06).
**B2. Render the 50 synthetic PDFs** from the ground truth (fictional data only).
**B3. Independently verify the ground truth.** A second actor checks each rendered PDF against the ground-truth file (values present, defects present, flags correct). **For ambiguous invoices, the second reviewer independently verifies that the ambiguous information is genuinely ambiguous** (not resolvable from the source) before the `AMBIGUOUS`/`NOT_EXTRACTED` label is confirmed (C-04). Record the ground-truth verification log.
**B4. Separate the artifacts.** Store the ground truth and the source PDFs in directories **separate from** the extraction pipeline and its output. **All 50 eligible invoices remain in scope** (C-01); rejection-test documents, if retained, form a **separate supplementary test set** outside the 50.

### Phase C — Pilot execution
**C1. Run intake + extraction + validation** on the 50 PDFs. Record **automated processing time** (T1, T2) and **total elapsed** timestamps; human active labour (T3–T7) is recorded during verification. The three measurements (human active labour / automated processing time / total elapsed delivery time) are recorded **separately** and not summed. A missing `invoice_number` or `vendor_name` does **not** prevent processing — the invoice is processed under its `document_id` (C-01).
**C2. Human verification.** A verifier (different from the extraction operator) verifies **100% of applicable fields** against the source PDFs. Record human timings (T3–T5) and the QA log.
**C3. QA review.** Batch-level QA: confirm coverage, spot-check, resolve open exceptions.
**C4. Generate output.** Assemble the Excel workbook, the **two CSV exports** (`invoices.csv`, `line_items.csv`), and the manifest (C-07), ensuring the Excel and CSVs are consistent.
**C5. Score.** A scorer (with access to both the extraction output and the ground truth) computes the **eight metrics** (Metrics 1–8, including the duplicate-detection metric and the arithmetic-anomaly measurement over validation-check opportunities) against the acceptance criteria. **The scorer is distinct from the extractor operator and the verifier where feasible.**

### Phase D — Analysis and reporting
**D1. Compute metrics.** All **eight** metrics, plus the **mandatory seven-item reporting** (raw field-level accuracy, per-document field accuracy, document-level accuracy, document-level error counts, missing-field detection results, arithmetic anomaly detection results, duplicate detection results), using the statistical methodology in the acceptance criteria (C-03, C-05, C-06).
**D2. Compute labour times.** Measured **human active labour** per scenario, compared against the R3.1 assumptions; automated processing time and total elapsed reported separately (no double-counting).
**D3. Compute economics.** Measured human-labour cost per document, contribution at batch 10, net revenue per labour hour — reported against the **frozen R3.1 commercial assumptions** (unchanged). If economics fail, report honestly; do not change prices/assumptions retrospectively.
**D4. Produce the pilot result report.** GO / CHANGE / NO-GO per the acceptance criteria.
**D5. STOP and await MD review.** The result report is **not** a request for production authorization; it is a feasibility result requiring MD independent review.

---

## 2. Prerequisites

| Prerequisite | Status | Notes |
|---|---|---|
| Managing Director / Owner authorization to execute the pilot | **NOT obtained** | Required before Phase B/C |
| Owner's WSL2 environment | **Established in Phase 4** | Owner's WSL2 environment was established during Phase 4; **Arena's access to it is NOT established** — the owner's workspace is not visible from Arena's container, but this does **not** mean the environment is absent. Current readiness requires a **separate authorized preflight** on the owner's environment. |
| Dev copy of the frozen v2.3.3 baseline | **NOT created** | Must be a copy; baseline immutable |
| PDF library licensing decision | **UNRESOLVED** | pdfplumber/Camelot selection; PyMuPDF excluded unless documented |
| Exact library versions pinned | **NOT done** | Required before build |
| Model files (Qwen2.5-1.5B-Instruct-GGUF) | **Retrieved & verified in Phase 4** | Previously retrieved and verified during Phase 4; current presence to be re-confirmed via the authorized preflight on the owner's environment |
| Ground-truth authoring/rendering tooling | **NOT built** | Fictional data only |
| Scorer, verifier, extractor-operator roles assigned | **NOT done** | Independence required where feasible |
| Acceptance criteria accepted (pre-registered) | **Pending MD review** | Thresholds fixed in the acceptance-criteria document |
| Phase 4 F-02 — Drive backup/restore verification | **OPEN (NOT complete)** | Outstanding Phase 4 item; remains open and is **not** falsely marked complete |

**STOP condition:** if any prerequisite cannot be met, the pilot is **not** executed; the limitation is reported honestly rather than worked around.

---

## 3. Required Resources

- **Environment:** owner's WSL2 workspace with a Python environment; the frozen baseline copied to a dev workspace.
- **Software (to be installed in the dev environment, per licensing decision):** pdfplumber, Camelot (lattice/stream), openpyxl, pandas; the local LLM (Qwen2.5-1.5B-Instruct-GGUF) and its runtime; PDF rendering/authoring tooling.
- **Human roles:** ground-truth author, second-actor ground-truth verifier, extraction operator, human verifier, QA reviewer, scorer (roles may overlap where independence is not required, but extractor-operator and verifier should be distinct).
- **Time:** modest — a 50-document pilot is small. The dominant human cost is the 100% field verification.
- **Storage:** local (Architecture A) for the pilot — no cloud/Drive dependency for customer data (there is no customer data).

**No purchases are authorized** for the pilot. If a tool is required that is not already available, it is **not** purchased under this assignment; the limitation is reported.

---

## 4. Risks

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| 1 | Current execution readiness not confirmed → pilot cannot run | Medium | High | **Do not treat the owner's WSL2 environment as absent** (it was established in Phase 4; only Arena's access is not established). Perform a **separate authorized preflight on the owner's environment**; STOP if it cannot be completed there; report honestly |
| 2 | Licensing decision not made → build blocked | Medium | High | Resolve licensing before build; use permissively-licensed alternatives |
| 3 | PDF library cannot extract a layout variant | Medium | Medium | Include the layout variants in the corpus; if extraction fails, the metric measures it honestly |
| 4 | LLM mapping introduces semantic errors | Medium | Medium | 100% human verification; deterministic validation authoritative; measure the gap |
| 5 | Human verification time exceeds assumptions | Medium | High | Measure actual time; if materially higher, re-run economics |
| 6 | Synthetic corpus does not represent real invoices | Certain | Medium | Disclose as a known limitation; pilot is a feasibility lower-bound, not real-world proof |
| 7 | Clustering overstates field-level precision | Certain (if ignored) | Medium | Cluster-aware reporting; 50 documents are the independent clusters; field-level ESS not assumed = 50 nor = field count; no unsupported CIs (R12-03) |
| 8 | Ground-truth generation errors | Low | High | Independent second-actor verification of ground truth (step B3) |
| 9 | Ambiguity in synthetic invoices unscoreable | Low | Medium | **Ground truth preserves genuine ambiguity (records `AMBIGUOUS`/`NOT_EXTRACTED`, never a single fabricated resolution); the second reviewer independently verifies that no single correct value is determinable from the source (step B3, R12-01); correct ambiguity handling is scored separately from extraction errors** |
| 10 | Thresholds manipulated after seeing results | Low | High | Thresholds pre-registered in the acceptance-criteria document; MD review |
| 11 | Pilot scope drifts into production/real data | Low | High | Strict design-only boundary; no real data; STOP conditions |
| 12 | Library version drift / transitive-dep licence issues | Medium | Medium | Pin versions; version-specific licence scan before any commercial use |
| 13 | Economic thresholds not met at measured times | Medium | High | Re-scope (not re-threshold); report honestly |

---

## 5. Evidence to Collect

For every executed step, retain complete raw evidence (not summaries). Evidence is retained locally (Architecture A) for the pilot.

| Evidence | Source step | Content |
|---|---|---|
| **Environment preflight log** | A1 | Hostname, kernel, WSL2 marker, Python version, library versions, model-weight presence — **captured on the owner's environment** (Arena's inability to see it is not evidence of absence) |
| **Dev-copy integrity log** | A2 | SHA-256 of the dev copy vs. baseline archive |
| **Licensing decision record** | A3 | Documented decision; pinned `requirements.lock`; licence-scan result |
| **Ground-truth files** | B1 | The 50-invoice ground-truth JSON (separate from extraction) |
| **Rendered PDFs** | B2 | The 50 synthetic PDFs + their SHA-256 |
| **Ground-truth verification log** | B3 | Second-actor verification record per invoice |
| **Three-way timing log** | C1 | **Three separate measurements per document:** (1) human active labour (T3–T7) timestamps, (2) automated processing time (T1–T2) timestamps, (3) total elapsed delivery time (`t_intake`→`t_delivered`) — kept separate, not summed |
| **QA log** | C2 | Per-field extracted vs. verified value, reviewer, timestamp, outcome |
| **QA-review log** | C3 | Batch QA record |
| **Output files** | C4 | The `.xlsx` workbook, **both CSV exports** (`invoices.csv`, `line_items.csv`), and the manifest — all consistent (C-07) |
| **Scoring worksheet** | C5 | The **eight-metric** computation with numerators/denominators, plus the mandatory seven-item reporting (C-03, C-05, C-06); FPR as FP ÷ (FP + TN) |
| **Labour-time comparison** | D2 | **Human active labour** measured vs. R3.1 assumptions; automated time & total elapsed reported separately (no double-counting) |
| **Economics computation** | D3 | Measured cost, contribution, net revenue per labour hour |
| **Pilot result report** | D4 | GO/CHANGE/NO-GO with all evidence references |

**Principle:** each claimed result must be backed by retained raw evidence. No evidence is fabricated or recreated.

---

## 6. STOP Conditions

The pilot execution **STOPS** (and is not worked around) if:
- The required environment cannot be positively established **via the authorized preflight on the owner's environment** (Arena's inability to see the owner's environment is not a valid basis for concluding it is absent).
- A required authorization (MD/Owner) is not obtained.
- A prerequisite (licensing, dev copy, model weights) cannot be met.
- The work would require modifying the frozen baseline, accessing real customer data, or any action outside the authorized scope.

When STOP is hit, the limitation is reported honestly; no substitute workspace or workaround is created.

---

## 7. Assumptions and Unresolved Questions

**Assumptions:**
- The 50-invoice corpus and the eight-stage workflow are sufficient for a feasibility pilot.
- The pre-registered acceptance criteria are appropriate.
- Local (Architecture A) execution is sufficient for the pilot (no customer data, no cloud dependency).

**Unresolved questions:**
- **Current execution readiness:** the owner's WSL2 environment and model files were established/verified in Phase 4, but **Arena cannot see the owner's environment**; a **separate authorized preflight** on the owner's environment is required to confirm current readiness. The owner's environment is **not** treated as absent.
- **Phase 4 F-02 (Drive backup/restore verification) — OPEN ITEM:** the outstanding Phase 4 F-02 Drive backup/restore verification **remains recorded as an open item and is NOT marked complete.** It is not resolved by this documentation round and must not be falsely reported as complete.
- Whether the required libraries remain available in that environment.
- Whether the measured **human active labour** times and metrics will meet the acceptance thresholds (unknown until execution).
- Whether the pilot result will support GO (unknown until executed and scored).

---

## 8. Self-Audit

| Check | Result |
|---|---|
| Execution plan is step-by-step and future-looking? | **Yes.** §1. |
| Prerequisites listed with status? | **Yes.** §2. |
| Required resources listed? | **Yes.** §3. |
| Risks listed with likelihood/impact/mitigation? | **Yes.** §4. |
| Evidence to collect specified? | **Yes.** §5. |
| STOP conditions defined? | **Yes.** §6. |
| Environment history represented accurately (owner WSL2 + model files established in Phase 4; Arena access NOT established; preflight required; owner env not treated as absent)? | **Yes.** A1, §2, §6, §7. |
| Phase 4 F-02 Drive backup/restore verification recorded as an OPEN item, not falsely marked complete? | **Yes.** §2, §7. |
| C-01: all 50 eligible invoices remain in scope; rejection tests separate supplementary set; missing invoice-number/vendor-name does not block processing? | **Yes.** B4, C1. |
| C-02 / R12-05: field classification (Required/Optional/Conditional only; "missing-field-test" is a test designation) and states (incl. `OPTIONAL_ABSENT`) referenced consistently with the pilot design? | **Yes.** B1, C2. |
| R12-06: optional-field absence represented as `OPTIONAL_ABSENT` (value:null) in ground truth and output? | **Yes.** B1, C4. |
| R12-02: Group E missing-field test targets are Required fields; absent Optional `due_date` is a separate optional-absence test, not a missing-Required-field event? | **Yes.** B1, C2. |
| C-04 / R12-01: second reviewer independently verifies ambiguity is genuine (no single correct value determinable); ground truth preserves ambiguity, never a single fabricated resolution; Risk 9 corrected? | **Yes.** B1, B3, §4 Risk 9. |
| C-05/C-06: eight metrics scored; arithmetic anomaly over validation-check opportunities; duplicate over the 1,225-pair universe? | **Yes.** C5, D1. |
| C-07 / R12-07: two CSV exports (`invoices.csv`, `line_items.csv`) generated and consistent with Excel? | **Yes.** C4, §5. |
| C-03 / R12-03: mandatory seven-item reporting computed; statistical methodology per acceptance criteria (ESS not assumed = 50 nor = field count; no unsupported CIs)? | **Yes.** D1. |
| Labour-time evidence records three separate measurements (human active / automated / total elapsed) with no double-counting? | **Yes.** C1, §5. |
| Commercial assumptions frozen (R3.1); failures reported honestly, not re-thresholded? | **Yes.** D3. |
| No claim the pilot has been executed? | **Yes.** |
| No code written, no installs, no real data, no Drive access, no purchases? | **Yes.** Design only. |
| Frozen baseline untouched? | **Yes.** (verified — baseline archive SHA unchanged) |

**Status:** DESIGN COMPLETE — awaiting Managing Director independent review. **Not MD-accepted.** **No execution authorized.** The Managing Director will independently review all four Phase 5.6 deliverables and decide whether to authorize pilot execution.
