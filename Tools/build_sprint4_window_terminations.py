"""Replace the inherited wide B roof aperture with a compact source-based study."""
import json
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

from build_sprint4_stagger_study import ROOT, WALL, boolean, mesh_state, read, sha, wall_hit

OUT = ROOT / "Evidence/Sprint4WindowTerminations20261118"

def main():
    prior = read("Evidence/Sprint4StaggerCandidate20261118/receipt.json")
    source = ROOT / prior["model"]
    target = source.with_name("House4Entry5RearSprint4TerminationsV10.blend")
    assert not target.exists() and sha(source) == prior["sha256"]
    for ref in prior["sources"]:
        assert sha(ROOT/ref["path"]) == ref["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before = mesh_state()
    cells = read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    moved = {c["id"]:c for c in prior["moves"]}
    old = next(c for c in cells if c["id"]=="B-upper-slot")
    revised = {**old,"w":.30}
    wall = bpy.data.objects[WALL]
    assert all(not wall_hit(wall,moved.get(c["id"],c)) for c in cells)
    boolean(wall,old,"UNION")
    boolean(wall,revised,"DIFFERENCE")
    previous = [o for o in bpy.context.scene.objects if o.name.startswith("B-upper-slot ")]
    assert previous
    collection = previous[0].users_collection[0]
    removed = {o.name for o in previous}
    for obj in previous:
        bpy.data.objects.remove(obj,do_unlink=True)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(old["x"],.31,old["z"]))
    backing = bpy.context.object
    backing.name = "B upper compact aperture recessed backing"
    backing.dimensions = (.29,.02,.33)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for owner in list(backing.users_collection):
        owner.objects.unlink(backing)
    collection.objects.link(backing)
    material = bpy.data.materials["Rear06 occlusion backing no interior"]
    backing.data.materials.append(material)
    bm=bmesh.new()
    bm.from_mesh(wall.data)
    assert all(e.is_manifold for e in bm.edges)
    assert all(f.calc_area()>1e-10 for f in bm.faces)
    bm.free()
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert before.keys()-after.keys()==removed
    assert after.keys()-before.keys()=={"B upper compact aperture recessed backing"}
    assert all(before[n]==after[n] for n in before.keys() & after.keys() if n!=WALL)
    wall=bpy.data.objects[WALL]
    assert all(not wall_hit(wall,moved.get(c["id"],c)) for c in cells)
    assert all(wall_hit(wall,{**old,"x":old["x"]+dx}) for dx in (-.5,.5))
    assert sha(source)==prior["sha256"]
    final=read("Evidence/Sprint4Final20261116/receipt.json")
    for path,digest in {**final["protected"], final["target"]:final["target_sha256"]}.items():
        assert sha(ROOT/path)==digest
    scene=bpy.context.scene
    scene.render.resolution_percentage=100
    scene.render.resolution_x=1000
    scene.render.resolution_y=770
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    scene.camera.location=(5,-17,22)
    scene.camera.rotation_euler=(Vector((3.5,0,26.6))-scene.camera.location).to_track_quat("-Z","Y").to_euler()
    scene.render.filepath=str(OUT/"upper-detail.png")
    bpy.ops.render.render(write_still=True)
    receipt=dict(task="H4-003A", model=str(target.relative_to(ROOT)),sha256=sha(target),
                 source_model=prior["model"], source_sha256=prior["sha256"], sources=prior["sources"],
                 model_width_m=dict(previous=old["w"],candidate=revised["w"]),model_height_m=old["h"],
                 metric_status="assumed",open_centres=len(cells),old_flanks_filled=2,
                 source_notes={"06":"Compact dark mark below roof, approximately x316–322 y30–39. Lower B opening head and part of the frame visible near x344–387 y498–530, foliage covers lower edge.",
                               "12":"Compact dark mark below roof near x337–344 y73–79. Lower B area hidden by foliage."},
                 limits=["Shape and scale remain approximate. No inferred frame divisions.",
                         "Lower opening needs separate placement across the join with the entrance study.",
                         "Uncalibrated diagnostic camera."],
                 render_sha256=sha(OUT/"upper-detail.png"))
    (OUT/"receipt.json").write_text(json.dumps(receipt,indent=2,ensure_ascii=False),encoding="utf-8")
    print("WINDOW_TERMINATION_VERIFIED",len(cells),flush=True)

if __name__=="__main__":
    main()
