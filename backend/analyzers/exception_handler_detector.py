
import ast


class ExceptionHandlerVisitor(ast.NodeVisitor):
    def __init__(self):
        self.suggestions = []

    def visit_ExceptHandler(self, node):
        # 1. Detect bare except clauses.
        if node.type is None:
            self.suggestions.append({
                "type": "bare_except",
                "severity": "medium",
                "line": node.lineno,
                "description": (
                    "A bare except clause catches almost all "
                    "exceptions. Catch specific exception types instead."
                )
            })

        # 2. Detect broad exception handling.
        elif isinstance(node.type, ast.Name) and node.type.id in (
            "Exception",
            "BaseException"
        ):
            self.suggestions.append({
                "type": "broad_exception",
                "severity": "medium",
                "line": node.lineno,
                "description": (
                    f"Catching {node.type.id} may hide unexpected errors. "
                    "Consider catching a more specific exception."
                )
            })

        # 3. Detect empty exception handlers.
        meaningful_statements = [
            statement for statement in node.body
            if not isinstance(statement, ast.Pass)
        ]

        if not meaningful_statements:
            self.suggestions.append({
                "type": "empty_exception_handler",
                "severity": "medium",
                "line": node.lineno,
                "description": (
                    "This exception handler does not handle the error. "
                    "Consider logging, recovering, or re-raising it."
                )
            })

        self.generic_visit(node)


def detect_exception_handlers(code: str) -> list:
    if not code.strip():
        return []

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []

    visitor = ExceptionHandlerVisitor()
    visitor.visit(tree)

    return visitor.suggestions
