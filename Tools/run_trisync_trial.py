"""Run the reviewed manual-update smoke in isolated Blender/Unity processes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

from plugin_benchmark_guard import check, run

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "trial", "unity", "blender", "addon-parent", "fixture", "receipt", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--port", type=int, default=19765)
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists():
        raise ValueError("Use a fresh evidence directory")
    gate = check(args.receipt, args.baseline, args.unity)
    if not gate["plugin_start_allowed"]:
        raise RuntimeError(json.dumps(gate))
    source_hash = hashlib.sha256(args.fixture.read_bytes()).hexdigest()
    out.mkdir(parents=True)
    blender = None
    started = time.monotonic()
    result = {"status": "running", "source_sha256_before": source_hash, "port": args.port}
    try:
        with (out / "blender.log").open("w", encoding="utf-8") as log:
            command = [str(args.blender), "--background", "--factory-startup", "--python-exit-code", "1",
                       "--python", str(ROOT / "Tools/trisync_blender_smoke.py"), "--",
                       "--addon-parent", str(args.addon_parent.resolve()), "--fixture", str(args.fixture.resolve()),
                       "--out", str(out), "--port", str(args.port), "--timeout", "600"]
            blender = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                       creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            result["blender_pid"] = blender.pid
            while not (out / "blender-listening.json").is_file():
                if blender.poll() is not None or time.monotonic() - started > 90:
                    raise RuntimeError("Blender listener not ready; inspect blender.log")
                time.sleep(.2)

            def launch_unity(command, **kwargs):
                env = kwargs["env"]
                env["EXPORT060_TRISYNC_OUT"] = str(out)
                env["EXPORT060_TRISYNC_PORT"] = str(args.port)
                return subprocess.run(command, **kwargs, timeout=600,
                                      creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)

            result["unity_process"] = run(args.receipt, args.baseline, args.unity, args.trial,
                                          out / "unity.log", launcher=launch_unity)
            result["blender_exit"] = blender.wait(timeout=60)
            unity_result = json.loads((out / "unity-result.json").read_text(encoding="utf-8-sig"))
            result["status"] = unity_result["status"]
            if result["status"] == "technical_smoke_partial" and result["blender_exit"] == 0:
                result["evaluation"] = "completed; candidate rejected by production criteria"
                raise SystemExit(2)
            if result["status"] != "technical_smoke_pass" or result["blender_exit"] != 0:
                raise RuntimeError("Trial failed or partial; inspect both result files")
    except Exception as exc:
        result.update(status="failed", error=str(exc))
        raise
    finally:
        if blender and blender.poll() is None:
            blender.terminate()
            blender.wait(timeout=15)
        result["source_sha256_after"] = hashlib.sha256(args.fixture.read_bytes()).hexdigest()
        result["source_preserved"] = result["source_sha256_after"] == source_hash
        result["elapsed_seconds"] = time.monotonic() - started
        (out / "orchestration.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
