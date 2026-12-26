
from analyzers.complexity_analyzer import (
    analyze_complexity,
    calculate_standard_metrics
)


def test_detect_nested_loops():
    code = """
for i in range(10):
    for j in range(10):
        print(i, j)
"""

    result = analyze_complexity(code)

    assert len(result) == 1
    assert result[0]["type"] == "nested_loop"
    assert result[0]["loop_depth"] == 2


def test_detect_three_nested_loops():
    code = """
for i in range(5):
    for j in range(5):
        for k in range(5):
            print(i, j, k)
"""

    result = analyze_complexity(code)

    assert result[0]["loop_depth"] == 3
    assert result[0]["estimated_complexity"] == "O(n^3)"


def test_no_nested_loops():
    code = """
for i in range(10):
    print(i)
"""

    result = analyze_complexity(code)

    assert result == []


def test_empty_code():
    assert analyze_complexity("") == []


def test_invalid_syntax():
    assert analyze_complexity("for i in range(") == []


def test_nested_while_loop():
    code = """
while True:
    while False:
        break
"""

    result = analyze_complexity(code)

    assert len(result) == 1
    assert result[0]["loop_depth"] == 2


def test_standard_metrics_structure():
    code = """
def calculate(a, b):
    if a > 0:
        return a + b
    return b
"""

    result = calculate_standard_metrics(code)

    assert "cyclomatic_complexity" in result
    assert "halstead" in result
    assert "maintainability_index" in result


def test_cyclomatic_complexity():
    code = """
def check_value(value):
    if value > 10:
        return True
    return False
"""

    result = calculate_standard_metrics(code)

    complexity = result["cyclomatic_complexity"]

    assert complexity["block_count"] >= 1
    assert complexity["maximum"] == 2
    assert complexity["functions"][0]["name"] == "check_value"


def test_halstead_metrics():
    code = """
def add(a, b):
    return a + b
"""

    result = calculate_standard_metrics(code)

    halstead = result["halstead"]["total"]

    assert halstead["volume"] > 0
    assert halstead["difficulty"] > 0
    assert halstead["effort"] > 0


def test_maintainability_index():
    code = """
def add(a, b):
    return a + b
"""

    result = calculate_standard_metrics(code)

    maintainability = result["maintainability_index"]

    assert 0 <= maintainability["score"] <= 100
    assert maintainability["interpretation"] in [
        "High",
        "Moderate",
        "Low"
    ]


def test_standard_metrics_empty_code():
    assert calculate_standard_metrics("") == {}


def test_standard_metrics_invalid_syntax():
    assert calculate_standard_metrics("def hello(") == {}
