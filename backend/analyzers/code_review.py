    
from collections import Counter


REVIEW_GUIDANCE = {
    "duplicate_function": {
        "title": "Potential duplicate functions",
        "why_it_matters": (
            "Maintaining multiple implementations of similar logic "
            "can increase maintenance effort and cause inconsistent changes."
        ),
        "recommendation": (
            "Compare the functions and consider extracting shared logic "
            "into a reusable function if their behavior is equivalent."
        ),
        "expected_impact": {
            "maintainability": "potential improvement",
            "runtime": "no guaranteed change",
        },
    },
    "duplicate_code_block": {
        "title": "Repeated code block",
        "why_it_matters": (
            "Repeated statements can make future changes harder because "
            "the same logic may need updating in multiple locations."
        ),
        "recommendation": (
            "Review the repeated statements and consider extracting "
            "common logic into a reusable function."
        ),
        "expected_impact": {
            "maintainability": "potential improvement",
            "runtime": "no guaranteed change",
        },
    },
    "redundant_list_conversion": {
        "title": "Potentially unnecessary list conversion",
        "why_it_matters": (
            "Creating an unnecessary list can add allocation and copying "
            "overhead."
        ),
        "recommendation": (
            "Check whether a separate list is required. If not, consider "
            "using the original iterable."
        ),
        "expected_impact": {
            "memory": "potential reduction in temporary allocations",
            "runtime": "depends on the iterable and usage",
        },
    },
    "repeated_length_check": {
        "title": "Length calculation inside a loop",
        "why_it_matters": (
            "Repeated calculations may add unnecessary work, depending "
            "on the collection and operation."
        ),
        "recommendation": (
            "Check whether the length can safely be reused. Do not move "
            "the calculation if the collection may change during the loop."
        ),
        "expected_impact": {
            "runtime": "potential reduction in repeated work",
        },
    },
    "repeated_concatenation": {
        "title": "Repeated string concatenation",
        "why_it_matters": (
            "Repeated string concatenation can create intermediate "
            "string objects and additional allocation overhead."
        ),
        "recommendation": (
            "Consider collecting string parts and joining them once "
            "after the loop."
        ),
        "expected_impact": {
            "memory": "potential reduction in intermediate allocations",
            "runtime": "potential improvement for repeated concatenation",
        },
    },
    "nested_loop_complexity": {
        "title": "Nested loop complexity",
        "why_it_matters": (
            "Nested loops can increase the amount of work as input size "
            "grows, depending on their iteration bounds."
        ),
        "recommendation": (
            "Review whether the nested iteration is necessary. Consider "
            "a more efficient algorithm or data structure when appropriate."
        ),
        "expected_impact": {
            "runtime": "potential improvement depending on the algorithm",
        },
    },
    "unused_variable": {
        "title": "Unused variable",
        "why_it_matters": (
            "Unused variables can make code harder to understand and "
            "maintain."
        ),
        "recommendation": (
            "Remove the variable if it is genuinely unnecessary. "
            "Check for intentional assignments before removing it."
        ),
        "expected_impact": {
            "maintainability": "potential improvement",
            "runtime": "usually negligible",
        },
    },
    "unused_import": {
        "title": "Unused import",
        "why_it_matters": (
            "Unused imports add clutter and can introduce unnecessary "
            "module-loading work."
        ),
        "recommendation": (
            "Remove the import if it is not needed by the module."
        ),
        "expected_impact": {
            "maintainability": "potential improvement",
            "runtime": "may reduce import overhead",
        },
    },
    "unused_function": {
        "title": "Potentially unused function",
        "why_it_matters": (
            "Functions that are never called within the analyzed project "
            "may increase maintenance complexity."
        ),
        "recommendation": (
            "Verify that the function is not used through external entry "
            "points, reflection, or dynamic imports before removing it."
        ),
        "expected_impact": {
            "maintainability": "potential improvement",
            "runtime": "no guaranteed change",
        },
    },
    "unreachable_code": {
        "title": "Unreachable code",
        "why_it_matters": (
            "Statements that cannot execute can confuse readers and "
            "hide mistakes in program logic."
        ),
        "recommendation": (
            "Review the preceding return, raise, break, or continue "
            "statement and remove or restructure unreachable statements."
        ),
        "expected_impact": {
            "maintainability": "potential improvement",
            "runtime": "no change to unreachable execution paths",
        },
    },
    "bare_except": {
        "title": "Bare exception handler",
        "why_it_matters": (
            "Catching every exception can hide unexpected errors and "
            "interrupt signals."
        ),
        "recommendation": (
            "Catch the specific exception types that the code is "
            "prepared to handle."
        ),
        "expected_impact": {
            "reliability": "potential improvement in error handling",
        },
    },
    "broad_exception": {
        "title": "Broad exception handler",
        "why_it_matters": (
            "Catching overly broad exceptions can conceal programming "
            "errors and make debugging difficult."
        ),
        "recommendation": (
            "Use narrower exception types and handle only expected "
            "failure conditions."
        ),
        "expected_impact": {
            "reliability": "potential improvement in error handling",
        },
    },
    "empty_exception_handler": {
        "title": "Empty exception handler",
        "why_it_matters": (
            "Silently ignoring exceptions can hide failures and leave "
            "the program in an unexpected state."
        ),
        "recommendation": (
            "Handle the exception explicitly, log useful context, "
            "or re-raise it when appropriate."
        ),
        "expected_impact": {
            "reliability": "improved visibility into failures",
        },
    },
    "possible_infinite_loop": {
        "title": "Possible infinite loop",
        "why_it_matters": (
            "A loop without a reachable termination condition may "
            "prevent the program from completing."
        ),
        "recommendation": (
            "Verify that the loop has a reachable exit condition and "
            "that its control variables can change appropriately."
        ),
        "expected_impact": {
            "reliability": "potential improvement in termination behavior",
        },
    },
}


