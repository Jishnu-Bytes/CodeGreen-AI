
from analyzers.analysis_summary import build_analysis_summary


def sample_metrics():
    return {
        "function_count": 2,
        "class_count": 1,
        "code_lines": 30,
        "standard_metrics": {
            "cyclomatic_complexity": {
                "average": 2.5,
                "maximum": 4,
                "block_count": 2
            },
            "maintainability_index": {
                "score": 78.5,
                "interpretation": "Moderate"
            }
        }
    }


def sample_quality_report():
    return {
        "score": 85,
        "rating": "Good",
        "total_findings": 2,
        "breakdown": {
            "medium": 1,
            "low": 1
        }
    }


def test_summary_structure():
    result = build_analysis_summary(
        sample_metrics(),
        sample_quality_report(),
        []
    )

    assert "overview" in result
    assert "quality_assessment" in result
    assert "metric_highlights" in result
    assert "key_findings" in result
    assert "recommended_priorities" in result


def test_summary_quality_score_is_identified_as_heuristic():
    result = build_analysis_summary(
        sample_metrics(),
        sample_quality_report(),
        []
    )

    assessment = result["quality_assessment"]

    assert assessment["score"] == 85
    assert assessment["score_type"] == "heuristic"


def test_summary_includes_standard_metrics():
    result = build_analysis_summary(
        sample_metrics(),
        sample_quality_report(),
        []
    )

    highlights = result["metric_highlights"]

    assert highlights["cyclomatic_complexity"]["maximum"] == 4
    assert highlights["maintainability_index"]["score"] == 78.5


def test_summary_includes_detected_findings():
    suggestions = [
        {
            "type": "nested_loop",
            "severity": "medium",
            "line": 10,
            "description": "Nested loops were detected."
        }
    ]

    result = build_analysis_summary(
        sample_metrics(),
        sample_quality_report(),
        suggestions
    )

    assert result["finding_count"] == 1
    assert result["key_findings"][0]["type"] == "nested_loop"


def test_high_severity_findings_get_higher_priority():
    suggestions = [
        {
            "type": "unused_variable",
            "severity": "low",
            "line": 20,
            "description": "Unused variable detected."
        },
        {
            "type": "possible_infinite_loop",
            "severity": "high",
            "line": 5,
            "description": "Possible infinite loop detected."
        }
    ]

    result = build_analysis_summary(
        sample_metrics(),
        sample_quality_report(),
        suggestions
    )

    assert (
        result["recommended_priorities"][0]["severity"]
        == "high"
    )


def test_summary_limits_key_findings_to_five():
    suggestions = [
        {
            "type": f"issue_{index}",
            "severity": "medium",
            "line": index + 1,
            "description": f"Issue {index} detected."
        }
        for index in range(8)
    ]

    result = build_analysis_summary(
        sample_metrics(),
        sample_quality_report(),
        suggestions
    )

    assert len(result["key_findings"]) == 5


def test_summary_limits_priorities_to_three():
    suggestions = [
        {
            "type": f"issue_{index}",
            "severity": "high",
            "line": index + 1,
            "description": f"Issue {index} detected."
        }
        for index in range(6)
    ]

    result = build_analysis_summary(
        sample_metrics(),
        sample_quality_report(),
        suggestions
    )

    assert len(result["recommended_priorities"]) == 3


def test_informational_fallback_is_not_a_real_finding():
    suggestions = [
        {
            "type": "code_reusability",
            "severity": "info",
            "description": "No known issues were detected."
        }
    ]

    result = build_analysis_summary(
        sample_metrics(),
        sample_quality_report(),
        suggestions
    )

    assert result["finding_count"] == 0
    assert result["key_findings"] == []
    assert result["recommended_priorities"] == []
    assert "No actionable issues" in result["overview"]


def test_empty_inputs_are_handled():
    result = build_analysis_summary({}, {}, [])

    assert result["finding_count"] == 0
    assert result["key_findings"] == []
    assert result["recommended_priorities"] == []
