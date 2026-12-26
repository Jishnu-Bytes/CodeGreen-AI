
import ast

from radon.complexity import cc_rank, cc_visit
from radon.metrics import h_visit, mi_visit


def detect_loop_depth(node):
    """Calculate maximum nested loop depth beneath an AST node."""
    if isinstance(node, (ast.For, ast.AsyncFor, ast.While)):
        return 1 + max(
            (
                detect_loop_depth(child)
                for child in ast.iter_child_nodes(node)
            ),
            default=0
        )

    return max(
        (
            detect_loop_depth(child)
            for child in ast.iter_child_nodes(node)
        ),
        default=0
    )


def analyze_complexity(code: str) -> list:
    """
    Detect nested loops.

    This is a heuristic detector, not a formal Big-O complexity
    calculation. Existing output structure is preserved.
    """
    if not code.strip():
        return []

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []

    suggestions = []

    for node in ast.walk(tree):
        if not isinstance(
            node,
            (ast.For, ast.AsyncFor, ast.While)
        ):
            continue

        depth = detect_loop_depth(node)

        if depth >= 2:
            suggestions.append({
                "type": "nested_loop",
                "severity": "medium",
                "line": node.lineno,
                "loop_depth": depth,
                "estimated_complexity": (
                    f"O(n^{depth})"
                    if depth <= 3
                    else "Potentially high polynomial complexity"
                ),
                "description": (
                    f"Nested loops with a maximum nesting depth "
                    f"of {depth} were detected. Review whether "
                    "the algorithm can be made more efficient."
                )
            })

    return suggestions


def _serialize_halstead(report) -> dict:
    """Convert a Radon Halstead report into JSON-friendly values."""
    fields = (
        "h1",
        "h2",
        "N1",
        "N2",
        "vocabulary",
        "length",
        "calculated_length",
        "volume",
        "difficulty",
        "effort",
        "time",
        "bugs"
    )

    result = {}

    for field in fields:
        value = getattr(report, field)

        if isinstance(value, float):
            value = round(value, 2)

        result[field] = value

    return result


def calculate_standard_metrics(code: str) -> dict:
    """
    Calculate standard software metrics using Radon.

    Metrics:
    - Cyclomatic Complexity
    - Halstead Metrics
    - Maintainability Index

    Returns an empty dictionary for empty or invalid source code.
    """
    if not code or not code.strip():
        return {}

    try:
        ast.parse(code)

        # 1. Cyclomatic Complexity
        complexity_blocks = cc_visit(code)

        complexity_functions = [
            {
                "name": block.name,
                "line": block.lineno,
                "complexity": block.complexity,
                "rank": cc_rank(block.complexity)
            }
            for block in complexity_blocks
        ]

        complexity_values = [
            block.complexity
            for block in complexity_blocks
        ]

        total_complexity = sum(complexity_values)

        average_complexity = (
            total_complexity / len(complexity_values)
            if complexity_values else 0
        )

        cyclomatic_metrics = {
            "block_count": len(complexity_blocks),
            "total": total_complexity,
            "average": round(average_complexity, 2),
            "maximum": max(complexity_values, default=0),
            "functions": complexity_functions
        }

        # 2. Halstead Metrics
        halstead_report = h_visit(code)

        halstead_functions = [
            {
                "name": name,
                **_serialize_halstead(report)
            }
            for name, report in halstead_report.functions
        ]

        halstead_metrics = {
            "total": _serialize_halstead(
                halstead_report.total
            ),
            "functions": halstead_functions
        }

        # 3. Maintainability Index
        maintainability_index = mi_visit(
            code,
            multi=False
        )

        maintainability_metrics = {
            "score": round(maintainability_index, 2),
            "scale": "0-100",
            "interpretation": (
                "High"
                if maintainability_index >= 85
                else "Moderate"
                if maintainability_index >= 65
                else "Low"
            )
        }

        return {
            "cyclomatic_complexity": cyclomatic_metrics,
            "halstead": halstead_metrics,
            "maintainability_index": maintainability_metrics
        }

    except (SyntaxError, ValueError):
        return {}
