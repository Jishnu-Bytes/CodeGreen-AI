
import ast

from analyzers.diagnostic_engine import (
    create_diagnostic,
    normalize_diagnostics
)
from analyzers.code_normalizer import normalize_function
from analyzers.duplicate_block_detector import detect_duplicate_blocks
from analyzers.inefficient_pattern_detector import detect_inefficient_patterns
from analyzers.complexity_analyzer import (
    analyze_complexity,
    calculate_standard_metrics
)
from analyzers.unused_variable_detector import detect_unused_variables
from analyzers.unused_function_detector import detect_unused_functions
from analyzers.unreachable_code_detector import detect_unreachable_code
from analyzers.exception_handler_detector import detect_exception_handlers
from analyzers.infinite_loop_detector import detect_infinite_loops
from analyzers.quality_scorer import calculate_quality_score
from analyzers.analysis_summary import build_analysis_summary
from analyzers.code_review import build_code_review
from analyzers.quality_dashboard import build_quality_dashboard


def analyze_optimization(
    code: str,
    language: str,
    project_files: dict | None = None
) -> dict:

    language = language.lower().strip()

    # 1. Handle empty source code.
    if not code.strip():
        return {
            "status": "error",
            "message": "No source code provided.",
            "metrics": {},
            "suggestions": [],
            "diagnostics": []
        }

    # 2. Handle unsupported languages.
    if language != "python":
        return {
            "status": "not_implemented",
            "message": (
                "Optimization analysis currently supports Python only."
            ),
            "metrics": {},
            "suggestions": [],
            "diagnostics": []
        }

    # 3. Parse source code.
    try:
        tree = ast.parse(code)

    except SyntaxError as error:
        description = error.msg

        diagnostic = create_diagnostic(
            code="PY000",
            diagnostic_type="syntax_error",
            severity="high",
            line=error.lineno or 1,
            column=error.offset or 1,
            confidence="high",
            description=description,
            suggestion=(
                "Review the reported line and correct the Python syntax."
            )
        )

        return {
            "status": "syntax_error",
            "message": (
                "Optimization analysis requires syntactically valid code."
            ),
            "metrics": {},
            "suggestions": [],
            "diagnostics": [diagnostic],
            "errors": [{
                "line": error.lineno,
                "column": error.offset,
                "description": description
            }]
        }

    # 4. Calculate basic code metrics.
    lines = code.splitlines()

    total_lines = len(lines)
    blank_lines = sum(
        1 for line in lines if not line.strip()
    )

    comment_lines = sum(
        1 for line in lines
        if line.strip().startswith("#")
    )

    code_lines = total_lines - blank_lines - comment_lines

    functions = [
        node for node in ast.walk(tree)
        if isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef)
        )
    ]

    classes = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.ClassDef)
    ]

    # 5. Calculate standard software metrics.
    standard_metrics = calculate_standard_metrics(code)

    suggestions = []

    # 6. Duplicate function detection.
    duplicate_function_groups = {}

    for function in functions:
        normalized_signature = normalize_function(function)

        duplicate_function_groups.setdefault(
            normalized_signature, []
        ).append({
            "name": function.name,
            "line": function.lineno
        })

    duplicate_functions = [
        group
        for group in duplicate_function_groups.values()
        if len(group) > 1
    ]

    for group in duplicate_functions:
        names = [item["name"] for item in group]

        suggestions.append({
            "type": "duplicate_function",
            "severity": "medium",
            "match_type": "normalized_structure",
            "description": (
                "These functions have structurally similar "
                "implementations after variable normalization: "
                + ", ".join(names)
                + ". Review whether their logic can be shared."
            ),
            "locations": group
        })

    # 7. Duplicate code-block detection.
    duplicate_blocks = detect_duplicate_blocks(code)

    for group in duplicate_blocks:
        function_names = list(dict.fromkeys(
            location["function"]
            for location in group["locations"]
        ))

        suggestions.append({
            "type": "duplicate_code_block",
            "severity": "medium",
            "match_type": "normalized_statement_structure",
            "description": (
                f"A repeated block of {group['statement_count']} "
                "statements was detected across these functions: "
                + ", ".join(function_names)
                + ". Review whether this logic can be extracted "
                "into a reusable function."
            ),
            "locations": group["locations"]
        })

    # 8. Inefficient-pattern detection.
    inefficient_patterns = detect_inefficient_patterns(code)
    suggestions.extend(inefficient_patterns)

    # 9. Nested-loop complexity analysis.
    complexity_suggestions = analyze_complexity(code)
    suggestions.extend(complexity_suggestions)

    # 10. Unused-variable and import detection.
    unused_variables = detect_unused_variables(code)
    suggestions.extend(unused_variables)

    # 11. Project-aware unused-function detection.
    unused_functions = detect_unused_functions(
        code,
        project_files=project_files
    )
    suggestions.extend(unused_functions)

    # 12. Unreachable-code detection.
    unreachable_code = detect_unreachable_code(code)
    suggestions.extend(unreachable_code)

    # 13. Exception-handling analysis.
    exception_suggestions = detect_exception_handlers(code)
    suggestions.extend(exception_suggestions)

    # 14. Infinite-loop risk detection.
    infinite_loop_suggestions = detect_infinite_loops(code)
    suggestions.extend(infinite_loop_suggestions)

    # 15. Add fallback when no other optimization findings exist.
    optimization_findings = [
        item for item in suggestions
        if item.get("type") != "unused_function"
    ]

    if not optimization_findings:
        suggestions.insert(0, {
            "type": "code_reusability",
            "severity": "info",
            "description": (
                "No duplicate functions, repeated code blocks, "
                "known inefficient patterns, nested-loop patterns, "
                "unused-variable issues, unreachable code, "
                "exception-handling issues, or infinite-loop "
                "risks were detected by the current rules."
            )
        })

    # 16. Calculate code-quality score.
    quality_report = calculate_quality_score(suggestions)

    # 17. Collect metrics.
    metrics = {
        "total_lines": total_lines,
        "code_lines": code_lines,
        "blank_lines": blank_lines,
        "comment_lines": comment_lines,
        "total_characters": len(code),
        "function_count": len(functions),
        "class_count": len(classes),
        "duplicate_function_groups": len(duplicate_functions),
        "duplicate_block_groups": len(duplicate_blocks),
        "inefficient_pattern_count": len(inefficient_patterns),
        "complexity_warning_count": len(complexity_suggestions),
        "unused_variable_count": len(unused_variables),
        "unused_function_count": len(unused_functions),
        "unreachable_code_count": len(unreachable_code),
        "exception_handling_issue_count": len(exception_suggestions),
        "infinite_loop_risk_count": len(infinite_loop_suggestions),
        "standard_metrics": standard_metrics
    }

    # 18. Build deterministic analysis summary.
    analysis_summary = build_analysis_summary(
        metrics=metrics,
        quality_report=quality_report,
        suggestions=suggestions
    )

    # 19. Normalize all findings into unified diagnostics.
    diagnostics = normalize_diagnostics(suggestions)

    # 20. Build explainable code review.
    code_review = build_code_review(diagnostics)

    # 21. Build frontend-ready quality dashboard data.
    quality_dashboard = build_quality_dashboard(
        metrics=metrics,
        quality_report=quality_report,
        diagnostics=diagnostics,
        analysis_summary=analysis_summary
    )

    return {
        "status": "success",
        "language": language,
        "message": "Optimization analysis completed.",
        "metrics": metrics,
        "quality_report": quality_report,
        "analysis_summary": analysis_summary,
        "code_review": code_review,
        "quality_dashboard": quality_dashboard,
        "diagnostics": diagnostics,
        "suggestions": suggestions
    }
