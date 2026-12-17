"""A small backend-neutral GUI toolkit for PsPy applications.

The toolkit renders through PsPy's existing command buffer, so it can be tested
without a window and later mapped to PSP drawing primitives.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Iterable, Any

from . import system
from .graphics import Color, normalize_color


@dataclass
class Rect:
    x: int = 0
    y: int = 0
    width: int = 0
    height: int = 0

    def contains(self, x: int, y: int) -> bool:
        return self.x <= x < self.x + self.width and self.y <= y < self.y + self.height


@dataclass(frozen=True)
class Theme:
    background: Color = (24, 28, 36, 255)
    surface: Color = (42, 48, 60, 255)
    primary: Color = (55, 125, 230, 255)
    text: Color = (240, 243, 248, 255)
    muted_text: Color = (170, 180, 195, 255)
    border: Color = (95, 108, 128, 255)
    focus: Color = (255, 205, 80, 255)
    danger: Color = (220, 75, 75, 255)


@dataclass
class Event:
    type: str
    x: int = 0
    y: int = 0
    button: str = ""
    text: str = ""
    value: Any = None
    handled: bool = False


class Widget:
    def __init__(self, width: int | None = None, height: int | None = None, *, visible: bool = True) -> None:
        self.rect = Rect(width=width or 0, height=height or 0)
        self.parent: Widget | None = None
        self.children: list[Widget] = []
        self.visible = visible
        self.enabled = True
        self.focusable = False
        self.focused = False
        self.margin = 0
        self.padding = 0

    def add(self, *widgets: Widget) -> Widget:
        for widget in widgets:
            widget.parent = self
            self.children.append(widget)
        return widgets[-1] if widgets else self

    def remove(self, widget: Widget) -> None:
        self.children.remove(widget)
        widget.parent = None

    def content_rect(self) -> Rect:
        p = self.padding
        return Rect(self.rect.x + p, self.rect.y + p, max(0, self.rect.width - 2 * p), max(0, self.rect.height - 2 * p))

    def layout(self) -> None:
        for child in self.children:
            child.layout()

    def draw(self, theme: Theme) -> None:
        for child in self.children:
            if child.visible:
                child.draw(theme)

    def handle(self, event: Event) -> bool:
        if not self.visible or not self.enabled:
            return False
        for child in reversed(self.children):
            if child.handle(event):
                return True
        return False

    def contains(self, x: int, y: int) -> bool:
        return self.rect.contains(x, y)


class Panel(Widget):
    def __init__(self, width: int | None = None, height: int | None = None, *, direction: str = "vertical", gap: int = 8, background: Color | None = None) -> None:
        super().__init__(width, height)
        if direction not in {"vertical", "horizontal"}:
            raise ValueError("direction must be 'vertical' or 'horizontal'")
        self.direction = direction
        self.gap = gap
        self.background = background
        self.padding = 8

    def layout(self) -> None:
        content = self.content_rect()
        cursor = content.y if self.direction == "vertical" else content.x
        for child in self.children:
            if self.direction == "vertical":
                child.rect.x = content.x + child.margin
                child.rect.y = cursor + child.margin
                if child.rect.width == 0:
                    child.rect.width = max(0, content.width - 2 * child.margin)
                cursor += child.rect.height + self.gap + child.margin * 2
            else:
                child.rect.x = cursor + child.margin
                child.rect.y = content.y + child.margin
                if child.rect.height == 0:
                    child.rect.height = max(0, content.height - 2 * child.margin)
                cursor += child.rect.width + self.gap + child.margin * 2
            child.layout()

    def draw(self, theme: Theme) -> None:
        if self.background is not None:
            system.rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height, self.background)
        super().draw(theme)


class Window(Panel):
    """A titled panel suitable as the main application window or a dialog."""
    def __init__(self, title: str, width: int = 440, height: int = 220, *, on_close: Callable[[Window], None] | None = None) -> None:
        super().__init__(width, height, direction="vertical", gap=8, background=None)
        self.title = title
        self.on_close = on_close
        self.padding = 10

    def draw(self, theme: Theme) -> None:
        system.rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height, theme.surface)
        system.rect(self.rect.x, self.rect.y, self.rect.width, 28, theme.primary)
        system.text(self.title, self.rect.x + 8, self.rect.y + 7, theme.text)
        super().draw(theme)

    def close(self) -> None:
        if self.on_close:
            self.on_close(self)


class Label(Widget):
    def __init__(self, value: str = "", width: int | None = None, height: int = 22, *, color: Color | None = None) -> None:
        super().__init__(width, height)
        self.value = value
        self.color = color

    def draw(self, theme: Theme) -> None:
        system.text(self.value, self.rect.x, self.rect.y, self.color or theme.text)


class Button(Widget):
    def __init__(self, value: str, width: int = 140, height: int = 36, *, on_click: Callable[[Button], None] | None = None) -> None:
        super().__init__(width, height)
        self.value = value
        self.on_click = on_click
        self.focusable = True
        self.pressed = False

    def draw(self, theme: Theme) -> None:
        color = theme.primary if self.enabled else theme.surface
        system.rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height, color)
        if self.focused:
            system.rect(self.rect.x - 2, self.rect.y - 2, self.rect.width + 4, self.rect.height + 4, theme.focus)
            system.rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height, color)
        system.text(self.value, self.rect.x + 10, self.rect.y + max(2, self.rect.height // 2 - 8), theme.text)

    def handle(self, event: Event) -> bool:
        if not self.enabled or not self.visible:
            return False
        if event.type == "pointer_down" and self.contains(event.x, event.y):
            self.pressed = True
            event.handled = True
            return True
        if event.type == "pointer_up" and self.pressed:
            self.pressed = False
            if self.contains(event.x, event.y) and self.on_click:
                self.on_click(self)
            event.handled = True
            return True
        if event.type == "key_down" and self.focused and event.button in {"cross", "enter", "space"}:
            if self.on_click:
                self.on_click(self)
            event.handled = True
            return True
        return False


class CheckBox(Widget):
    def __init__(self, value: str, checked: bool = False, width: int = 220, height: int = 30, *, on_change: Callable[[CheckBox], None] | None = None) -> None:
        super().__init__(width, height)
        self.value = value
        self.checked = checked
        self.on_change = on_change
        self.focusable = True

    def toggle(self) -> None:
        self.checked = not self.checked
        if self.on_change:
            self.on_change(self)

    def draw(self, theme: Theme) -> None:
        system.rect(self.rect.x, self.rect.y, 22, 22, theme.focus if self.focused else theme.border)
        if self.checked:
            system.rect(self.rect.x + 5, self.rect.y + 5, 12, 12, theme.primary)
        system.text(self.value, self.rect.x + 30, self.rect.y + 2, theme.text)

    def handle(self, event: Event) -> bool:
        if event.type == "pointer_up" and self.contains(event.x, event.y):
            self.toggle(); event.handled = True; return True
        if event.type == "key_down" and self.focused and event.button in {"cross", "enter", "space"}:
            self.toggle(); event.handled = True; return True
        return False


class Slider(Widget):
    def __init__(self, minimum: float = 0, maximum: float = 1, value: float = 0.5, width: int = 220, height: int = 30, *, on_change: Callable[[Slider], None] | None = None) -> None:
        super().__init__(width, height)
        if maximum <= minimum:
            raise ValueError("maximum must be greater than minimum")
        self.minimum, self.maximum = minimum, maximum
        self.value = max(minimum, min(maximum, value))
        self.on_change = on_change
        self.focusable = True

    def set_value(self, value: float) -> None:
        self.value = max(self.minimum, min(self.maximum, value))
        if self.on_change:
            self.on_change(self)

    def draw(self, theme: Theme) -> None:
        track_y = self.rect.y + self.rect.height // 2
        system.rect(self.rect.x, track_y - 2, self.rect.width, 4, theme.border)
        ratio = (self.value - self.minimum) / (self.maximum - self.minimum)
        system.rect(self.rect.x, track_y - 5, max(1, int(self.rect.width * ratio)), 10, theme.primary)

    def handle(self, event: Event) -> bool:
        if event.type == "pointer_down" and self.contains(event.x, event.y):
            ratio = (event.x - self.rect.x) / max(1, self.rect.width)
            self.set_value(self.minimum + ratio * (self.maximum - self.minimum))
            event.handled = True; return True
        if event.type == "key_down" and self.focused and event.button in {"left", "right"}:
            step = (self.maximum - self.minimum) / 20
            self.set_value(self.value + (step if event.button == "right" else -step))
            event.handled = True; return True
        return False


class TextInput(Widget):
    def __init__(self, value: str = "", width: int = 220, height: int = 34, *, placeholder: str = "") -> None:
        super().__init__(width, height)
        self.value = value
        self.placeholder = placeholder
        self.cursor = len(value)
        self.focusable = True

    def draw(self, theme: Theme) -> None:
        system.rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height, theme.surface)
        system.rect(self.rect.x, self.rect.y, self.rect.width, 2, theme.focus if self.focused else theme.border)
        system.text(self.value or self.placeholder, self.rect.x + 8, self.rect.y + 8, theme.text if self.value else theme.muted_text)

    def handle(self, event: Event) -> bool:
        if event.type == "text_input" and self.focused:
            self.value = self.value[:self.cursor] + event.text + self.value[self.cursor:]
            self.cursor += len(event.text); event.handled = True; return True
        if event.type == "key_down" and self.focused:
            if event.button == "backspace" and self.cursor:
                self.value = self.value[:self.cursor - 1] + self.value[self.cursor:]
                self.cursor -= 1
                event.handled = True; return True
            if event.button == "left":
                self.cursor = max(0, self.cursor - 1); event.handled = True; return True
            if event.button == "right":
                self.cursor = min(len(self.value), self.cursor + 1); event.handled = True; return True
        return False


class App:
    def __init__(self, title: str = "PsPy App", width: int = 480, height: int = 272, *, theme: Theme | None = None) -> None:
        self.title, self.width, self.height = title, width, height
        self.theme = theme or Theme()
        self.root = Panel(width, height, background=self.theme.background)
        self.events: list[Event] = []
        self.running = False
        self.focus: Widget | None = None
        self._focusables: list[Widget] = []

    def add(self, *widgets: Widget) -> Widget:
        return self.root.add(*widgets)

    def post(self, event: Event) -> None:
        self.events.append(event)

    def focus_widget(self, widget: Widget | None) -> None:
        if self.focus:
            self.focus.focused = False
        self.focus = widget
        if widget:
            widget.focused = True

    def _collect_focusables(self, widget: Widget) -> None:
        if widget.focusable and widget.visible and widget.enabled:
            self._focusables.append(widget)
        for child in widget.children:
            self._collect_focusables(child)

    def _next_focus(self) -> None:
        self._focusables = []
        self._collect_focusables(self.root)
        if not self._focusables:
            return
        index = self._focusables.index(self.focus) if self.focus in self._focusables else -1
        self.focus_widget(self._focusables[(index + 1) % len(self._focusables)])

    def dispatch(self, event: Event) -> None:
        if event.type == "quit":
            self.running = False
            return
        if event.type == "key_down" and event.button == "tab":
            self._next_focus()
            return
        if event.type == "pointer_down":
            target = self._find_target(self.root, event.x, event.y)
            if target and target.focusable:
                self.focus_widget(target)
        if self.focus and self.focus.handle(event):
            return
        self.root.handle(event)

    def _find_target(self, widget: Widget, x: int, y: int) -> Widget | None:
        for child in reversed(widget.children):
            if child.visible and child.contains(x, y):
                nested = self._find_target(child, x, y)
                return nested or child
        return widget if widget.contains(x, y) else None

    def frame(self) -> tuple[tuple[str, tuple[Any, ...]], ...]:
        self.root.layout()
        while self.events:
            self.dispatch(self.events.pop(0))
        system.clear(self.theme.background)
        self.root.draw(self.theme)
        return system.flip()

    def run(self, frames: int | None = None) -> None:
        system.init(self.title)
        self.running = True
        count = 0
        try:
            while self.running and system.running():
                self.frame()
                count += 1
                if frames is not None and count >= frames:
                    self.running = False
        finally:
            system.quit()


def button_event(name: str, *, x: int = 0, y: int = 0) -> Event:
    return Event("key_down", x=x, y=y, button=name)


def click(x: int, y: int, released: bool = True) -> list[Event]:
    events = [Event("pointer_down", x=x, y=y)]
    if released:
        events.append(Event("pointer_up", x=x, y=y))
    return events
