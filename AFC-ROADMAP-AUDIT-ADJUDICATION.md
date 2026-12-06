# AFC — ROADMAP AUDIT ADJUDICATION
## Narrowly Scoped Read-Only Adjudication of Unresolved Issues

**Document:** `AFC-ROADMAP-AUDIT-ADJUDICATION.md`
**Adjudication date:** 2026-12-04
**Prepared by:** Independent Senior Project Auditor (read-only)
**Reporting to:** Managing Director, AI Freelance Corporation (AFC)
**Classification:** Read-only adjudication — disposable workspace, NOT uploaded
**Scope:** Adjudicates (1) original seven-phase structure, (2) Phase 2 dependency relevance, (3) minimum functional product path. **No source-code changes, no repo modifications, no new phases, no pilot execution, no changes to accepted deliverables, no modification of frozen Phase 5.5 R3.1 model or Phase 5.6 R1.3 design.**

---

## 1. CONFIRMED ORIGINAL ROADMAP HIERARCHY

### 1.1 Finding: No explicitly approved seven-phase roadmap ever existed as a standalone charter

**Evidence:**
- Drive `search_files` for files named with "seven-phase," "Phase-1-7," "Phase 1–7," or any "Phase" + "Roadmap/Plan/Structure/Hierarchy" returned **0 results**.
- The single authoritative original-plan roadmap document is **`08-Implementation-Roadmap.md`** (Document ID `AFC-0002-R1-H`, dated **2026-12-02**), located in `AI_FREELANCE_CORPORATION/01_CORPORATE_INTELLIGENCE/AFC-0002-R1_Architecture_Corrections/`. It defines **Phases 0 through 10** (eleven gated implementation steps), **not seven phases**. This is the only roadmap document in Google Drive that enumerates a phase sequence.
- The AFC-0002-R1 Index-and-Validation-Report (`00-AFC-0002-R1-Index-and-Validation-Report.md`) confirms `08-Implementation-Roadmap.md` as Deliverable H of the AFC-0002-R1 package and lists its MD5/SHA-256, confirming it as the authoritative original roadmap artifact.
- The AFC-0001 Corporate Feasibility Report and AFC-0002 Complete Technical Architecture define the **pre-roadmap** planning baseline (feasibility + architecture), but do **not** enumerate a seven-phase sequence.

**Conclusion:** **No authoritative seven-phase source exists.** There is no document in Google Drive or the workspace that was ever approved as a "seven-phase roadmap." The original approved roadmap is the **Phases 0–10** sequence in `08-Implementation-Roadmap.md`.

### 1.2 The current seven-phase structure is a later reconstruction

The seven-phase macro structure (Phase 1 = Feasibility, Phase 2 = Implementation, Phase 3 = Deployment, Phase 4 = Closure, Phase 5 = Commercial Preparation, Phase 6 = Launch, Phase 7 = Scale-up) is **not** found in any single charter. It is a **structural grouping reconstructed** from:
- Document headers in Phase 5.5/5.6 deliverables (e.g., "**Phase 5: Operational Readiness & Commercial Preparation**").
- The Phase 5.5 roadmap table (`AFC-PHASE5.5-FIRST-COMMERCIAL-SERVICE-RESEARCH-DESIGN-REPORT.md` §J), which explicitly maps implementation steps to sub-phase stages **5.1 through 5.5** — the only place a sub-phase structure is formally enumerated.
- Cross-references in Phase 5.5/5.6 records to "Phase 4 closure," "Phase 4 blocker" (F-01), and the original `08-Implementation-Roadmap.md` §15 ("Revenue-funded future upgrades") for Phase 7.

**This reconstruction is not the original.** It was not approved as a standalone document. The prior audit's seven-phase grouping was explicitly flagged as a "structural reconstruction, not a verbatim original document."

### 1.3 How the Phases 0–10 roadmap relates to the current Phase 1–7 structure

The two structures represent **different levels of planning, not conflicting roadmaps**:

