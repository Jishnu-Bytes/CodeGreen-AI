
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_upload_multiple_python_files():
    response = client.post(
        "/analyze-project",
        files=[
            ("files", ("main.py", b"print('Hello')", "text/x-python")),
            ("files", ("utils.py", b"def add(a, b):\n    return a + b", "text/x-python"))
        ]
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert data["files_received"] == 2
    assert data["files_analyzed"] == 2
    assert data["successful_files"] == 2
    assert data["failed_files"] == 0


def test_project_with_syntax_error():
    response = client.post(
        "/analyze-project",
        files=[
            ("files", ("main.py", b"print('Hello')", "text/x-python")),
            ("files", ("broken.py", b"def hello(", "text/x-python"))
        ]
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "partial_success"
    assert data["successful_files"] == 1
    assert data["failed_files"] == 1


def test_project_with_unsupported_file():
    response = client.post(
        "/analyze-project",
        files=[
            ("files", ("main.py", b"print('Hello')", "text/x-python")),
            ("files", ("notes.txt", b"Some notes", "text/plain"))
        ]
    )

    data = response.json()

    assert response.status_code == 200
    assert data["files_received"] == 2
    assert data["successful_files"] == 1
    assert data["failed_files"] == 1


def test_project_with_empty_python_file():
    response = client.post(
        "/analyze-project",
        files=[
            ("files", ("empty.py", b"", "text/x-python"))
        ]
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "error"
    assert data["failed_files"] == 1


def test_project_preserves_nested_file_paths():
    response = client.post(
        "/analyze-project",
        files=[
            ("files", (
                "src/utils/helper.py",
                b"def helper():\n    return True",
                "text/x-python"
            ))
        ]
    )

    data = response.json()

    assert response.status_code == 200
    assert data["results"][0]["filename"] == "src/utils/helper.py"
