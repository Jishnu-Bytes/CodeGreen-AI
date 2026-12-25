
from analyzer import analyze_code
from analyzers.syntax_analyzer import analyze_syntax

def test_valid_python_code():
    code = "def add(a, b):\n    return a + b"
    result = analyze_code(code, "python")

    assert result["status"] == "success"
    assert result["errors"] == []


def test_invalid_python_syntax():
    code = "def add(a, b)\n    return a + b"
    result = analyze_code(code, "python")

    assert result["status"] == "syntax_error"
    assert len(result["errors"]) > 0


def test_empty_code():
    result = analyze_code("", "python")

    assert result["status"] == "error"


def test_unsupported_language():
    result = analyze_code("int main() {}", "c")

    assert result["status"] == "not_implemented"


def test_syntax_error_returns_unified_diagnostic():
    result = analyze_syntax("def hello(\n    print('hi')")

    assert result["status"] == "syntax_error"
    assert len(result["errors"]) == 1
    assert len(result["diagnostics"]) == 1

    diagnostic = result["diagnostics"][0]

    assert diagnostic["code"] == "PY000"
    assert diagnostic["type"] == "syntax_error"
    assert diagnostic["severity"] == "high"
    assert diagnostic["line"] >= 1


def test_valid_syntax_returns_empty_diagnostics():
    result = analyze_syntax("print('Hello World')")

    assert result["status"] == "success"
    assert result["diagnostics"] == []
