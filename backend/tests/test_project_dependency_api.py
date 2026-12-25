from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_project_api_detects_internal_dependencies():
    files = [
        (
            "files",
            (
                "main.py",
                b"from utils import helper\nprint(helper())",
                "text/x-python"
            )
        ),
        (
            "files",
            (
                "utils.py",
                b"def helper():\n    return 'hello'",
                "text/x-python"
            )
        )
    ]

    response = client.post(
        "/analyze-project",
        files=files
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "success"
    assert "dependency_analysis" in result

    dependency_result = result["dependency_analysis"]

    assert dependency_result["total_dependencies"] == 1
    assert len(
        dependency_result["internal_dependencies"]
    ) == 1

    assert (
        result["project_metrics"]["dependencies"]
        ["internal_dependency_count"] == 1
    )


def test_project_api_classifies_standard_library_imports():
    files = [
        (
            "files",
            (
                "main.py",
                b"import os\nimport json",
                "text/x-python"
            )
        )
    ]

    response = client.post(
        "/analyze-project",
        files=files
    )

    assert response.status_code == 200

    result = response.json()

    modules = {
        item["module"]
        for item in result["dependency_analysis"]
        ["standard_library_imports"]
    }

    assert "os" in modules
    assert "json" in modules


def test_project_api_detects_unresolved_imports():
    files = [
        (
            "files",
            (
                "main.py",
                b"import codegreen_missing_module_xyz",
                "text/x-python"
            )
        )
    ]

    response = client.post(
        "/analyze-project",
        files=files
    )

    assert response.status_code == 200

    result = response.json()

    unresolved = result["dependency_analysis"][
        "unresolved_imports"
    ]

    assert len(unresolved) == 1

    assert (
        unresolved[0]["module"]
        == "codegreen_missing_module_xyz"
    )