"""PsPy: Make PSP development simple with Python.

The first implementation is backend-agnostic.  It records drawing commands on a
PC and leaves the PSP-native backend behind the same small public API.
"""
from .system import (
    BLACK, BLUE, GREEN, RED, WHITE, YELLOW,
    build, clear, draw, flip, img, init, key, live, quit, rect, running,
    snd, text, watch,
)
from .gui import App, Button, CheckBox, Event, Label, Panel, Rect, Slider, TextInput, Theme, Widget, Window, button_event, click

__all__ = [
    "BLACK", "BLUE", "GREEN", "RED", "WHITE", "YELLOW",
    "build", "clear", "draw", "flip", "img", "init", "key", "live",
    "quit", "rect", "running", "snd", "text", "watch",
    "App", "Button", "CheckBox", "Event", "Label", "Panel", "Rect", "Slider",
    "TextInput", "Theme", "Widget", "Window", "button_event", "click",
]
__version__ = "0.2.0"
