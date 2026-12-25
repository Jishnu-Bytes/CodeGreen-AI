
from analyzers.diagnostic_engine import (
    create_diagnostic,
    normalize_diagnostic,
    normalize_diagnostics
)


def test_create_diagnostic():
    result = create_diagnostic(
        code="CG001",
        diagnostic_type="unused_variable",
        severity="medium",
        line=5,
        column=1,
        confidence="high",
        description="Unused variable detected."
    )

    assert result["code"] == "CG001"
    assert result["type"] == "unused_variable"
    assert result["severity"] == "medium"
    assert result["line"] == 5
    assert result["confidence"] == "high"


def test_invalid_severity_defaults_to_info():
    result = create_diagnostic(
        "CG001", "test", "unknown", 1, 1, "high", "Test"
    )

    assert result["severity"] == "info"


def test_invalid_confidence_defaults_to_low():
    result = create_diagnostic(
        "CG001", "test", "medium", 1, 1, "unknown", "Test"
    )

    assert result["confidence"] == "low"


def test_normalize_existing_finding():
    finding = {
        "type": "bare_except",
        "severity": "medium",
        "line": 10,
        "description": "Bare except detected."
    }

    result = normalize_diagnostic(finding)

    assert result["type"] == "bare_except"
    assert result["severity"] == "medium"
    assert result["line"] == 10
    assert result["code"] == "CG008"


def test_normalize_multiple_findings():
    findings = [
        {
            "type": "unused_variable",
            "severity": "low",
            "line": 2,
            "description": "Unused variable."
        },
        {
            "type": "bare_except",
            "severity": "medium",
            "line": 5,
            "description": "Bare except."
        }
    ]

    result = normalize_diagnostics(findings)

    assert len(result) == 2
    assert result[0]["type"] == "unused_variable"
    assert result[0]["code"] == "CG005"
    assert result[1]["type"] == "bare_except"
    assert result[1]["code"] == "CG008"


def test_optional_suggestion():
    result = create_diagnostic(
        "CG001",
        "unused_variable",
        "low",
        2,
        1,
        "high",
        "Unused variable.",
        "Remove the unused variable."
    )

    assert result["suggestion"] == "Remove the unused variable."


def test_empty_findings():
    assert normalize_diagnostics([]) == []


def test_normalize_preserves_multiple_locations():
    finding = {
        "type": "duplicate_function",
        "severity": "medium",
        "description": "Duplicate functions detected.",
        "locations": [
            {"name": "calculate_a", "line": 5},
            {"name": "calculate_b", "line": 15},
            {"name": "calculate_c", "line": 25}
        ]
    }

    result = normalize_diagnostic(finding)

    assert result["code"] == "CG001"
    assert result["line"] == 5
    assert len(result["locations"]) == 3
    assert result["locations"][2]["line"] == 25


def test_normalize_preserves_explicit_line():
    finding = {
        "type": "duplicate_function",
        "severity": "medium",
        "line": 40,
        "description": "Duplicate functions detected.",
        "locations": [
            {"name": "first", "line": 5},
            {"name": "second", "line": 15}
        ]
    }

    result = normalize_diagnostic(finding)

    assert result["line"] == 40
    assert len(result["locations"]) == 2
