"""Unit & smoke tests for TOOLS-064 (Tools/extract_video_keyframes.py)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "Tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "Tools"))

import extract_video_keyframes as evk


def make_checker_frame(w: int, h: int, offset_x: int, color_shift: int = 0) -> np.ndarray:
    img = np.zeros((h, w, 3), dtype=np.uint8)
    cell = 32
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            parity = ((x + offset_x) // cell + y // cell) % 2
            val = 235 if parity == 0 else 30
            img[y:y + cell, x:x + cell] = (val, max(0, min(255, val - color_shift)), max(0, min(255, 255 - val if color_shift > 50 else val)))
    return img


class TestExtractVideoKeyframes(unittest.TestCase):
    def test_sharpness_dedup_and_blur_rejection(self):
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            vid = td_p / "walk_test.mp4"
            out_dir = td_p / "out"
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            writer = cv2.VideoWriter(str(vid), fourcc, 10.0, (640, 360))
            assert writer.isOpened(), "VideoWriter failed to open"

            # Window 1 (0..1s): sharp checkerboard scene A
            scene_a = make_checker_frame(640, 360, 0, color_shift=0)
            for _ in range(10):
                writer.write(scene_a)
            # Window 2 (1..2s): exact duplicate of scene A (should be deduped!)
            for _ in range(10):
                writer.write(scene_a)
            # Window 3 (2..3s): heavily blurred scene B (should be rejected by min_blur!)
            scene_b_blur = cv2.GaussianBlur(make_checker_frame(640, 360, 16, color_shift=90), (41, 41), 15.0)
            for _ in range(10):
                writer.write(scene_b_blur)
            # Window 4 (3..4s): sharp distinct scene C (completely different geometry & palette!)
            scene_c = np.zeros((360, 640, 3), dtype=np.uint8)
            for y in range(0, 360, 20):
                cv2.line(scene_c, (0, y), (640, y), (40, 200, 240), 4)
            for x in range(0, 640, 40):
                cv2.rectangle(scene_c, (x + 5, 40), (x + 30, 320), (220, 60, 30), 3)
            for _ in range(10):
                writer.write(scene_c)
            writer.release()

            manifest = evk.extract_keyframes(
                video_path=vid,
                out_dir=out_dir,
                mode="both",
                window_sec=1.0,
                min_blur="80.0",
                dedup_ssim=0.92,
                dedup_hist=0.96,
            )
            self.assertEqual(manifest["stats"]["saved_total"], 2)
            self.assertGreaterEqual(manifest["stats"]["dropped_blur"], 1)
            self.assertGreaterEqual(manifest["stats"]["dropped_dup"], 1)
            self.assertTrue((out_dir / "manifest.json").is_file())
            self.assertTrue((out_dir / "contact_sheet.html").is_file())
            self.assertTrue((out_dir / "colmap_images").is_dir())
            loaded = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(len(loaded["frames"]), 2)
            for fr in loaded["frames"]:
                self.assertTrue((out_dir / fr["file"]).is_file())
                self.assertTrue((out_dir / fr["thumb"]).is_file())

    def test_timeline_grid_and_timestamps(self):
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            vid = td_p / "short_walk.mp4"
            out_dir = td_p / "out_ts"
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            writer = cv2.VideoWriter(str(vid), fourcc, 10.0, (320, 180))
            assert writer.isOpened()
            for i in range(30):
                writer.write(make_checker_frame(320, 180, i * 4, color_shift=(i * 3) % 80))
            writer.release()

            meta = evk.build_timeline_grid(vid, out_dir, step_sec=1.0, tile_width=160, cols=3, threads=2)
            self.assertGreaterEqual(len(meta["timestamps_sampled"]), 2)
            self.assertTrue((out_dir / "timeline_grid.jpg").is_file())
            self.assertTrue((out_dir / "timeline_meta.json").is_file())

            manifest = evk.extract_at_timestamps(vid, out_dir, [0.5, 2.0], threads=2)
            self.assertEqual(manifest["stats"]["saved_total"], 2)
            self.assertTrue((out_dir / "manifest.json").is_file())
            self.assertTrue((out_dir / "contact_sheet.html").is_file())

    def test_missing_video_raises(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(FileNotFoundError):
                evk.extract_keyframes(Path(td) / "missing.mp4", Path(td) / "out")


if __name__ == "__main__":
    unittest.main()
