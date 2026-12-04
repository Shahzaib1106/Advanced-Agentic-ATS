# Project Audit

Audit date: 4 December 2026. This document began as an initial audit and now records the implementation state after the ranking, agent, privacy, frontend, and evaluation milestones. Historical observations below are labeled where needed; current limitations and deliverables are summarized in the latest sections.

## Repository and Git state

- Branch: `master`, tracking `origin/master`.
- Current remote history includes the resume/JD ingestion, hybrid ranking, agent workflow, privacy, dashboard, and evaluation milestones. See `git log` for the exact commit list.
- The initial audit observed a dirty tree. Those existing JD changes were preserved and later reviewed/committed as the JD milestone. At the current documentation pass, the only unidentified pre-existing artifact is `backend/app/database/models.py.backup`; it remains untracked and untouched.
- The current repository includes a FastAPI backend, SQLAlchemy database/models, PDF/DOCX parser and persistence service, JD API/extractor, retrieval/ranking services, agents, auth/privacy APIs, Streamlit frontend, tests, five notebooks, and project documentation.
- Local `data/ats.db` exists. Its records are user data and must not be deleted or reset.

## Implemented and verified

- FastAPI app with root/health endpoints and resume upload/detail endpoints.
- PDF text extraction with per-page provenance and confidence; scanned pages use Tesseract OCR when native text is short.
- DOCX paragraph/table extraction, input size/extension/signature checks, SHA-256 duplicate detection, and transactional resume persistence.
- SQLAlchemy models for users, jobs, resumes/sections/embedding cache, ranking runs/results, agent traces, approvals, audit logs, and model registry.
- Heuristic JD extraction for title, skills, experience, education, and bullet responsibilities; job create/list/detail handlers and Pydantic validation exist in the pre-existing uncommitted changes.
- Additive startup migration for five job columns was already present. It checks existing columns and uses `ALTER TABLE`; it does not drop or recreate existing tables.
- Baseline test run: 7 passed, 5 failed. All resume ingestion tests passed. Failures were the FastAPI skill assertion and four API tests returning 404 (including the list/detail test failing downstream because creation returned 404).

## Broken at audit start and corrected

- The jobs router was defined but not included in `backend/app/main.py`, making all `/api/v1/jobs` requests 404. The router is now registered.
- Skill matching used a right boundary that rejected `.`. Therefore `FastAPI.` did not match the vocabulary item `fastapi`. The boundary now permits punctuation while still blocking adjacent alphanumeric/`+`/`#` characters.

## Incomplete or missing

- An authenticated Streamlit recruiter dashboard now integrates job creation/listing, resume upload, candidate ranking/evidence review, decision recording, model registry, and admin audit endpoints. Job editing/archiving and candidate deletion controls in the UI remain incomplete.
- Persistent model registry list/register endpoints are implemented at `/api/v1/models`.
- Candidate ranking endpoints and persistence now exist. BM25, optional local MiniLM dense retrieval, RRF, optional local cross-encoder reranking, configurable explainable scoring, and source-section evidence are implemented. BM25-only mode works without model files.
- Explicit candidate names, emails, phone numbers, contact fields, and lines containing protected-attribute details are removed from ranking/retrieval feature text. Evidence quotes still come from the original parsed resume sections.
- Optional sentence-transformers package and model weights are not installed/cached in the current `.venv`; hybrid dense and cross-encoder paths are tested with deterministic injected encoders but require explicit local model setup to run real pretrained inference.
- Six deterministic specialized components now run through a fixed bounded state machine and persist stage traces/checkpoints; they are explicitly not autonomous LLM agents. Later work may add model-backed behavior only with clear labeling and controls.
- Bearer authentication now protects recruiter APIs; human decisions create an `Approval` and actor-attributed audit event. Admin-only candidate deletion, audit listing, and retention-expiry reporting are implemented. Retention reporting is manual and there is no scheduled purge; auth secret rotation, rate limiting, and role administration beyond the CLI remain future work.
- Schema migration is an ad-hoc additive startup check, not a versioned/reversible migration system. The legacy jobs migration has an isolated data-preservation test; the new embedding-cache table is created additively by SQLAlchemy `create_all`.
- Five notebook templates and a metrics/ablation harness now exist. No evaluation dataset or model weights are present, so no empirical ranking/fairness/injection/latency/cost results have been measured; see `EVALUATION_REPORT.md`.
- README, architecture, API, database, setup, testing, audit, evaluation-status, limitations, demo, viva, and progress documentation exist. A formatted DOCX final report and reproducible generator are present.
- `requirements.txt` includes `rank-bm25`; `requirements-ml.txt` now declares optional `sentence-transformers`. Neither pretrained model weights nor the optional package is installed in the current `.venv`.

## Data and safety notes

- The database path is `data/ats.db`; resume files are stored under `data/resumes/`.
- No database deletion or reset was performed. Existing database contents were inspected after additive schema creation.
- Read-only inspection after startup migration: `data/ats.db` exists (73,728 bytes), all 10 expected tables are present, `jobs` has all 13 columns, and the database contains 0 jobs, 2 resumes, and 2 resume sections. Existing resume rows remain present.
- Do not commit SQLite files, resume files, `.venv`, secrets, or generated artifacts.
- Resume name/email extraction is heuristic and should not be used as a ranking feature. Hiring recommendations must remain reviewable and subject to human approval.

## Current next steps

1. Run browser-driven dashboard verification and complete job editing/archive and UI candidate deletion controls.
2. Consider versioned database migrations, backup/restore procedures, concurrency handling, and scheduled retention only as project scope permits.
3. If authorized data and local model assets become available, measure model inference and evaluate retrieval quality, fairness, latency, and cost. No empirical results are currently claimed.
4. Review university-specific submission requirements and update the report cover details if needed.
