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
    (root / "checks.json").write_text(json.dumps(dict(errors=errors, views=report), indent=2))
    print("Capture integrity errors:", len(errors), errors[:3])
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(inspect(Path(sys.argv[1])))
