# AFC — EXECUTION STRATEGY REVIEW
## Chief Technical Architect & Project Execution Auditor Assessment

**Document:** `AFC-EXECUTION-STRATEGY-REVIEW.md`
**Review date:** 2026-12-04
**Prepared by:** Chief Technical Architect and Project Execution Auditor
**Reporting to:** Managing Director, AI Freelance Corporation (AFC)
**Classification:** Read-only strategy assignment — disposable workspace, NOT uploaded
**Scope:** Move AFC from current state to a functioning, commercially usable **Verified Invoice Data Extraction** service. Priority: a working product, not architectural perfection or further documentation.

**Authorization boundary:** Read-only. No source-code changes, no DB changes, no installs, no downloads, no config changes, no migrations, no deployment, no repo modifications, no phase-status changes, no pilot execution, no changes to accepted/frozen deliverables (Phase 5.5 R3.1, Phase 5.6 R1.3). Non-mutating inspection only.

---

## 1. EXECUTIVE RECOMMENDATION

**Stop producing documentation. Start building.**

AFC has spent the past two weeks producing extensive, well-corrected design documents (Phase 5.5 R1→R3.1, Phase 5.6 R1.1→R1.3) while **zero lines of invoice-processing code have been written and zero invoices have been processed.** The design is converged and frozen. The blocker is not design — it is **execution environment readiness** and **model durability**.

**Recommended strategy: a single, narrow, gated build track that reuses the existing Phase 2 authority architecture and builds only the invoice-specific extraction pipeline on top of it.** Do not build a new agent framework. Do not build transcription. Do not rebuild functioning components. Reuse what works, build only what is missing.

**The critical path is:** (1) establish the owner's WSL2 dev environment + retrieve the Qwen LLM weights, (2) build the invoice extraction/validation pipeline reusing `llm.py`/`qa_agent.py`/`approvals.py` patterns, (3) run the Phase 5.6 R1.3 synthetic pilot (already designed — do not redesign it), (4) verify Excel/CSV output + human-review workflow, (5) only then consider commercial launch.

**The single biggest risk to this strategy:** the owner's WSL2 environment (`~/afc-development/workspace`) is **not established in this container** and has never been verified. If it cannot be established, nothing builds. This is the first thing to confirm.

---

## 2. VERIFIED CURRENT PROJECT STATE

### 2.1 What exists (verified by inspecting the frozen v2.3.3 baseline)

The frozen baseline `AFC-Phase2-source.zip` (Drive ID `1dr5amvgBfbwiK9A9adMPhizvfB9NUiXV`, SHA-256 `718e16b513c219041e1083068d9b357a62f0cbca502bcf155660a22da8093047`) was extracted to `/home/user/afc-audit-v2.3.3/` and inspected. It contains:

- **24 `src/afc/*.py` modules** (~8,321 LOC): a real `llama-cpp-python` GGUF backend, `faster-whisper` ASR backend, four LLM-backed agents (Hermes COO, BD, Production, QA/CS), an out-of-process authority broker with Ed25519 human approvals, kernel-enforced worker confinement, SQLite state, and crash/backup recovery.
- **4 SQLite migrations** (`0001`–`0004`) with append-only triggers on `finance_transactions` and `audit_logs`, SHA-256 audit chain, and role-scoped permissions.
- **6 test files** (`test_system.py`, `test_actual_asr.py`, `test_integration_real_models.py`, `test_unit_faults_and_security.py`, `test_phase2_2_approval_security.py`, `test_phase2_3_adversarial_authority.py`).
- **Pinned dependencies** (`requirements.lock`): `llama-cpp-python==0.3.38`, `faster-whisper==1.2.1`, `ctranslate2==4.9.1`, `pydantic==2.13.4`, `cryptography==46.0.7`, `hermes-agent==0.19.0`.

**Code-level verification confirmed** (not just document claims):
- `llm.py::LocalLlamaCppBackend` — genuine local LLM, `is_real_local_model=True`, refuses raw DB handles, enforces schema via GBNF+Pydantic, logs every call to broker. **Reusable for invoice field mapping.**
- `util.py` — `atomic_write`, `canonical_json`, `sha256_bytes/text/file`, `ensure_within`. **Reusable for provenance/audit.**
- `approvals.py` + `human_auth.py` — `ApprovalWorkflowGateway` (holds zero signing keys), `HumanApprovalAuthority`, Ed25519 `SignedHumanDecision`, `HumanTrustAnchor`. **Reusable for human-review gating.**
- `authority_broker.py` — out-of-process broker daemon, role-scoped clients, SQL firewall, cryptographic authority chain. **Reusable for the authority layer.**
- `qa_agent.py::QAAgent` — deterministic-structural + LLM-semantic QA pattern. **Reusable as template for invoice QA.**
- `db.py` — SQLite schema: actors, customers, orders, tasks, deliverables, qa_checks, revisions, approval_requests/decisions/consumptions, finance_transactions, audit_logs, backup_runs, security_audit_chain. **Reusable for state/audit.**
- `message_bus.py` — typed inter-agent messages (`DELEGATE_TASK`, `TASK_RESULT`, `APPROVAL_GATE`) with payload-hashing and route enforcement. **Reusable for orchestration.**
- `sandbox.py` + `permissions.py` — worker confinement, role-scoped SQL restrictions. **Reusable for security.**

### 2.2 What does NOT exist

