# Testing Report

Latest complete run in this milestone: `.venv\Scripts\python.exe -m pytest -q` — **32 passed**, 1 deprecation warning. `git diff --check` passed. Notebook JSON and all code cells were separately validated; the Streamlit source compiled and its installed `streamlit`/`requests` dependencies were confirmed.

The warning is emitted by the installed Starlette TestClient compatibility layer for httpx. It did not fail tests.

## Coverage included

- Resume PDF/DOCX parsing, OCR-path regression coverage, validation, duplicate detection, and persistence.
- JD skill/experience extraction, create/list/detail/validation, manual overrides, and model registry behavior.
- Additive migration against an in-memory legacy schema with preservation of an existing job record.
- BM25, RRF, dense-embedding plumbing and cache invalidation, cross-encoder reranking plumbing, score components, exact evidence and source sections, and ranking persistence.
- Six agent trace order, completion/failure state, missing-model errors, and authenticated reviewer decision persistence.
- JWT login, role protection, candidate deletion, dependent-record cleanup, audit entry, safe source path checks, retention behavior endpoints.
- Evaluation metric calculations, bootstrap interval shape, paired significance availability, BM25-only ablation, fairness descriptive output, and adversarial rank-shift helper.

## Not covered or not measured

- Real MiniLM/cross-encoder inference: optional package and pretrained weights are not installed/cached.
- Browser-driven end-to-end testing of the Streamlit UI; only compilation and dependency availability were checked.
- Ranking-quality evaluation on a labeled candidate dataset, fairness conclusions, prompt-injection conclusions, model latency, and cost. Synthetic unit fixtures validate code behavior only and are not evaluation results.
- Production security review, load/concurrency testing, and scheduled retention purge (no scheduled purge exists).
