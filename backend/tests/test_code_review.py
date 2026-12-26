
from analyzers.code_review import build_code_review


def test_empty_diagnostics():
    result = build_code_review([])

    assert result["total_findings"] == 0
    assert result["findings"] == []
    assert "No diagnostic findings" in result["review_summary"]


def test_review_explains_unused_variable():
    diagnostics = [{
        "code": "CG005",
        "type": "unused_variable",
        "severity": "low",
        "line": 5,
        "column": 3,
        "confidence": "high",
        "description": "Variable 'total' is unused."
    }]

    result = build_code_review(diagnostics)
    finding = result["findings"][0]

    assert result["total_findings"] == 1
    assert finding["title"] == "Unused variable"
    assert finding["why_it_matters"]
    assert finding["recommendation"]
    assert finding["expected_impact"]
    assert finding["location"]["line"] == 5


def test_review_preserves_multiple_locations():
    diagnostics = [{
        "code": "CG001",
        "type": "duplicate_function",
        "severity": "medium",
        "line": 2,
        "column": 1,
        "confidence": "high",
        "description": "Duplicate functions detected.",
        "locations": [
            {"name": "first", "line": 2},
            {"name": "second", "line": 8}
        ]
    }]

    result = build_code_review(diagnostics)
    finding = result["findings"][0]

    assert len(finding["locations"]) == 2
    assert finding["locations"][1]["line"] == 8


def test_findings_are_sorted_by_severity():
    diagnostics = [
        {
            "code": "CG005",
            "type": "unused_variable",
            "severity": "low",
            "line": 2,
            "confidence": "high",
            "description": "Unused variable."
        },
        {
            "code": "CG008",
            "type": "broad_exception",
            "severity": "high",
            "line": 10,
            "confidence": "high",
            "description": "Broad exception."
        }
    ]

    result = build_code_review(diagnostics)

    assert result["findings"][0]["severity"] == "high"
    assert result["findings"][1]["severity"] == "low"


def test_severity_breakdown():
    diagnostics = [
        {
            "code": "CG005",
            "type": "unused_variable",
            "severity": "low",
            "line": 2,
            "confidence": "high",
            "description": "Unused variable."
        },
        {
            "code": "CG008",
            "type": "broad_exception",
            "severity": "high",
            "line": 10,
            "confidence": "high",
            "description": "Broad exception."
        }
    ]

    result = build_code_review(diagnostics)

    assert result["severity_breakdown"]["high"] == 1
    assert result["severity_breakdown"]["low"] == 1
    assert result["severity_breakdown"]["medium"] == 0


def test_unknown_diagnostic_type_uses_safe_fallback():
    diagnostics = [{
        "code": "CG999",
        "type": "unknown_issue",
        "severity": "info",
        "line": 3,
        "confidence": "low",
        "description": "Unknown finding."
    }]

    result = build_code_review(diagnostics)
    finding = result["findings"][0]

    assert finding["title"] == "Unknown Issue"
    assert finding["why_it_matters"]
    assert finding["recommendation"]
    assert finding["expected_impact"]["assessment"] == "not estimated"


def test_diagnostic_suggestion_takes_precedence():
    diagnostics = [{
        "code": "CG005",
        "type": "unused_variable",
        "severity": "low",
        "line": 4,
        "confidence": "high",
        "description": "Unused variable.",
        "suggestion": "Remove this assignment."
    }]

    result = build_code_review(diagnostics)

    assert (
        result["findings"][0]["recommendation"]
        == "Remove this assignment."
    )
