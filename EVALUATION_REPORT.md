# Evaluation Report

Status: evaluation harness and a deterministic synthetic benchmark are implemented. **No real-world ranking-quality results are available.** A BM25-only local smoke evaluation has been measured on the synthetic benchmark; no Colab or model-backed experiment has been executed.

## Why results are unavailable

- No human-labeled resume/job query set is present in this repository. The bundled labels are generated from a disclosed skill-overlap rule and are not pooled human judgments.
- The optional MiniLM and cross-encoder packages/weights are not installed/cached in the current environment.
- The CPU hardware's measured ranking latency and any agreed electricity/compute charge have not been supplied.
- No protected-group dataset exists, so fairness metrics must not be inferred from the two stored sample resumes.

## Measured synthetic BM25 smoke run

Reproduced with `.venv\\Scripts\\python.exe scripts\\run_synthetic_bm25.py`. The latest saved run is `notebooks/fixtures/outputs/bm25_local_measured.json` and used 12 queries with 96 synthetic candidates per query. It measured Recall@50 **0.8599** (bootstrap 95% interval **0.7307–0.9635**), nDCG@10 **0.9980** (95% interval **0.9940–1.0000**), MRR **1.0000** (95% interval **1.0000–1.0000**), and p95 query latency **66.82 ms** on the recorded local runtime. The cost estimate is unavailable because no compute-hour price was supplied. These unusually favorable synthetic metrics reflect the constructed skill-overlap task and must not be represented as candidate-ranking quality.

No dense, hybrid, reranking, fairness, prompt-injection, or model-backed result is claimed. The confidence intervals summarize only the 12 generated synthetic queries; they do not fix dataset validity or establish statistical generalization.

## Implemented measurements

`backend/app/services/evaluation.py` supports:

- BM25, dense MiniLM, hybrid RRF, and hybrid plus top-k cross-encoder ranking.
- Recall@50, nDCG@10, MRR, bootstrap percentile confidence intervals, and paired Wilcoxon tests when paired queries are sufficient.
- p50/p95 wall-clock query latency and model-load duration.
- Cost per 1,000 rankings as an explicitly labeled estimate only when the caller supplies a CPU cost per hour; otherwise cost remains unavailable.
- Evaluation-only top-k group exposure and adversarial resume-text rank movement. Protected-group labels are not accepted by retrieval or scoring APIs.
- Candidate deletion regression coverage uses an isolated temporary SQLite DB and temporary file; it does not touch the real ATS database.

## Dataset format

Provide a consented, de-identified JSON file outside version control and set `ATS_EVAL_DATASET` to its path. It must contain a list of queries:

```json
[
  {
    "id": "query-001",
    "text": "Python API engineer",
    "candidates": [
      {"id": "candidate-001", "text": "De-identified resume text"}
    ],
    "relevant": {"candidate-001": 2}
  }
]
```

Relevance grades are numeric, with 0 or omission meaning not relevant. Optional evaluation-only group labels belong in a separate file configured by `ATS_EVAL_GROUPS`; do not include them in candidate text or ranker input. Small sample sizes should be reported with wide/unstable intervals and no unsupported significance claims.

## Reproduce

Open `notebooks/02_Hybrid_Retrieval.ipynb`, `03_Cross_Encoder_Reranking.ipynb`, and `05_Evaluation_and_Ablations.ipynb` after providing the dataset and locally cached model weights. The notebooks save no fabricated outputs. For the prompt-injection sensitivity cell, also set `ATS_INJECTION_CANDIDATE_ID` to an ID in the first query's candidate pool.
