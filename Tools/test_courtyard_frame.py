"""Unit tests for PROCESS-085 (Tools/courtyard_frame.py)."""
import math
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "Tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "Tools"))

import courtyard_frame as cf


class TestCourtyardFrame(unittest.TestCase):
    def test_orthonormal_basis_and_roundtrip(self):
        dot = cf.AXIS_ALONG_TUPLE[0] * cf.AXIS_OUT_TUPLE[0] + cf.AXIS_ALONG_TUPLE[1] * cf.AXIS_OUT_TUPLE[1]
        self.assertAlmostEqual(dot, 0.0, places=9)
        self.assertAlmostEqual(math.hypot(*cf.AXIS_ALONG_TUPLE[:2]), 1.0, places=9)
        self.assertAlmostEqual(math.hypot(*cf.AXIS_OUT_TUPLE[:2]), 1.0, places=9)

        x, y, z = cf.sd_to_world_tuple(27.4, 14.8, 2.15)
        s, d, z2 = cf.world_to_sdz_tuple(x, y, z)
        self.assertAlmostEqual(s, 27.4, places=6)
        self.assertAlmostEqual(d, 14.8, places=6)
        self.assertAlmostEqual(z2, 2.15, places=6)

    def test_right_for_outward_normal(self):
        # House 4 courtyard facade faces +AXIS_OUT -> viewer right must be -AXIS_ALONG
        rx, ry, rz = cf.right_for_outward_normal_tuple(cf.AXIS_OUT_TUPLE[0], cf.AXIS_OUT_TUPLE[1])
        self.assertAlmostEqual(rx, -cf.AXIS_ALONG_TUPLE[0], places=6)
        self.assertAlmostEqual(ry, -cf.AXIS_ALONG_TUPLE[1], places=6)
        self.assertEqual(rz, 0.0)
        # House 6 Economika courtyard facade faces -AXIS_OUT -> viewer right must be +AXIS_ALONG
        rx2, ry2, _ = cf.right_for_outward_normal_tuple(-cf.AXIS_OUT_TUPLE[0], -cf.AXIS_OUT_TUPLE[1])
        self.assertAlmostEqual(rx2, cf.AXIS_ALONG_TUPLE[0], places=6)
        self.assertAlmostEqual(ry2, cf.AXIS_ALONG_TUPLE[1], places=6)

    def test_png_and_normal_writers(self):
        with tempfile.TemporaryDirectory() as td:
            p1 = Path(td) / "test.png"
            buf = bytearray([128] * (32 * 16 * 3))
            cf.draw_text_5x7(buf, 32, 16, "6", 16, 8, 1, (255, 255, 255))
            cf.write_rgb_png(p1, 32, 16, buf)
            self.assertTrue(p1.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

            p2 = Path(td) / "norm.png"
            h = [0.5] * (16 * 16)
            cf.height_to_normal_png(p2, 16, h, strength=1.5)
            self.assertTrue(p2.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))


if __name__ == "__main__":
    unittest.main()
