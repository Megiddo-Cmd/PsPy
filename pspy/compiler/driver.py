"""File-oriented driver for the restricted compiler frontend."""
from dataclasses import dataclass
from pathlib import Path

from .frontend import Call, parse
from .mips_asm import calls_to_comments, module_stub


@dataclass(frozen=True)
class CompileResult:
    source: Path
    assembly: Path
    calls: tuple[Call, ...]


def compile_source(source: str | Path, output_dir: str | Path = "build", module_name: str = "PsPy") -> CompileResult:
    source_path = Path(source)
    if not source_path.is_file():
        raise FileNotFoundError(source_path)
    calls = parse(source_path)
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    assembly_path = target_dir / f"{source_path.stem}.s"
    assembly_path.write_text(calls_to_comments(calls) + module_stub(module_name), encoding="utf-8")
    return CompileResult(source_path, assembly_path, calls)
