
from analyzers.unused_function_detector import detect_unused_functions


def test_detect_unused_function():
    code = """
def calculate():
    return 10

def display():
    print("Hello")
"""

    result = detect_unused_functions(code)

    unused_names = [
        item["function"] for item in result
    ]

    assert "calculate" in unused_names
    assert "display" in unused_names


def test_used_function_not_reported():
    code = """
def calculate():
    return 10

result = calculate()
"""

    result = detect_unused_functions(code)

    assert not any(
        item["function"] == "calculate"
        for item in result
    )


def test_multiple_function_calls():
    code = """
def first():
    return 1

def second():
    return 2

def main():
    first()
    second()

main()
"""

    result = detect_unused_functions(code)

    assert result == []


def test_empty_code():
    result = detect_unused_functions("")

    assert result == []


def test_invalid_syntax():
    code = """
def calculate(
    return 10
"""

    result = detect_unused_functions(code)

    assert result == []


def test_recursive_function():
    code = """
def countdown(n):
    if n > 0:
        countdown(n - 1)
"""

    result = detect_unused_functions(code)

    assert result == []

def test_imported_function_alias_is_not_unused():
    project_files = {
        "main.py": """
from utils import helper as h

def main():
    print(h())

if __name__ == "__main__":
    main()
""",
        "utils.py": """
def helper():
    return "Hello"
"""
    }

    result = detect_unused_functions(
        project_files["utils.py"],
        project_files=project_files
    )

    assert result == []


def test_module_attribute_import_is_recognized():
    project_files = {
        "main.py": """
import database

database.helper()
""",
        "database.py": """
def helper():
    return "Database"
"""
    }

    result = detect_unused_functions(
        project_files["database.py"],
        project_files=project_files
    )

    assert result == []


def test_aliased_module_import_is_recognized():
    project_files = {
        "main.py": """
import database as db

db.helper()
""",
        "database.py": """
def helper():
    return "Database"
"""
    }

    result = detect_unused_functions(
        project_files["database.py"],
        project_files=project_files
    )

    assert result == []


def test_relative_import_is_recognized():
    project_files = {
        "main.py": """
from .utils import helper

helper()
""",
        "utils.py": """
def helper():
    return "Utility"
"""
    }

    result = detect_unused_functions(
        project_files["utils.py"],
        project_files=project_files
    )

    assert result == []


def test_unrelated_same_name_function_remains_unused():
    project_files = {
        "main.py": """
from database import helper

helper()
""",
        "utils.py": """
def helper():
    return "Utility"
""",
        "database.py": """
def helper():
    return "Database"
"""
    }

    utils_result = detect_unused_functions(
        project_files["utils.py"],
        project_files=project_files
    )

    database_result = detect_unused_functions(
        project_files["database.py"],
        project_files=project_files
    )

    assert len(utils_result) == 1
    assert utils_result[0]["function"] == "helper"
    assert database_result == []

def test_imported_but_never_called_function_is_unused():
    project_files = {
        "main.py": """
from utils import helper

print("Hello CodeGreen AI")
""",
        "utils.py": """
def helper():
    return "I am not called"
"""
    }

    result = detect_unused_functions(
        project_files["utils.py"],
        project_files=project_files
    )

    assert len(result) == 1
    assert result[0]["function"] == "helper"

from analyzers.optimization_analyzer import analyze_optimization


def test_unused_function_detected_in_project_context():
    project_files = {
        "main.py": (
            "from utils import helper\n"
            "print('Hello CodeGreen AI')\n"
        ),
        "utils.py": (
            "def helper():\n"
            "    return 'I am not called'\n"
        )
    }

    result = analyze_optimization(
        project_files["utils.py"],
        "python",
        project_files=project_files
    )

    assert result["metrics"]["unused_function_count"] == 1