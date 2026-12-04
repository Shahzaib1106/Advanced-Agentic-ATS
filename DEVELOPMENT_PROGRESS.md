# Development Progress

Updated: 4 December 2026

## Completed this turn

- Inspected repository files, Git status/history, dependency manifests, API/router code, ingestion/parser code, database models, migration code, and tests.
- Ran existing tests before edits: **7 passed, 5 failed**. All resume ingestion tests passed.
- Diagnosed the five failures: four API failures stemmed from the jobs router not being included in the FastAPI app; FastAPI skill extraction failed because the token regex rejected a sentence-ending period.
- Registered the jobs router and corrected skill token boundaries.
- Added `PROJECT_AUDIT.md` with implemented, broken, incomplete, and missing areas.
- Preserved the pre-existing dirty worktree and database; no reset/deletion performed.
- Fixed preferred-skill section collection and recognition of “Minimum N years” after those issues were exposed by the first post-fix run.
- Added an isolated SQLite migration regression test proving existing job data survives additive migration.
- Replaced the empty model registry placeholder with persistent list/register endpoints, including version/task/status and arbitrary cost/latency metadata; duplicate name/version returns 409.
- Current milestone: implemented BM25 retrieval, local-only lazy CPU MiniLM embeddings, SHA-256 keyed SQLite embedding cache, cache invalidation after extracted text changes, RRF, optional local CPU cross-encoder top-k reranking, weighted scoring, and literal resume evidence with source section/page metadata.
- Added ranking start/detail endpoints and human decision recording; ranking runs/results and audit entries persist in existing tables. Added API and architecture docs for model setup, retrieval modes, scoring, and limits.
- Added tests covering BM25, RRF, dense-encoder plumbing/cache/invalidation, cross-encoder reranking plumbing, weighted scoring, source evidence, API persistence, and clear HTTP 503 model-unavailable behavior.
- Follow-up policy fix: ranking features now exclude candidate names, email/phone/contact lines, and lines explicitly identifying age, gender, race, ethnicity, religion, nationality, disability, marital status, pronouns, veteran status, pregnancy, and similar protected details. Evidence continues to reference the original resume text. Added a regression test proving such details do not change scores.
- Next milestone: added six deterministic Planner/JD Extractor/Retriever/Ranking/Critic/Compliance agents, explicit fixed state order and iteration limits, per-stage persisted traces, failure traces, and run-detail trace visibility. These are transparent Python agents, not LLMs. Ranking API now executes through this orchestration.
- Current milestone: implemented Argon2 password hashing, signed short-lived JWT login, CLI-only account provisioning, API authentication/role checks, Approval persistence, admin-only candidate deletion with staged file cleanup and dependency deletion, audit event listing, and retention-expiry preview. Added setup/API security documentation and deletion/auth tests.
- Current milestone: added a Streamlit recruiter dashboard integrated with authenticated job, resume, ranking, review, model registry, and audit endpoints. It makes model limitations visible and displays literal evidence and score components.
- Current milestone: added five notebook templates and an evaluation harness for BM25/dense/hybrid/reranked ablations, Recall@50, nDCG@10, MRR, bootstrap intervals, paired significance, p95 latency, explicit cost estimates, fairness exposure, and injection sensitivity. `EVALUATION_REPORT.md` records unavailable empirical results honestly.
- Ranking zero-score investigation: read-only inspection confirmed the parser stored the Test Candidate's Python/SQL/FastAPI text in both `Resume.extracted_text` and resume #2 page 1 (`tesseract_ocr`), and ranking Run #4 linked sections to all three candidates. Job #2 actually persisted only `required_skills=["api development"]`; its description is “Backend API development and database management.” The UI previously provided no way to enter/update explicit requirements, so the expected Python/FastAPI/SQL/Git list was never stored. The ranker correctly returned zero for the persisted list. Added explicit requirement entry/edit UI, an audited PATCH API, a saved-requirements preview before ranking, and regressions for 75% skill coverage/nonzero score with Git correctly unmatched.

