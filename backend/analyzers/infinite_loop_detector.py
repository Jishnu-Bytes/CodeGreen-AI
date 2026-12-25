
import ast


class BreakDetector(ast.NodeVisitor):
    """
    Detect break statements that belong directly to
    the loop currently being analyzed.

    Ignore breaks inside nested loops and functions.
    """

    def __init__(self):
        self.has_break = False

    def visit_Break(self, node):
        self.has_break = True

    def visit_For(self, node):
        # A break inside a nested loop belongs to that loop.
        return

    def visit_AsyncFor(self, node):
        return

    def visit_While(self, node):
        return

    def visit_FunctionDef(self, node):
        return

    def visit_AsyncFunctionDef(self, node):
        return

    def visit_Lambda(self, node):
        return

    def visit_ClassDef(self, node):
        return


class InfiniteLoopVisitor(ast.NodeVisitor):

    def __init__(self):
        self.suggestions = []

    def visit_While(self, node):

        # Detect while True.
        if (
            isinstance(node.test, ast.Constant)
            and node.test.value is True
        ):
            detector = BreakDetector()

            for statement in node.body:
                detector.visit(statement)

            if not detector.has_break:
                self.suggestions.append({
                    "type": "possible_infinite_loop",
                    "severity": "medium",
                    "line": node.lineno,
                    "description": (
                        "This while True loop has no detected break "
                        "statement belonging to this loop. "
                        "Review whether it can terminate."
                    )
                })

        self.generic_visit(node)


def detect_infinite_loops(code: str) -> list:

    if not code.strip():
        return []

    try:
        tree = ast.parse(code)

    except SyntaxError:
        return []

    visitor = InfiniteLoopVisitor()
    visitor.visit(tree)

    return visitor.suggestions
