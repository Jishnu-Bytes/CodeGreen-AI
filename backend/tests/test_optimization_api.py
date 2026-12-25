
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_optimize_endpoint_success():
    response = client.post(
        "/optimize",
        json={
            "code": "def add(a, b):\n    return a + b",
            "language": "python"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert "diagnostics" in data


def test_optimize_endpoint_empty_code():
    response = client.post(
        "/optimize",
        json={
            "code": "",
            "language": "python"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "error"
    assert data["diagnostics"] == []


def test_optimize_endpoint_unsupported_language():
    response = client.post(
        "/optimize",
        json={
            "code": "print('hello')",
            "language": "java"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "not_implemented"
    assert data["diagnostics"] == []


def test_optimize_syntax_error_returns_diagnostic():
    response = client.post(
        "/optimize",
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


def test_optimize_detects_redundant_list():
    response = client.post(
        "/optimize",
        json={
            "code": "values = list([1, 2, 3])",
            "language": "python"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["metrics"]["inefficient_pattern_count"] == 1
    assert data["suggestions"][0]["type"] == "redundant_list_conversion"


def test_optimize_detects_loop_patterns():
    code = """
result = ""

for item in ["a", "b", "c"]:
    result += item
    size = len(result)
"""

    response = client.post(
        "/optimize",
        json={
            "code": code,
            "language": "python"
        }
    )

    data = response.json()

    assert response.status_code == 200

    detected_types = {
        item["type"]
        for item in data["suggestions"]
    }

    assert "repeated_concatenation" in detected_types
    assert "repeated_length_check" in detected_types