| Level | Structure | Source | Nature |
|---|---|---|---|
| **Tactical / implementation** | Phases 0–10 | `08-Implementation-Roadmap.md` (AFC-0002-R1-H, 2026-12-02) | The **approved** original roadmap. Eleven sequential gated steps for building and launching the transcription/subtitle service. This is the only **approved** roadmap. |
| **Macro / corporate** | Phase 1–7 (reconstructed) | Document headers + Phase 5.5 sub-phase table + cross-references | A **later structural grouping** that emerged as the project advanced. Never chartered or approved as a standalone document. |

The macro structure **groups** the tactical Phases 0–10 (e.g., Phase 1 macro ≈ tactical Phases 0–1; Phase 2 macro ≈ tactical Phases 2–5; Phase 6 macro ≈ tactical Phases 9–10) and extends beyond the original tactical roadmap with Phase 4 (closure) and Phase 5 (commercial preparation) work that evolved after the original roadmap was authored.

**They do not conflict** — the tactical roadmap defines *how* to execute; the macro grouping describes *what has been worked on*. But the macro grouping was **never formally approved**, and the tactical roadmap remains the authoritative approved baseline. **Do not treat the reconstructed seven-phase structure as the original approved roadmap.**

---

## 2. PHASE 2 DEPENDENCY CLASSIFICATION

The original `08-Implementation-Roadmap.md` and Phase 2 core were built around **transcription/subtitle** functionality. The current commercial service is **Verified Invoice Data Extraction**. The MD-approved `v1.0` acceptance criteria (`MDP2-01`–`MDP2-09`, from `AFC-PHASE2-CORRECTIVE-ASSIGNMENT-MD-APPROVED-v1.0.md`, preserved verbatim in `AFC-ACCEPTANCE-CRITERIA-v3-2026-12-04.md`) are classified below for relevance to the **current invoice-processing service**. Code existence was verified against the frozen v2.3.3 baseline (`/home/user/afc-audit-v2.3.3/src/afc/`).

### 2.1 Classification Table