SEVERITY_ORDER = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
    "info": 4,
}


def build_code_review(diagnostics: list) -> dict:
    """
    Convert normalized diagnostics into deterministic,
    developer-friendly code review findings.
    """

    findings = []

    for diagnostic in diagnostics:
        diagnostic_type = diagnostic.get(
            "type", "general_issue"
        )

        guidance = REVIEW_GUIDANCE.get(
            diagnostic_type,
            {
                "title": diagnostic_type.replace("_", " ").title(),
                "why_it_matters": (
                    "This finding was reported by the analysis engine. "
                    "Review the description to understand its context."
                ),
                "recommendation": (
                    "Inspect the reported location and verify whether "
                    "a correction is required."
                ),
                "expected_impact": {
                    "assessment": "not estimated",
                },
            },
        )

        locations = diagnostic.get("locations") or []

        if not locations:
            locations = [{
                "line": diagnostic.get("line", 1),
                "column": diagnostic.get("column", 1),
            }]

        finding = {
            "code": diagnostic.get("code", "CG000"),
            "type": diagnostic_type,
            "title": guidance["title"],
            "severity": diagnostic.get("severity", "info"),
            "confidence": diagnostic.get("confidence", "low"),
            "location": {
                "line": diagnostic.get("line", 1),
                "column": diagnostic.get("column", 1),
            },
            "locations": locations,
            "description": diagnostic.get(
                "description", "No description available."
            ),
            "why_it_matters": guidance["why_it_matters"],
            "recommendation": diagnostic.get("suggestion")
            or guidance["recommendation"],
            "expected_impact": guidance["expected_impact"],
        }

        findings.append(finding)

    findings.sort(
        key=lambda item: (
            SEVERITY_ORDER.get(item["severity"], 4),
            item["location"]["line"],
            item["location"]["column"],
            item["type"],
        )
    )

    severity_breakdown = {
        severity: 0
        for severity in SEVERITY_ORDER
    }

    severity_counts = Counter(
        finding["severity"]
        for finding in findings
    )

    for severity in severity_breakdown:
        severity_breakdown[severity] = severity_counts.get(
            severity, 0
        )

    total_findings = len(findings)

    if total_findings == 0:
        review_summary = (
            "Code review completed. No diagnostic findings "
            "were reported by the current analysis rules."
        )
    else:
        review_summary = (
            f"Code review completed. {total_findings} finding(s) "
            "require review. Findings are ordered by severity."
        )

    return {
        "review_summary": review_summary,
        "total_findings": total_findings,
        "severity_breakdown": severity_breakdown,
        "findings": findings,
    }
