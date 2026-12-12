"""Diagnose lamp visibility in a held view, independent of the 293-frame route gate."""
import json
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
log = (root / "player.log").read_text(encoding="utf-8", errors="replace")
samples = json.loads((root.parent / (root.name + ".json")).read_text(encoding="utf-8-sig"))
trace = {int(i): (float(s.replace(",", ".")), h, m)
         for i, s, h, m in re.findall(r"TRACE29 (-?\d+) scale=([\d.,]+) hits=(.*?) vp=(.*)", log)}
assert "LIGHT026_COMPLETE" in log and "LIGHT029_FORCE" not in log
assert [r['frame'] for r in samples] == list(range(-8, 1)) + list(range(292, 301))
for sample in samples:
    i = sample["frame"]
    scale, hits, matrix = trace[i]
    print(i, scale, hits or "clear", matrix == trace[0][2], sample["counts"])
    assert matrix == trace[0][2] and not hits
    assert scale == (1 if i<=0 or i in (293,294,299,300) else .92 if i in (295,296) else .85)
    assert sample['counts'][:2] == [0,0]
    if "--baseline" in sys.argv:
        assert (sample["counts"][2] == 0) == (scale == .85)
    else:
        assert sample["counts"][2] >= 3