| ID | Criterion (verbatim) | Classification | Technical Reason & Source |
|---|---|---|---|
| **MDP2-01** | Intelligent Hermes COO with persistent memory, planning, delegation, monitoring and exception handling | **REQUIRED — shared infrastructure/security** | The invoice service's delivery workflow (Phase 5.5 §G, §F.4) requires orchestration, task delegation, monitoring, and the approval-gating that the COO mediates. `hermes_coo.py` (91 KB) exists in the frozen baseline and implements `execute_integrated_company_workflow()`, FTS5 persistent memory, and exception recovery. The COO is the **authority layer** that gates delivery releases. However, the full "intelligent" LLM-backed planning is not independently verified (MDP2-05 gap); the **delegation/monitoring/approval-gating** subset is required, the full LLM intelligence is a later improvement. |
| **MDP2-02** | Genuine model-backed Business Development agent | **NOT APPLICABLE** | The BD agent (`bd_agent.py`, 13 KB) performs lead research, qualification, and gig-prep — a **commercial/lead-generation function**, not part of the invoice-processing pipeline. The invoice service does not require a BD agent to extract, validate, and deliver invoice data. BD is relevant to Phase 6 (customer acquisition), not the invoice service itself. |
| **MDP2-03** | Production agent integrating the actual Whisper workflow | **TRANSCRIPTION-SPECIFIC** | Whisper/`faster-whisper` (`asr.py`, 4.3 KB; `production_agent.py`, 14 KB) is **automatic speech recognition** (audio→text). The invoice service processes **document PDFs**, not audio. No ASR is involved. This criterion is **specific to the original transcription/subtitle service** and is not required for invoice processing. |
| **MDP2-04** | Independent AI-assisted QA and Customer Success agent | **REQUIRED — for the invoice service** | The invoice service's core value proposition is **deterministic validation + independent QA + human review** (Phase 5.5 §D.5, §F.3; Phase 5.6 design §3). `qa_agent.py` (17 KB) implements the deterministic-structural + LLM-semantic QA pattern that Phase 5.5 §F.4 explicitly calls "a direct template for document QA." QA is **central** to the invoice service, not merely shared infrastructure. |
| **MDP2-05** | Real free/local/open-source model integration. No fake LLM responses. | **REQUIRED — for the invoice service** | The invoice service uses a **local LLM (Qwen2.5-1.5B-Instruct GGUF)** for document-type classification and field mapping (Phase 5.5 §F.1, §F.3; Phase 5.6 design §1). `llm.py` (`LocalLlamaCppBackend`, 10 KB) implements genuine `llama-cpp-python` GGUF inference with structured-output/Pydantic validation, timeout/error handling, and `is_real_local_model=True`. **Currently PARTIAL**: the model weights are not durably stored (`MODEL-001`), so real-model execution is not independently verified. This is a **mandatory** prerequisite for the invoice service. |
| **MDP2-06** | Working integration between Hermes and all three specialist agents | **REQUIRED — shared infrastructure/security** | The invoice service's delivery workflow routes through the broker-mediated agent architecture: intake → classification → extraction → validation → QA → human review → approval → delivery (Phase 5.5 §G). `message_bus.py` (6 KB) implements typed inter-agent messages with payload-hashing; `hermes_coo.py` orchestrates. The **integration/authority architecture** is required. Note: the "three specialist agents" (BD/Production/QA) may be re-scoped for invoice processing (Production→Extraction, QA→Document-QA), but the **integration backbone** is required. |
| **MDP2-07** | Level 2 autonomy: consequential external actions require human approval | **REQUIRED — shared infrastructure/security** | The invoice service **mandates** Level-2 human approval before delivery release (Phase 5.5 §D.8; §F.4 "Approval gateway → Level-2 human approval before delivery release"). `approvals.py` (9 KB), `human_auth.py` (32 KB, Ed25519 `SignedHumanDecision`), and `authority_broker.py` (78 KB) implement this. **Do not waive.** This is a genuine security/authority control. |
| **MDP2-08** | End-to-end testing: model failures, timeouts, invalid outputs, duplicate tasks, retries, recovery, authorization | **REQUIRED — shared infrastructure/security** | Any production invoice service needs E2E testing of failure modes, retries, recovery, and authorization. The frozen baseline has 6 test files (`tests/`), including `test_integration_real_models.py` and `test_unit_faults_and_security.py`. **Do not waive** reliability/recovery testing. Currently the `18/18` vs `17/17` discrepancy (`EVIDENCE-001`) is unresolved. |
| **MDP2-09** | Reproducible source code, test evidence, documentation and verified Google Drive delivery | **REQUIRED — shared infrastructure/security** | Reproducibility and verified delivery are required for any production service. The `v3` continuity package and `RECOVERY-TEST-001` (records-only, PASS WITH CONDITIONS) partially satisfy this, but `MODEL-001` (durable model packaging) and `v1.0` test artifacts remain outstanding. **Do not waive** reproducibility. |

### 2.2 Gate Determination

**The entire Phase 2 acceptance gate does NOT need to block invoice-service development.** Only the **shared-requirement subset** must be satisfied before invoice-service implementation:

| Classification | Criteria | Must Satisfy Before Invoice Development? |
|---|---|---|
| **REQUIRED — shared infrastructure/security** | MDP2-01, MDP2-06, MDP2-07, MDP2-08, MDP2-09 | **YES** — these are the authority/security/reliability backbone. Do not waive. |
| **REQUIRED — for the invoice service** | MDP2-04, MDP2-05 | **YES** — QA and local-LLM integration are core to the invoice service. |
| **TRANSCRIPTION-SPECIFIC** | MDP2-03 | **NO** — Whisper/ASR is not used by invoice processing. May be deferred or separated. |
| **NOT APPLICABLE** | MDP2-02 | **NO** — BD agent is a commercial/lead-gen function, not part of the invoice pipeline. May be deferred. |

**Rationale:** The original Phase 2 acceptance was scoped to the **transcription/subtitle service**. MDP2-03 (Whisper) and MDP2-02 (BD) were designed for that service. The invoice service shares the **authority architecture, QA pattern, local-LLM backend, and integration backbone** (MDP2-01, 04, 05, 06, 07, 08, 09) but does **not** use ASR or BD. Therefore the gate should be **re-scoped**: invoice-service development is gated on the **7 shared/invoice-specific criteria** (MDP2-01, 04, 05, 06, 07, 08, 09), while MDP2-02 and MDP2-03 can be tracked separately for the (now-deferred) transcription service.

