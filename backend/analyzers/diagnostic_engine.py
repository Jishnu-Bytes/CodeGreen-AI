
from typing import Optional


DIAGNOSTIC_CODES = {
    "duplicate_function": "CG001",
    "duplicate_code_block": "CG002",
    "redundant_list_conversion": "CG003",
    "repeated_length_check": "CG003",
    "repeated_concatenation": "CG003",
    "nested_loop_complexity": "CG004",
    "unused_variable": "CG005",
    "unused_import": "CG005",
    "unused_function": "CG006",
    "unreachable_code": "CG007",
    "bare_except": "CG008",
    "broad_exception": "CG008",
    "empty_exception_handler": "CG008",
    "possible_infinite_loop": "CG009",
}

VALID_SEVERITIES = {
    "critical", "high", "medium", "low", "info"
}

VALID_CONFIDENCE_LEVELS = {
    "high", "medium", "low"
}


def create_diagnostic(
    code: str,
    diagnostic_type: str,
    severity: str,
    line: int,
    column: int,
    confidence: str,
    description: str,
    suggestion: Optional[str] = None,
    locations: Optional[list] = None
) -> dict:

    severity = str(severity).lower().strip()
    confidence = str(confidence).lower().strip()

    if severity not in VALID_SEVERITIES:
        severity = "info"

    if confidence not in VALID_CONFIDENCE_LEVELS:
        confidence = "low"

    try:
        line = max(1, int(line))
    except (TypeError, ValueError):
        line = 1

    try:
        column = max(1, int(column))
    except (TypeError, ValueError):
        column = 1

    diagnostic = {
        "code": code,
        "type": diagnostic_type,
        "severity": severity,
        "line": line,
        "column": column,
        "confidence": confidence,
        "description": description
    }

    if suggestion:
        diagnostic["suggestion"] = suggestion

    if locations:
        diagnostic["locations"] = locations

    return diagnostic


def normalize_diagnostic(
    finding: dict,
    default_code: str = "CG000"
) -> dict:

    finding_type = finding.get("type", "general_issue")

    code = finding.get(
        "code",
        DIAGNOSTIC_CODES.get(finding_type, default_code)
    )

    locations = finding.get("locations", [])

    line = finding.get("line")

    if line is None and locations:
        line = locations[0].get("line", 1)

    return create_diagnostic(
        code=code,
        diagnostic_type=finding_type,
        severity=finding.get("severity", "info"),
        line=line if line is not None else 1,
        column=finding.get("column", 1),
        confidence=finding.get("confidence", "low"),
        description=finding.get(
            "description",
            "No description available."
        ),
        suggestion=finding.get("suggestion"),
        locations=locations
    )


def normalize_diagnostics(
    findings: list,
    default_code: str = "CG000"
) -> list:

    return [
        normalize_diagnostic(finding, default_code)
        for finding in findings
    ]
