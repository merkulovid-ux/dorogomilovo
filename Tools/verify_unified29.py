"""Verify the sole Windows player and its saved-scene QA evidence."""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageStat

d = Path("Evidence/Sprint29")
visual = d/"AllPlayer"
walk = d/"AllWalk"
exe = Path("Builds/Berezhki/Berezhki.exe")
level = exe.parent/"Berezhki_Data/level0"
scene = Path("Assets/Game/Scenes/Sprint29Benches.unity")
assert [f for f in Path("Builds").rglob("*.exe") if not f.name.startswith("UnityCrashHandler")] == [exe]
assert level.stat().st_mtime >= scene.stat().st_mtime
for path, marker in [(d/"Visual/benchesbuild.log","S29_ENTRY_BUILT"),
                     (visual/"player.log","S29_PLAYER_OK Sprint29Benches 24 Direct3D11"),
                     (walk/"player.log","WALK29_COMPLETE")]:
    text = path.read_text("utf8",errors="replace")
    assert marker in text and not any(token in text for token in ("Exception:","Shader error","error CS")), path
    if path.name=="player.log":
        assert path.stat().st_mtime >= level.stat().st_mtime
        assert int(path.with_name("exit.txt").read_text("utf-8-sig"))==0
frames = sorted(visual.glob("p_*.png"))
assert len(frames)==46 and {p.name for p in frames}==({p.name for p in (d/"unified").glob("p_*.png")} | {"p_Q07.png"} | {f"p_Q07_E{i:02}.png" for i in [1,2,3,4,6]})
for path in frames:
    with Image.open(path) as im:
        assert ImageStat.Stat(im.convert("L")).stddev[0]>2,path
legs=json.loads((walk/"result.json").read_text("utf-8-sig"))
assert len(legs)==2 and all(r["metres"]>=90.2 and r["drift"]<=.1 and not r["airborne"] and not r["side_hits"] for r in legs)
files = [scene,exe,level,walk/"walk.csv",visual/"views.json"] + frames
checksums = {p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
manifest = visual/"verified.json"
if manifest.exists():
    assert json.loads(manifest.read_text())==checksums, "Evidence drift"
else:
    manifest.write_text(json.dumps(checksums,indent=2))
print("Sprint29Benches | 46 views | 2 walks |",checksums[level.as_posix()])
