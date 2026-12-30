
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_project_runs_all_three_analyzers():
    response = client.post(
        "/analyze-project",
        files=[
            (
                "files",
                (
                    "main.py",
                    b"def add(a, b):\n    return a + b",
                    "text/x-python"
                )
            )
        ]
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "success"

    result = data["results"][0]

    assert result["syntax_analysis"]["status"] == "success"
    assert result["runtime_analysis"]["status"] == "success"
    assert result["optimization_analysis"]["status"] == "success"


def test_project_skips_other_analyzers_on_syntax_error():
    response = client.post(
        "/analyze-project",
        files=[
            (
                "files",
                (
                    "broken.py",
                    b"def hello(",
                    "text/x-python"
                )
            )
        ]
    )

    data = response.json()
    result = data["results"][0]

    assert response.status_code == 200
    assert data["failed_files"] == 1
    assert result["runtime_analysis"]["status"] == "skipped"
    assert result["optimization_analysis"]["status"] == "skipped"


def test_project_aggregates_metrics():
    response = client.post(
        "/analyze-project",
        files=[
            (
                "files",
                (
                    "first.py",
                    b"x = 10\nprint(x)",
                    "text/x-python"
                )
            ),
            (
                "files",
                (
                    "second.py",
                    b"def multiply(a, b):\n    return a * b",
                    "text/x-python"
                )
            )
        ]
    )

    data = response.json()
    metrics = data["project_metrics"]

    assert response.status_code == 200
    assert data["successful_files"] == 2
    assert metrics["total_lines"] > 0
    assert metrics["total_characters"] > 0
    assert metrics["total_runtime_risks"] >= 0
    assert metrics["total_optimization_findings"] >= 0

def test_project_rejects_more_than_20_files():
    files = [
        (
            "files",
            (f"file_{i}.py", b"x = 1", "text/x-python")
        )
        for i in range(21)
    ]

    response = client.post("/analyze-project", files=files)
    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "error"
    assert data["files_received"] == 21
    assert data["files_analyzed"] == 0


def test_project_accepts_exactly_20_files():
    files = [
        (
            "files",
            (f"file_{i}.py", b"x = 1", "text/x-python")
        )
        for i in range(20)
    ]

    response = client.post("/analyze-project", files=files)
    data = response.json()

    assert response.status_code == 200
    assert data["files_received"] == 20
    assert data["successful_files"] == 20


def test_project_rejects_duplicate_filenames():
    files = [
        ("files", ("main.py", b"x = 1", "text/x-python")),
        ("files", ("main.py", b"y = 2", "text/x-python")),
    ]

    response = client.post("/analyze-project", files=files)
    data = response.json()

    assert response.status_code == 200
    assert data["failed_files"] == 1
    assert data["successful_files"] == 1


def test_project_rejects_path_traversal_filename():
    files = [
        (
            "files",
            ("../outside.py", b"x = 1", "text/x-python")
        )
    ]

    response = client.post("/analyze-project", files=files)
    data = response.json()

    assert response.status_code == 200
    assert data["failed_files"] == 1
    assert data["results"][0]["status"] == "error"

MAX_FILE_SIZE = 2 * 1024 * 1024
MAX_PROJECT_SIZE = 10 * 1024 * 1024


def test_project_accepts_exact_total_size_limit():
    content = b"x = 1\n"
    content += b" " * (MAX_FILE_SIZE - len(content))

    files = [
        ("files", (f"file_{i}.py", content, "text/x-python"))
        for i in range(5)
    ]

    response = client.post("/analyze-project", files=files)
    data = response.json()

    assert response.status_code == 200
    assert data["files_received"] == 5
    assert data["successful_files"] == 5
    assert data["failed_files"] == 0


def test_project_rejects_total_size_over_limit():
    content = b"x = 1\n"
    content += b" " * (MAX_FILE_SIZE - len(content))

    files = [
        ("files", (f"file_{i}.py", content, "text/x-python"))
        for i in range(5)
    ]
    files.append(
        ("files", ("extra.py", b"x", "text/x-python"))
    )

    response = client.post("/analyze-project", files=files)
    data = response.json()

    assert response.status_code == 200
    assert data["files_received"] == 6
    assert data["successful_files"] == 5
    assert data["failed_files"] == 1

def test_project_rejects_unicode_equivalent_filenames():
    files = [
        ("files", ("caf\u00e9.py", b"x = 1", "text/x-python")),
        ("files", ("cafe\u0301.py", b"y = 2", "text/x-python")),
    ]

    response = client.post("/analyze-project", files=files)
    data = response.json()

    assert response.status_code == 200
    assert data["files_received"] == 2
    assert data["successful_files"] == 1
    assert data["failed_files"] == 1