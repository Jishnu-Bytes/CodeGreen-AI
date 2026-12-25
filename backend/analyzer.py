
from analyzers.syntax_analyzer import analyze_syntax


def analyze_code(code: str, language: str) -> dict:
    language = language.lower().strip()

    if not code.strip():
        return {
            "status": "error",
            "message": "No source code provided."
        }

    if language != "python":
        return {
            "status": "not_implemented",
            "message": "Only Python analysis is supported currently."
        }

    return analyze_syntax(code)