- **No invoice-processing code.** No PDF extraction module, no invoice field-mapping schema code, no invoice-specific validation logic, no Excel/CSV output assembly, no ground-truth tooling.
- **No PDF libraries** (PyMuPDF, pdfplumber, Camelot, Docling) — not in baseline, not installed.
- **No openpyxl/pandas** — not in baseline `requirements.lock`.
- **`validate_customer_input` in `security.py`** is configured for **audio/video suffixes only** (`.wav`, `.mp3`, `.m4a`, `.flac`, `.ogg`, `.mp4`, `.mov`, `.mkv`, `.webm`). **No PDF support.** Must be extended.
- **The owner's WSL2 environment** (`~/afc-development/workspace`) — **NOT present in this container** (verified: `afc-development` does not exist). Never verified on the owner's actual laptop.

### 2.3 Acceptance state

- **Phase 2 `v1.0`: 0/9 criteria accepted** (`MDP2-01`–`MDP2-09`). The Phase 2 Final Technical Audit Report (`AFC-PHASE2-FINAL-TECHNICAL-AUDIT-REPORT.md`, in workspace/Drive) reported MDP2-01/02/03/04/06/07 as PASS against the **transcription service**, but MDP2-05 as **PARTIAL** (real-model execution not independently reproduced in that audit session because weights were absent).
- **`EVIDENCE-001`**: 18/18 vs 17/17 test discrepancy — cause unestablished, both logs preserved.
- **`MODEL-001`**: partially outdated (see §6) — `faster-whisper-tiny.en` is now archived in Drive (2026-12-04); Qwen LLM weights remain a durability gap.

### 2.4 Documentation state

- 398 Drive files; 40+ workspace AFC MD files across Phases 2–5.6.
- Phase 5.5 R3.1 (frozen financial model) and Phase 5.6 R1.3 (frozen pilot design) are **converged and authoritative**. Further correction rounds on these would be documentation overhead, not progress.
- **Zero revenue, zero orders, zero completed workflow demos, zero operational usability.**

---

## 3. PHASE 2 GATE DEPENDENCY RESOLUTION

Each MDP2 criterion is classified for the **invoice-processing service** (not the original transcription service). Classification reflects when the requirement must be satisfied relative to the invoice product.

| ID | Criterion | Classification | Reason & Evidence |
|---|---|---|---|
| **MDP2-01** | Intelligent Hermes COO (persistent memory, planning, delegation, monitoring, exception handling) | **Required during implementation** | The invoice delivery workflow (Phase 5.5 §G) routes through the COO's delegation + approval-gating + monitoring. `hermes_coo.py` (91 KB) exists and implements `execute_integrated_company_workflow()`. The COO is the orchestration backbone. **But:** the full "intelligent" LLM-backed planning is not independently verified (MDP2-05 gap). The **delegation/monitoring/approval-routing** subset is needed during implementation; the full LLM planning intelligence is not blocking — the deterministic orchestration path works. |
| **MDP2-02** | Genuine model-backed Business Development agent | **Not applicable to the invoice service** | `bd_agent.py` performs lead research/qualification/gig-prep — a **commercial acquisition function**, not part of the invoice extraction/validation/delivery pipeline. The invoice service does not require a BD agent. Defer entirely. |
| **MDP2-03** | Production agent integrating the actual Whisper workflow | **Not applicable to the invoice service** | Whisper/`faster-whisper` (`asr.py`) is **speech recognition** (audio→text). The invoice service processes **document PDFs**. No ASR is involved. Transcription is deferred per MD scope. Do not require this for invoice development. |
| **MDP2-04** | Independent AI-assisted QA and Customer Success agent | **Required during implementation** | The invoice service's core value is **deterministic validation + independent QA + human review** (Phase 5.5 §D.5, §F.3). `qa_agent.py` (17 KB) implements the deterministic+LLM-semantic QA pattern that Phase 5.5 §F.4 calls "a direct template for document QA." QA is **central** to the product. Must be built/adapted during implementation. |
| **MDP2-05** | Real free/local/open-source model integration; no fake LLM responses | **Required before development** | The invoice service **requires** the local LLM (Qwen2.5-1.5B-Instruct GGUF) for document classification + field mapping (Phase 5.5 §F.1/§F.3; Phase 5.6 design §1). `llm.py::LocalLlamaCppBackend` exists and is genuine (`is_real_local_model=True`). **BUT the model weights are not durably stored** (see §6) — this is a **pre-development blocker**. The LLM must actually execute before any invoice code can be tested. |
| **MDP2-06** | Working integration between Hermes and all three specialist agents | **Required during implementation** | The invoice workflow routes through the broker-mediated agent architecture. `message_bus.py` + `hermes_coo.py` provide the integration backbone. **Re-scope:** the "three specialist agents" become Extraction/QA/Approval for invoices. The **integration/authority architecture** is required during implementation; the specific agent count/roles may be simplified (see §4 — do not introduce new agents unnecessarily). |
| **MDP2-07** | Level 2 autonomy: consequential external actions require human approval | **Required before production** | The invoice service **mandates** human approval before delivery release (Phase 5.5 §D.8). `approvals.py`/`human_auth.py`/`authority_broker.py` implement Ed25519-signed human approvals. **Do not waive.** This is a genuine production safety control. The mechanism exists; it must be wired into the invoice workflow and verified before production. |
| **MDP2-08** | End-to-end testing (model failures, timeouts, invalid outputs, duplicate tasks, retries, recovery, authorization) | **Required during implementation** + **Required before production** | **Two distinct phases:** (a) **Infrastructure-level E2E** (model failures, timeouts, retries, recovery, authorization bypass) — required **during implementation**, using the existing `tests/` suite adapted for invoices. The baseline test infrastructure exists. **Do NOT require invoice-specific product E2E testing before invoice software exists** — that is circular. (b) **Product-level E2E** (invoice processing end-to-end) — required **before production**, once the invoice pipeline exists. The Phase 5.6 pilot acceptance criteria define these thresholds. The `18/18` vs `17/17` discrepancy (`EVIDENCE-001`) must be resolved as part of infrastructure verification. |
| **MDP2-09** | Reproducible source code, test evidence, documentation, verified Drive delivery | **Required before production** | Reproducibility is required for production delivery. **Separate layers:** (a) **Source reproducibility** — the frozen v2.3.3 baseline is hash-verified (SHA-256 `80e1b566…d36c1d24`); invoice code must be added under the same discipline. (b) **Model reproducibility** — `MODEL-001`: `faster-whisper` now archived in Drive; **Qwen weights still gap** (see §6). (c) **Drive delivery** — `RECOVERY-TEST-001` passed (records-only). Model packaging for the Qwen LLM remains outstanding. Required before production, not before development. |

