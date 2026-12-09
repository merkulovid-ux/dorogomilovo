"""Sprint 19 (S19-04 QA-005): Automated post-build DX11 runtime smoke runner & validator for Berezhki.exe.

Launches Builds/DistrictUnifiedV41/Berezhki.exe with:
  -qa-smoke -qa-smoke-dir=<abs> -force-d3d11 -popupwindow -screen-width 1280 -screen-height 720 -logFile <abs>/player.log

Validates:
1. Clean exit code == 0 within timeout (60s).
2. smoke-result.json: Direct3D11, URP active, 0 invalid shaders, all waypoints grounded & y > -0.5,
   F1 movement > 0.1m, Winter_Day -> Summer_Day -> Winter_Evening switches, all InteractiveGates moved,
   runtime Umbra Occlusion Culling active (culledByUmbraCount > 0).
3. player.log: 0 runtime exceptions, shader errors, crashes, or occlusion errors.
4. All 6 captured PNGs (Pillow + NumPy): non-black (mean_luma >= 8.0), non-flat (std_luma >= 2.0),
   no magenta shader fallback (magenta_ratio < 0.001), and real visual delta between
   Winter_Day / Summer_Day / Winter_Evening (> 3.0 mean abs diff).

Writes Evidence/SmokeQA/qa-smoke-receipt.json and prints SMOKE_QA_PASS / SMOKE_QA_FAIL.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from Tools import unity_environment as ue

LOG_ERROR_PATTERNS = [
    re.compile(r"\b\w*Exception:", re.IGNORECASE),
    re.compile(r"Shader error|ERROR:\s*Shader|InternalErrorShader|Unsupported shader", re.IGNORECASE),
    re.compile(r"Invalid AABB|Assertion failed|Crash!!!|d3d11:\s*failed", re.IGNORECASE),
    re.compile(r"Failed to load occlusion data|Occlusion culling data.*out of date", re.IGNORECASE),
]

EXPECTED_SHOTS = [
    "01-f1-winter-day.png",
    "02-f6-2a-rotunda.png",
    "03-f8-embankment.png",
    "04-f1-summer-day.png",
    "05-f1-winter-evening.png",
    "06-f2-gates-open.png",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def parse_player_log(log_path: Path) -> dict:
    if not log_path.is_file():
        return {"exists": False, "line_count": 0, "error_hits": ["player.log missing"], "passed": False}
    text = log_path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    hits = []
    for idx, line in enumerate(lines, 1):
        for pat in LOG_ERROR_PATTERNS:
            if pat.search(line):
                hits.append(f"L{idx}: {line[:200]}")
                break
    return {
        "exists": True,
        "line_count": len(lines),
        "error_hits": hits[:30],
        "error_count": len(hits),
        "passed": len(lines) > 10 and len(hits) == 0,
    }


def analyze_png(png_path: Path) -> dict:
    if not png_path.is_file() or png_path.stat().st_size <= 1024:
        return {"file": png_path.name, "exists": False, "passed": False, "reason": "missing_or_tiny"}
    with Image.open(png_path) as im:
        rgb = np.asarray(im.convert("RGB"), dtype=np.float32)
    h, w, _ = rgb.shape
    luma = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    mean_luma = float(luma.mean())
    std_luma = float(luma.std())
    magenta_mask = (rgb[:, :, 0] > 220.0) & (rgb[:, :, 1] < 30.0) & (rgb[:, :, 2] > 220.0)
    magenta_ratio = float(magenta_mask.mean())
    ok = (w >= 640 and h >= 360 and mean_luma >= 8.0 and std_luma >= 2.0 and magenta_ratio < 0.001)
    return {
        "file": png_path.name,
        "exists": True,
        "width": int(w),
        "height": int(h),
        "size_bytes": int(png_path.stat().st_size),
        "mean_luma": round(mean_luma, 3),
        "std_luma": round(std_luma, 3),
        "magenta_ratio": round(magenta_ratio, 6),
        "passed": ok,
    }


def mean_abs_diff(p1: Path, p2: Path) -> float:
    with Image.open(p1) as im1, Image.open(p2) as im2:
        a1 = np.asarray(im1.convert("RGB"), dtype=np.float32)
        a2 = np.asarray(im2.convert("RGB"), dtype=np.float32)
    if a1.shape != a2.shape:
        return 0.0
    return float(np.abs(a1 - a2).mean())


def validate_smoke_artifacts(smoke_dir: Path, exit_code: int) -> dict:
    errors = []
    if exit_code != 0:
        errors.append(f"exit_code={exit_code}")

    log_rep = parse_player_log(smoke_dir / "player.log")
    if not log_rep["passed"]:
        errors.append(f"player_log_errors={log_rep.get('error_count', 'missing')}")

    res_path = smoke_dir / "smoke-result.json"
    smoke_json = None
    if not res_path.is_file():
        errors.append("smoke-result.json missing")
    else:
        smoke_json = json.loads(res_path.read_text(encoding="utf-8"))
        if not smoke_json.get("passed"):
            errors.append("smoke_json.passed=false")
        if smoke_json.get("graphicsDeviceType") != "Direct3D11":
            errors.append(f"graphics={smoke_json.get('graphicsDeviceType')}")
        pipe = smoke_json.get("pipeline", {})
        if not pipe.get("urpActive") or pipe.get("invalidShaderRendererCount", 1) != 0:
            errors.append(f"pipeline_invalid={pipe}")
        umbra = smoke_json.get("umbra", {})
        if not (umbra.get("cameraUseOcclusionCulling") and umbra.get("occlusionAreaCount", 0) >= 1 and umbra.get("passed")):
            errors.append(f"umbra_failed={umbra}")
        # Cross-check baked Umbra PVS asset size from import-result.txt when present in repo
        imp_res = REPO / "Evidence" / "UnityUnifiedV41" / "import-result.txt"
        if imp_res.is_file():
            m_u = re.search(r"umbra_data_size=(\d+)", imp_res.read_text(encoding="utf-8", errors="replace"))
            if not m_u or int(m_u.group(1)) <= 0:
                errors.append("umbra_baked_data_size_missing_or_zero")
        gates = smoke_json.get("gates", [])
        if len(gates) < 1 or not all(g.get("passed") for g in gates):
            errors.append(f"gates_failed={gates}")
        seasons = smoke_json.get("seasons", {})
        if not (seasons.get("initialSeason") == "Winter" and seasons.get("summerApplied") and seasons.get("eveningApplied")):
            errors.append(f"seasons_failed={seasons}")
        if "snowClipCount" in seasons:
            if int(seasons.get("snowClipCount", 0)) < 6 or float(seasons.get("maxSnowPeak", 1.0)) > 0.45 or float(seasons.get("footstepGainScale", 1.0)) > 0.30:
                errors.append(f"audio_snow_steps_failed={seasons}")
        if "atmosphere" in smoke_json and isinstance(smoke_json["atmosphere"], dict):
            atm = smoke_json["atmosphere"]
            if not (atm.get("fpsGovernorPresent") and 0.75 <= float(atm.get("renderScale", 0.0)) <= 1.0 and atm.get("fogEnabled") and float(atm.get("winterWeightWinter", 0.0)) >= 0.99 and float(atm.get("winterWeightSummer", 1.0)) <= 0.01 and atm.get("precipDomeActive")):
                errors.append(f"vis005_atmosphere_failed={atm}")
            if not (atm.get("postProcessVolumePresent") and atm.get("mainCameraPostProcessing") and atm.get("hasTonemapping") and 0.10 <= float(atm.get("vignetteIntensity", 0.0)) <= 0.30 and 0.05 <= float(atm.get("filmGrainIntensity", 0.0)) <= 0.25 and atm.get("hasBloom")):
                errors.append(f"vis007_35mm_look_failed={atm}")
            if not (int(atm.get("spatialEmitterCount", 0)) >= 2 and atm.get("boilerHumEmitterPresent") and int(atm.get("steamParticleCount", 0)) >= 1 and atm.get("spindriftParticlePresent") and atm.get("windShaderActive") and float(atm.get("maxSpatialAudioPeak", 1.0)) <= 0.30):
                errors.append(f"vis008_micro_motion_audio_failed={atm}")
            if "smoothedFps" in atm:
                if float(atm.get("smoothedFps", 0.0)) <= 0.0 or not (0 <= int(atm.get("qualityTier", -1)) <= 3):
                    errors.append(f"vis009_fps_governor_telemetry_failed={atm}")
            if "hasLiftGammaGain" in atm and not atm.get("hasLiftGammaGain"):
                errors.append("vis009_lift_gamma_gain_missing")
            if "wallWeatheringActive" in atm and not atm.get("wallWeatheringActive"):
                errors.append("vis006_wall_weathering_inactive")

    png_reports = []
    for name in EXPECTED_SHOTS:
        pr = analyze_png(smoke_dir / name)
        png_reports.append(pr)
        if not pr["passed"]:
            errors.append(f"png_failed:{name}")

    season_diffs = {}
    p_win = smoke_dir / "01-f1-winter-day.png"
    p_sum = smoke_dir / "04-f1-summer-day.png"
    p_eve = smoke_dir / "05-f1-winter-evening.png"
    if p_win.is_file() and p_sum.is_file() and p_eve.is_file():
        d_ws = round(mean_abs_diff(p_win, p_sum), 3)
        d_we = round(mean_abs_diff(p_win, p_eve), 3)
        season_diffs = {"winter_vs_summer": d_ws, "winter_vs_evening": d_we}
        if d_ws <= 3.0 or d_we <= 3.0:
            errors.append(f"season_diff_too_small={season_diffs}")
    else:
        errors.append("season_diff_missing_pngs")

    return {
        "passed": len(errors) == 0,
        "errors": errors,
        "player_log": log_rep,
        "smoke_result": smoke_json,
        "pngs": png_reports,
        "season_diffs": season_diffs,
    }


def check_no_running_berezhki() -> None:
    if os.name != "nt":
        return
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Berezhki.exe"], capture_output=True, text=True)
    if "Berezhki.exe" in (r.stdout or ""):
        raise RuntimeError("Berezhki.exe is already running; close it before smoke QA!")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--exe", default=str(REPO / "Builds" / "DistrictUnifiedV41" / "Berezhki.exe"))
    parser.add_argument("--out-dir", default=str(REPO / "Evidence" / "SmokeQA"))
    parser.add_argument("--timeout", type=int, default=60)
    args = parser.parse_args()

    exe_path = Path(args.exe).resolve()
    smoke_dir = Path(args.out_dir).resolve()
    if not exe_path.is_file():
        print(f"SMOKE_QA_FAIL exe_missing={exe_path}", flush=True)
        return 1

    check_no_running_berezhki()
    smoke_dir.mkdir(parents=True, exist_ok=True)
    # Clean stale artifacts so previous runs can never produce false PASS
    for old in list(smoke_dir.glob("*.png")) + [smoke_dir / "player.log", smoke_dir / "smoke-result.json", smoke_dir / "qa-smoke-receipt.json"]:
        if old.is_file():
            old.unlink()

    exe_sha = sha256_file(exe_path)
    cmd = [
        str(exe_path),
        "-qa-smoke",
        f"-qa-smoke-dir={smoke_dir}",
        "-force-d3d11",
        "-popupwindow",
        "-screen-width", "1280",
        "-screen-height", "720",
        "-logFile", str(smoke_dir / "player.log"),
    ]

    t0 = time.time()
    timed_out = False
    exit_code = -1
    proc = subprocess.Popen(cmd, cwd=str(REPO), env=ue.child_environment())
    try:
        exit_code = proc.wait(timeout=args.timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
        else:
            proc.kill()
        exit_code = 124
    dur = round(time.time() - t0, 2)

    val = validate_smoke_artifacts(smoke_dir, exit_code)
    if timed_out:
        val["passed"] = False
        val["errors"].insert(0, f"timeout>{args.timeout}s")

    receipt = {
        "schema_version": 1,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "exe_path": str(exe_path),
        "exe_sha256": exe_sha,
        "exe_bytes": exe_path.stat().st_size,
        "exit_code": exit_code,
        "duration_s": dur,
        "timed_out": timed_out,
        "technical_verification": "PASS" if val["passed"] else "FAIL",
        "human_acceptance": "pending",
        **val,
    }
    (smoke_dir / "qa-smoke-receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if val["passed"]:
        umbra = val["smoke_result"]["umbra"]
        print(
            f"SMOKE_QA_PASS exit=0 dur={dur}s shots={len(val['pngs'])}/6 "
            f"umbra_culled={umbra['culledByUmbraCount']} gates={len(val['smoke_result']['gates'])} "
            f"diffs={val['season_diffs']}",
            flush=True,
        )
        return 0
    print(f"SMOKE_QA_FAIL errors={val['errors']}", flush=True)
    return 1


if __name__ == "__main__":
    sys.exit(main())
