"""Add a provisional D1 opening from the existing D2 module."""
import json

import bmesh
import bpy
from mathutils import Vector

from build_sprint4_stagger_study import ROOT, WALL, boolean, mesh_state, read, sha, wall_hit

OUT = ROOT / "Evidence/Sprint4D1Study20261123"
POSITION = (10.2, -13, 8)
FOCUS = (8.25, 0, 8.5)


def render(name):
    scene = bpy.context.scene
    scene.camera.location = POSITION
    scene.camera.rotation_euler = (Vector(FOCUS) - scene.camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera.data.lens = 45
    scene.render.resolution_x = 970
    scene.render.resolution_y = 850
    scene.render.resolution_percentage = 100
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = 24
    path = OUT / (name + ".png")
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    return {"path": path.name, "sha256": sha(path)}


def main():
    prior = read("Evidence/Sprint4C4Sash20261118/receipt.json")
    source = ROOT / prior["model"]
    target = source.with_name("House4Entry5RearSprint4D1StudyV25.blend")
    assert not target.exists() and not OUT.exists() and sha(source) == prior["sha256"]
    refs = prior["source_views"]
    assert all(sha(ROOT / ref["path"]) == ref["sha256"] for ref in refs)
    inference = ROOT / "Evidence/Sprint4D1Prediction20261123/ANALYSIS.md"
    inference_sha = sha(inference)
    layout = read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    moves = read("Evidence/Sprint4StaggerCandidate20261118/receipt.json")["moves"]
    aligned = read("Evidence/Sprint4AlignedWindows20261118/receipt.json")["relocated_ordinary_windows"]
    d_windows = read("Evidence/Sprint4ApartmentTriads20261118/receipt.json")["new_openings"]
    previous = {cell["id"]: cell for cell in layout + moves + aligned + d_windows}
    assert len(previous) == prior["open_aperture_centres"]
    template = previous["D-ordinary-02"]
    d1 = dict(template, id="D-ordinary-01-study", z=previous["B-visibleband01"]["z"])
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene = bpy.context.scene
    before = mesh_state()
    wall = scene.objects[WALL]
    assert wall_hit(wall, d1)
    boolean(wall, d1, "DIFFERENCE")
    added = set()
    parts = [obj for obj in scene.objects if obj.type == "MESH" and obj.name.startswith(template["id"] + " ")]
    assert len(parts) == 8
    for part in parts:
        clone = part.copy()
        part.users_collection[0].objects.link(clone)
        clone.name = part.name.replace(template["id"], d1["id"], 1)
        clone.location.z += d1["z"] - template["z"]
        added.add(clone.name)
    OUT.mkdir()
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after = mesh_state()
    assert after.keys() - before.keys() == added and not before.keys() - after.keys()
    assert {name for name in before if before[name] != after[name]} == {WALL}
    wall = bpy.data.objects[WALL]
    assert all(not wall_hit(wall, cell) for cell in [*previous.values(), d1])
    bm = bmesh.new()
    try:
        bm.from_mesh(wall.data)
        assert all(edge.is_manifold for edge in bm.edges)
        assert all(face.calc_area() > 1e-10 for face in bm.faces)
    finally:
        bm.free()
    after_render = render("V25-after")
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before_render = render("V23-before")
    assert sha(source) == prior["sha256"]
    receipt = {"task": "H4-003A", "model": str(target.relative_to(ROOT)), "sha256": sha(target),
               "baseline": prior["model"], "baseline_sha256": prior["sha256"],
               "source_views": refs, "estimate_sha256": inference_sha, "opening": d1,
               "model_prior": "D2 width/height/x and B1 centre level. Not a metric fit.",
               "added_objects": sorted(added), "verified_aperture_centres": len(previous) + 1,
               "camera": {"position": POSITION, "focus": FOCUS, "lens_mm": 45},
               "renders": [before_render, after_render]}
    (OUT / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print("D1_STUDY_VERIFIED", len(added), len(previous) + 1, flush=True)


if __name__ == "__main__":
    main()
