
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

MAX_FILE_SIZE = 2 * 1024 * 1024


def test_upload_oversized_python_file():
    content = b"x = 1\n" + b" " * MAX_FILE_SIZE

    response = client.post(
        "/analyze-file",
        files={"file": ("large.py", content, "text/x-python")}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "error"
    assert "size limit" in response.json()["message"]


def test_upload_file_with_invalid_utf8():
    response = client.post(
        "/analyze-file",
        files={
            "file": ("invalid.py", b"\xff\xfe\xfa", "text/x-python")
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "error"
    assert response.json()["message"] == "File must use UTF-8 encoding."


def test_upload_rejects_path_traversal_filename():
    response = client.post(
        "/analyze-file",
        files={
            "file": ("../evil.py", b"x = 1", "text/x-python")
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "error"
    assert response.json()["message"] == "Invalid file path."


def test_upload_file_at_exact_size_limit():
    prefix = b"x = 1\n"
    content = prefix + b" " * (MAX_FILE_SIZE - len(prefix))

    response = client.post(
        "/analyze-file",
        files={"file": ("boundary.py", content, "text/x-python")}
    )

    assert response.status_code == 200
    assert response.json()["analysis"]["status"] == "success"