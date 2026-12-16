from evaluation.compare_models import metrics


def test_metrics_reports_accuracy_and_language_recall():
    rows = [
        {"gold": "fa", "predicted": "fa", "latency_seconds": "0.1"},
        {"gold": "fa", "predicted": "en", "latency_seconds": "0.2"},
        {"gold": "en", "predicted": "en", "latency_seconds": "0.3"},
    ]
    result = metrics(rows, bootstrap=100)

    assert result["samples"] == 3
    assert result["accuracy"] == 2 / 3
    assert result["per_language_recall"] == {"fa": 0.5, "en": 1.0}
    assert len(result["accuracy_95pct_bootstrap_ci"]) == 2


from evaluation.compare_models import exact_mcnemar


def test_exact_mcnemar_uses_paired_samples():
    model_a = [
        {"sample_id": "1", "gold": "fa", "predicted": "fa"},
        {"sample_id": "2", "gold": "en", "predicted": "fa"},
    ]
    model_b = [
        {"sample_id": "1", "gold": "fa", "predicted": "en"},
        {"sample_id": "2", "gold": "en", "predicted": "en"},
    ]
    result = exact_mcnemar(model_a, model_b)

    assert result["paired_samples"] == 2
    assert result["model_a_only_correct"] == 1
    assert result["model_b_only_correct"] == 1
    assert result["exact_mcnemar_p"] == 1.0