**Critical caveat:** The 7 shared/invoice-specific criteria are **currently NOT ACCEPTED (0/9 overall)**. MDP2-05 is PARTIAL (model weights absent from durable storage). MDP2-08 has an unresolved test-count discrepancy. **The invoice service cannot be built on a non-accepted shared foundation.** The re-scoping does not waive controls — it correctly identifies which controls apply to the invoice service.

---

## 3. MINIMUM FUNCTIONAL PRODUCT PATH

### 3.1 Existing AFC architecture mapped to the invoice-processing service

The frozen v2.3.3 baseline (`/home/user/afc-audit-v2.3.3/`, SHA-256 `80e1b566…d36c1d24`, 1,190,739 B, verified) contains **24 `src/afc/*.py` modules** (~8,321 LOC) + 4 migrations + 6 test files. Code existence was verified directly.

**Components that EXIST and CAN be reused (verified in code):**

| Component | File(s) | Size | Reuse for Invoice Service | Evidence |
|---|---|---|---|---|
| **Local LLM backend** | `llm.py` (`LocalLlamaCppBackend`) | 10 KB | Field mapping + document classification (Qwen2.5-1.5B GGUF). Structured output via Pydantic/GBNF, timeout/error handling, `is_real_local_model=True`. | Verified: class exists, `is_real_local_model = True` |
| **Provenance/audit helpers** | `util.py` (`atomic_write`, `canonical_json`, `sha256_bytes/text/file`, `ensure_within`) | 1.8 KB | SHA-256 manifests, audit chain, atomic output writes. | Verified: functions present |
| **Input validation** | `security.py` (`validate_customer_input`) | 1.6 KB | Input validation pattern (symlink/traversal guards, size cap). **NOTE:** currently configured for audio/video suffixes — **must be extended** for `.pdf`. | Verified: function present; `ALLOWED_INPUT_SUFFIXES` = audio/video only |
| **Authority broker** | `authority_broker.py` | 78 KB | Role-scoped broker daemon, approval/audit chain. | Verified: file present |
| **Approval / human-review** | `approvals.py` + `human_auth.py` (`ApprovalWorkflowGateway`, `HumanApprovalAuthority`, `SignedHumanDecision`, Ed25519) | 9 KB + 32 KB | Level-2 human approval before delivery; `SignedHumanReview` pattern for reviewer attestation. | Verified: classes present, Ed25519 imports |
| **QA pattern** | `qa_agent.py` (`QAAgent`) | 17 KB | Deterministic-structural + LLM-semantic QA template for document QA (Phase 5.5 §F.4: "direct template for document QA"). | Verified: class present |
| **State/DB schema** | `db.py` | 30 KB | SQLite schema: customers, orders, tasks, deliverables, qa, approvals, audit, finance; SHA-256 audit chain. | Verified: tables present |
| **Message bus** | `message_bus.py` | 6 KB | Typed inter-agent messages with payload-hashing. | Verified: file present |
| **Finance/reporting** | `finance.py` + `dashboard.py` | 2 KB + 7 KB | Financial tracking + reporting patterns. | Verified: files present |
| **Sandbox / permissions** | `sandbox.py` + `permissions.py` | 7.5 KB + 7.5 KB | Worker confinement, role-scoped SQL restrictions. | Verified: files present |
| **Model registry** | `model_registry.py` | 6.7 KB | Model version pinning/registry pattern. | Verified: file present |

**Components that are UNBUILT or require new construction:**

