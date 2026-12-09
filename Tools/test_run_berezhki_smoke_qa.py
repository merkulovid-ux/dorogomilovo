"""Unit tests for Tools/run_berezhki_smoke_qa.py (log parser, PNG validator & smoke gates)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from Tools import run_berezhki_smoke_qa as sqa


def _save_png(path: Path, arr: np.ndarray) -> None:
    Image.fromarray(arr.astype(np.uint8), mode="RGB").save(path)


class TestRunBerezhkiSmokeQa(unittest.TestCase):
    def test_log_parser_clean_and_error(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "player.log"
            p.write_text("\n".join([f"Info line {i}" for i in range(15)]), encoding="utf-8")
            self.assertTrue(sqa.parse_player_log(p)["passed"])

            p.write_text("\n".join([f"Info {i}" for i in range(12)] + ["NullReferenceException: boom"]), encoding="utf-8")
            rep = sqa.parse_player_log(p)
            self.assertFalse(rep["passed"])
            self.assertEqual(rep["error_count"], 1)

    def test_png_analyzer_detects_black_magenta_and_valid(self):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            # Black image -> FAIL
            _save_png(tdp / "black.png", np.zeros((360, 640, 3), dtype=np.uint8))
            self.assertFalse(sqa.analyze_png(tdp / "black.png")["passed"])

            # Magenta image -> FAIL
            mag = np.zeros((360, 640, 3), dtype=np.uint8)
            mag[:, :, 0] = 250
            mag[:, :, 2] = 250
            _save_png(tdp / "magenta.png", mag)
            self.assertFalse(sqa.analyze_png(tdp / "magenta.png")["passed"])

            # Valid textured gradient -> PASS
            yy, xx = np.mgrid[0:360, 0:640]
            grad = np.stack([(xx % 200) + 30, (yy % 180) + 40, ((xx + yy) % 150) + 50], axis=-1)
            _save_png(tdp / "ok.png", grad)
            rep = sqa.analyze_png(tdp / "ok.png")
            self.assertTrue(rep["passed"])
            self.assertEqual(rep["magenta_ratio"], 0.0)

    def test_validate_smoke_artifacts_full_pass_and_umbra_fail(self):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            (tdp / "player.log").write_text("\n".join([f"Line {i}" for i in range(20)]), encoding="utf-8")
            yy, xx = np.mgrid[0:360, 0:640]
            for idx, name in enumerate(sqa.EXPECTED_SHOTS):
                shift = idx * 25
                img = np.stack([((xx + shift) % 180) + 40, ((yy + shift) % 160) + 50, np.full((360, 640), 60 + idx * 15)], axis=-1)
                _save_png(tdp / name, img)

            smoke_json = {
                "passed": True,
                "graphicsDeviceType": "Direct3D11",
                "pipeline": {"urpActive": True, "invalidShaderRendererCount": 0},
                "umbra": {"cameraUseOcclusionCulling": True, "occlusionAreaCount": 1, "culledByUmbraCount": 42, "passed": True},
                "gates": [{"name": "Vehicle sliding gate root", "passed": True, "positionDeltaM": 4.18}],
                "seasons": {"initialSeason": "Winter", "summerApplied": True, "eveningApplied": True},
            }
            (tdp / "smoke-result.json").write_text(json.dumps(smoke_json), encoding="utf-8")
            val = sqa.validate_smoke_artifacts(tdp, exit_code=0)
            self.assertTrue(val["passed"], val["errors"])

            # Break Umbra -> FAIL
            smoke_json["umbra"]["cameraUseOcclusionCulling"] = False
            smoke_json["umbra"]["passed"] = False
            (tdp / "smoke-result.json").write_text(json.dumps(smoke_json), encoding="utf-8")
            val2 = sqa.validate_smoke_artifacts(tdp, exit_code=0)
            self.assertFalse(val2["passed"])

            # Restore Umbra and validate audio snow step guard (BUG-001)
            smoke_json["umbra"]["cameraUseOcclusionCulling"] = True
            smoke_json["umbra"]["passed"] = True
            smoke_json["seasons"]["snowClipCount"] = 6
            smoke_json["seasons"]["maxSnowPeak"] = 0.33
            smoke_json["seasons"]["footstepGainScale"] = 0.22
            (tdp / "smoke-result.json").write_text(json.dumps(smoke_json), encoding="utf-8")
            self.assertTrue(sqa.validate_smoke_artifacts(tdp, exit_code=0)["passed"])

            smoke_json["seasons"]["snowClipCount"] = 1
            smoke_json["seasons"]["maxSnowPeak"] = 0.90
            (tdp / "smoke-result.json").write_text(json.dumps(smoke_json), encoding="utf-8")
            self.assertFalse(sqa.validate_smoke_artifacts(tdp, exit_code=0)["passed"])

    def test_validate_smoke_artifacts_sprint21_atmosphere_gates(self):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            (tdp / "player.log").write_text("\n".join([f"Line {i}" for i in range(20)]), encoding="utf-8")
            yy, xx = np.mgrid[0:360, 0:640]
            for idx, name in enumerate(sqa.EXPECTED_SHOTS):
                shift = idx * 25
                img = np.stack([((xx + shift) % 180) + 40, ((yy + shift) % 160) + 50, np.full((360, 640), 60 + idx * 15)], axis=-1)
                _save_png(tdp / name, img)

            valid_atm = {
                "fpsGovernorPresent": True, "renderScale": 1.0, "smoothedFps": 38.5, "qualityTier": 0, "fogEnabled": True,
                "winterWeightWinter": 1.0, "winterWeightSummer": 0.0, "precipDomeActive": True,
                "postProcessVolumePresent": True, "mainCameraPostProcessing": True,
                "hasTonemapping": True, "hasLiftGammaGain": True, "vignetteIntensity": 0.20, "filmGrainIntensity": 0.12, "hasBloom": True,
                "spatialEmitterCount": 4, "spatialAudioClipCount": 4, "maxSpatialAudioPeak": 0.25,
                "boilerHumEmitterPresent": True, "steamParticleCount": 1, "spindriftParticlePresent": True,
                "windShaderActive": True, "wallWeatheringActive": True,
            }
            smoke_json = {
                "passed": True,
                "graphicsDeviceType": "Direct3D11",
                "pipeline": {"urpActive": True, "invalidShaderRendererCount": 0},
                "umbra": {"cameraUseOcclusionCulling": True, "occlusionAreaCount": 1, "culledByUmbraCount": 12, "passed": True},
                "gates": [{"name": "Vehicle sliding gate root", "passed": True, "positionDeltaM": 4.18}],
                "seasons": {"initialSeason": "Winter", "summerApplied": True, "eveningApplied": True, "snowClipCount": 6, "maxSnowPeak": 0.33, "footstepGainScale": 0.22},
                "atmosphere": dict(valid_atm),
            }
            (tdp / "smoke-result.json").write_text(json.dumps(smoke_json), encoding="utf-8")
            val = sqa.validate_smoke_artifacts(tdp, exit_code=0)
            self.assertTrue(val["passed"], val["errors"])

            # VIS-005 fail: renderScale out of bounds
            smoke_json["atmosphere"] = dict(valid_atm, renderScale=0.40)
            (tdp / "smoke-result.json").write_text(json.dumps(smoke_json), encoding="utf-8")
            self.assertFalse(sqa.validate_smoke_artifacts(tdp, exit_code=0)["passed"])

            # VIS-007 fail: missing Tonemapping
            smoke_json["atmosphere"] = dict(valid_atm, hasTonemapping=False)
            (tdp / "smoke-result.json").write_text(json.dumps(smoke_json), encoding="utf-8")
            self.assertFalse(sqa.validate_smoke_artifacts(tdp, exit_code=0)["passed"])

            # VIS-008 fail: missing steam & emitters
            smoke_json["atmosphere"] = dict(valid_atm, spatialEmitterCount=0, steamParticleCount=0)
            (tdp / "smoke-result.json").write_text(json.dumps(smoke_json), encoding="utf-8")
            self.assertFalse(sqa.validate_smoke_artifacts(tdp, exit_code=0)["passed"])


if __name__ == "__main__":
    unittest.main()
