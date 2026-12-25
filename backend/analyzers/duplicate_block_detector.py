
import ast
from collections import defaultdict


class BlockVariableNormalizer(ast.NodeTransformer):
    def __init__(self):
        self.variable_names = {}

    def get_normalized_name(self, name):
        if name not in self.variable_names:
            self.variable_names[name] = (
                f"var_{len(self.variable_names)}"
            )

        return self.variable_names[name]

    def visit_Name(self, node):
        node.id = self.get_normalized_name(node.id)
        return node

    def visit_arg(self, node):
        node.arg = self.get_normalized_name(node.arg)
        return node


def get_statement_signature(statements):
    normalizer = BlockVariableNormalizer()

    normalized = [
        normalizer.visit(statement)
        for statement in statements
    ]

    return tuple(
        ast.dump(statement, include_attributes=False)
        for statement in normalized
    )


def is_covered_by_larger_block(candidate, larger):
    if larger["statement_count"] <= candidate["statement_count"]:
        return False

    for candidate_location in candidate["locations"]:
        covered = any(
            larger_location["function"] == candidate_location["function"]
            and larger_location["start_line"] <= candidate_location["start_line"]
            and larger_location["end_line"] >= candidate_location["end_line"]
            for larger_location in larger["locations"]
        )

        if not covered:
            return False

    return True


def detect_duplicate_blocks(
    code: str,
    minimum_statements: int = 2
) -> list:

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []

    functions = [
        node for node in ast.walk(tree)
        if isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef)
        )
    ]

    block_groups = defaultdict(list)

    for function in functions:
        statements = function.body

        for start in range(len(statements)):
            for size in range(
                minimum_statements,
                len(statements) - start + 1
            ):
                block = statements[start:start + size]
                signature = get_statement_signature(block)

                block_groups[signature].append({
                    "function": function.name,
                    "start_line": block[0].lineno,
                    "end_line": block[-1].end_lineno
                })

    candidates = []

    for signature, locations in block_groups.items():
        unique_functions = {
            location["function"]
            for location in locations
        }

        if len(unique_functions) > 1:
            candidates.append({
                "statement_count": len(signature),
                "locations": locations
            })

    # Remove smaller matches fully covered by larger matches.
    duplicates = []

    for candidate in candidates:
        covered = any(
            is_covered_by_larger_block(candidate, other)
            for other in candidates
            if other is not candidate
        )

        if not covered:
            duplicates.append(candidate)

    return duplicates
