
from collections import Counter


SEVERITY_LEVELS = (
    "critical",
    "high",
    "medium",
    "low",
    "info",
)


def build_quality_dashboard(
    metrics: dict,
    quality_report: dict,
    diagnostics: list,
    analysis_summary: dict | None = None,
) -> dict:
    """
    Build deterministic, frontend-ready quality dashboard data.

    Uses existing analyzer outputs without recalculating
    software metrics or modifying the heuristic score.
    """

    diagnostics = diagnostics or []
    metrics = metrics or {}
    quality_report = quality_report or {}
    analysis_summary = analysis_summary or {}

    # 1. Severity distribution.
    severity_counts = Counter(
        diagnostic.get("severity", "info")
        for diagnostic in diagnostics
    )

    severity_distribution = {
        severity: severity_counts.get(severity, 0)
        for severity in SEVERITY_LEVELS
    }

    # 2. Finding categories.
    category_counts = Counter(
        diagnostic.get("type", "general_issue")
        for diagnostic in diagnostics
    )

    finding_categories = [
        {
            "category": category,
            "count": count,
        }
        for category, count in sorted(
            category_counts.items(),
            key=lambda item: (-item[1], item[0])
        )
    ]

    # 3. Standard software metrics.
    standard_metrics = metrics.get("standard_metrics", {})

    cyclomatic = standard_metrics.get(
        "cyclomatic_complexity", {}
    )

    maintainability = standard_metrics.get(
        "maintainability_index", {}
    )

    # 4. Code metrics.
    code_metrics = {
        "total_lines": metrics.get("total_lines", 0),
        "code_lines": metrics.get("code_lines", 0),
        "blank_lines": metrics.get("blank_lines", 0),
        "comment_lines": metrics.get("comment_lines", 0),
        "total_characters": metrics.get("total_characters", 0),
        "function_count": metrics.get("function_count", 0),
        "class_count": metrics.get("class_count", 0),
    }

    # 5. Complexity indicators.
    complexity_metrics = {
        "cyclomatic_complexity": {
            "average": cyclomatic.get("average", 0),
            "maximum": cyclomatic.get("maximum", 0),
            "block_count": cyclomatic.get("block_count", 0),
        }
    }

    # 6. Maintainability indicators.
    maintainability_metrics = {
        "maintainability_index": {
            "score": maintainability.get("score"),
            "interpretation": maintainability.get(
                "interpretation", "Not available"
            ),
            "scale": maintainability.get("scale", "0-100"),
        }
    }

    # 7. Quality indicators.
    score = quality_report.get("score")

    quality_indicators = {
        "score": score,
        "rating": quality_report.get(
            "rating", "Not available"
        ),
        "score_type": "heuristic",
        "total_suggestions": quality_report.get(
            "total_findings", 0
        ),
        "actionable_findings": analysis_summary.get(
            "finding_count", len(diagnostics)
        ),
        "score_breakdown": quality_report.get(
            "breakdown", {}
        ),
    }

    # 8. Overview.
    total_diagnostics = len(diagnostics)

    critical_and_high = (
        severity_distribution["critical"]
        + severity_distribution["high"]
    )

    if total_diagnostics == 0:
        overview = (
            "No diagnostic findings were reported by "
            "the current analysis rules."
        )
    else:
        overview = (
            f"{total_diagnostics} diagnostic finding(s) "
            f"reported, including {critical_and_high} "
            "critical or high-severity finding(s)."
        )

    # 9. Dashboard response.
    return {
        "overview": overview,
        "quality_indicators": quality_indicators,
        "finding_statistics": {
            "total_diagnostics": total_diagnostics,
            "severity_distribution": severity_distribution,
            "finding_categories": finding_categories,
        },
        "code_metrics": code_metrics,
        "complexity_metrics": complexity_metrics,
        "maintainability_metrics": maintainability_metrics,
    }