### 3.1 Gate determination

**Phase 2 `v1.0` does NOT need to be fully accepted before invoice development begins.** The criteria split cleanly:

- **Pre-development blockers (must satisfy before any invoice code is written):** **MDP2-05 only** — the local LLM must actually execute (weights must be available and verified). Without this, no field-mapping code can be tested.
- **Implementation-time requirements (satisfy during the build):** MDP2-01, MDP2-04, MDP2-06, MDP2-08 (infrastructure layer). These reuse existing code; they are wiring/adaptation, not new construction.
- **Pre-production requirements (satisfy before commercial launch):** MDP2-07, MDP2-08 (product layer), MDP2-09. These are the genuine safety/reliability gates.
- **Deferred/Not applicable:** MDP2-02 (BD), MDP2-03 (Whisper/transcription).

**The invoice service is NOT gated on the full transcription-service Phase 2 acceptance.** It is gated on **MDP2-05 (LLM execution)** before development, and **MDP2-07 + MDP2-08(product) + MDP2-09** before production. This is a re-scoping, not a waiver — security, backup, reliability, and human-approval controls are preserved, not bypassed.

---

## 4. REUSABLE INFRASTRUCTURE ASSESSMENT

Inspected against the actual frozen v2.3.3 codebase at `/home/user/afc-audit-v2.3.3/src/afc/`.

### 4.1 Reusable immediately (verified in code, no modification needed)

| Component | File | Reuse for Invoice Service |
|---|---|---|
| **Local LLM backend** | `llm.py` (`LocalLlamaCppBackend`) | Field mapping + document classification. Genuine `llama-cpp-python`, GBNF+Pydantic structured output, timeout/error handling, broker-logged. **Core reuse.** |
| **Provenance/audit helpers** | `util.py` (`atomic_write`, `canonical_json`, `sha256_*`, `ensure_within`) | SHA-256 manifests, audit chain, atomic output. **Core reuse.** |
| **Authority broker** | `authority_broker.py` | Out-of-process broker, role-scoped clients, SQL firewall, Ed25519 authority chain. **Core reuse** — this is the security backbone. |
| **Approval / human-review** | `approvals.py` + `human_auth.py` (`HumanApprovalAuthority`, `SignedHumanDecision`, `HumanTrustAnchor`) | Level-2 human approval before delivery; signed reviewer attestation. **Core reuse.** |
| **Message bus** | `message_bus.py` (`AgentMessageBus`) | Typed inter-agent messages with payload-hashing + route enforcement. **Reuse** for orchestration. |
| **DB schema** | `db.py` + `migrations/0001–0004.sql` | SQLite schema (customers, orders, tasks, deliverables, qa, approvals, audit, finance) with append-only triggers. **Reuse** — the schema is general enough for invoice orders. |
| **Sandbox / permissions** | `sandbox.py` + `permissions.py` | Worker confinement, role-scoped SQL. **Reuse** for security isolation. |
| **Model registry** | `model_registry.py` + `config/model_registry.json` | Model version pinning, SHA-256 verification, policy enforcement. **Reuse.** |
| **Finance/reporting** | `finance.py` + `dashboard.py` | Financial tracking + reporting patterns. **Reuse** for order finance. |

### 4.2 Requiring modification

| Component | File | Modification Required |
|---|---|---|
| **Input validation** | `security.py` (`validate_customer_input`) | **Extend** `ALLOWED_INPUT_SUFFIXES` from audio/video to include `.pdf`. Add PDF-specific checks (file type verification, page count, size cap). This is a small, contained change. |
| **QA agent** | `qa_agent.py` (`QAAgent`) | **Adapt** from SRT/VTT/subtitle QA to invoice QA. The deterministic+LLM-semantic pattern is reusable; the specific checks must be rewritten for invoice fields (totals, VAT, required-field presence). |
| **Production agent** | `production_agent.py` | **Replace/repurpose** — the current `ProductionAgent` does Whisper ASR. For invoices, replace with an `InvoiceExtractionAgent` that calls pdfplumber/Camelot + LLM field mapping. The agent shell/pattern is reusable; the core logic is not. |
| **Hermes COO workflow** | `hermes_coo.py` (`execute_integrated_company_workflow`) | **Extend** to add an invoice-processing workflow path. The COO orchestration pattern is reusable; add an `execute_invoice_workflow()` alongside the existing transcription workflow. |

### 4.3 Incomplete or unverified

