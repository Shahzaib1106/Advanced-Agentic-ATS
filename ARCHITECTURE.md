# Current Architecture

The application is a Python modular monolith. FastAPI exposes resume, job, model registry, and ranking endpoints. SQLAlchemy stores jobs, resumes, extracted resume sections, ranking runs/results, cached embeddings, model registry records, and audit events in SQLite.

## Agent workflow

Ranking runs pass through six deterministic agents: Planner, JD Extractor, Retriever, Ranking, Critic, and Compliance. The state sequence is fixed, each stage runs once, critic validation is bounded to one pass, and each stage writes a checkpoint/trace to `agent_traces`. `GET /api/v1/rankings/{run_id}` includes those traces. The agents are ordinary Python components with structured inputs/outputs; they do not use an LLM or act autonomously. Compliance marks every result for human review and verifies that only the five allowlisted score dimensions are used.

## Ranking pipeline

1. Job fields are extracted heuristically or supplied/overridden by the recruiter.
2. BM25 retrieves candidates from parsed resume text (`rank-bm25`).
3. Hybrid mode encodes job/resume text with locally cached `sentence-transformers/all-MiniLM-L6-v2` on CPU. Resume vectors are cached in `resume_embeddings`, keyed by resume ID and model name, and refreshed when SHA-256 of the extracted text changes.
4. BM25 and dense rankings are fused with reciprocal rank fusion (RRF, `k=60`).
5. The optional cross-encoder scores the top candidates with locally cached `cross-encoder/ms-marco-MiniLM-L-6-v2` on CPU.
6. Candidate scores combine required skills (35%), semantic relevance (25%), experience (20%), education (10%), and preferred skills (10%). If a job has no education or experience criterion, the remaining active weights are renormalized. Callers may override weights.
7. Literal evidence quotes are returned and persisted with their parsed section ID/page/source method when available. Candidate decisions remain `pending` until a human records a decision.

The embedding and cross-encoder packages and weights are optional and are never downloaded by application startup. Hybrid mode returns HTTP 503 with installation/cache guidance if its model is unavailable. BM25-only mode can be requested explicitly; it is labeled as lexical retrieval and does not claim dense semantic scoring. No protected attributes are features. Candidate names and email addresses are not used by scoring.

## Persistence and migration

The existing job-column migration is additive. `Base.metadata.create_all()` creates the new `resume_embeddings` table on startup when absent; it does not delete or recreate existing tables. Cached vectors are derived data and may be recomputed from `Resume.extracted_text`.

## Authentication and privacy

Recruiter/admin accounts are created with the interactive `backend.app.auth_cli` tool; passwords use Argon2 and bearer tokens use HS256 with a required `ATS_SECRET_KEY`. Candidate/job/model/ranking routes require an active user. Resume deletion and audit/retention routes require an admin. Candidate deletion stages the file rename, removes dependent records in a DB transaction, restores the file if the transaction fails, then removes the staged source and records cleanup status. Retention is report-only; no timer or purge job runs.

## Limits

There is no authentication/authorization layer yet, so this API is a local demonstrator and must not be exposed to untrusted networks. Ranking outputs are decision support and need recruiter review. No ranking quality, fairness, latency, or cost evaluation has been measured; use a labeled dataset before making such claims.
