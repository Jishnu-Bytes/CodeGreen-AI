
import ast
import difflib


def _line_offsets(source: str) -> list:
    """Return character offsets for the beginning of each line."""
    offsets = [0]

    for index, character in enumerate(source):
        if character == "\n":
            offsets.append(index + 1)

    return offsets


def _absolute_position(
    source: str,
    line_offsets: list,
    line: int,
    byte_column: int
) -> int:
    """Convert AST UTF-8 byte columns into Python character offsets."""
    line_start = line_offsets[line - 1]
    line_end = (
        line_offsets[line]
        if line < len(line_offsets)
        else len(source)
    )

    line_text = source[line_start:line_end]
    prefix_bytes = line_text.encode("utf-8")[:byte_column]
    prefix = prefix_bytes.decode("utf-8")

    return line_start + len(prefix)


def _list_name_is_shadowed(tree: ast.AST) -> bool:
    """Conservatively skip fixes if the builtin 'list' may be shadowed."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            if node.id == "list" and isinstance(node.ctx, ast.Store):
                return True

        elif isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            if node.name == "list":
                return True

        elif isinstance(node, ast.arg):
            if node.arg == "list":
                return True

        elif isinstance(node, ast.alias):
            imported_name = node.asname or node.name.split(".")[0]
            if imported_name == "list":
                return True

    return False


def _find_safe_fixes(source: str, tree: ast.AST) -> list:
    """Find safe redundant list conversions around list literals."""
    if _list_name_is_shadowed(tree):
        return []

    candidates = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue

        if not isinstance(node.func, ast.Name) or node.func.id != "list":
            continue

        if len(node.args) != 1 or node.keywords:
            continue

        argument = node.args[0]

        if not isinstance(argument, ast.List):
            continue

        if (
            node.end_lineno is None
            or node.end_col_offset is None
            or argument.end_lineno is None
            or argument.end_col_offset is None
        ):
            continue

        replacement = ast.get_source_segment(source, argument)
        original = ast.get_source_segment(source, node)

        if replacement is None or original is None:
            continue

        candidates.append({
            "type": "redundant_list_conversion",
            "line": node.lineno,
            "column": node.col_offset + 1,
            "start": (node.lineno, node.col_offset),
            "end": (node.end_lineno, node.end_col_offset),
            "replacement": replacement,
            "original": original,
        })

    # Convert positions and identify comments in the wrapper.
    line_offsets = _line_offsets(source)
    valid_candidates = []

    for candidate in candidates:
        start_line, start_column = candidate["start"]
        end_line, end_column = candidate["end"]

        start = _absolute_position(
            source, line_offsets, start_line, start_column
        )
        end = _absolute_position(
            source, line_offsets, end_line, end_column
        )

        argument = next(
            (
                node.args[0]
                for node in ast.walk(tree)
                if isinstance(node, ast.Call)
                and node.lineno == start_line
                and node.col_offset == start_column
                and isinstance(node.func, ast.Name)
                and node.func.id == "list"
                and len(node.args) == 1
                and isinstance(node.args[0], ast.List)
            ),
            None
        )

        if argument is None:
            continue

        argument_start = _absolute_position(
            source,
            line_offsets,
            argument.lineno,
            argument.col_offset
        )
        argument_end = _absolute_position(
            source,
            line_offsets,
            argument.end_lineno,
            argument.end_col_offset
        )

        # Do not discard comments located in the removed wrapper.
        wrapper_text = (
            source[start:argument_start]
            + source[argument_end:end]
        )

        if "#" in wrapper_text:
            continue

        candidate["_absolute_start"] = start
        candidate["_absolute_end"] = end
        valid_candidates.append(candidate)

    # Keep outermost conversions only. This prevents overlapping edits.
    valid_candidates.sort(
        key=lambda item: (
            item["_absolute_start"],
            -item["_absolute_end"]
        )
    )

    non_overlapping = []
    last_end = -1

    for candidate in valid_candidates:
        if candidate["_absolute_start"] < last_end:
            continue

        non_overlapping.append(candidate)
        last_end = candidate["_absolute_end"]

    return non_overlapping


def build_auto_fixes(code: str) -> dict:
    """
    Generate deterministic Python source-code fixes.

    The function does not execute code or write files.
    Generated source is syntax-validated before being returned.
    """

    if not isinstance(code, str) or not code.strip():
        return {
            "status": "error",
            "message": "No source code provided.",
            "original_code": code if isinstance(code, str) else "",
            "fixed_code": code if isinstance(code, str) else "",
            "changes": [],
            "diff": ""
        }

    try:
        tree = ast.parse(code)

    except SyntaxError as error:
        return {
            "status": "syntax_error",
            "message": "Auto-fix requires syntactically valid Python code.",
            "original_code": code,
            "fixed_code": code,
            "changes": [],
            "diff": "",
            "error": {
                "line": error.lineno,
                "column": error.offset,
                "description": error.msg
            }
        }

    fixes = _find_safe_fixes(code, tree)

    if not fixes:
        return {
            "status": "no_fixes_available",
            "message": "No supported safe automatic fixes were detected.",
            "original_code": code,
            "fixed_code": code,
            "changes": [],
            "diff": ""
        }

    edits = []

    for fix in fixes:
        edits.append({
            "start": fix["_absolute_start"],
            "end": fix["_absolute_end"],
            "replacement": fix["replacement"],
            "change": {
                "type": fix["type"],
                "line": fix["line"],
                "column": fix["column"],
                "before": fix["original"],
                "after": fix["replacement"]
            }
        })

    fixed_code = code

    # Apply edits right-to-left to preserve earlier source positions.
    for edit in sorted(
        edits,
        key=lambda item: item["start"],
        reverse=True
    ):
        fixed_code = (
            fixed_code[:edit["start"]]
            + edit["replacement"]
            + fixed_code[edit["end"]:]
        )

    # Syntax validation is necessary, but does not prove semantic equivalence.
    try:
        ast.parse(fixed_code)

    except SyntaxError:
        return {
            "status": "validation_failed",
            "message": "Generated changes failed syntax validation.",
            "original_code": code,
            "fixed_code": code,
            "changes": [],
            "diff": ""
        }

    diff = "\n".join(difflib.unified_diff(
        code.splitlines(),
        fixed_code.splitlines(),
        fromfile="original.py",
        tofile="fixed.py",
        lineterm=""
    ))

    return {
        "status": "success",
        "message": f"Generated {len(edits)} safe automatic fix(es).",
        "original_code": code,
        "fixed_code": fixed_code,
        "changes": [
            edit["change"] for edit in edits
        ],
        "diff": diff
    }
