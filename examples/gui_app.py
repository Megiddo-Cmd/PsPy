import pspy as p


app = p.App("PsPy Settings", width=480, height=272)
form = p.Panel(direction="vertical", gap=8)
app.add(form)
form.add(p.Label("Settings"))
name = form.add(p.TextInput(placeholder="Your name"))
notifications = form.add(p.CheckBox("Enable notifications", checked=True))
volume = form.add(p.Slider(0, 100, 70))


def save(_button):
    print({"name": name.value, "notifications": notifications.checked, "volume": volume.value})


save_button = form.add(p.Button("Save", on_click=save))
app.post(p.Event("pointer_down", x=20, y=20))
app.post(p.Event("pointer_up", x=20, y=20))
app.run(frames=1)
