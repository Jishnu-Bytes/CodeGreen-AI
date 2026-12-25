
from analyzers.unreachable_code_detector import detect_unreachable_code


def test_detect_code_after_return():
    code = """
def calculate():
    return 100
    print("unreachable")
"""
    result = detect_unreachable_code(code)
    assert len(result) == 1
    assert result[0]["type"] == "unreachable_code"


def test_detect_code_after_raise():
    code = """
def validate():
    raise ValueError("Invalid")
    print("unreachable")
"""
    result = detect_unreachable_code(code)
    assert len(result) == 1


def test_detect_code_after_break():
    code = """
for i in range(10):
    break
    print(i)
"""
    result = detect_unreachable_code(code)
    assert len(result) == 1


def test_detect_code_after_continue():
    code = """
for i in range(10):
    continue
    print(i)
"""
    result = detect_unreachable_code(code)
    assert len(result) == 1


def test_valid_code_is_not_flagged():
    code = """
def calculate():
    print("Working")
    return 100
"""
    result = detect_unreachable_code(code)
    assert result == []


def test_empty_code():
    assert detect_unreachable_code("") == []


def test_invalid_syntax():
    assert detect_unreachable_code("def calculate(") == []

def test_detect_unreachable_code_after_both_branches_return():
    code = """
def calculate(value):
    if value > 0:
        return 1
    else:
        return -1

    print("unreachable")
"""
    result = detect_unreachable_code(code)

    assert len(result) == 1
    assert result[0]["line"] == 8


def test_conditional_with_one_non_terminating_branch():
    code = """
def calculate(value):
    if value > 0:
        return 1
    else:
        print("still reachable")

    print("reachable")
"""
    result = detect_unreachable_code(code)

    assert result == []