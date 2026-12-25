
import ast


class InefficientPatternVisitor(ast.NodeVisitor):
    def __init__(self):
        self.suggestions = []
        self.loop_depth = 0
        self.string_variables = set()

    def visit_Assign(self, node):
        if isinstance(node.value, ast.Constant) and isinstance(
            node.value.value, str
        ):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self.string_variables.add(target.id)

        self.generic_visit(node)

    def visit_AnnAssign(self, node):
        if (
            isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
            and isinstance(node.target, ast.Name)
        ):
            self.string_variables.add(node.target.id)

        self.generic_visit(node)

    def visit_For(self, node):
        self.loop_depth += 1

        for statement in node.body:
            self.visit(statement)

        for statement in node.orelse:
            self.visit(statement)

        self.loop_depth -= 1

    def visit_While(self, node):
        self.loop_depth += 1

        for statement in node.body:
            self.visit(statement)

        for statement in node.orelse:
            self.visit(statement)

        self.loop_depth -= 1

    def visit_Call(self, node):
        if (
            isinstance(node.func, ast.Name)
            and node.func.id == "list"
            and len(node.args) == 1
            and isinstance(node.args[0], ast.List)
            and not node.keywords
        ):
            self.suggestions.append({
                "type": "redundant_list_conversion",
                "severity": "low",
                "line": node.lineno,
                "description": (
                    "list() is wrapping a list literal. "
                    "Consider using the list literal directly."
                )
            })

        if (
            self.loop_depth > 0
            and isinstance(node.func, ast.Name)
            and node.func.id == "len"
        ):
            self.suggestions.append({
                "type": "repeated_length_check",
                "severity": "info",
                "line": node.lineno,
                "description": (
                    "A len() call occurs inside a loop. "
                    "Review whether its result can be reused. "
                    "Do not move it outside if the collection "
                    "may change during the loop."
                )
            })

        self.generic_visit(node)

    def visit_AugAssign(self, node):
        if (
            self.loop_depth > 0
            and isinstance(node.op, ast.Add)
            and isinstance(node.target, ast.Name)
            and node.target.id in self.string_variables
        ):
            self.suggestions.append({
                "type": "repeated_concatenation",
                "severity": "info",
                "line": node.lineno,
                "description": (
                    "Repeated string concatenation occurs inside a loop. "
                    "Consider collecting string parts and joining them once."
                )
            })

        self.generic_visit(node)


def detect_inefficient_patterns(code: str) -> list:
    if not code.strip():
        return []

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []

    visitor = InefficientPatternVisitor()
    visitor.visit(tree)

    return visitor.suggestions
