
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "CodeGreen AI"


def test_analyze_endpoint():
    response = client.post(
        "/analyze",
        json={
            "code": "result = 10 + 20",
            "language": "python"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert "diagnostics" in data


def test_analyze_empty_code():
    response = client.post(
        "/analyze",
        json={
            "code": "",
            "language": "python"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "error"
    assert data["diagnostics"] == []


def test_analyze_unsupported_language():
    response = client.post(
        "/analyze",
        json={
            "code": "int main() {}",
            "language": "c"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "not_implemented"
    assert data["diagnostics"] == []


def test_analyze_syntax_error_returns_diagnostic():
    response = client.post(
        "/analyze",
        json={
            "code": "def hello(",
            "language": "python"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "syntax_error"
    assert len(data["diagnostics"]) == 1
    assert data["diagnostics"][0]["code"] == "PY000"


def test_runtime_check_endpoint():
    response = client.post(
        "/runtime-check",
        json={
            "code": "result = 10 / 0",
            "language": "python"
        }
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
        json={
            "code": "int main() {}",
            "language": "c"
        }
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

   
   
    # Temporary diagnostic output to inspect the actual response.
    print("\nUTILS RESULT:")
    print(utils_result)

    # Confirm that the file was analyzed successfully.
    assert utils_result["status"] == "success"