## Verification

- Baseline: `.venv\Scripts\python.exe -m pytest -q` — 7 passed, 5 failed (expected before the fixes above).
- Post-fix full suite before ranking work: `.venv\Scripts\python.exe -m pytest -q` — **14 passed**, one Starlette/httpx deprecation warning.
- Ranking milestone full suite before the protected-detail follow-up: `.venv\Scripts\python.exe -m pytest -q` — **21 passed**, one Starlette/httpx deprecation warning.
- Protected-detail regression: `.venv\Scripts\python.exe -m pytest tests/unit/test_ranking.py -q` — **8 passed**, one Starlette/httpx deprecation warning.
- Agent workflow integration: full `.venv\Scripts\python.exe -m pytest -q` — **22 passed**, one Starlette/httpx deprecation warning. Includes six-stage trace ordering and failed-stage persistence.
- Authentication/privacy integration: full `.venv\Scripts\python.exe -m pytest -q` — **27 passed**, one Starlette/httpx deprecation warning. Includes login, protected routes, role restrictions, approvals, audited deletion, dependency cleanup, and path traversal refusal.
- Frontend integration: dashboard source compiled successfully and installed Streamlit/requests imports were verified; full test suite remains **27 passed**. No browser-driven UI test has been run.
- Evaluation milestone: all five `.ipynb` files parse as nbformat 4 JSON and every code cell compiles. Full `.venv\Scripts\python.exe -m pytest -q`: **32 passed**, one Starlette/httpx deprecation warning. Evaluation metric tests use small synthetic fixtures strictly for implementation validation; empirical model results remain unavailable.
- Ranking issue fix: focused ranker/JD suite **21 passed**. Full `.venv\Scripts\python.exe -m pytest -q`: **37 passed**, one Starlette/httpx deprecation warning. Dashboard/API Python compilation passed; `git diff --check` passed.
- Documentation milestone: added database/testing/limitations/demo/viva guides and generated `FINAL_PROJECT_REPORT.docx`. Verified A4 dimensions, 1-inch margins, Times New Roman runs, 1.5 spacing, and black text through python-docx inspection. Updated this audit to remove stale initial-state/future-work statements and linked the deliverables from README.
- `git diff --check`: clean (Git prints only standard LF-to-CRLF notices for new text files).
- Isolated migration test: passed on an in-memory SQLite fixture; verified the original job row and all five added columns.
- Read-only local database inspection: 10 tables, all expected job columns, 0 jobs, 2 resumes, 2 resume sections; no reset or row deletion was performed.
- `git diff --check`: clean (Git reports only its standard LF-to-CRLF working-copy notice for `requirements-ml.txt`).

## Blockers and limitations

- No labeled evaluation set is present; frontend browser testing remains incomplete.
- Existing `data/ats.db` is user data; any migration validation must use a temporary fixture and must not reset this database.
- CPU-only model downloads may require network access and substantial storage; favor lazy optional model loading and deterministic fallbacks, and do not report unmeasured results.
- `sentence-transformers` and pretrained MiniLM/cross-encoder weights are absent in `.venv`; default hybrid/reranking API mode returns HTTP 503 until explicitly installed/cached. Model-backed inference is therefore not yet verified on this machine.
- Optional real MiniLM/cross-encoder inference is not measured because the package and model weights are not installed. Tests exercise the real retrieval/cache/scoring/reranking plumbing with injected deterministic encoders; BM25 and API persistence tests run against actual project code and SQLite fixtures.

## Next steps

1. Use the dashboard's “Edit a job's required skills” control to set Job #2 to Python, FastAPI, SQL, Git, then rerun BM25 and confirm required-skill coverage is 75% for Test Candidate (Git remains unmatched).
2. Continue with browser-driven dashboard verification, remaining recruiter UI actions, and database migration/retention improvements as scope permits.
3. Provision optional pretrained weights and an authorized evaluation set before reporting empirical results.