| Component | Status | Issue |
|---|---|---|
| **Real-model execution** | Unverified | MDP2-05 is PARTIAL. The `LocalLlamaCppBackend` code is genuine, but the Qwen weights were not durably stored during the audit session, so real-model execution was not independently reproduced. **Must verify** once weights are available on the owner's environment. |
| **`EVIDENCE-001`** | Unresolved | 18/18 vs 17/17 test count discrepancy. Cause unestablished. Must resolve during infrastructure test re-run. |
| **Model reproducibility (`MODEL-001`)** | Partially resolved | `faster-whisper-tiny.en` now archived in Drive (2026-12-04). **Qwen LLM weights remain a durability gap** — not in Drive (exceeds 100MB cap), not in `AFC-Phase2-source.zip`. |

### 4.4 Unnecessary for the first invoice product (defer)

| Component | Reason to Defer |
|---|---|
| **`asr.py` / `production_agent.py` (Whisper)** | Transcription is deferred per MD scope. No ASR needed for invoices. |
| **`bd_agent.py` (Business Development)** | Lead-gen function, not part of invoice pipeline. Defer until commercial launch phase. |
| **`subtitles.py`** | Subtitle generation — transcription-specific. Defer. |
| **`dashboard.py` (full HTML dashboard)** | The static HTML dashboard is transcription-focused. A minimal invoice order tracker suffices for the first product; the full dashboard can wait. |
| **Hermes full agent roster** | Do **not** build all 3 specialist agents for invoices. A minimal pipeline (Extraction → Validation → QA → Human Review → Delivery) needs **no new agents** — reuse the existing COO + broker + QA pattern. The MD instruction is explicit: "Do not introduce new agents unless there is a demonstrated need." There is no demonstrated need for additional agents. |
| **Docling / OCR engines** | Excluded from Phase 5.6 pilot scope (digital PDFs with text layer only). Defer until scanned-PDF demand is demonstrated. |

### 4.5 Critical assessment: is the architecture unnecessarily complicated?

**Partly yes.** The Phase 2 architecture is a full multi-agent company runtime (COO + 3 agents + authority broker + sandbox + message bus) designed for a transcription service. For the **first invoice product**, this is more than needed. However, **the authority broker, approval, and audit-chain components are genuinely essential** — they are the security/data-integrity backbone and must not be simplified away.

**Recommendation:** Use a **minimal subset** of the existing architecture:
- **Keep:** `llm.py`, `util.py`, `approvals.py`, `human_auth.py`, `authority_broker.py`, `db.py`, `message_bus.py`, `sandbox.py`, `permissions.py`, `model_registry.py`.
- **Adapt:** `security.py` (PDF input), `qa_agent.py` (invoice QA), `production_agent.py` (→ extraction agent).
- **Simplify orchestration:** Do not build a full COO workflow for invoices. A **direct pipeline** (intake → extract → validate → QA → human-review → deliver) mediated by the broker is sufficient. The `hermes_coo.py` workflow can be extended later if multi-service orchestration is needed. This avoids unnecessary complexity while preserving all security controls.

---

## 5. MINIMUM TECHNICAL FOUNDATION

### 5.1 Essential requirements (must have for the first product)

