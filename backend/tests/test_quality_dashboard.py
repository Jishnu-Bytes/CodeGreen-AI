
from analyzers.quality_dashboard import build_quality_dashboard


def test_dashboard_returns_expected_structure():
    dashboard = build_quality_dashboard(
        metrics={},
        quality_report={},
        diagnostics=[],
    )

    assert "overview" in dashboard
    assert "quality_indicators" in dashboard
    assert "finding_statistics" in dashboard
    assert "code_metrics" in dashboard
    assert "complexity_metrics" in dashboard
    assert "maintainability_metrics" in dashboard


def test_dashboard_calculates_severity_distribution():
    diagnostics = [
        {"type": "unused_variable", "severity": "low"},
        {"type": "unused_import", "severity": "medium"},
        {"type": "broad_exception", "severity": "high"},
        {"type": "duplicate_function", "severity": "medium"},
    ]

    dashboard = build_quality_dashboard(
        metrics={},
        quality_report={},
        diagnostics=diagnostics,
    )

    distribution = dashboard["finding_statistics"][
        "severity_distribution"
    ]

    assert distribution["high"] == 1
    assert distribution["medium"] == 2
    assert distribution["low"] == 1
    assert distribution["critical"] == 0
    assert distribution["info"] == 0


def test_dashboard_groups_finding_categories():
    diagnostics = [
        {"type": "unused_variable", "severity": "low"},
        {"type": "unused_variable", "severity": "low"},
        {"type": "broad_exception", "severity": "high"},
    ]

    dashboard = build_quality_dashboard(
        metrics={},
        quality_report={},
        diagnostics=diagnostics,
    )

    categories = {
        item["category"]: item["count"]
        for item in dashboard["finding_statistics"][
            "finding_categories"
        ]
    }

    assert categories["unused_variable"] == 2
    assert categories["broad_exception"] == 1


def test_dashboard_preserves_existing_quality_score():
    quality_report = {
        "score": 84,
        "rating": "Good",
        "total_findings": 2,
        "breakdown": {"medium": 2},
    }

    dashboard = build_quality_dashboard(
        metrics={},
        quality_report=quality_report,
        diagnostics=[],
    )

    indicators = dashboard["quality_indicators"]

    assert indicators["score"] == 84
    assert indicators["rating"] == "Good"
    assert indicators["score_type"] == "heuristic"


def test_dashboard_includes_standard_metrics():
    metrics = {
        "total_lines": 20,
        "code_lines": 15,
        "blank_lines": 3,
        "comment_lines": 2,
        "function_count": 2,
        "class_count": 1,
        "standard_metrics": {
            "cyclomatic_complexity": {
                "average": 3.5,
                "maximum": 6,
                "block_count": 2,
            },
            "maintainability_index": {
                "score": 82.5,
                "interpretation": "High",
                "scale": "0-100",
            },
        },
    }

    dashboard = build_quality_dashboard(
        metrics=metrics,
        quality_report={},
        diagnostics=[],
    )

    assert dashboard["code_metrics"]["function_count"] == 2

    assert (
        dashboard["complexity_metrics"]
        ["cyclomatic_complexity"]["maximum"] == 6
    )

    assert (
        dashboard["maintainability_metrics"]
        ["maintainability_index"]["score"] == 82.5
    )


def test_dashboard_handles_empty_inputs():
    dashboard = build_quality_dashboard(
        metrics={},
        quality_report={},
        diagnostics=[],
    )

    assert dashboard["finding_statistics"][
        "total_diagnostics"
    ] == 0

    assert dashboard["quality_indicators"]["score"] is None

    assert dashboard["finding_statistics"][
        "severity_distribution"
    ] == {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
        "info": 0,
    }


def test_dashboard_uses_analysis_summary_finding_count():
    summary = {"finding_count": 3}

    quality_report = {
        "score": 80,
        "rating": "Good",
        "total_findings": 4,
        "breakdown": {"medium": 4},
    }

    diagnostics = [
        {"type": "unused_variable", "severity": "medium"},
        {"type": "unused_import", "severity": "medium"},
    ]

    dashboard = build_quality_dashboard(
        metrics={},
        quality_report=quality_report,
        diagnostics=diagnostics,
        analysis_summary=summary,
    )

    assert (
        dashboard["quality_indicators"]["actionable_findings"]
        == 3
    )
