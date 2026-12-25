
def calculate_quality_score(suggestions: list) -> dict:
    """
    Calculate a heuristic code-quality score.
    Higher severity findings reduce the score more.
    """

    deductions = {
        "high": 15,
        "medium": 8,
        "low": 3,
        "info": 1
    }

    score = 100
    breakdown = {}

    for suggestion in suggestions:
        severity = suggestion.get("severity", "info")
        deduction = deductions.get(severity, 1)

        score -= deduction
        breakdown[severity] = breakdown.get(severity, 0) + 1

    score = max(0, min(100, score))

    if score >= 90:
        rating = "Excellent"
    elif score >= 75:
        rating = "Good"
    elif score >= 50:
        rating = "Needs Improvement"
    else:
        rating = "Poor"

    return {
        "score": score,
        "rating": rating,
        "total_findings": len(suggestions),
        "breakdown": breakdown
    }
