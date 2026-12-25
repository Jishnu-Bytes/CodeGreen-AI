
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


# Classification tests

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


# New nested package tests

def test_detect_nested_package_import():
    files = {
        "src/main.py": "from src.services import user_service",
        "src/services/__init__.py": "",
        "src/services/user_service.py": "def get_user(): return True"
    }

    result = analyze_project_dependencies(files)

    assert any(
        item["target"] == "src/services/user_service.py"
        for item in result["dependencies"]
    )


def test_detect_relative_import_inside_package():
    files = {
        "src/services/__init__.py": "",
        "src/services/user_service.py": (
            "from .helpers import format_name"
        ),
        "src/services/helpers.py": (
            "def format_name(name): return name.title()"
        )
    }

    result = analyze_project_dependencies(files)

    assert any(
        item["source"] == "src/services/user_service.py"
        and item["target"] == "src/services/helpers.py"
        for item in result["dependencies"]
    )


def test_detect_parent_relative_import():
    files = {
        "src/services/__init__.py": "",
        "src/services/user_service.py": (
            "from ..utils import normalize"
        ),
        "src/utils.py": (
            "def normalize(value): return value.strip()"
        )
    }

    result = analyze_project_dependencies(files)

    assert any(
        item["source"] == "src/services/user_service.py"
        and item["target"] == "src/utils.py"
        for item in result["dependencies"]
    )


def test_detect_relative_import_from_package_init():
    files = {
        "src/services/__init__.py": (
            "from .user_service import get_user"
        ),
        "src/services/user_service.py": (
            "def get_user(): return True"
        )
    }

    result = analyze_project_dependencies(files)

    assert any(
        item["source"] == "src/services/__init__.py"
        and item["target"] == "src/services/user_service.py"
        for item in result["dependencies"]
    )


def test_detect_windows_style_nested_paths():
    files = {
        "src\\services\\user_service.py": (
            "from .helpers import format_name"
        ),
        "src\\services\\helpers.py": (
            "def format_name(name): return name.title()"
        )
    }

    result = analyze_project_dependencies(files)

    assert any(
        item["target"] == "src\\services\\helpers.py"
        for item in result["dependencies"]
    )

def test_detect_nested_package_import():
    files = {
        "src/__init__.py": "",
        "src/main.py": "from src.services import user_service",
        "src/services/__init__.py": "",
        "src/services/user_service.py": "def get_user(): return True"
    }

    result = analyze_project_dependencies(files)

    assert result["total_dependencies"] == 1
    assert any(
        item["target"] == "src/services/user_service.py"
        for item in result["dependencies"]
    )


def test_detect_relative_import_inside_package():
    files = {
        "src/__init__.py": "",
        "src/services/__init__.py": "",
        "src/services/user_service.py": "from . import helpers",
        "src/services/helpers.py": "def helper(): return True"
    }

    result = analyze_project_dependencies(files)

    assert result["total_dependencies"] == 1
    assert any(
        item["target"] == "src/services/helpers.py"
        for item in result["dependencies"]
    )


def test_detect_parent_relative_import():
    files = {
        "src/__init__.py": "",
        "src/main.py": "",
        "src/services/__init__.py": "",
        "src/services/user_service.py": (
            "from ..utils.helpers import helper"
        ),
        "src/utils/__init__.py": "",
        "src/utils/helpers.py": "def helper(): return True"
    }

    result = analyze_project_dependencies(files)

    assert any(
        item["target"] == "src/utils/helpers.py"
        for item in result["dependencies"]
    )


def test_detect_nested_submodule_import():
    files = {
        "src/__init__.py": "",
        "src/main.py": "from src.utils import helpers",
        "src/utils/__init__.py": "",
        "src/utils/helpers.py": "def helper(): return True"
    }

    result = analyze_project_dependencies(files)

    assert any(
        item["target"] == "src/utils/helpers.py"
        for item in result["dependencies"]
    )