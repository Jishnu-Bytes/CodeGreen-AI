
from runtime_checks import detect_runtime_risks


def test_detect_division_by_zero():
    result = detect_runtime_risks("result = 10 / 0")

    assert result["status"] == "success"
    assert len(result["risks"]) == 1
    assert result["risks"][0]["type"] == "possible_zero_division"


def test_safe_division():
    result = detect_runtime_risks("result = 10 / 2")

    assert result["status"] == "success"
    assert result["risks"] == []


def test_invalid_syntax():
    result = detect_runtime_risks("result = 10 /")

    assert result["status"] == "skipped"


def test_empty_code():
    result = detect_runtime_risks("")

    assert result["status"] == "error"


def test_detect_zero_division_through_variable():
    code = "divisor = 0\nresult = 10 / divisor"
    result = detect_runtime_risks(code)

    assert result["status"] == "success"
    assert len(result["risks"]) == 1


def test_safe_division_through_variable():
    code = "divisor = 2\nresult = 10 / divisor"
    result = detect_runtime_risks(code)

    assert result["status"] == "success"
    assert result["risks"] == []


def test_unknown_divisor_is_not_assumed_zero():
    result = detect_runtime_risks("result = 10 / divisor")

    assert result["status"] == "success"
    assert result["risks"] == []


def test_variable_reassigned_to_safe_value():
    code = "divisor = 0\ndivisor = 2\nresult = 10 / divisor"
    result = detect_runtime_risks(code)

    assert result["risks"] == []


def test_unknown_assignment_clears_old_value():
    code = "divisor = 0\ndivisor = get_divisor()\nresult = 10 / divisor"
    result = detect_runtime_risks(code)

    assert result["risks"] == []


def test_assignment_after_division_does_not_create_false_detection():
    code = "result = 10 / divisor\ndivisor = 0"
    result = detect_runtime_risks(code)

    assert result["risks"] == []


def test_detect_zero_from_arithmetic_expression():
    result = detect_runtime_risks("result = 10 / (5 - 5)")

    assert len(result["risks"]) == 1
    assert result["risks"][0]["type"] == "possible_zero_division"


def test_detect_zero_from_computed_variable():
    code = "divisor = 10 - 10\nresult = 100 / divisor"
    result = detect_runtime_risks(code)

    assert len(result["risks"]) == 1


def test_detect_zero_from_multiplication():
    result = detect_runtime_risks("result = 10 / (2 * 0)")

    assert len(result["risks"]) == 1


def test_safe_arithmetic_expression():
    code = "divisor = 2 + 3\nresult = 100 / divisor"
    result = detect_runtime_risks(code)

    assert result["risks"] == []


def test_structured_diagnostic_is_returned():
    code = "divisor = 0\nresult = 10 / divisor"
    result = detect_runtime_risks(code)

    assert "diagnostics" in result
    assert len(result["diagnostics"]) == 1

    diagnostic = result["diagnostics"][0]

    assert diagnostic["code"] == "PY001"
    assert diagnostic["type"] == "possible_zero_division"
    assert diagnostic["severity"] == "high"
    assert diagnostic["line"] == 2
    assert diagnostic["confidence"] == "high"


def test_diagnostic_contains_column():
    result = detect_runtime_risks("result = 10 / 0")

    diagnostic = result["diagnostics"][0]

    assert diagnostic["column"] > 0


def test_legacy_risks_are_preserved():
    result = detect_runtime_risks("result = 10 / 0")

    assert "risks" in result
    assert len(result["risks"]) == 1


# NEW EDGE-CASE TESTS

def test_diagnostic_points_to_exact_divisor_column():
    code = "result = 10 / 0"
    result = detect_runtime_risks(code)

    diagnostic = result["diagnostics"][0]

    # The zero is at column 15 (1-based).
    assert diagnostic["column"] == 15


def test_multiple_diagnostics_are_detected():
    code = (
        "a = 10 / 0\n"
        "b = 20 // 0\n"
        "c = 30 % 0"
    )

    result = detect_runtime_risks(code)

    assert len(result["diagnostics"]) == 3

    lines = [
        diagnostic["line"]
        for diagnostic in result["diagnostics"]
    ]

    assert lines == [1, 2, 3]
