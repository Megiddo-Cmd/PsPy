import tempfile
import unittest
from pathlib import Path

import pspy as p
from pspy.build import build
from pspy.system import _test_state


class PsPyRuntimeTests(unittest.TestCase):
    def tearDown(self):
        p.quit()

    def test_commands_are_recorded_and_flipped(self):
        p.init("Test")
        p.clear(p.BLACK)
        p.rect(1, 2, 3, 4, p.RED)
        p.text("ok", 5, 6)
        frame = p.flip()
        self.assertEqual([name for name, _ in frame], ["clear", "rect", "text"])
        self.assertEqual(_test_state()["frame"], 1)

    def test_runtime_requires_init(self):
        with self.assertRaises(RuntimeError):
            p.clear()

    def test_build_cache_detects_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "game.py"
            source.write_text("print('one')\n", encoding="utf-8")
            first = build(source, Path(directory) / "cache")
            second = build(source, Path(directory) / "cache")
            source.write_text("print('two')\n", encoding="utf-8")
            third = build(source, Path(directory) / "cache")
            self.assertTrue(first.changed)
            self.assertFalse(second.changed)
            self.assertTrue(third.changed)


if __name__ == "__main__":
    unittest.main()
