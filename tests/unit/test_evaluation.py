import pytest

from backend.app.services.evaluation import (
    bootstrap_mean_ci,
    evaluate_dataset,
    fairness_exposure,
    injection_rank_shift,
    ndcg_at_k,
    paired_significance,
    recall_at_k,
    reciprocal_rank,
)


def test_retrieval_metrics_use_labeled_relevance():
    relevant = {"a": 2, "b": 1}
    ranked = ["x", "a", "b"]
    assert recall_at_k(ranked, relevant, 2) == 0.5
    assert reciprocal_rank(ranked, relevant) == 0.5
    assert 0 < ndcg_at_k(ranked, relevant, 3) < 1


def test_bootstrap_ci_and_paired_significance_report_sample_support():
    ci = bootstrap_mean_ci([0.2, 0.4, 0.6], resamples=500)
    assert ci["n"] == 3
    assert ci["lower"] <= ci["mean"] <= ci["upper"]
    assert paired_significance([1.0], [0.0])["p_value"] is None
    assert paired_significance([0.2, 0.3], [0.2, 0.3])["p_value"] == 1.0


def test_bm25_ablation_runs_without_model_weights_and_marks_cost_unavailable():
    dataset = [{
        "id": "job-1",
        "text": "python api engineer",
        "candidates": [
            {"id": "a", "text": "Python developer building APIs"},
            {"id": "b", "text": "Landscape photography"},
        ],
        "relevant": {"a": 2},
    }]
    result = evaluate_dataset(dataset, methods=("bm25",))
    assert result["results"]["bm25"]["per_query"][0]["ranking"][0] == "a"
    assert result["results"]["bm25"]["latency_ms"]["p95"] is not None
    assert result["results"]["bm25"]["metrics"]["mrr"]["mean"] == 1.0
    assert result["cost_per_1000_rankings"]["bm25"]["value"] is None


def test_fairness_and_injection_tools_are_explicitly_descriptive():
    fairness = fairness_exposure(
        ["candidate-a", "candidate-c"],
        {"candidate-a": "group-1", "candidate-b": "group-1", "candidate-c": "group-2"},
        top_k=2,
    )
    assert fairness["groups"]["group-1"]["selection_rate"] == 0.5
    assert fairness["groups"]["group-2"]["selection_rate"] == 1.0
    assert "not ranking features" in fairness["warning"]

    shift = injection_rank_shift(["a", "b"], ["b", "a"], "b")
    assert shift["rank_shift"] == -1
    assert "no LLM prompt" in shift["interpretation"]


def test_evaluation_rejects_empty_or_invalid_method_sets():
    with pytest.raises(ValueError, match="at least one query"):
        evaluate_dataset([], methods=("bm25",))
    with pytest.raises(ValueError, match="Unknown evaluation"):
        evaluate_dataset([{}], methods=("fake",))
