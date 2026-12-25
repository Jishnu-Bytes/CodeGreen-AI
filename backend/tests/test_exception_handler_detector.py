
from analyzers.exception_handler_detector import (
    detect_exception_handlers
)


def test_detect_bare_except():
    code = """
try:
    risky_operation()
except:
    print("Error")
"""
    result = detect_exception_handlers(code)

    assert any(item["type"] == "bare_except" for item in result)


def test_detect_broad_exception():
    code = """
try:
    risky_operation()
except Exception:
    print("Error")
"""
    result = detect_exception_handlers(code)

    assert any(
        item["type"] == "broad_exception"
        for item in result
    )


def test_detect_base_exception():
    code = """
try:
    risky_operation()
except BaseException:
    print("Error")
"""
    result = detect_exception_handlers(code)

    assert any(
        item["type"] == "broad_exception"
        for item in result
    )


def test_detect_empty_exception_handler():
    code = """
try:
    risky_operation()
except ValueError:
    pass
"""
    result = detect_exception_handlers(code)

    assert any(
        item["type"] == "empty_exception_handler"
        for item in result
    )


def test_specific_exception_with_handling():
    code = """
try:
    risky_operation()
except ValueError as error:
    print(error)
"""
    result = detect_exception_handlers(code)

    assert result == []


def test_empty_code():
    assert detect_exception_handlers("") == []


def test_invalid_syntax():
    assert detect_exception_handlers("try:") == []
