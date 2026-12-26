
from analyzers.auto_fix_engine import build_auto_fixes


def test_fixes_redundant_list_conversion():
    code = "values = list([1, 2, 3])\n"

    result = build_auto_fixes(code)

    assert result["status"] == "success"
    assert result["fixed_code"] == "values = [1, 2, 3]\n"
    assert len(result["changes"]) == 1
    assert result["changes"][0]["type"] == "redundant_list_conversion"


def test_preserves_list_literal_formatting():
    code = "values = list([ 1,  2,  3 ])\n"

    result = build_auto_fixes(code)

    assert result["status"] == "success"
    assert result["fixed_code"] == "values = [ 1,  2,  3 ]\n"


def test_fixes_multiple_redundant_conversions():
    code = (
        "first = list([1, 2])\n"
        "second = list(['a', 'b'])\n"
    )

    result = build_auto_fixes(code)

    assert result["status"] == "success"
    assert result["fixed_code"] == (
        "first = [1, 2]\n"
        "second = ['a', 'b']\n"
    )
    assert len(result["changes"]) == 2


def test_does_not_remove_list_copy():
    code = "values = list(original_values)\n"

    result = build_auto_fixes(code)

    assert result["status"] == "no_fixes_available"
    assert result["fixed_code"] == code


def test_does_not_fix_shadowed_builtin():
    code = (
        "list = custom_converter\n"
        "values = list([1, 2])\n"
    )

    result = build_auto_fixes(code)

    assert result["status"] == "no_fixes_available"
    assert result["fixed_code"] == code


def test_handles_empty_code():
    result = build_auto_fixes("")

    assert result["status"] == "error"
    assert result["changes"] == []


def test_handles_invalid_syntax():
    code = "values = list([1, 2]\n"

    result = build_auto_fixes(code)

    assert result["status"] == "syntax_error"
    assert result["fixed_code"] == code
    assert result["changes"] == []


def test_returns_unified_diff():
    code = "values = list([1, 2])\n"

    result = build_auto_fixes(code)

    assert result["status"] == "success"
    assert "--- original.py" in result["diff"]
    assert "+++ fixed.py" in result["diff"]
    assert "-values = list([1, 2])" in result["diff"]
    assert "+values = [1, 2]" in result["diff"]


def test_preserves_unicode_before_fix():
    code = (
        'message = "café"\n'
        "values = list([1, 2])\n"
    )

    result = build_auto_fixes(code)

    assert result["status"] == "success"
    assert result["fixed_code"] == (
        'message = "café"\n'
        "values = [1, 2]\n"
    )


def test_no_fix_returns_empty_diff():
    code = "values = [1, 2, 3]\n"

    result = build_auto_fixes(code)

    assert result["status"] == "no_fixes_available"
    assert result["diff"] == ""


# ---------------------------------------------------------
# Additional safety and edge-case tests
# ---------------------------------------------------------

def test_handles_nested_redundant_conversions_without_overlapping_edits():
    code = "values = list([list([1, 2])])\n"

    result = build_auto_fixes(code)

    assert result["status"] == "success"
    assert result["fixed_code"] == "values = [list([1, 2])]\n"
    assert len(result["changes"]) == 1


def test_preserves_multiline_list_literal_formatting():
    code = (
        "values = list(\n"
        "    [\n"
        "        1,\n"
        "        2,\n"
        "    ]\n"
        ")\n"
    )

    expected = (
        "values = [\n"
        "        1,\n"
        "        2,\n"
        "    ]\n"
    )

    result = build_auto_fixes(code)

    assert result["status"] == "success"
    assert result["fixed_code"] == expected
    assert len(result["changes"]) == 1


def test_preserves_comments_inside_list_literal():
    code = (
        "values = list([\n"
        "    1,  # keep this comment\n"
        "    2,\n"
        "])\n"
    )

    expected = (
        "values = [\n"
        "    1,  # keep this comment\n"
        "    2,\n"
        "]\n"
    )

    result = build_auto_fixes(code)

    assert result["status"] == "success"
    assert result["fixed_code"] == expected


def test_skips_conversion_when_wrapper_contains_comment():
    code = (
        "values = list(\n"
        "    # important explanation\n"
        "    [1, 2]\n"
        ")\n"
    )

    result = build_auto_fixes(code)

    assert result["status"] == "no_fixes_available"
    assert result["fixed_code"] == code
    assert result["changes"] == []


def test_preserves_unicode_before_multiline_fix():
    code = (
        'message = "こんにちは café"\n'
        "values = list(\n"
        "    [1, 2]\n"
        ")\n"
    )

    expected = (
        'message = "こんにちは café"\n'
        "values = [1, 2]\n"
    )

    result = build_auto_fixes(code)

    assert result["status"] == "success"
    assert result["fixed_code"] == expected
