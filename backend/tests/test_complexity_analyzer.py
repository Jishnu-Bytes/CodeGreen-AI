
from analyzers.complexity_analyzer import analyze_complexity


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