| Requirement | What | Basis |
|---|---|---|
| **Development environment** | Owner's Windows 11 / WSL2 Ubuntu with `~/afc-development/workspace`, Python venv, pinned dependencies. **Currently NOT established** — first blocker. | Phase 5.5 §J; Phase 5.6 execution plan A1 |
| **PDF processing** | pdfplumber + Camelot (table extraction) + PyMuPDF (text/geometry). Licensing decision required (PyMuPDF AGPL question). **Not in baseline.** | Phase 5.5 §F.2; Phase 5.6 A3 |
| **Invoice extraction** | Deterministic parser (pdfplumber/Camelot) extracting text + tables from digital PDFs. **Not built.** | Phase 5.5 §F.3; Phase 5.6 §4 |
| **Field mapping** | Local LLM (Qwen2.5-1.5B) maps extracted strings → schema fields (vendor, invoice #, dates, line items, totals). Reuses `llm.py`. **Code not built; backend exists.** | Phase 5.5 §F.1; Phase 5.6 §3.1 |
| **Deterministic validation** | Total-sum reconciliation, VAT math (5%), required-field presence, duplicate detection, currency check (AED). Reuses `util.py` helpers; logic not built. **Phase 5.6 §3.5 defines rules V1–V10.** | Phase 5.6 §3.5 |
| **Human review** | Mandatory human verification of every field before delivery. Reuses `SignedHumanReview`/`SignedHumanDecision` (Ed25519). **Mechanism exists; wiring not built.** | Phase 5.5 §D.8; Phase 5.6 §3.6 |
| **Excel/CSV generation** | openpyxl + pandas. **Not in baseline `requirements.lock`.** Output schema defined (Phase 5.6 §3.2). | Phase 5.5 §F.2; Phase 5.6 §3.2 |
| **Error handling** | No silent failures. Exception queue for: unparseable docs, missing fields, validation failures, duplicates. All logged to audit trail. **Pattern exists (`util.py` atomic_write); invoice logic not built.** | Phase 5.5 §D.7; Phase 5.6 §3.6 |
| **Logging & auditability** | SHA-256 audit chain, per-document manifest, broker-logged LLM calls. **Exists** (`db.py`, `authority_broker.py`, `llm.py`). Reuse directly. | Phase 5.5 §F.4; `db.py` |
| **Data protection** | Local-only processing (Architecture A); no cloud APIs; confidentiality terms; input validation. **Exists** (`security.py`, `sandbox.py`); extend `validate_customer_input` for PDFs. | Phase 5.5 §8.5; Phase 5.6 §3 |
| **Backup & recovery** | SQLite online backup + disposable restore test. **Design exists** (`06-Backup-and-Recovery-Design.md`, `db.py` backup_runs). **F-02 (Drive backup/restore) OPEN** — but for the **synthetic pilot** (no real customer data), Architecture A (local-only) avoids F-02. F-02 is a **pre-production** gate for real data, not a development blocker. | Phase 4 F-02; Phase 5.6 §3 |
| **Reproducible testing** | Pinned versions, SHA-256 model verification, test suite. **Exists** (`requirements.lock`, `model_registry.py`, `tests/`). Reuse; add invoice tests. | `requirements.lock`; Phase 5.6 A2 |

### 5.2 Future enhancements (NOT needed for first product)

- OCR (Tesseract/EasyOCR/RapidOCR) for scanned PDFs — excluded from pilot scope.
- Docling for complex/scanned layouts — excluded from pilot scope.
- Arabic language support — deferred.
- ERP integrations — deferred.
- Multiple currencies — AED-only in pilot.
- Purchase-order extraction (Phase 5.6 pilot is invoice-only; PO is Phase 5.5 scope but not in 5.6 pilot).
- Full multi-agent COO workflow — a direct pipeline suffices for the first product.
- Fiverr gig publication / commercial launch — Phase 6, after the product works.

---

## 6. MODEL INVENTORY AND UNRESOLVED ISSUES

Inspected `config/model_registry.json` (schema `afc.model-registry.v2.1`, updated 2026-12-04), `licenses/model-manifest-v2.1.json` (verified 2026-12-04), and `evidence/MODEL-HASH-VERIFICATION.json`. Verified against Drive.

### 6.1 Precise model inventory

| Model | Version / Revision | Filename | Purpose | Required for Invoice? | Available Locally/Durably? | License | Checksum (SHA-256) |
|---|---|---|---|---|---|---|---|
| **Qwen2.5-1.5B-Instruct** | GGUF Q4_K_M, rev `91cad51170dc346986eccefdc2dd33a9da36ead9` | `qwen2.5-1.5b-instruct-q4_k_m.gguf` | Primary local LLM: document classification + field mapping + QA critique | **YES** — core to invoice service | **NOT in durable Drive storage** (1.04 GiB exceeds 100MB Drive cap). Was `verified_existing` at `/var/tmp/afc-work/models/` in ephemeral session. **Durability gap.** | **Apache-2.0** (commercial-permissive) | `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e` |
| **Qwen2.5-0.5B-Instruct** | GGUF Q4_K_M, rev `9217f5db79a29953eb74d5343926648285ec7e67` | `qwen2.5-0.5b-instruct-q4_k_m.gguf` | Secondary benchmark comparison (documented as **inadequate for subtle QA reasoning**) | **NO** — benchmark only | **NOT in durable Drive storage** (468.6 MiB exceeds 100MB cap). Ephemeral only. | **Apache-2.0** | `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db` |
| **faster-whisper-tiny.en** | rev `0d3d19a32d3338f10357c0889762bd8d64bbdeba` | `model.bin` (75,537,502 B) + config/tokenizer/vocab | Speech recognition (ASR) — transcription | **NO** — transcription deferred | **YES — durably archived in Drive** (`1aL3OG6EoTlfthsC2Pleay9Ux_f7YCPgw`, tar.gz 70,531,310 B, dated 2026-12-04). **MODEL-001 partially resolved.** | **MIT** | `model.bin`: `1a5afae06a4db91c975c9a9d78be5cc110ee4ea022ad57d55492e4550e936b2a`; archive: `1ba6927fd3d6e63d93bbe8ff178adea8590089981f48580588cd1073c802fee4` |

### 6.2 Conflict resolution

**Conflicting references resolved:**

1. **Qwen2.5-1.5B-Instruct vs Qwen2.5-0.5B-Instruct:** These are **two distinct models** with different roles. **Qwen2.5-1.5B** is the **primary** LLM for the invoice service (classification, field mapping, QA). **Qwen2.5-0.5B** is a **benchmark comparison** model, explicitly documented as "inadequate for subtle QA reasoning." **Only Qwen2.5-1.5B is required for invoice processing.** Qwen2.5-0.5B can be deferred entirely. The prior audit's reference to "Qwen2.5-0.5B" as a supplemental smoke model was the benchmark model, not the production LLM.

2. **faster-whisper-tiny.en durability:** The prior audit's `MODEL-001` finding stated this model was "absent from Drive and `AFC-Phase2-source.zip`." **This is now outdated.** The v2.1 model registry (2026-12-04) and Drive search confirm the archive **exists in Drive** (`1aL3OG6EoTlfthsC2Pleay9Ux_f7YCPgw`, dated 2026-12-04). The original `model-manifest.json` (Drive ID `1YYy3gCb6FkjwVRTPHxZYjrsg8kSnU-U6`, dated 2026-12-02) did not have the archive; it was added 2026-12-04. **MODEL-001 is resolved for Whisper.**

3. **Qwen LLM durability gap remains:** Qwen2.5-1.5B (required for invoices) is **not durably stored** — it exceeds the 100MB Drive single-file cap and was only verified in ephemeral `/var/tmp/afc-work/models/`. This is the **critical unresolved issue** blocking MDP2-05 and invoice development. The `scripts/retrieve_and_verify_models.py` script exists and can retrieve it reproducibly (range-resume download + SHA-256 verification), but the weights must be placed on the **owner's durable environment**.

### 6.3 Unresolved model issues

1. **Qwen2.5-1.5B-Instruct not in durable storage** — must be retrieved to the owner's WSL2 environment and SHA-256 verified. This is the **#1 pre-development blocker**.
2. **Qwen2.5-0.5B-Instruct** — defer; not required.
3. **faster-whisper-tiny.en** — archived in Drive; not needed for invoices (transcription deferred). No action required.

---

## 7. RECOMMENDED IMPLEMENTATION SEQUENCE

Reuses the Phase 5.6 R1.3 pilot design where appropriate. **No redesign.** Eight stages, each with measurable completion criteria.

### Stage 1 — Environment & Model Retrieval (BLOCKER RESOLUTION)
**Goal:** Establish the owner's dev environment and get the Qwen LLM executing.
- **Actions:** (a) Establish owner's WSL2 Ubuntu workspace `~/afc-development/workspace` + Python venv with pinned dependencies from `requirements.lock` + the new PDF/Excel libraries (pdfplumber, Camelot, openpyxl, pandas — pending licensing decision). (b) Copy frozen v2.3.3 baseline to dev workspace (baseline immutable). (c) Retrieve `qwen2.5-1.5b-instruct-q4_k_m.gguf` via `scripts/retrieve_and_verify_models.py`; SHA-256 verify (`6a1a2eb6…9407e`). (d) Resolve PDF library licensing decision (PyMuPDF AGPL question); pin exact versions.
- **Completion criteria:** WSL2 env established; `nvidia-smi` confirms GPU (or CPU fallback confirmed); Qwen GGUF retrieved + SHA-256 verified; `LocalLlamaCppBackend` smoke-test passes (real model inference on a simple structured-output prompt).
- **Dependencies:** MD authorization to establish environment + retrieve models.

### Stage 2 — Invoice Extraction Pipeline (CORE BUILD)
**Goal:** Build the deterministic extraction + LLM field-mapping pipeline.
- **Actions:** (a) Extend `security.py` `validate_customer_input` for `.pdf` suffix + PDF checks. (b) Build extraction module: pdfplumber/Camelot parse digital PDFs → text + tables. (c) Build field-mapping: `LocalLlamaCppBackend.generate_structured()` maps extracted strings → schema fields (Phase 5.6 §3.1 schema: vendor, invoice #, dates, line items, totals). (d) Build deterministic validation (Phase 5.6 §3.5 rules V1–V10: total-sum, VAT 5%, required-field, duplicate, currency). (e) Build exception queue + error handling (no silent failures).
- **Completion criteria:** A single synthetic invoice PDF → pipeline produces structured output (Excel/CSV) with extracted fields + validation results + exception list. Runs on owner's environment.
- **Dependencies:** Stage 1 complete.

### Stage 3 — QA + Human-Review Workflow
**Goal:** Wire the QA + human-approval gate.
- **Actions:** (a) Adapt `qa_agent.py` QA pattern for invoices (deterministic structural + LLM semantic cross-check). (b) Wire `SignedHumanReview`/`SignedHumanDecision` (Ed25519) for mandatory human verification of every field. (c) Wire `ApprovalWorkflowGateway` for Level-2 human approval before delivery release. (d) Generate audit manifest (SHA-256 of source + output + processing metadata).
- **Completion criteria:** QA report generated per invoice; human-review record signed (Ed25519 verified); delivery blocked until human approval; audit chain records full flow.
- **Dependencies:** Stage 2 complete.

### Stage 4 — Synthetic Pilot Execution (Phase 5.6 R1.3 — REUSE, DO NOT REDESIGN)
**Goal:** Execute the designed 50-invoice synthetic pilot to measure economics + accuracy.
- **Actions:** Follow the Phase 5.6 R1.3 execution plan (Phases A–D) exactly: (a) author ground-truth JSON for 50 fictional invoices; (b) render 50 synthetic PDFs; (c) independently verify ground truth (second actor); (d) run intake+extraction+validation (record T1, T2 timings); (e) 100% human verification (record T3–T5); (f) QA review; (g) score against the 7 acceptance metrics; (h) produce GO/CHANGE/NO-GO result report.
- **Completion criteria:** 50 invoices processed end-to-end; 7 metrics computed; labour times measured; GO/CHANGE/NO-GO verdict produced. **MD independent review of result.**
- **Dependencies:** Stages 1–3 complete; MD/Owner authorization to execute.

### Stage 5 — Excel/CSV Output Validation
**Goal:** Verify output correctness + format.
- **Actions:** Verify Excel workbook + CSV against Phase 5.6 §3.2 schema (6 sheets: invoices, line_items, validation, exceptions, qa_log, manifest). Verify SHA-256 manifest. Verify output against ground truth.
- **Completion criteria:** Output schema matches spec; outputs are correct (field-level accuracy measured); manifest SHA-256 verifies.
- **Dependencies:** Stage 4 complete.

### Stage 6 — Error Handling & Recovery Testing
**Goal:** Verify failure modes + recovery.
- **Actions:** Test: unparseable PDF, missing field, validation failure (sum/VAT mismatch), duplicate, OCR-failure (rejection). Verify no silent failures; all exceptions logged to audit trail. Test backup/restore in disposable environment (SQLite online backup). Verify `EVIDENCE-001` resolution (re-run test suite, reconcile 18/18 vs 17/17).
- **Completion criteria:** All failure modes handled correctly; audit trail complete; backup restore passes disposable test; test count discrepancy resolved.
- **Dependencies:** Stage 5 complete.

### Stage 7 — Operational Readiness
**Goal:** Production safety + reproducibility.
- **Actions:** (a) Verify MDP2-07 (human approval) enforced in invoice workflow. (b) Verify MDP2-09 reproducibility (source + model + test evidence in Drive). (c) Resolve F-02 (Drive backup/restore) **if real customer data is intended** — for synthetic/pilot data, Architecture A (local-only) is sufficient. (d) Document operational runbook.
- **Completion criteria:** MDP2-07 + MDP2-09 satisfied; F-02 resolved or explicitly scoped (Architecture A for local-only); runbook documented.
- **Dependencies:** Stage 6 complete.

### Stage 8 — Controlled Commercial Launch
**Goal:** First real order (if MD authorizes).
- **Actions:** Follow original roadmap §12–13: MD rechecks policies, verifies Gig assets, publishes one Gig manually, executes first order safely, performs post-order review.
- **Completion criteria:** One Gig published (MD-only, manual); first order accepted + completed; postmortem done.
- **Dependencies:** Stage 7 complete + all compliance gates (insurance, Fiverr location, UAE authorization) + 12-item Go/No-Go checklist all "yes".

---

## 8. ACCEPTANCE CRITERIA FOR EACH STAGE

| Stage | Measurable Completion Criteria | Verification Method |
|---|---|---|
| **1. Environment & Models** | WSL2 env established; Qwen GGUF SHA-256 verified (`6a1a2eb6…9407e`); `LocalLlamaCppBackend` smoke-test passes (real inference) | `nvidia-smi`/`nvcc`; `sha256sum`; LLM smoke test output |
| **2. Extraction Pipeline** | 1 synthetic invoice → structured output (Excel/CSV) + validation results + exceptions; runs on owner env | Manual run; output inspected against ground truth |
| **3. QA + Human Review** | QA report per invoice; Ed25519 human-review signed + verified; delivery blocked until approval; audit chain complete | Inspect QA report; verify Ed25519 signature; attempt unauthorized delivery (must fail) |
| **4. Synthetic Pilot** | 50 invoices processed; 7 metrics computed; labour times measured; GO/CHANGE/NO-GO verdict | Pilot result report; MD independent review |
| **5. Output Validation** | Output schema matches Phase 5.6 §3.2; field accuracy measured; manifest SHA-256 verifies | Schema check; accuracy computation; `sha256sum -c` |
| **6. Error Handling & Recovery** | All failure modes handled; no silent failures; backup restore passes disposable test; `EVIDENCE-001` resolved | Adversarial tests; restore test; test log reconciliation |
| **7. Operational Readiness** | MDP2-07 + MDP2-09 satisfied; F-02 resolved/scoped; runbook documented | Acceptance checklist; F-02 test report |
| **8. Commercial Launch** | One Gig published (manual); first order completed; postmortem done | Gig evidence; order record; postmortem report |

---

## 9. DEFERRED WORK AND UNNECESSARY COMPLEXITY

### 9.1 Documentation to complete NOW
- **Environment setup runbook** — how to establish WSL2 + retrieve models + install pinned dependencies. (Enables Stage 1.)
- **PDF library licensing decision record** — resolve PyMuPDF AGPL question, pin versions. (Enables Stage 2.)
- **Invoice extraction module design note** — concise, referencing Phase 5.6 R1.3 (do not redesign; just document the build plan).

### 9.2 Documents to PRESERVE (do not modify, rewrite, or downgrade)
- **Phase 5.5 R3.1** commercial strategy (frozen financial model — DO NOT CHANGE).
- **Phase 5.6 R1.3** pilot design package (frozen — DO NOT CHANGE).
- **AFC-0001** feasibility, **AFC-0002-R1** architecture, **08-Implementation-Roadmap.md** (original baseline).
- **AFC-ACCEPTANCE-CRITERIA-v3**, **AFC-TASK-REGISTER-v3**, **AFC-MASTER-INDEX-v3** (continuity records).
- **Phase 2 Final Technical Audit Report** (historical acceptance evidence).
- **Phase 3 deployment feasibility reports** (v1/v2/v3 — historical).
- All correction logs, source registers, SHA256SUMS (provenance).

### 9.3 Documentation that can WAIT
- Phase 5.7 planning records (no evidence exists; if needed, produce later).
- Phase 4 standalone closure record (can be produced alongside Stage 7).
- Service-scope-change decision record (can be produced alongside Stage 8).
- Any further Phase 5.5/5.6 correction rounds (design is converged — **stop correcting, start building**).

### 9.4 Architecture unnecessary for the initial product
- **Full multi-agent COO workflow** (`hermes_coo.py` integrated workflow) — a direct pipeline suffices for the first invoice product. Extend later if multi-service orchestration is needed.
- **BD agent** (`bd_agent.py`) — defer to commercial launch phase.
- **ASR/transcription** (`asr.py`, `production_agent.py` Whisper path, `subtitles.py`) — defer entirely per MD scope.
- **Full HTML dashboard** (`dashboard.py`) — minimal order tracker suffices.
- **Docling / OCR engines** — defer until scanned-PDF demand is demonstrated.
- **Additional agents** — do not introduce new agents. Reuse the existing COO + broker + QA pattern with a direct pipeline.

### 9.5 Historical requirements that should NOT block invoice development
- **MDP2-02 (BD agent)** — not applicable to invoices.
- **MDP2-03 (Whisper/transcription)** — not applicable to invoices.
- **Full Phase 2 `v1.0` acceptance (0/9 as a single gate)** — re-scope to the invoice-relevant subset (see §3). Do not let transcription-specific criteria block invoice development.
- **F-02 (Drive backup/restore)** — does not block the **synthetic pilot** (Architecture A, local-only, no real customer data). It is a **pre-production** gate for real data, not a development blocker.

---

## 10. RISKS, DEPENDENCIES AND UNRESOLVED DECISIONS

### 10.1 Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| **Owner WSL2 environment cannot be established** | Medium | **Critical** — nothing builds | Verify environment FIRST (Stage 1). If cannot establish, STOP and report honestly. Do not substitute. |
| **Qwen LLM weights cannot be retrieved/verified** | Low-Medium | **Critical** — no field mapping possible | `scripts/retrieve_and_verify_models.py` exists; SHA-256 pinned. Retrieval is reproducible. |
| **PDF library licensing unresolved (PyMuPDF AGPL)** | Medium | Medium — blocks Stage 2 | Resolve licensing decision before build; use permissively-licensed alternatives (pdfplumber is MIT, Camelot is BSD). |
| **LLM field-mapping accuracy too low** | Medium | High — product viability | 100% human verification is mandatory; deterministic validation is authoritative. The pilot measures the gap. If accuracy is inadequate, the pilot's NO-GO verdict catches it. |
| **Human-review time exceeds R3.1 assumptions** | Medium | High — economics fail | Pilot measures actual time (T3–T5); if materially higher, re-run economics. |
| **`EVIDENCE-001` (18/18 vs 17/17) unresolved** | Low | Low-Medium | Resolve during Stage 6 test re-run. |
| **Architecture over-engineered for first product** | Certain | Low — wasted effort | Use minimal subset (§4.5); direct pipeline, no new agents. |

### 10.2 Dependencies

- **MD authorization** to establish the owner's environment + retrieve models (Stage 1).
- **MD/Owner authorization** to execute the Phase 5.6 pilot (Stage 4).
- **Owner's Windows 11 / RTX 4060 hardware** (or CPU fallback) for model execution.
- **PDF library licensing decision** (Stage 2).
- **F-02 resolution** only if real customer data is intended before production (Stage 7).

### 10.3 Unresolved decisions requiring MD action

1. **Authorize environment establishment + model retrieval** (Stage 1).
2. **Resolve PDF library licensing** (PyMuPDF AGPL vs pdfplumber/Camelot).
3. **Authorize Phase 5.6 pilot execution** (Stage 4) — or formally close the 5.6 cycle.
4. **Confirm F-02 scope** — confirm Architecture A (local-only) is acceptable for the synthetic pilot, with F-02 as a pre-production gate for real data.
5. **Approve the minimal architecture subset** (§4.5) — direct pipeline, no new agents, no full COO workflow for the first product.
6. **Re-scope Phase 2 acceptance** to the invoice-relevant subset (MDP2-05 pre-development; MDP2-01/04/06/08(infra) during implementation; MDP2-07/08(product)/09 pre-production; MDP2-02/03 deferred).

---

## 11. THE FIRST IMPLEMENTATION ASSIGNMENT

**THE FIRST IMPLEMENTATION ASSIGNMENT**

**Task:** Establish the owner's WSL2 development environment and retrieve + verify the Qwen2.5-1.5B-Instruct GGUF model weights, then run a real-model smoke test of `LocalLlamaCppBackend`.

**Specifically:**
1. On the owner's Windows 11 laptop, establish the WSL2 Ubuntu workspace at `~/afc-development/workspace` with a Python 3.11+ venv.
2. Install the pinned dependencies from `requirements.lock` (frozen v2.3.3 baseline), plus `pdfplumber`, `Camelot` (with ghostscript), `openpyxl`, and `pandas` — pending the PDF library licensing decision.
3. Copy the frozen v2.3.3 baseline (`AFC-Phase2-source.zip`, SHA-256 `718e16b5…8093047`) to the dev workspace. **Do not modify the baseline.**
4. Retrieve `qwen2.5-1.5b-instruct-q4_k_m.gguf` via `scripts/retrieve_and_verify_models.py` (immutable commit `91cad51170dc346986eccefdc2dd33a9da36ead9`). Verify SHA-256 = `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`.
5. Run a real-model smoke test: instantiate `LocalLlamaCppBackend` with the verified artifact and call `generate_structured()` on a simple structured-output prompt (e.g., extract a JSON object with two fields). Confirm `is_real_local_model=True` and that inference produces valid structured output.

**Completion evidence:** WSL2 environment established (commands + output); Qwen GGUF SHA-256 verified; smoke-test output showing real model inference. **This evidence unlocks Stage 2 (invoice extraction pipeline build).**

**Why this first:** This is the single pre-development blocker (MDP2-05). Nothing else can proceed until the local LLM actually executes on the owner's environment. It is concrete, measurable, and unblocks the entire build track. It requires no code changes, no new design, and no additional documentation — only environment setup + model retrieval + a smoke test.

**Authorization required:** MD approval to establish the environment, retrieve the model, and run the smoke test. **This assignment is read-only strategy — implementation begins only after MD authorization.**

---

*End of `AFC-EXECUTION-STRATEGY-REVIEW.md`. Read-only strategy assignment — disposable workspace, not uploaded, not modified into any existing record. STOP — awaiting MD review and authorization.*
