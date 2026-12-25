
import ast

from analyzers.diagnostic_engine import create_diagnostic


def is_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
    )


def evaluate_expression(node, known_values):
    if isinstance(node, ast.Constant):
        if is_number(node.value):
            return node.value
        return None

    if isinstance(node, ast.Name):
        return known_values.get(node.id)

    if isinstance(node, ast.UnaryOp):
        value = evaluate_expression(node.operand, known_values)

        if value is None:
            return None

        if isinstance(node.op, ast.UAdd):
            return value

        if isinstance(node.op, ast.USub):
            return -value

        return None

    if isinstance(node, ast.BinOp):
        left = evaluate_expression(node.left, known_values)
        right = evaluate_expression(node.right, known_values)

        if left is None or right is None:
            return None

        try:
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                return left / right
            if isinstance(node.op, ast.FloorDiv):
                return left // right
            if isinstance(node.op, ast.Mod):
                return left % right

        except (ZeroDivisionError, OverflowError, TypeError):
            return None

    return None


def detect_runtime_risks(code: str) -> dict:
    if not code.strip():
        return {
            "status": "error",
            "risks": [],
            "diagnostics": [],
            "message": "No source code provided."
        }

    try:
        tree = ast.parse(code)

    except SyntaxError:
        return {
            "status": "skipped",
            "risks": [],
            "diagnostics": [],
            "message": "Runtime-risk analysis skipped because the code has syntax errors."
        }

    risks = []
    diagnostics = []
    known_values = {}

    def inspect_expression(expression):
        for node in ast.walk(expression):
            if not isinstance(node, ast.BinOp):
                continue

            if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)):
                divisor = evaluate_expression(
                    node.right,
                    known_values
                )

                if divisor == 0:
                    description = "The divisor evaluates to zero."

                    risks.append({
                        "line": node.lineno,
                        "type": "possible_zero_division",
                        "description": description
                    })

                    diagnostics.append(
                        create_diagnostic(
                            code="PY001",
                            diagnostic_type="possible_zero_division",
                            severity="high",
                            line=node.lineno,
                            column=node.right.col_offset + 1,
                            confidence="high",
                            description=description
                        )
                    )

    def process_assignment(target, value):
        if isinstance(target, ast.Name):
            known_value = evaluate_expression(
                value,
                known_values
            )

            if known_value is not None:
                known_values[target.id] = known_value
            else:
                known_values.pop(target.id, None)

        elif isinstance(target, (ast.Tuple, ast.List)):
            for element in target.elts:
                process_assignment(
                    element,
                    ast.Constant(value=None)
                )

    for statement in tree.body:
        if isinstance(statement, ast.Assign):
            inspect_expression(statement.value)

            for target in statement.targets:
                process_assignment(target, statement.value)

        elif isinstance(statement, ast.AnnAssign):
            if statement.value is not None:
                inspect_expression(statement.value)
                process_assignment(
                    statement.target,
                    statement.value
                )

        elif isinstance(statement, ast.Expr):
            inspect_expression(statement.value)

        else:
            known_values.clear()

    return {
        "status": "success",
        "risks": risks,
        "diagnostics": diagnostics,
        "message": (
            "Potential runtime risks detected."
            if risks else
            "No obvious runtime risks detected by the current rules."
        )
    }
