"""Measure paired 128 px crops of Courtyard 01 on both legs of a Unity walk."""
import csv
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(sys.argv[1])
log = (root / "player.log").read_text(encoding="utf-8", errors="replace")
levels = int(re.search(r"LIGHT026 .*levels=(\d+)", log)[1])
frames = list(csv.DictReader((root / "route.csv").open()))
mid = len(frames)//2
if "LIGHT026_COMPLETE" not in log or len(frames) not in (281,293):
    sys.exit("Incomplete capture")
changes, failed = [], []
with (root / "metrics.csv").open("w", newline="") as out:
    table = csv.writer(out)
    table.writerow(["frame", "horizontal_m", "lod", "peak_luma", "peak_delta", "pixels_delta_gt_5"])
    for n, frame in enumerate(frames):
        if int(frame["frame"]) != n or float(frame["distance"]) != 74 - (mid - abs(n-mid))*.5:
            sys.exit("Invalid route")
        def luminance(j):
            with Image.open(root / f"{n:03}-{j}.png") as im:
                return np.asarray(im.convert("RGB")) @ [.2126, .7152, .0722]
        on = luminance(0)
        if frame["lod"] == "probe":
            deltas = [on - luminance(j+1) for j in range(levels)]
            visible = [j for j, d in enumerate(deltas) if (d > 25).sum() >= 3]
            frame["lod"] = str(visible[0]) if len(visible)==1 else ""
            diff = max(deltas, key=lambda d: (d > 25).sum())
        else:
            diff = on - luminance(1)
        if n and frame["lod"] != frames[n-1]["lod"]:
            changes.append(n)
        mask = diff > 5
        table.writerow([n, frame["distance"], frame["lod"], round(on.max(),2),
                        round(diff.max(),2), int(mask.sum())])
        if not frame["lod"] or not mask.any():
            failed.append(n)
samples = sorted({0, mid, 2*mid} | {k for n in changes for k in (n-1,n,n+1) if k<len(frames)})
print("transitions", [(n, frames[n]["distance"], frames[n]["lod"]) for n in changes][:20])
print("missing",len(failed),failed[:10])
sheet = Image.new("RGB",(128*min(6,len(samples)),128*((len(samples)+5)//6)))
for j,n in enumerate(samples):
    sheet.paste(Image.open(root / f"{n:03}-0.png"), (128*(j%6),128*(j//6)))
sheet.save(root / "transitions.png")
for leg in (frames[:mid+1],frames[mid:]):
    if {str(i) for i in range(levels)} - {x["lod"] for x in leg}:
        sys.exit("Incomplete LOD coverage")
    sequence = [int(x["lod"]) for x in leg if x["lod"].isdigit()]
    if sequence != sorted(sequence, reverse=leg[0]["frame"] == "0"):
        sys.exit("Unexpected level reversal")
if failed:
    sys.exit("Missing lamp contribution or visibility")
