
import ast


class UnreachableCodeVisitor:
    def __init__(self):
        self.suggestions = []

    def block_terminates(self, statements):
        for statement in statements:
            if self.is_terminating(statement):
                return True

        return False

    def is_terminating(self, statement):
        if isinstance(
            statement,
            (ast.Return, ast.Raise, ast.Break, ast.Continue)
        ):
            return True

        if isinstance(statement, ast.If):
            return (
                bool(statement.orelse)
                and self.block_terminates(statement.body)
                and self.block_terminates(statement.orelse)
            )

        return False

    def visit_block(self, statements):
        unreachable = False

        for statement in statements:
            if unreachable:
                self.suggestions.append({
                    "type": "unreachable_code",
                    "severity": "medium",
                    "line": statement.lineno,
                    "description": (
                        "This statement appears after a control-flow "
                        "exit and may never execute."
                    )
                })

            self.visit_statement(statement)

            if self.is_terminating(statement):
                unreachable = True

    def visit_statement(self, statement):
        if isinstance(
            statement,
            (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            self.visit_block(statement.body)

        elif isinstance(statement, ast.If):
            self.visit_block(statement.body)
            self.visit_block(statement.orelse)

        elif isinstance(
            statement,
            (ast.For, ast.AsyncFor, ast.While)
        ):
            self.visit_block(statement.body)
            self.visit_block(statement.orelse)

        elif isinstance(
            statement,
            (ast.With, ast.AsyncWith)
        ):
            self.visit_block(statement.body)

        elif isinstance(statement, ast.Try):
            self.visit_block(statement.body)

            for handler in statement.handlers:
                self.visit_block(handler.body)

            self.visit_block(statement.orelse)
            self.visit_block(statement.finalbody)

        elif isinstance(statement, ast.Match):
            for case in statement.cases:
                self.visit_block(case.body)


def detect_unreachable_code(code: str) -> list:
    if not code.strip():
        return []

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []

    visitor = UnreachableCodeVisitor()
    visitor.visit_block(tree.body)

    return visitor.suggestions
