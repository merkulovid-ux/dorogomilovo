"""Model the short upper crossbar visible in the left light of C4."""
import json
from mathutils import Vector
import bpy

from build_sprint4_stagger_study import ROOT, WALL, mesh_state, read, sha, wall_hit
from build_sprint4_frame_study import add_rail, select_members
from fix_sprint4_frame_corners import x_limits, verify

OUT = ROOT / "Evidence/Sprint4C4Sash20261118"
WINDOW = "C-visibleband04"
POSITION = (8.4, -5.5, 17.0)
FOCUS = (8.4, 0, 17.0)
LENS = 58


def render(label):
    scene = bpy.context.scene
    scene.camera.location = POSITION
    scene.camera.rotation_euler = (Vector(FOCUS) - scene.camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera.data.lens = LENS
    scene.render.resolution_x = 860
    scene.render.resolution_y = 710
    scene.render.resolution_percentage = 100
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = 24
    path = OUT / (label + ".png")
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    return {"path": path.name, "sha256": sha(path)}


def main():
    prior = read("Evidence/Sprint4RightWindowDetails20261118/receipt.json")
    pair_report = read("Evidence/Sprint4FloorPairs20261118/report.json")
    source = ROOT / prior["model"]
    target = source.with_name("House4Entry5RearSprint4C4SashV23.blend")
    assert not target.exists() and not OUT.exists() and sha(source) == prior["sha256"]
    views = pair_report["views"]
    for view in views:
        assert sha(ROOT / view["path"]) == view["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before = mesh_state()
    layout = read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    shifts = read("Evidence/Sprint4StaggerCandidate20261118/receipt.json")["moves"]
    aligned = read("Evidence/Sprint4AlignedWindows20261118/receipt.json")["relocated_ordinary_windows"]
    added = read("Evidence/Sprint4ApartmentTriads20261118/receipt.json")["new_openings"]
    cells = {cell["id"]: cell for cell in layout + shifts + aligned + added}
    cell = cells[WINDOW]
    left_jamb, _ = select_members(WINDOW, "jamb")
    divider, = select_members(WINDOW, "mullion")
    template = select_members(WINDOW, "head sill")[0]
    left = x_limits(left_jamb)[1]
    right = x_limits(divider)[0]
    assert left < right
    OUT.mkdir()
    before_render = render("V22-before")
    rail = add_rail(template, WINDOW + " upper left sash crossbar",
                    (left + right) / 2, cell["z"] + .21 * cell["h"], right - left)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after = mesh_state()
    assert set(after) - set(before) == {rail}
    assert all(after[name] == state for name, state in before.items())
    verify(bpy.data.objects, {rail: (left, right)})
    assert len(cells) == prior["aperture_centres"]
    assert all(not wall_hit(bpy.data.objects[WALL], opening) for opening in cells.values())
    assert sha(source) == prior["sha256"]
    result = {
        "task": "H4-003A",
        "baseline": prior["model"],
        "baseline_sha256": prior["sha256"],
        "model": str(target.relative_to(ROOT)),
        "sha256": sha(target),
        "source_views": [{"path": v["path"], "sha256": v["sha256"]} for v in views],
        "new_mesh": rail,
        "interval_model_m": [left, right],
        "height_fraction_above_centre": .21,
        "open_aperture_centres": len(cells),
        "camera": {"position": POSITION, "focus": FOCUS, "lens_mm": LENS},
        "renders": [before_render, render("V23-after")],
        "limits": "C4 short left crossbar visible in 06, finer split unresolved in 12. Model height is approximate."
    }
    (OUT / "receipt.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("C4_CROSSBAR_VERIFIED", rail, len(cells), flush=True)


if __name__ == "__main__":
    main()
