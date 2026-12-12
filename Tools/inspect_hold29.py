"""Compare stationary endpoints of a -drive28 -hold29 capture."""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(sys.argv[1])
log = (root / "player.log").read_text(encoding="utf-8", errors="replace")
poses = dict(re.findall(r"LIGHT026_END (-?\d+) (.+)", log))
if "LIGHT026_COMPLETE" not in log or "drive=True" not in log:
    raise SystemExit("Incomplete axial route")
levels = int(re.search(r"LIGHT026 .*levels=(\d+)", log)[1])
results = []
for frame in [*range(-8, 1), *range(292, 301)]:
    images = []
    for index in range(levels + 1):
        with Image.open(root / f"{frame:03d}-{index}.png" if frame >= 0 else
                        root / f"-{abs(frame):03d}-{index}.png") as im:
            images.append(np.asarray(im.convert("RGB")) @ [.2126, .7152, .0722])
    counts = [int(((images[0] - img) > 5).sum()) for img in images[1:]]
    results.append(dict(frame=frame, pose=poses[str(frame)], counts=counts,
                        peak=float(images[0].max())))
print(json.dumps(results, indent=2))
sys.exit(int(len({r['pose'] for r in results}) != 1 or
             any(not max(r['counts']) for r in results)))
