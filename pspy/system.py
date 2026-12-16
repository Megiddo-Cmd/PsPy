"""Public PsPy runtime API for the portable first implementation."""
from pathlib import Path
from typing import Any

from .build import BuildResult, build as build_project, watch as watch_project
from .graphics import CommandBuffer, Image, normalize_color
from .input import InputState

BLACK = (0, 0, 0, 255)
WHITE = (255, 255, 255, 255)
RED = (255, 0, 0, 255)
GREEN = (0, 255, 0, 255)
BLUE = (0, 0, 255, 255)
YELLOW = (255, 255, 0, 255)

_buffer = CommandBuffer()
_input = InputState()
_title = "PsPy"
_running = False
_frame = 0


def init(title: str = "PsPy") -> None:
    global _title, _running, _frame
    if not title.strip():
        raise ValueError("title must not be empty")
    _title = title
    _running = True
    _frame = 0
    _buffer.reset()
    _input.clear()


def running() -> bool:
    return _running


def clear(color: Any = BLACK) -> None:
    _require_initialized()
    _buffer.add("clear", normalize_color(color))


def rect(x: int, y: int, width: int, height: int, color: Any = WHITE) -> None:
    _require_initialized()
    if width < 0 or height < 0:
        raise ValueError("width and height must be non-negative")
    _buffer.add("rect", int(x), int(y), int(width), int(height), normalize_color(color))


def img(path: str | Path) -> Image:
    from .image import load
    return load(path)


def draw(image: Image, x: int, y: int) -> None:
    _require_initialized()
    if not isinstance(image, Image):
        raise TypeError("draw() expects an Image returned by img()")
    _buffer.add("draw", image, int(x), int(y))


def text(value: str, x: int, y: int, color: Any = WHITE) -> None:
    _require_initialized()
    _buffer.add("text", str(value), int(x), int(y), normalize_color(color))


def key(button: str) -> bool:
    return _input.pressed(button)


def snd(path: str | Path) -> Path:
    sound_path = Path(path)
    if not sound_path.is_file():
        raise FileNotFoundError(sound_path)
    _buffer.add("sound", sound_path)
    return sound_path


def flip() -> tuple[tuple[str, tuple[Any, ...]], ...]:
    global _frame
    _require_initialized()
    _frame += 1
    snapshot = tuple(_buffer.commands)
    _buffer.reset()
    return snapshot


def quit() -> None:
    global _running
    _running = False
    _buffer.reset()
    _input.clear()


def build(source: str | Path, cache_dir: str | Path = ".pspy/cache") -> BuildResult:
    return build_project(source, cache_dir)


def watch(source: str | Path, interval: float = 0.5):
    return watch_project(source, interval)


def live(source: str | Path, interval: float = 0.5):
    """Return the first changed build and leave loop policy to the caller."""
    return next(watch(source, interval))


def _require_initialized() -> None:
    if not _running:
        raise RuntimeError("call pspy.init() before using the runtime")


def _test_set_buttons(*buttons: str) -> None:
    """Test hook; a PSP backend will replace this with hardware input."""
    _input.set_pressed(buttons)


def _test_state() -> dict[str, Any]:
    return {"title": _title, "running": _running, "frame": _frame}
