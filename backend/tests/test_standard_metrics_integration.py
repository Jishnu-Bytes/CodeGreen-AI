
from analyzers.optimization_analyzer import analyze_optimization


def test_standard_metrics_are_included_in_optimization_result():
    code = """
def calculate_total(price, quantity):
    if price > 0:
        return price * quantity
    return 0
"""

    result = analyze_optimization(code, "python")

    assert result["status"] == "success"

    metrics = result["metrics"]["standard_metrics"]

    assert "cyclomatic_complexity" in metrics
    assert "halstead" in metrics
    assert "maintainability_index" in metrics

    assert (
        metrics["cyclomatic_complexity"]["maximum"] >= 2
    )

    assert metrics["halstead"]["total"]["volume"] > 0

    assert (
        0 <= metrics["maintainability_index"]["score"] <= 100
    )


def test_existing_metrics_are_preserved():
    code = """
def greet():
    print("Hello")
"""

    result = analyze_optimization(code, "python")

    metrics = result["metrics"]

    assert metrics["function_count"] == 1
    assert metrics["class_count"] == 0
    assert "total_lines" in metrics
    assert "complexity_warning_count" in metrics
    assert "standard_metrics" in metrics


def test_invalid_syntax_does_not_calculate_standard_metrics():
    result = analyze_optimization("def hello(", "python")

    assert result["status"] == "syntax_error"
    assert result["metrics"] == {}
