
from analyzers.inefficient_pattern_detector import detect_inefficient_patterns


def test_detect_redundant_list_conversion():
    code = """
values = list([1, 2, 3])
"""

    result = detect_inefficient_patterns(code)

    assert any(
        item["type"] == "redundant_list_conversion"
        for item in result
    )


def test_detect_list_conversion_of_named_iterable_in_for_loop():
    code = """
def process_names(names):
    for name in list(names):
        print(name)
"""

    result = detect_inefficient_patterns(code)

    assert any(
        item["type"] == "redundant_list_conversion"
        and item["line"] == 3
        for item in result
    )


def test_detect_len_inside_loop():
    code = """
values = [1, 2, 3]

for item in values:
    size = len(values)
"""

    result = detect_inefficient_patterns(code)

    assert any(
        item["type"] == "repeated_length_check"
        for item in result
    )


def test_detect_concatenation_inside_loop():
    code = """
result = ""

for item in ["a", "b", "c"]:
    result += item
"""

    result = detect_inefficient_patterns(code)

    assert any(
        item["type"] == "repeated_concatenation"
        for item in result
    )


def test_no_inefficient_patterns():
    code = """
def add(a, b):
    return a + b
"""

    result = detect_inefficient_patterns(code)

    assert result == []


def test_invalid_syntax():
    result = detect_inefficient_patterns("def broken(")

    assert result == []


def test_empty_code():
    result = detect_inefficient_patterns("")

    assert result == []


def test_numeric_accumulation_not_flagged_as_string_concatenation():
    code = """
result = 0

for i in range(10):
    result += i
"""

    suggestions = detect_inefficient_patterns(code)

    assert not any(
        item["type"] == "repeated_concatenation"
        for item in suggestions
    )


def test_string_concatenation_inside_loop_is_detected():
    code = """
result = ""

for item in ["a", "b", "c"]:
    result += item
"""

    suggestions = detect_inefficient_patterns(code)

    assert any(
        item["type"] == "repeated_concatenation"
        for item in suggestions
    )