| Component | Status | Reason |
|---|---|---|
| **PDF extraction libraries** (PyMuPDF, pdfplumber, Camelot, Docling) | **NOT in baseline** | Phase 5.5 §F.2: "to be added in owner WSL2 — NOT in baseline, NOT installed here." Licensing decision (PyMuPDF AGPL) UNRESOLVED. |
| **Document extraction + validation module** (parse → map → validate) | **NOT built** | Phase 5.5 §J step 3; Phase 5.6 execution plan A4. Requires owner WSL2. |
| **Invoice field-mapping schema** | **NOT built** | Phase 5.6 §3.1 defines the schema (design only); no code. |
| **Document QA module for invoices** | **NOT built** | `qa_agent.py` is a pattern/template; the invoice-specific QA module must be built (adapt the pattern). |
| **Excel/CSV output assembly** | **NOT built** | openpyxl/pandas NOT in baseline (Phase 5.5 §F.2). Output schema defined (Phase 5.6 §3.2) but no code. |
| **Ground-truth authoring/rendering tooling** | **NOT built** | Phase 5.6 execution plan A5. Fictional-data tooling not built. |
| **Invoice-specific input validation** | **NOT built** | `security.py` `validate_customer_input` is audio/video-only; must be extended for `.pdf` suffix + PDF-specific checks. |
| **Model weights (Qwen2.5-1.5B GGUF)** | **NOT durably stored** | `MODEL-001`: absent from Drive and `AFC-Phase2-source.zip`. Retrieval script exists (`scripts/retrieve_and_verify_models.py`) but weights not persisted. |

### 3.2 Minimum end-to-end demonstration path (synthetic, 50 fictional invoices)

The minimum functional product is a **synthetic pilot** (Phase 5.6 design) — not a production service. The following maps the 8 required capabilities to reused/built components:

| Capability (required) | Reused from Baseline? | New Build Required? | Mandatory Prerequisite |
|---|---|---|---|
| **1. Invoice input** | Partially — `security.py` `validate_customer_input` pattern (must extend for `.pdf`) | Yes — PDF suffix + PDF-specific checks | Owner WSL2 environment |
| **2. Data extraction** | **No** — no PDF libraries in baseline | Yes — pdfplumber/Camelot extraction module | PDF library licensing decision + version pinning |
| **3. Deterministic validation** | Pattern only — `util.py` helpers; no invoice validation logic | Yes — total-sum, VAT-math, required-field, duplicate checks (Phase 5.6 §3.5) | PDF extraction module built |
| **4. Human verification** | Yes — `SignedHumanReview` / `SignedHumanDecision` pattern (Ed25519) | Minimal — wire to invoice output schema | Approval/authority architecture (exists) |
| **5. Excel/CSV output** | **No** — openpyxl/pandas not in baseline | Yes — output assembly per Phase 5.6 §3.2 schema | Extraction + validation built |
| **6. Error handling** | Pattern — `util.py` atomic_write; exception-queue pattern | Yes — invoice-specific exception handling (no silent failures, Phase 5.6 §3.6) | Validation module built |
| **7. Backup and recovery** | Yes — SQLite online backup pattern (`db.py`); backup design doc (`06-Backup-and-Recovery-Design.md`) | Minimal — verify restore in disposable env | **F-02 OPEN** for Drive; Architecture A (local-only) avoids F-02 for synthetic pilot |
| **8. Security and data handling** | Yes — `sandbox.py`, `permissions.py`, `authority_broker.py`, `human_auth.py` | Minimal — extend `validate_customer_input` for PDFs; validate isolation | Sandbox confinement validated for document processing |

### 3.3 Mandatory prerequisites vs. later improvements

**Mandatory prerequisites (before any end-to-end demo):**

1. **Owner WSL2 environment established** — `~/afc-development/workspace`, Python venv, model weights. (Phase 5.6 execution plan A1; currently **UNRESOLVED** — `~/afc-development/` absent in container.)
2. **Dev copy of frozen v2.3.3 baseline** created (baseline immutable). (Phase 5.6 A2; **NOT created**.)
3. **PDF library licensing decision** — pdfplumber/Camelot selection; PyMuPDF AGPL/commercial question resolved. (Phase 5.6 A3; **UNRESOLVED**.)
4. **Exact library versions pinned.** (Phase 5.6; **NOT done**.)
5. **Model weights (Qwen2.5-1.5B-Instruct-GGUF) durably available** — `MODEL-001` currently open. (Phase 5.6; **UNVERIFIED**.)
6. **`validate_customer_input` extended** for `.pdf` suffix + PDF-specific input checks.
7. **Ground-truth authoring/rendering tooling** built (fictional data only). (Phase 5.6 A5; **NOT built**.)

