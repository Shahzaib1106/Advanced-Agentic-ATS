# Evaluation Report

Status: evaluation harness implemented; **no ranking-quality results are available yet**.

## Why results are unavailable

- No labeled resume/job query set is present in this repository.
- The optional MiniLM and cross-encoder packages/weights are not installed/cached in the current environment.
- The CPU hardware's measured ranking latency and any agreed electricity/compute charge have not been supplied.
- No protected-group dataset exists, so fairness metrics must not be inferred from the two stored sample resumes.

No recall, nDCG, MRR, p95, cost, fairness, confidence interval, or significance result is claimed here. Small synthetic data in unit tests checks metric implementations only and is not an ATS evaluation.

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
