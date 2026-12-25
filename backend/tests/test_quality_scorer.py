
from analyzers.quality_scorer import calculate_quality_score


def test_clean_code_gets_perfect_score():
    result = calculate_quality_score([])

    assert result["score"] == 100
    assert result["rating"] == "Excellent"
    assert result["total_findings"] == 0


def test_low_severity_deduction():
    suggestions = [
        {"severity": "low"}
    ]

    result = calculate_quality_score(suggestions)

    assert result["score"] == 97
    assert result["rating"] == "Excellent"


def test_multiple_severity_deductions():
    suggestions = [
        {"severity": "high"},
        {"severity": "medium"},
        {"severity": "low"},
        {"severity": "info"}
    ]

    result = calculate_quality_score(suggestions)

    assert result["score"] == 73
    assert result["rating"] == "Needs Improvement"
    assert result["breakdown"] == {
        "high": 1,
        "medium": 1,
        "low": 1,
        "info": 1
    }


def test_score_never_goes_below_zero():
    suggestions = [
        {"severity": "high"}
        for _ in range(10)
    ]

    result = calculate_quality_score(suggestions)

    assert result["score"] == 0
    assert result["rating"] == "Poor"


def test_unknown_severity_uses_default_deduction():
    suggestions = [
        {"severity": "unknown"}
    ]

    result = calculate_quality_score(suggestions)

    assert result["score"] == 99
    assert result["breakdown"] == {"unknown": 1}
