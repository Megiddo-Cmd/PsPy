import pspy as p

p.init("Hello PsPy")
p.clear(p.BLACK)
p.rect(80, 60, 120, 40, p.BLUE)
p.text("Hello, PSP!", 92, 76, p.WHITE)
commands = p.flip()
print(f"rendered {len(commands)} command(s)")
p.quit()
