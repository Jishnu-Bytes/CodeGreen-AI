from analyzers.unused_variable_detector import detect_unused_variables


def test_detect_unused_variable():
    code = """
def calculate(a, b):
    unused = 100
    result = a + b
    return result
"""

    result = detect_unused_variables(code)

    assert any(
        item["variable"] == "unused"
        for item in result
    )


def test_used_variable_not_reported():
    code = """
def calculate(a, b):
    result = a + b
    return result
"""

    result = detect_unused_variables(code)

    assert not any(
        item["variable"] == "result"
        for item in result
    )


def test_detect_multiple_unused_variables():
    code = """
def calculate():
    first = 10
    second = 20
    return 30
"""

    result = detect_unused_variables(code)

    names = {
        item["variable"]
        for item in result
    }

    assert "first" in names
    assert "second" in names


def test_empty_code():
    assert detect_unused_variables("") == []


def test_invalid_syntax():
    assert detect_unused_variables("def broken(") == []


def test_no_unused_variables():
    code = """
x = 10
print(x)
"""

    assert detect_unused_variables(code) == []


def test_variable_usage_does_not_cross_function_scopes():
    code = """
def first():
    value = 10

def second():
    print(value)
"""

    result = detect_unused_variables(code)

    assert any(
        item["variable"] == "value"
        and item["scope"] == "first"
        for item in result
    )


def test_used_variable_in_same_function_is_not_reported():
    code = """
def calculate():
    value = 10
    print(value)
"""

    result = detect_unused_variables(code)

    assert not any(
        item["variable"] == "value"
        for item in result
    )


def test_unused_function_parameter():
    code = """
def calculate(a, b):
    return a
"""

    result = detect_unused_variables(code)

    assert any(
        item["variable"] == "b"
        for item in result
    )


def test_all_function_parameters_used():
    code = """
def calculate(a, b):
    return a + b
"""

    result = detect_unused_variables(code)

    assert not any(
        item["variable"] in {"a", "b"}
        for item in result
    )

def test_detect_unused_imports():
    code = """
import math
import os

def calculate():
    return 10
"""

    result = detect_unused_variables(code)

    unused_imports = [
        item["variable"]
        for item in result
        if item["type"] == "unused_import"
    ]

    assert "math" in unused_imports
    assert "os" in unused_imports


def test_used_import_not_reported():
    code = """
import math

def calculate():
    return math.sqrt(25)
"""

    result = detect_unused_variables(code)

    assert not any(
        item["type"] == "unused_import"
        and item["variable"] == "math"
        for item in result
    )

