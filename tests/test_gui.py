import unittest

import pspy as p


class GuiTests(unittest.TestCase):
    def tearDown(self):
        p.quit()

    def test_button_click_callback_and_render(self):
        clicked = []
        app = p.App("Test", width=200, height=120)
        button = app.add(p.Button("OK", on_click=lambda widget: clicked.append(widget.value)))
        frame = app.frame() if False else None
        p.init("Test")
        app.running = True
        app.root.layout()
        app.post(p.Event("pointer_down", x=20, y=20))
        app.post(p.Event("pointer_up", x=20, y=20))
        commands = app.frame()
        self.assertEqual(clicked, ["OK"])
        self.assertTrue(any(name == "rect" for name, _ in commands))
        p.quit()

    def test_text_input_and_checkbox(self):
        app = p.App("Test", width=300, height=160)
        field = app.add(p.TextInput(placeholder="Name"))
        checkbox = app.add(p.CheckBox("Updates"))
        p.init("Test")
        app.root.layout()
        app.post(p.Event("pointer_down", x=10, y=10))
        app.post(p.Event("pointer_up", x=10, y=10))
        app.post(p.Event("text_input", text="Junho"))
        app.post(p.Event("pointer_down", x=10, y=50))
        app.post(p.Event("pointer_up", x=10, y=50))
        app.frame()
        self.assertEqual(field.value, "Junho")
        self.assertTrue(checkbox.checked)

    def test_tab_focus_and_slider_keyboard(self):
        app = p.App("Test", width=300, height=160)
        button = app.add(p.Button("OK"))
        slider = app.add(p.Slider(0, 10, 5))
        p.init("Test")
        app.root.layout()
        app.post(p.button_event("tab"))
        app.post(p.button_event("tab"))
        app.post(p.button_event("right"))
        app.frame()
        self.assertIs(app.focus, slider)
        self.assertGreater(slider.value, 5)

    def test_window_renders_title_and_close_callback(self):
        closed = []
        window = p.Window("About", on_close=lambda item: closed.append(item.title))
        window.close()
        p.init("Test")
        app = p.App("Test")
        app.add(window)
        commands = app.frame()
        self.assertEqual(closed, ["About"])
        self.assertTrue(any(args and args[0] == "About" for name, args in commands if name == "text"))


if __name__ == "__main__":
    unittest.main()
