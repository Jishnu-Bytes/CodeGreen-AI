
from analyzers.duplicate_block_detector import detect_duplicate_blocks


def test_detect_identical_blocks():
    code = """
def process_student(marks):
    total = sum(marks)
    average = total / len(marks)
    return average


def process_employee(salaries):
    total = sum(salaries)
    average = total / len(salaries)
    return average
"""

    result = detect_duplicate_blocks(code)

    assert len(result) > 0

    matching_blocks = [
        block for block in result
        if block["statement_count"] >= 2
    ]

    assert len(matching_blocks) > 0


def test_no_duplicate_blocks():
    code = """
def add(a, b):
    result = a + b
    return result


def multiply(x, y):
    result = x * y
    return result
"""

    result = detect_duplicate_blocks(code)

    assert result == []


def test_invalid_syntax():
    code = """
def broken(
"""

    result = detect_duplicate_blocks(code)

    assert result == []


def test_empty_code():
    result = detect_duplicate_blocks("")

    assert result == []
