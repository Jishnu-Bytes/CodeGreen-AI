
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