**Later improvements (NOT needed for minimum demo):**

- **OCR (Tesseract/EasyOCR/RapidOCR)** for scanned PDFs — excluded from pilot scope (Phase 5.6 §2).
- **Docling** for complex/scanned layouts — excluded from pilot scope (Phase 5.6 §2).
- **Arabic support** — deferred (Phase 5.5 §I).
- **ERP integrations** — deferred (Phase 5.6 §2).
- **Multiple currencies** — AED-only in pilot (Phase 5.6 §2).
- **Customer demand validation** — separate workstream (Phase 5.5 §5).
- **Fiverr gig publication / Phase 6** — not part of the demo.
- **BD agent (MDP2-02)** — not part of the invoice pipeline.
- **Whisper/transcription (MDP2-03)** — not used by invoice service.

### 3.4 Reuse determination

**Code that can actually be reused (verified present in frozen v2.3.3 baseline):**
- `llm.py` (`LocalLlamaCppBackend`) — local LLM for field mapping.
- `util.py` — SHA-256, atomic_write, canonical_json provenance helpers.
- `approvals.py` + `human_auth.py` — Level-2 human approval + signed review.
- `authority_broker.py` — role-scoped broker + audit chain.
- `qa_agent.py` — QA pattern template (must adapt for invoices).
- `db.py` — SQLite schema (customers/orders/tasks/deliverables/qa/approvals/audit/finance).
- `message_bus.py` — inter-agent messaging.
- `finance.py` + `dashboard.py` — financial tracking patterns.
- `sandbox.py` + `permissions.py` — worker confinement + role restrictions.
- `security.py` — input validation pattern (**must extend** for PDFs).

**Components that remain unbuilt or unverified:**
- PDF extraction libraries (not in baseline).
- Document extraction + validation module (not built).
- Invoice field-mapping schema code (design only).
- Excel/CSV output assembly (libraries not in baseline).
- Ground-truth tooling (not built).
- Model weights (not durably stored — `MODEL-001`).
- `validate_customer_input` PDF extension (not built).

**Do not assume historical code works without evidence:** The Phase 2 Final Technical Audit Report (`AFC-PHASE2-FINAL-TECHNICAL-AUDIT-REPORT.md`) reports MDP2-01/02/03/04/06/07 as PASS against the transcription service, but **MDP2-05 is PARTIAL** (real-model execution not independently reproduced; weights absent). The 18/18 vs 17/17 discrepancy (`EVIDENCE-001`) is unresolved. The reusable components are **verified to exist as code** but their **runtime behavior with the invoice pipeline is unverified** — no invoice-processing workflow has ever executed.

---

## 4. EVIDENCE GAPS

1. **No approved seven-phase roadmap document exists.** The original approved roadmap is the Phases 0–10 sequence in `08-Implementation-Roadmap.md`. The seven-phase structure is a later reconstruction, never chartered.
2. **Original Phase 2 corrective assignment prompt (`CONT-003`)** — never recovered verbatim; `AFC-PHASE2-CORRECTIVE-ASSIGNMENT-MD-APPROVED-v1.0.md` is the MD-approved replacement, not a reconstruction.
3. **Phase 4 standalone charter** — no document defines Phase 4 boundaries; reconstructed from Phase 5.5/5.6 cross-references.
4. **Phase 5.7 planning records** — none exist in Drive or workspace.
5. **`MODEL-001`** — `faster-whisper-tiny.en` snapshot and `Qwen2.5-0.5B` GGUF absent from Drive and `AFC-Phase2-source.zip`.
6. **`EVIDENCE-001`** — 18/18 vs 17/17 test discrepancy cause unestablished.
7. **Phase 2 acceptance re-scoping decision** — the MD-approved `v1.0` criteria were scoped to the transcription service; no document has formally re-scoped them for the invoice service. The classification in §2 is an auditor's technical determination, not an approved decision.
8. **PDF library licensing decision** — PyMuPDF AGPL/commercial question unresolved.
9. **Service-scope-change decision record** — no document records the formal decision to pivot from transcription/subtitles to invoice data extraction.

