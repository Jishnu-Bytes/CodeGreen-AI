
import pytest
from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app, raise_server_exceptions=False)


# ---------------------------------------------------------
# Basic API tests
# ---------------------------------------------------------

def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "CodeGreen AI"
    assert response.json()["version"] == "0.10.0"


def test_analyze_endpoint():
    response = client.post(
        "/analyze",
        json={"code": "result = 10 + 20", "language": "python"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert "diagnostics" in data


def test_analyze_empty_code():
    response = client.post(
        "/analyze",
        json={"code": "", "language": "python"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "error"
    assert data["diagnostics"] == []


def test_analyze_unsupported_language():
    response = client.post(
        "/analyze",
        json={"code": "int main() {}", "language": "c"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "not_implemented"
    assert data["diagnostics"] == []


def test_analyze_syntax_error_returns_diagnostic():
    response = client.post(
        "/analyze",
        json={"code": "def hello(", "language": "python"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "syntax_error"
    assert len(data["diagnostics"]) == 1
    assert data["diagnostics"][0]["code"] == "PY000"


def test_runtime_check_endpoint():
    response = client.post(
        "/runtime-check",
        json={"code": "result = 10 / 0", "language": "python"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert len(data["risks"]) == 1
    assert data["risks"][0]["type"] == "possible_zero_division"
    assert "diagnostics" in data


def test_unsupported_runtime_language():
    response = client.post(
        "/runtime-check",
        json={"code": "int main() {}", "language": "c"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "not_implemented"
    assert data["diagnostics"] == []


def test_analyze_project_detects_unused_imported_function():
    response = client.post(
        "/analyze-project",
        files=[
            (
                "files",
                (
                    "main.py",
                    b"from utils import helper\nprint('Hello CodeGreen AI')",
                    "text/x-python"
                )
            ),
            (
                "files",
                (
                    "utils.py",
                    b"def helper():\n    return 'I am not called'",
                    "text/x-python"
                )
            )
        ]
    )

    assert response.status_code == 200

    data = response.json()

    utils_result = next(
        item for item in data["results"]
        if item["filename"] == "utils.py"
    )

    assert utils_result["status"] == "success"

    optimization = utils_result["optimization_analysis"]

    assert optimization["metrics"]["unused_function_count"] == 1

    assert any(
        diagnostic["code"] == "CG006"
        for diagnostic in optimization["diagnostics"]
    )


def test_analyze_project_rejects_duplicate_filenames():
    response = client.post(
        "/analyze-project",
        files=[
            (
                "files",
                (
                    "helper.py",
                    b"def calculate_price():\n    return 100",
                    "text/x-python"
                )
            ),
            (
                "files",
                (
                    "helper.py",
                    b"def calculate_tax():\n    return 18",
                    "text/x-python"
                )
            ),
            (
                "files",
                (
                    "main.py",
                    b"from helper import calculate_price\nprint(calculate_price())",
                    "text/x-python"
                )
            )
        ]
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "partial_success"
    assert data["files_received"] == 3
    assert data["files_analyzed"] == 2
    assert data["successful_files"] == 2
    assert data["failed_files"] == 1

    duplicate_results = [
        item for item in data["results"]
        if item["filename"] == "helper.py"
        and item["status"] == "error"
    ]

    assert len(duplicate_results) == 1
    assert "Duplicate filename" in duplicate_results[0]["message"]

    successful_helper = next(
        item for item in data["results"]
        if item["filename"] == "helper.py"
        and item["status"] == "success"
    )

    assert successful_helper["optimization_analysis"]["metrics"][
        "unused_function_count"
    ] == 0

    assert data["dependency_analysis"]["total_files"] == 2


# ---------------------------------------------------------
# Auto-fix API tests
# ---------------------------------------------------------

def test_auto_fix_endpoint():
    code = "values = list([1, 2, 3])\n"

    response = client.post(
        "/auto-fix",
        json={"code": code, "language": "python"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert data["language"] == "python"
    assert data["original_code"] == code
    assert data["fixed_code"] == "values = [1, 2, 3]\n"
    assert len(data["changes"]) == 1
    assert data["diff"]


def test_auto_fix_returns_no_fixes_when_not_applicable():
    code = "values = list(original_values)\n"

    response = client.post(
        "/auto-fix",
        json={"code": code, "language": "python"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "no_fixes_available"
    assert data["fixed_code"] == code
    assert data["changes"] == []
    assert data["diff"] == ""


def test_auto_fix_rejects_empty_code():
    response = client.post(
        "/auto-fix",
        json={"code": "", "language": "python"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "error"
    assert data["fixed_code"] == ""
    assert data["changes"] == []


def test_auto_fix_rejects_unsupported_language():
    code = "int main() {}"

    response = client.post(
        "/auto-fix",
        json={"code": code, "language": "c"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "not_implemented"
    assert data["language"] == "c"
    assert data["fixed_code"] == code
    assert data["changes"] == []


def test_auto_fix_handles_invalid_python_syntax():
    code = "values = list([1, 2]\n"

    response = client.post(
        "/auto-fix",
        json={"code": code, "language": "python"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "syntax_error"
    assert data["fixed_code"] == code
    assert data["changes"] == []


def test_auto_fix_handles_unexpected_engine_exception(monkeypatch):
    def failing_engine(code):
        raise RuntimeError("Internal test exception")

    monkeypatch.setattr(main, "build_auto_fixes", failing_engine)

    response = client.post(
        "/auto-fix",
        json={
            "code": "values = list([1, 2])",
            "language": "python"
        }
    )

    assert response.status_code == 500
    assert response.json()["status"] == "error"


# ---------------------------------------------------------
# Error-handling regression tests
# ---------------------------------------------------------

def test_analyze_handles_unexpected_analyzer_exception(monkeypatch):
    def failing_analyzer(code):
        raise RuntimeError("Internal test exception")

    monkeypatch.setattr(main, "analyze_syntax", failing_analyzer)

    response = client.post(
        "/analyze",
        json={"code": "print('hello')", "language": "python"}
    )

    assert response.status_code == 500


def test_runtime_check_handles_unexpected_analyzer_exception(monkeypatch):
    def failing_analyzer(code):
        raise RuntimeError("Internal test exception")

    monkeypatch.setattr(
        main, "detect_runtime_risks", failing_analyzer
    )

    response = client.post(
        "/runtime-check",
        json={"code": "print('hello')", "language": "python"}
    )

    assert response.status_code == 500


def test_optimize_handles_unexpected_analyzer_exception(monkeypatch):
    def failing_analyzer(code, language):
        raise RuntimeError("Internal test exception")

    monkeypatch.setattr(
        main, "analyze_optimization", failing_analyzer
    )

    response = client.post(
        "/optimize",
        json={"code": "print('hello')", "language": "python"}
    )

    assert response.status_code == 500


def test_invalid_analyze_request_returns_422():
    response = client.post(
        "/analyze",
        json={"language": "python"}
    )

    assert response.status_code == 422


def test_project_analysis_continues_after_one_file_fails(monkeypatch):
    original_analyzer = main.analyze_syntax

    def selective_failure(code):
        if "FAIL_ANALYSIS" in code:
            raise RuntimeError("Internal test exception")

        return original_analyzer(code)

    monkeypatch.setattr(main, "analyze_syntax", selective_failure)

    response = client.post(
        "/analyze-project",
        files=[
            (
                "files",
                (
                    "broken_analysis.py",
                    b"# FAIL_ANALYSIS\nprint('first')",
                    "text/x-python"
                )
            ),
            (
                "files",
                (
                    "working.py",
                    b"print('second')",
                    "text/x-python"
                )
            )
        ]
    )

    assert response.status_code == 200

    data = response.json()

    assert data["successful_files"] == 1
    assert data["failed_files"] == 1
    assert data["status"] == "partial_success"

    failed_result = next(
        item for item in data["results"]
        if item["filename"] == "broken_analysis.py"
    )

    successful_result = next(
        item for item in data["results"]
        if item["filename"] == "working.py"
    )

    assert failed_result["status"] == "error"
    assert successful_result["status"] == "success"


# ---------------------------------------------------------
# Analysis summary API tests
# ---------------------------------------------------------

def test_optimize_endpoint_returns_analysis_summary():
    response = client.post(
        "/optimize",
        json={
            "code": (
                "def calculate_total(price, tax):\n"
                "    return price + tax\n"
            ),
            "language": "python"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert "analysis_summary" in data

    summary = data["analysis_summary"]

    assert "overview" in summary
    assert "quality_assessment" in summary
    assert "metric_highlights" in summary
    assert "finding_count" in summary
    assert "key_findings" in summary
    assert "recommended_priorities" in summary

    assert summary["quality_assessment"]["score_type"] == "heuristic"
    assert "cyclomatic_complexity" in summary["metric_highlights"]
    assert "maintainability_index" in summary["metric_highlights"]


def test_analyze_project_includes_analysis_summary():
    response = client.post(
        "/analyze-project",
        files=[
            (
                "files",
                (
                    "main.py",
                    b"def calculate_total(price, tax):\n    return price + tax",
                    "text/x-python"
                )
            )
        ]
    )

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "success"

    result = next(
        item for item in data["results"]
        if item["filename"] == "main.py"
    )

    optimization = result["optimization_analysis"]

    assert optimization["status"] == "success"
    assert "analysis_summary" in optimization

    assert (
        optimization["analysis_summary"]["quality_assessment"]["score_type"]
        == "heuristic"
    )


# ---------------------------------------------------------
# Code review API tests
# ---------------------------------------------------------

def test_optimize_endpoint_returns_code_review():
    response = client.post(
        "/optimize",
        json={
            "code": (
                "def calculate_total(items):\n"
                "    total = 0\n"
                "    for item in items:\n"
                "        unused_value = item\n"
                "        total += item\n"
                "    return total\n"
            ),
            "language": "python"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert "code_review" in data

    review = data["code_review"]

    assert "review_summary" in review
    assert "total_findings" in review
    assert "severity_breakdown" in review
    assert "findings" in review
    assert review["total_findings"] >= 1

    assert any(
        finding["type"] == "unused_variable"
        for finding in review["findings"]
    )


def test_analyze_project_includes_code_review():
    response = client.post(
        "/analyze-project",
        files=[
            (
                "files",
                (
                    "main.py",
                    (
                        b"def calculate_total(items):\n"
                        b"    total = 0\n"
                        b"    for item in items:\n"
                        b"        unused_value = item\n"
                        b"        total += item\n"
                        b"    return total"
                    ),
                    "text/x-python"
                )
            )
        ]
    )

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "success"

    result = next(
        item for item in data["results"]
        if item["filename"] == "main.py"
    )

    optimization = result["optimization_analysis"]

    assert "code_review" in optimization
    assert optimization["code_review"]["total_findings"] >= 1
    assert isinstance(optimization["code_review"]["findings"], list)


# ---------------------------------------------------------
# Quality dashboard API tests
# ---------------------------------------------------------

def test_optimize_endpoint_returns_quality_dashboard():
    response = client.post(
        "/optimize",
        json={
            "code": (
                "def calculate_total(items):\n"
                "    total = 0\n"
                "    for item in items:\n"
                "        unused_value = item\n"
                "        total += item\n"
                "    return total\n"
            ),
            "language": "python"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert "quality_dashboard" in data

    dashboard = data["quality_dashboard"]

    assert "overview" in dashboard
    assert "quality_indicators" in dashboard
    assert "finding_statistics" in dashboard
    assert "code_metrics" in dashboard
    assert "complexity_metrics" in dashboard
    assert "maintainability_metrics" in dashboard

    assert dashboard["quality_indicators"]["score_type"] == "heuristic"
    assert dashboard["finding_statistics"]["total_diagnostics"] >= 1


def test_analyze_project_includes_quality_dashboard():
    response = client.post(
        "/analyze-project",
        files=[
            (
                "files",
                (
                    "main.py",
                    (
                        b"def calculate_total(items):\n"
                        b"    total = 0\n"
                        b"    for item in items:\n"
                        b"        unused_value = item\n"
                        b"        total += item\n"
                        b"    return total"
                    ),
                    "text/x-python"
                )
            )
        ]
    )

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "success"

    result = next(
        item for item in data["results"]
        if item["filename"] == "main.py"
    )

    optimization = result["optimization_analysis"]

    assert optimization["status"] == "success"
    assert "quality_dashboard" in optimization

    dashboard = optimization["quality_dashboard"]

    assert "quality_indicators" in dashboard
    assert "finding_statistics" in dashboard
    assert "code_metrics" in dashboard

    assert dashboard["quality_indicators"]["score_type"] == "heuristic"
