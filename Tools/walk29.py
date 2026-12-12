"""Validate actual controller motion. Warm pixel gaps are review flags, not inferred defects."""
import csv
import json
import sys
from pathlib import Path
from PIL import Image, ImageStat

root = Path(sys.argv[1])
log = (root / "player.log").read_text(encoding="utf-8", errors="replace")
if "WALK29_COMPLETE" not in log or any(x in log for x in ("ReadPixels was called", "Exception:", "LIGHT029_FORCE")):
    raise SystemExit("Invalid capture")
rows = list(csv.DictReader((root / "walk.csv").open()))
summary = []
sheet = Image.new("RGB", (960, 720))
for leg in range(2):
    run = [r for r in rows if int(r["leg"]) == leg]
    assert len(run) % 5 == 0
    for i, row in enumerate(run):
        assert int(row["frame"]) == i // 5 and int(row["lamp"]) == 1 + i % 5
    feet = run[50::5]
    shots = sorted(root.glob(f"walk{leg}_*.jpg"))
    for j in range(6):
        shot = shots[round((len(shots)-1)*j/5)]
        with Image.open(shot) as im:
            assert ImageStat.Stat(im.convert("L")).stddev[0] > 4
            sheet.paste(im.resize((320,180)),(320*(j%3),180*(2*leg+j//3)))
    gaps = {}
    for pole in range(1,6):
        visible = [r for r in run if int(r['lamp']) == pole and int(r['peak']) >= 0]
        weak = [int(r['frame']) for r in visible if int(r['peak']) < 22]
        gaps[pole] = [len(visible), len(weak), weak[:4]]
    summary.append(dict(leg=leg, metres=float(feet[-1]['progress']),
                        drift=max(abs(float(r['lateral'])) for r in feet),
                        airborne=sum(r['grounded']!='True' for r in feet),
                        side_hits=sum(bool(int(r['flags'])&1) for r in feet),
                        frames=len(run)//5, warm_proxy=gaps))
sheet.save(root/'sheet.jpg',quality=93)
print(json.dumps(summary,indent=2))
if any(r['metres']<90.2 or r['drift']>.1 or r['airborne'] or r['side_hits'] for r in summary):
    raise SystemExit("Walk interrupted")
