
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_upload_valid_python_file():
    response = client.post(
        "/analyze-file",
        files={
            "file": (
                "sample.py",
                b"def add(a, b):\n    return a + b",
                "text/x-python"
            )
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["filename"] == "sample.py"
    assert data["analysis"]["status"] == "success"


def test_upload_empty_python_file():
    response = client.post(
        "/analyze-file",
        files={
            "file": ("empty.py", b"", "text/x-python")
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "error"
    assert data["message"] == "Uploaded file is empty."


def test_upload_unsupported_file_extension():
    response = client.post(
        "/analyze-file",
        files={
            "file": ("sample.txt", b"Hello World", "text/plain")
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "not_implemented"


def test_upload_python_file_with_syntax_error():
    response = client.post(
        "/analyze-file",
        files={
            "file": ("invalid.py", b"def hello(", "text/x-python")
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["filename"] == "invalid.py"
    assert data["analysis"]["status"] == "syntax_error"
    assert data["analysis"]["diagnostics"][0]["code"] == "PY000"
