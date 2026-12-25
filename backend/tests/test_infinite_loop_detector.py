
from analyzers.infinite_loop_detector import detect_infinite_loops


# Original 7 tests

def test_detect_while_true_without_break():
    code = """
while True:
    print("Running")
"""
    result = detect_infinite_loops(code)

    assert len(result) == 1
    assert result[0]["type"] == "possible_infinite_loop"


def test_while_true_with_break():
    code = """
while True:
    if user_input():
        break
"""
    result = detect_infinite_loops(code)

    assert result == []


def test_detect_constant_true_condition():
    code = """
while (1 == 1):
    print("Running")
"""
    result = detect_infinite_loops(code)

    assert result == []


def test_normal_while_loop():
    code = """
count = 0
while count < 5:
    count += 1
"""
    result = detect_infinite_loops(code)

    assert result == []


def test_nested_while_true_without_break():
    code = """
while True:
    while True:
        print("Running")
"""
    result = detect_infinite_loops(code)

    assert len(result) == 2


def test_empty_code():
    assert detect_infinite_loops("") == []


def test_invalid_syntax():
    assert detect_infinite_loops("while True") == []


# New 3 regression tests

def test_nested_loop_break_does_not_hide_outer_infinite_loop():
    code = """
while True:
    for item in [1, 2, 3]:
        break
"""
    result = detect_infinite_loops(code)

    assert len(result) == 1
    assert result[0]["type"] == "possible_infinite_loop"


def test_break_in_outer_loop_prevents_warning():
    code = """
while True:
    for item in [1, 2, 3]:
        print(item)
    break
"""
    result = detect_infinite_loops(code)

    assert result == []


def test_nested_while_break_does_not_hide_outer_loop():
    code = """
while True:
    while True:
        break
"""
    result = detect_infinite_loops(code)

    assert len(result) == 1
    assert result[0]["type"] == "possible_infinite_loop"
