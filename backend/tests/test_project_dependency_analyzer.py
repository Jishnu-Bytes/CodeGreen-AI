
from analyzers.project_dependency_analyzer import (
    analyze_project_dependencies
)


# Original tests

def test_detect_internal_dependency():
    files = {
        "main.py": "from utils import helper",
        "utils.py": "def helper():\n    return True"
    }

    result = analyze_project_dependencies(files)

    assert result["status"] == "success"
    assert result["total_dependencies"] == 1
    assert result["dependencies"][0]["source"] == "main.py"
    assert result["dependencies"][0]["target"] == "utils.py"


def test_detect_multiple_dependencies():
    files = {
        "main.py": "import utils\nimport calculator",
        "utils.py": "def helper(): pass",
        "calculator.py": "def add(a, b): return a + b"
    }

    result = analyze_project_dependencies(files)

    assert result["total_dependencies"] == 2


def test_ignore_external_imports_as_internal_dependencies():
    files = {
        "main.py": "import os\nimport math"
    }

    result = analyze_project_dependencies(files)

    assert result["total_dependencies"] == 0
    assert len(result["external_imports"]) == 2


def test_detect_syntax_error_in_project_file():
    files = {
        "main.py": "from utils import helper",
        "utils.py": "def helper("
    }

    result = analyze_project_dependencies(files)

    assert result["status"] == "success"
    assert len(result["diagnostics"]) == 1
    assert result["diagnostics"][0]["code"] == "DEP001"


def test_empty_project():
    result = analyze_project_dependencies({})

    assert result["status"] == "error"
    assert result["total_files"] == 0


def test_nested_project_dependency():
    files = {
        "src/main.py": "from src.utils import helper",
        "src/utils.py": "def helper(): return True"
    }

    result = analyze_project_dependencies(files)

    assert result["total_dependencies"] == 1
    assert result["dependencies"][0]["target"] == "src/utils.py"


# New classification tests

def test_classify_standard_library_import():
    files = {
        "main.py": "import os\nimport json"
    }

    result = analyze_project_dependencies(files)

    modules = {
        item["module"]
        for item in result["standard_library_imports"]
    }

    assert "os" in modules
    assert "json" in modules


def test_classify_third_party_import():
    files = {
        "main.py": "import pytest"
    }

    result = analyze_project_dependencies(files)

    modules = {
        item["module"]
        for item in result["third_party_imports"]
    }

    assert "pytest" in modules


def test_detect_unresolved_import():
    files = {
        "main.py": "import codegreen_missing_module_xyz"
    }

    result = analyze_project_dependencies(files)

    assert len(result["unresolved_imports"]) == 1
    assert (
        result["unresolved_imports"][0]["module"]
        == "codegreen_missing_module_xyz"
    )


def test_from_import_detects_internal_dependency():
    files = {
        "main.py": "from utils import helper",
        "utils.py": "def helper(): return True"
    }

    result = analyze_project_dependencies(files)

    assert result["total_dependencies"] == 1
    assert result["dependencies"][0]["target"] == "utils.py"
