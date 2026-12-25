
import ast


def detect_loop_depth(node):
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
