# Advanced Agentic ATS

CPU-first modular monolith for resume ingestion, job description management, explainable candidate retrieval/ranking, and recruiter review.

## Windows setup

Python 3.11 and the existing `.venv` are expected.

```powershell
.venv\Scripts\Activate.ps1
```

Set a private JWT signing key in each development shell (keep it out of source control):

```powershell
$env:ATS_SECRET_KEY = "replace-with-at-least-32-random-characters"
```

Provision the first recruiter/admin account interactively. Password input is hidden and stored as an Argon2 hash:

```powershell
python -m backend.app.auth_cli
```

Start the API:

```powershell
python -m uvicorn backend.app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`. Obtain a token at `POST /api/v1/auth/token` using OAuth form fields `username` (email) and `password`; click **Authorize** in Swagger and enter the bearer token. Candidate/job/model/ranking APIs require authentication. Candidate deletion and audit/retention inspection require an admin account.

Start the recruiter dashboard in a second PowerShell window:

```powershell
.venv\Scripts\Activate.ps1
$env:ATS_API_URL = "http://127.0.0.1:8000"
streamlit run frontend/app.py
```

The dashboard signs in through the API and supports JD creation, PDF/DOCX resume upload, ranking, score/evidence review, human decision recording, model registry visibility, and admin audit viewing.

## Retrieval models

BM25 mode is available without model downloads. Dense hybrid retrieval and cross-encoder reranking use CPU and load lazily, but the weights are optional and must be cached explicitly:

```powershell
python -m pip install -r requirements-ml.txt
```

Cache `sentence-transformers/all-MiniLM-L6-v2` and `cross-encoder/ms-marco-MiniLM-L-6-v2` in the Hugging Face cache before requesting hybrid retrieval/reranking. The application never downloads weights at startup and returns HTTP 503 if a requested local model is unavailable. `ATS_SECRET_KEY` must also be configured for tokens.

## Tests

```powershell
.venv\Scripts\python.exe -m pytest -q
```

The test suite uses isolated SQLite databases. Current ranking integration tests exercise BM25 and deterministic injected model adapters; pretrained model inference and ranking quality have not been measured. See [ARCHITECTURE.md](ARCHITECTURE.md), [API.md](API.md), [DATABASE.md](DATABASE.md), [TESTING_REPORT.md](TESTING_REPORT.md), [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md), [DEMO_GUIDE.md](DEMO_GUIDE.md), [VIVA_PREPARATION.md](VIVA_PREPARATION.md), [PROJECT_AUDIT.md](PROJECT_AUDIT.md), [EVALUATION_REPORT.md](EVALUATION_REPORT.md), and [DEVELOPMENT_PROGRESS.md](DEVELOPMENT_PROGRESS.md). The formatted [final project report](FINAL_PROJECT_REPORT.docx) can be regenerated with `python scripts/build_final_report.py`. Five executable notebook templates are in `notebooks/`; they require external authorized data and local model weights for model-backed experiments.
