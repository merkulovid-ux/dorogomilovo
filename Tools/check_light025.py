"""Verify DX11 capture integrity, not visual acceptance. Run against a single route directory."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image


def inspect(root):
    log = (root / "player.log").read_text(encoding="utf-8", errors="replace")
    errors = []
    if "LIGHT025_MATERIAL_CHECK ok=True slots=3" not in log:
        errors.append("missing three restored glass slots")
    if "Direct3D 11" not in log or "Exception:" in log:
        errors.append("check Player log")
    report = {}
    seen = set()
    for label in ("approach", "canopy", "control", "near", "far"):
        frames = []
        hashes = []
        for step in range(3):
            path = root / f"{step}-{label}.png"
            with Image.open(path) as image:
                data = np.asarray(image.convert("RGB"), dtype=np.float32)
            if data.shape != (720, 1280, 3) or data.std() < 1:
                errors.append(f"{path.name} empty or wrong resolution")
            frames.append(data)
            hashes.append(hashlib.sha256(path.read_bytes()).hexdigest())
        if hashes[0] in seen:
            errors.append(f"{label} duplicate view")
        seen.add(hashes[0])
        night, restored = [float(np.abs(frame - frames[0]).mean()) for frame in frames[1:]]
        if night < 1 or restored >= night:
            errors.append(f"{label} day/evening/day not distinguished")
        report[label] = dict(sha256=hashes, evening_delta=night, return_delta=restored)
    if "--pool" in sys.argv:
        for label in ("approach", "control"):
            pair = root / f"without-pool-{label}.png"
            if not pair.is_file():
                errors.append(f"{label} missing reference")
                continue
            with Image.open(pair) as off, Image.open(root / f"1-{label}.png") as on:
                if off.size != (1280, 720) or on.size != off.size:
                    errors.append(f"{label} recalibrate camera ROI")
                    continue
                a, b = [np.asarray(im.convert("RGB"), dtype=np.float32) for im in (on, off)]
            if b.std() < 1:
                errors.append(f"{label} empty reference")
            delta = a[520:575, 550:730] - b[520:575, 550:730]
            mean = delta.mean(axis=(0, 1))
            report[label]["pool_rgb"] = mean.tolist()
            if label == "approach" and not (mean[0] > 2 and mean[0] > mean[1] > mean[2]):
                errors.append("missing warm threshold")
            if label == "control" and np.abs(delta).mean() > 0.5:
                errors.append("control changed")
    result = "pool-checks.json" if "--pool" in sys.argv else "checks.json"
    (root / result).write_text(json.dumps(dict(errors=errors, views=report), indent=2))
    print("Capture integrity errors:", len(errors), errors[:3])
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(inspect(Path(sys.argv[1])))
