"""Portable input state; a PSP backend can feed the same object later."""
from collections.abc import Iterable

BUTTONS = frozenset({"up", "down", "left", "right", "cross", "circle", "square", "triangle", "start", "select", "l", "r"})


class InputState:
    def __init__(self) -> None:
        self._pressed: set[str] = set()

    def set_pressed(self, buttons: Iterable[str]) -> None:
        normalized = {button.lower() for button in buttons}
        unknown = normalized - BUTTONS
        if unknown:
            raise ValueError(f"unknown button(s): {', '.join(sorted(unknown))}")
        self._pressed = normalized

    def pressed(self, button: str) -> bool:
        return button.lower() in self._pressed

    def clear(self) -> None:
        self._pressed.clear()