---

## 5. RECOMMENDED NEXT EXECUTION GATE

**Recommended next execution gate: Resolve the Phase 2 shared-requirement subset (MDP2-01, 04, 05, 06, 07, 08, 09) before invoice-service development.**

Rationale:
- The invoice service **cannot** be built on a non-accepted shared foundation. MDP2-05 (local model integration) is PARTIAL — the model weights are not durably stored. MDP2-08 (E2E testing) has an unresolved discrepancy. MDP2-07 (human approval) and MDP2-09 (reproducibility) are unmet.
- MDP2-02 (BD) and MDP2-03 (Whisper) are **not required** for invoice processing and should be tracked separately for the deferred transcription service.
- Resolving the shared subset is a **prerequisite** for both the Phase 5.6 synthetic pilot (which needs the local LLM, QA pattern, approval architecture, and audit chain) and any invoice-service implementation.

**Concrete gate sequence (recommended, awaiting MD approval):**

1. **Gate 1 — Durable model storage (`MODEL-001`):** Authorize retrieval and durable storage of `Qwen2.5-1.5B-Instruct-GGUF` (and `faster-whisper-tiny.en` if transcription is retained). Verify via SHA-256 in Drive.
2. **Gate 2 — Shared-requirement acceptance:** Re-scope Phase 2 `v1.0` acceptance to the 7 shared/invoice-specific criteria (MDP2-01, 04, 05, 06, 07, 08, 09). MD to review and accept each individually. MDP2-02 and MDP2-03 tracked separately.
3. **Gate 3 — Owner environment + PDF licensing:** Establish owner WSL2 environment; resolve PDF library licensing; pin versions.
4. **Gate 4 — Phase 5.6 pilot execution:** Execute the synthetic pilot (50 fictional invoices) on the owner's environment to obtain measured economic data.
5. **Gate 5 — Phase 6 launch:** Only after Gates 1–4 pass and the 12-item Go/No-Go checklist is all "yes."

**F-02 note:** For the **synthetic pilot** (no real customer data), Architecture A (local-only) avoids the F-02 Drive backup/restore dependency. F-02 remains a **mandatory** gate before any **real customer data** processing, but does not block the synthetic pilot.

---

## 6. DECISIONS REQUIRING MANAGING DIRECTOR APPROVAL

All of the following are **awaiting MD approval** — none implemented, none authorized:

1. **Re-scope Phase 2 `v1.0` acceptance** from the transcription-service criteria (MDP2-01–09 as-is) to the invoice-service-relevant subset (MDP2-01, 04, 05, 06, 07, 08, 09), with MDP2-02 (BD) and MDP2-03 (Whisper) tracked separately for the deferred transcription service.
2. **Authorize `MODEL-001` resolution** — retrieval and durable storage of model weights, with Drive SHA-256 verification.
3. **Authorize owner WSL2 environment establishment** and dev-copy creation from the frozen v2.3.3 baseline.
4. **Resolve the PDF library licensing decision** (pdfplumber/Camelot; PyMuPDF AGPL/commercial question) and pin exact versions.
5. **Authorize Phase 5.6 synthetic pilot execution** on the owner's environment (after Gates 1–3 pass), or formally close the 5.6 documentation cycle.
6. **Approve the minimum functional product path** (§3) as the basis for invoice-service development — or direct an alternative path.
7. **Confirm F-02 scope:** For the synthetic pilot, confirm Architecture A (local-only) is acceptable, with F-02 as a mandatory gate only before real customer data.
8. **Document the service-scope pivot** (transcription → invoice extraction) as a formal decision record, if not already done.

---

*End of `AFC-ROADMAP-AUDIT-ADJUDICATION.md`. Read-only adjudication — disposable workspace, not uploaded, not modified into any existing record. STOP — awaiting MD review.*
