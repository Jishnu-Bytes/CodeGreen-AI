
import ast


def analyze_code(code: str, language: str) -> dict:

    language = language.lower().strip()

    # Check whether code is empty
    if not code.strip():
        return {
            "status": "error",
            "message": "No source code provided."
        }

    # First version supports Python only
    if language != "python":
        return {
            "status": "not_implemented",
            "message": "Only Python analysis is supported currently."
        }

    # Parse Python code
    try:
        ast.parse(code)

        return {
            "status": "success",
            "language": "python",
            "message": "No syntax errors detected.",
            "errors": []
        }

    except SyntaxError as error:

        return {
            "status": "syntax_error",
            "language": "python",
            "message": "Syntax error detected.",
            "errors": [{
                "line": error.lineno,
                "column": error.offset,
                "description": error.msg
            }]
        }
