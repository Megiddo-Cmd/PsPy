"""Restricted Python frontend for the first PsPy compiler step."""
import ast
from dataclasses import dataclass
from pathlib import Path

SUPPORTED_CALLS = {"init", "clear", "rect", "draw", "text", "key", "flip", "quit"}


@dataclass(frozen=True)
class Call:
    name: str
    line: int
    arguments: tuple[object, ...]


def parse(source: str | Path) -> tuple[Call, ...]:
    if isinstance(source, Path) or (isinstance(source, str) and "\n" not in source and Path(source).is_file()):
        path = Path(source)
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    else:
        tree = ast.parse(str(source), filename="<pspy-source>")
    calls: list[Call] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if not isinstance(node.func.value, ast.Name) or node.func.value.id != "p":
            continue
        if node.func.attr not in SUPPORTED_CALLS:
            raise SyntaxError(f"unsupported PsPy API call '{node.func.attr}' at line {node.lineno}")
        values = []
        for argument in node.args:
            try:
                values.append(ast.literal_eval(argument))
            except ValueError:
                values.append(None)
        calls.append(Call(node.func.attr, node.lineno, tuple(values)))
    return tuple(sorted(calls, key=lambda call: call.line))
