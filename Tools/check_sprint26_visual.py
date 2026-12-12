"""Validate Sprint 26 paired previews, without asserting photographic likeness."""
from pathlib import Path
import hashlib
import json
from PIL import Image
import numpy as np

root = Path("Evidence/Sprint26/Visual")
source = root / "preview.json"
scene = json.loads(source.read_text("utf8"))
assert len({v["name"] for v in scene["views"]}) == 16
assert {m["name"] for m in scene["meshes"] if m["name"].startswith("REF066")} == {
    "REF066" + k for k in "ABCDEFGH"
}
for obj in scene["meshes"]:
    vertices = np.asarray(obj["xyz"]).reshape(-1, 3)
    assert np.isfinite(vertices).all()
    for part in obj["parts"]:
        idx = np.array(part["tri"]).reshape(-1, 3)
        assert idx.min() >= 0 and idx.max() < len(vertices)
        if obj["name"].startswith("REF066"):
            edges = np.vstack((idx[:, [0,1]], idx[:, [1,2]], idx[:, [2,0]]))
            _, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
            assert np.all(counts == 2), obj["name"]
files = [root / "District26.blend", source, root / "unity5.log", root / "blender.log",
         Path("Tools/build_sprint26_visual.py"), Path("Assets/Game/Editor/UnifiedDistrictV41Build.cs")]
assert "S26_PREVIEW_OK 16" in files[2].read_text("utf8",errors="replace")
assert "Blender quit" in files[3].read_text("utf8",errors="replace")
seen = set()
for key in [p + v["name"] for v in scene["views"] for p in ("u_", "b_")] + [
        "u_dark", "u_evening", "u_road_dark", "u_road_evening"]:
    f = root / (key + ".png")
    assert f.stat().st_mtime >= source.stat().st_mtime, key
    with Image.open(f) as im:
        assert im.size == (900,720) and np.asarray(im.convert("L")).std() > 3, key
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    assert h not in seen, key
    seen.add(h)
    files.append(f)
for prefix in ["u_", "u_road_"]:
    off, on = [np.asarray(Image.open(root / (prefix+k+".png")).convert("L"),float)
               for k in ("dark","evening")]
    print(prefix, "bottom 20% mean delta",round((on-off)[576:].mean(),2))
    assert (on-off)[576:].mean() > 0
(root / "manifest.sha256").write_text("".join(
    hashlib.sha256(f.read_bytes()).hexdigest()+"  "+f.as_posix()+"\n" for f in files),encoding="utf8")
print("PASS",len(seen),"views",len(files),"hashes")
