# API Reference (Current)

The FastAPI interactive schema is available at `/docs` when the server is running.

## Start a ranking run

`POST /api/v1/jobs/{job_id}/rankings`

Example BM25-only request that does not require model weights:

```json
{
  "retrieval_mode": "bm25",
  "rerank": false
}
```

For the full local-model path, use `"retrieval_mode": "hybrid"` and optionally `"rerank": true` (default). `rerank_top_k` is 1–100 (default 20). `weights` may override any of `required_skills`, `semantic_relevance`, `experience_relevance`, `education`, and `preferred_skills`; unspecified values retain the 0.35/0.25/0.20/0.10/0.10 defaults. Scores are normalized across criteria present in that job.

Response includes run ID, rank, normalized score, component breakdown, configured weights, retrieval/reranker names, actual resume evidence with source section/page IDs, and a `pending` human decision.

## Read a run

`GET /api/v1/rankings/{run_id}` returns persisted results, evidence, and the six workflow stage traces. Failed runs retain a failed-stage trace and a `failed` status.

## Record a human review

`POST /api/v1/ranking-results/{result_id}/decision`

```json
{
  "decision": "needs_review",
  "comments": "Please verify the dates in the experience section."
}
```

Allowed decisions: `approved`, `rejected`, `needs_review`. This endpoint records a review event and audit log entry; it does not trigger an automated hiring action.

## Model availability

`retrieval_mode: hybrid` and reranking require the optional `sentence-transformers` package and local weights. Missing dependency/model files produce HTTP 503 with a clear message. Install `requirements-ml.txt` and cache the named model files explicitly before using those paths. No downloads happen at server startup.
