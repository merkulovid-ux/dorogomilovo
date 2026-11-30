"""Isolated H4-003A candidate with a consistent stagger across the seven B windows."""
import hashlib
import json
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Evidence/Sprint4StaggerCandidate20261118"
WALL = "Rear06 wall with actual openings"
DELTA = 1.625

def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))

def sha(path):
    return hashlib.file_digest(path.open("rb"), "sha256").hexdigest()

def mesh_state():
    return {obj.name: (tuple(map(tuple,obj.matrix_world)), tuple(tuple(v.co) for v in obj.data.vertices),
                       tuple(tuple(face.vertices) for face in obj.data.polygons))
            for obj in bpy.context.scene.objects if obj.type == "MESH"}

def boolean(wall, cell, operation):
    fill = operation == "UNION"
    bpy.ops.mesh.primitive_cube_add(size=1,location=(cell["x"],.2,cell["z"]))
    cutter = bpy.context.object
    cutter.dimensions = (cell["w"]+.02 if fill else cell["w"], .4 if fill else .8,
                          cell["h"]+.02 if fill else cell["h"])
    cutter.data.materials.append(wall.data.materials[0])
    modifier = wall.modifiers.new("B window masonry", "BOOLEAN")
    modifier.operation = operation
    modifier.solver = "EXACT"
    modifier.object = cutter
    bpy.context.view_layer.objects.active = wall
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter,do_unlink=True)

def wall_hit(wall, cell):
    return wall.ray_cast(Vector((cell["x"],-2,cell["z"])),Vector((0,1,0)),distance=4)[0]

def main():
    baseline = read("Evidence/Sprint4Final20261116/receipt.json")
    source = ROOT / baseline["target"]
    target = source.with_name("House4Entry5RearSprint4StaggerStudyV9.blend")
    assert not target.exists()
    assert sha(source) == baseline["target_sha256"]
    for ref in baseline["sources"]:
        assert sha(ROOT/ref["path"]) == ref["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before = mesh_state()
    wall = bpy.data.objects[WALL]
    cells = read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    old = [c for c in cells if c["id"].startswith("B-visibleband")]
    assert len(old)==7 and all(not wall_hit(wall,c) for c in cells)
    proposed = [{**c,"z":c["z"]+DELTA} for c in old]
    upper = next(c for c in cells if c["id"]=="B-upper-slot")
    slot_web = upper["z"]-upper["h"]/2-(proposed[-1]["z"]+proposed[-1]["h"]/2)
    assert slot_web > 0
    for cell in old:
        boolean(wall,cell,"UNION")
    moved = set()
    for cell in proposed:
        boolean(wall,cell,"DIFFERENCE")
        components = [o for o in bpy.context.scene.objects if o.name.startswith(cell["id"]+" ")]
        assert components
        for obj in components:
            obj.location.z += DELTA
            moved.add(obj.name)
    bpy.context.view_layer.update()
    bm=bmesh.new()
    bm.from_mesh(wall.data)
    assert all(e.is_manifold for e in bm.edges)
    assert all(f.calc_area()>1e-10 for f in bm.faces)
    bm.free()
    actual_cells = [c for c in cells if c not in old]+proposed
    assert all(not wall_hit(wall,c) for c in actual_cells)
    assert all(wall_hit(wall,c) for c in old)
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after = mesh_state()
    assert before.keys()==after.keys()
    assert {n for n in before if before[n]!=after[n]} == moved|{WALL}
    for name in moved:
        assert before[name][1:]==after[name][1:]
        translation = [after[name][0][i][3]-before[name][0][i][3] for i in range(3)]
        assert (Vector(translation)-Vector((0,0,DELTA))).length<1e-5
    wall = bpy.data.objects[WALL]
    assert all(not wall_hit(wall,c) for c in actual_cells)
    assert all(wall_hit(wall,c) for c in old)
    assert sha(source)==baseline["target_sha256"]
    for path,digest in baseline["protected"].items():
        assert sha(ROOT/path)==digest
    scene=bpy.context.scene
    scene.render.resolution_percentage=100
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=12
    renders=[]
    for name, position, focus in (
        ("entry-facing",(7,-29,9),(2,0,15)),
        ("oblique",(-10,-34,10),(3,0,16)),
    ):
        scene.camera.location=position
        scene.camera.rotation_euler=(Vector(focus)-Vector(position)).to_track_quat("-Z","Y").to_euler()
        scene.render.resolution_x=780
        scene.render.resolution_y=1050
        render=OUT/(name+".png")
        scene.render.filepath=str(render)
        bpy.ops.render.render(write_still=True)
        renders.append(dict(path=render.name,sha256=sha(render),position=position,focus=focus,
                            resolution=[780,1050],mode="diagnostic uncalibrated"))
    receipt=dict(task="H4-003A", model=str(target.relative_to(ROOT)), sha256=sha(target),
                 base_sha256=sha(source), sources=baseline["sources"], moves=proposed,
                 measured=False, model_delta_m=DELTA, model_web_below_upper_slot_m=slot_web,
                 old_centres_closed=len(old), open_centres=len(actual_cells),
                 changed_window_components=len(moved), renders=renders,
                 limits=["Whole-column diagnostic, not a survey or calibrated camera.",
                         "Photo06 shows an additional low opening under B1. Placement and lower wall join remain open.",
                         "Tiny upper B opening retained at inherited dimensions; photographs do not establish its width.",
                         "AC and ladder-side access features retain previous candidate placements."])
    (OUT/"receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print("STAGGER_STUDY_VERIFIED",len(moved), len(actual_cells),slot_web,flush=True)

if __name__ == "__main__":
    main()
