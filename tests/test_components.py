import tempfile
import unittest
from pathlib import Path

from pspy.abi import PSP_CTRL_CROSS, PSP_CTRL_UP
from pspy.compiler import compile_source, module_stub, parse
from pspy.image.converter import encode_pixels
from pspy.sdk import Toolchain


class ComponentTests(unittest.TestCase):
    def test_abi_constants(self):
        self.assertEqual(PSP_CTRL_CROSS, 0x004000)
        self.assertEqual(PSP_CTRL_UP, 0x000010)

    def test_frontend_and_assembly_stub(self):
        calls = parse('import pspy as p\np.init("Demo")\np.clear(p.BLACK)\np.flip()\n')
        self.assertEqual([call.name for call in calls], ["init", "clear", "flip"])
        assembly = module_stub("Demo")
        self.assertIn(".rodata.sceModuleInfo", assembly)
        self.assertIn(".globl main", assembly)

    def test_texture_encoders(self):
        pixels = [(255, 0, 0, 255), (0, 255, 0, 128)]
        self.assertEqual(len(encode_pixels(pixels, "RGBA8888")), 8)
        self.assertEqual(len(encode_pixels(pixels, "RGB5650")), 4)
        self.assertEqual(len(encode_pixels(pixels, "RGBA5551")), 4)
        self.assertEqual(len(encode_pixels(pixels, "RGBA4444")), 4)
        self.assertEqual(encode_pixels(pixels, "INDEXED4"), bytes([0x10]))

    def test_toolchain_discovers_tools(self):
        toolchain = Toolchain(Path("pspdev"))
        self.assertTrue(toolchain.path("psp-as").is_file())

    def test_compile_source_writes_assembly(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "game.py"
            source.write_text('import pspy as p\np.init("Game")\np.flip()\n', encoding="utf-8")
            result = compile_source(source, root / "build", "Game")
            self.assertEqual(result.assembly.name, "game.s")
            self.assertIn(".globl main", result.assembly.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
