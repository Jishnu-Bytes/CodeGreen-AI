
import ast

from analyzers.diagnostic_engine import create_diagnostic


def analyze_syntax(code: str) -> dict:
    if not code.strip():
        return {
            "status": "error",
            "language": "python",
            "message": "No source code provided.",
            "errors": [],
            "diagnostics": []
        }

    try:
        ast.parse(code)

        return {
            "status": "success",
            "language": "python",
            "message": "No syntax errors detected.",
            "errors": [],
            "diagnostics": []
        }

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
            suggestion="Review the reported line and correct the Python syntax."
        )

        return {
            "status": "syntax_error",
            "language": "python",
            "message": "Syntax error detected.",
            "errors": [
                {
                    "line": error.lineno,
                    "column": error.offset,
                    "description": description
                }
            ],
            "diagnostics": [diagnostic]
        }
