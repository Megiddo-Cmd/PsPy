"""Backend-neutral graphics primitives used by the public API."""
from dataclasses import dataclass
from pathlib import Path
from typing import Any

Color = tuple[int, int, int, int]


def normalize_color(color: Any) -> Color:
    if isinstance(color, str):
        value = color.lstrip("#")
        if len(value) == 6:
            value += "ff"
        if len(value) == 8:
            return tuple(int(value[i:i + 2], 16) for i in range(0, 8, 2))  # type: ignore[return-value]
    if isinstance(color, (tuple, list)) and len(color) in (3, 4):
        values = tuple(max(0, min(255, int(v))) for v in color)
        return values if len(values) == 4 else (*values, 255)  # type: ignore[return-value]
    raise ValueError("color must be '#rrggbb', '#rrggbbaa', or a 3/4-item sequence")


@dataclass(frozen=True)
class Image:
    """A portable image reference; decoding is deferred to the selected backend."""
    path: Path
    width: int | None = None
    height: int | None = None

    def __post_init__(self) -> None:
        if not self.path.is_file():
            raise FileNotFoundError(self.path)


class CommandBuffer:
    """Small command buffer that makes the API testable without a PSP display."""
    def __init__(self) -> None:
        self.commands: list[tuple[str, tuple[Any, ...]]] = []

    def add(self, name: str, *args: Any) -> None:
        self.commands.append((name, args))

    def reset(self) -> None:
        self.commands.clear()
