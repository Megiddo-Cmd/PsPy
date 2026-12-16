"""Wrappers around the checked-in PSP SDK command-line tools."""
from dataclasses import dataclass
from pathlib import Path
import os
import stat
import subprocess
from typing import Sequence


class ToolchainError(RuntimeError):
    """Raised when a PSP SDK command cannot be run successfully."""


@dataclass(frozen=True)
class ToolResult:
    command: tuple[str, ...]
    stdout: str
    stderr: str


class Toolchain:
    def __init__(self, root: str | Path = "pspdev") -> None:
        self.root = Path(root)
        self.bin = self.root / "bin"
        if not self.bin.is_dir():
            raise FileNotFoundError(f"PSP SDK bin directory not found: {self.bin}")

    def path(self, name: str) -> Path:
        path = self.bin / name
        if not path.is_file():
            raise FileNotFoundError(path)
        return path

    def run(self, name: str, args: Sequence[str] = (), *, cwd: str | Path | None = None) -> ToolResult:
        executable = self.path(name)
        self._ensure_executable(executable)
        command = (str(executable), *map(str, args))
        try:
            completed = subprocess.run(command, cwd=cwd, text=True, capture_output=True, check=False)
        except OSError as error:
            raise ToolchainError(f"could not execute {name}: {error}") from error
        result = ToolResult(command, completed.stdout, completed.stderr)
        if completed.returncode != 0:
            details = (completed.stderr or completed.stdout).strip()
            raise ToolchainError(f"{name} failed with exit code {completed.returncode}: {details}")
        return result

    def assemble(self, source: str | Path, output: str | Path) -> ToolResult:
        return self.run("psp-as", ["-o", output, source])

    def fixup_imports(self, elf: str | Path) -> ToolResult:
        return self.run("psp-fixup-imports", [elf])

    def strip(self, source: str | Path, output: str | Path) -> ToolResult:
        return self.run("psp-strip", ["-o", output, source])

    def make_sfo(self, title: str, output: str | Path) -> ToolResult:
        return self.run("mksfoex", [title, output])

    def pack_pbp(self, output: str | Path, sfo: str | Path, elf: str | Path, icon: str | Path | None = None) -> ToolResult:
        icon_arg = str(icon) if icon else "NULL"
        return self.run("pack-pbp", [output, sfo, icon_arg, "NULL", "NULL", "NULL", elf, "NULL"])

    @staticmethod
    def _ensure_executable(path: Path) -> None:
        if os.access(path, os.X_OK):
            return
        try:
            path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        except OSError as error:
            raise ToolchainError(f"PSP tool is not executable: {path}") from error
