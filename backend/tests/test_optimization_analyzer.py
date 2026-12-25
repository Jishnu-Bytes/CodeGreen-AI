from analyzers.optimization_analyzer import analyze_optimization



def test_empty_code():
    result = analyze_optimization("", "python")

    assert result["status"] == "error"
    assert "diagnostics" in result
    assert result["diagnostics"] == []


def test_unsupported_language():
    result = analyze_optimization("print('hello')", "java")

    assert result["status"] == "not_implemented"
    assert "diagnostics" in result
    assert result["diagnostics"] == []


def test_invalid_python_syntax():
    result = analyze_optimization("def hello(", "python")

    assert result["status"] == "syntax_error"
    assert "diagnostics" in result
    assert len(result["diagnostics"]) == 1

    diagnostic = result["diagnostics"][0]

    assert diagnostic["code"] == "PY000"
    assert diagnostic["type"] == "syntax_error"
    assert diagnostic["severity"] == "high"
    assert diagnostic["line"] >= 1



def test_code_metrics():
    code = """# Sample program

def greet():
    print("Hello")
"""

    result = analyze_optimization(code, "python")

    assert result["status"] == "success"
    assert result["metrics"]["function_count"] == 1
    assert result["metrics"]["class_count"] == 0
    assert result["metrics"]["blank_lines"] == 1
    assert result["metrics"]["comment_lines"] == 1


def test_duplicate_functions():
    code = """
def add_one(x):
    return x + 1

def increment(x):
    return x + 1
"""

    result = analyze_optimization(code, "python")

    assert result["status"] == "success"
    assert result["metrics"]["duplicate_function_groups"] == 1
    assert result["suggestions"][0]["type"] == "duplicate_function"

def test_structurally_similar_functions():
    code = """
def calculate_total(price, quantity):
    return price * quantity

def get_amount(cost, count):
    return cost * count
"""

    result = analyze_optimization(code, "python")

    assert result["status"] == "success"
    assert result["metrics"]["duplicate_function_groups"] == 1

    suggestion = result["suggestions"][0]

    assert suggestion["type"] == "duplicate_function"
    assert suggestion["match_type"] == "normalized_structure"


def test_different_operations_are_not_duplicates():
    code = """
def calculate_total(a, b):
    return a + b

def calculate_product(x, y):
    return x * y
"""

    result = analyze_optimization(code, "python")

    assert result["status"] == "success"
    assert result["metrics"]["duplicate_function_groups"] == 0
    assert result["suggestions"][0]["type"] == "code_reusability"