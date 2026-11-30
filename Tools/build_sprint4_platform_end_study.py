"""Compare the visible left ends of the upper walkways with photo 06."""
import json

import bpy
from mathutils import Matrix, Vector

from build_sprint4_stagger_study import ROOT, mesh_state, read, sha
from fix_sprint4_frame_corners import x_limits, verify

OUT = ROOT / "Evidence/Sprint4PlatformEndStudy20261118"
LONG = ("Upper walkway edge beam", "Upper walkway continuous rail")
SHORT = ("Upper walkway open tread", "Upper walkway guard post", "Upper walkway support brace")
POSITION = (8.3, -11.3, 25.5)
FOCUS = (9.0, 0.0, 25.8)
LENS = 54


def render(label):
    scene = bpy.context.scene
    scene.camera.location = POSITION
    scene.camera.rotation_euler = (Vector(FOCUS) - scene.camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera.data.lens = LENS
    scene.render.resolution_x = 950
    scene.render.resolution_y = 780
    scene.render.resolution_percentage = 100
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = 24
    path = OUT / (label + ".png")
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    return {"path": path.name, "sha256": sha(path)}


def main():
    prior = read("Evidence/Sprint4C4Sash20261118/receipt.json")
    observations = read("Evidence/Sprint4PlatformEnds20261118/observations.json")
    source = ROOT / prior["model"]
    target = source.with_name("House4Entry5RearSprint4PlatformEndsV24.blend")
    assert sha(source) == prior["sha256"] == observations["model"]["sha256"]
    assert not target.exists() and not OUT.exists()
    for view in observations["views"]:
        assert sha(ROOT / view["path"]) == view["sha256"]
    layout = read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    left_jamb = {c["x"] - c["w"] / 2 for c in layout if c["id"].startswith("D-walkway-access-")}
    jamb_x, = left_jamb
    # Align the visible end approximately to the existing third-opening reveal.
    end_x = jamb_x - .22
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before = mesh_state()
    scene = bpy.context.scene
    spans = [o for o in scene.objects if o.name.startswith(LONG)]
    assert len(spans) == 8
    trimmed = {}
    for obj in spans:
        start, right = x_limits(obj)
        assert start < end_x < right
        factor = (right - end_x) / (right - start)
        transform = Matrix.Diagonal((factor, 1, 1, 1))
        transform[0][3] = right * (1 - factor)
        obj.matrix_world = transform @ obj.matrix_world
        trimmed[obj.name] = [end_x, right]
    short = [o for o in scene.objects if o.name.startswith(SHORT)]
    removed = {o.name for o in short if x_limits(o)[0] < end_x}
    assert len(removed) > 0
    replacement_posts = []
    for level in (24.48, 27.73):
        post = min((o for o in short if o.name.startswith(SHORT[1]) and level < o.location.z < level+1),
                   key=lambda o: o.location.x)
        corner = post.copy()
        post.users_collection[0].objects.link(corner)
        corner.name = f"Visible left end post {level:.2f} — candidate"
        corner.location.x += end_x - x_limits(post)[0]
        replacement_posts.append(corner.name)
    for name in removed:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    bpy.context.view_layer.update()
    OUT.mkdir()
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after = mesh_state()
    assert set(before) - set(after) == removed
    assert set(after) - set(before) == set(replacement_posts)
    assert {n for n in before.keys() & after.keys() if before[n] != after[n]} == set(trimmed)
    verify(bpy.data.objects, trimmed)
    assert all(abs(x_limits(bpy.data.objects[name])[0]-end_x) < 1e-5 for name in replacement_posts)
    assert all(x_limits(o)[0] >= end_x-1e-5 for o in bpy.context.scene.objects if o.name.startswith(SHORT))
    ladder_x = max(x_limits(o)[1] for o in bpy.context.scene.objects if o.name.startswith("Fire ladder continuous rail"))
    assert end_x > ladder_x
    revised_render = render("V24-after")
    bpy.ops.wm.open_mainfile(filepath=str(source))
    baseline_render = render("V23-before")
    assert sha(source) == prior["sha256"]
    result = {
        "task": "H4-003A", "baseline": prior["model"], "baseline_sha256": prior["sha256"],
        "model": str(target.relative_to(ROOT)), "sha256": sha(target),
        "source_observations": "Evidence/Sprint4PlatformEnds20261118/observations.json",
        "trimmed_ground_and_guard_spans": trimmed, "removed_discrete_members": sorted(removed),
        "end_posts": replacement_posts, "prior_left_end_model_x": end_x,
        "camera": {"position": POSITION, "focus": FOCUS, "lens_mm": LENS},
        "renders": [baseline_render, revised_render],
        "limits": "Visible silhouette study only; depth, left return, structural load path and connector to ladder unresolved."
    }
    (OUT / "receipt.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("PLATFORM_END_STUDY_VERIFIED", len(trimmed), len(removed), len(replacement_posts), flush=True)


if __name__ == "__main__":
    main()
