from language_detector.benchmark import calculate


def test_benchmark_calculates_metrics_and_confusions():
    report = calculate([("en", "en"), ("fr", "fr"), ("fr", "en")])
    assert report["samples"] == 3
    assert report["accuracy"] == 2 / 3
    assert report["per_language_recall"]["fr"] == 0.5
    assert report["confusion_pairs"] == [{"gold": "fr", "predicted": "en", "count": 1}]
