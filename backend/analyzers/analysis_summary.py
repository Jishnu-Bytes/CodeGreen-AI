
def build_analysis_summary(
    metrics: dict,
    quality_report: dict,
    suggestions: list
) -> dict:
    """
    Build a deterministic, explainable summary of code analysis.

    The summary uses existing analyzer findings and metrics.
    It does not generate or assume findings that were not detected.
    """

    # Ignore informational fallback suggestions.
    actionable_findings = [
        item for item in suggestions
        if item.get("type") != "code_reusability"
    ]

    severity_order = {
        "critical": 0,
        "high": 1,
        "medium": 2,
        "low": 3,
        "info": 4
    }

    sorted_findings = sorted(
        actionable_findings,
        key=lambda item: (
            severity_order.get(
                item.get("severity", "info"),
                4
            ),
            item.get("line", 0)
        )
    )

    # 1. Build key findings.
    key_findings = []

    for finding in sorted_findings[:5]:
        item = {
            "type": finding.get("type", "general_issue"),
            "severity": finding.get("severity", "info"),
            "description": finding.get(
                "description",
                "No description available."
            )
        }

        if finding.get("line") is not None:
            item["line"] = finding["line"]

        elif finding.get("locations"):
            item["line"] = finding["locations"][0].get("line", 1)

        key_findings.append(item)

    # 2. Build recommended priorities.
    recommended_priorities = []

    priority_labels = {
        "critical": "Address this critical issue first.",
        "high": "Review and resolve this high-severity issue.",
        "medium": "Review this issue for potential improvement.",
        "low": "Consider addressing this minor improvement."
    }

    for finding in sorted_findings:
        severity = finding.get("severity", "info")

        if severity not in priority_labels:
            continue

        description = finding.get(
            "description",
            "Review the detected issue."
        )

        priority = {
            "severity": severity,
            "type": finding.get("type", "general_issue"),
            "action": priority_labels[severity],
            "reason": description
        }

        if finding.get("line") is not None:
            priority["line"] = finding["line"]

        elif finding.get("locations"):
            priority["line"] = finding["locations"][0].get(
                "line", 1
            )

        recommended_priorities.append(priority)

        if len(recommended_priorities) == 3:
            break

    # 3. Build quality assessment.
    score = quality_report.get("score")
    rating = quality_report.get("rating", "Not available")

    if score is not None:
        quality_assessment = {
            "rating": rating,
            "score": score,
            "score_type": "heuristic",
            "description": (
                f"The heuristic quality score is {score}/100 "
                f"with a rating of {rating}. This score is based "
                "on detected findings and is not a standard "
                "software metric."
            )
        }
    else:
        quality_assessment = {
            "rating": rating,
            "score": None,
            "score_type": "heuristic",
            "description": "A heuristic quality score is unavailable."
        }

    # 4. Build standard metric highlights.
    standard_metrics = metrics.get("standard_metrics", {})

    cyclomatic = standard_metrics.get(
        "cyclomatic_complexity", {}
    )

    maintainability = standard_metrics.get(
        "maintainability_index", {}
    )

    metric_highlights = {
        "function_count": metrics.get("function_count", 0),
        "class_count": metrics.get("class_count", 0),
        "code_lines": metrics.get("code_lines", 0),
        "cyclomatic_complexity": {
            "average": cyclomatic.get("average", 0),
            "maximum": cyclomatic.get("maximum", 0),
            "block_count": cyclomatic.get("block_count", 0)
        },
        "maintainability_index": {
            "score": maintainability.get("score"),
            "interpretation": maintainability.get(
                "interpretation",
                "Not available"
            )
        }
    }

    # 5. Build overview.
    finding_count = len(actionable_findings)

    if finding_count == 0:
        overview = (
            "Analysis completed. No actionable issues were "
            "detected by the current analysis rules."
        )
    else:
        overview = (
            f"Analysis completed. {finding_count} actionable "
            f"finding(s) were detected. Review the key findings "
            "and recommended priorities."
        )

    return {
        "overview": overview,
        "quality_assessment": quality_assessment,
        "metric_highlights": metric_highlights,
        "finding_count": finding_count,
        "key_findings": key_findings,
        "recommended_priorities": recommended_priorities
    }
