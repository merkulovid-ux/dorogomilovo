"""Fix coplanar head/sill and jamb overlaps on the A/B windows of the entrance study."""
import json
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT, WALL, mesh_state, read, sha, wall_hit

OUT = ROOT / "Evidence/Sprint4FrameCorners20261118"

def x_limits(obj):
    xs = [(obj.matrix_world @ Vector(point)).x for point in obj.bound_box]
    return min(xs), max(xs)

def verify(model, expected):
    for name, limits in expected.items():
        actual = x_limits(model[name])
        assert all(abs(x-y)<1e-5 for x,y in zip(actual,limits)), (name,actual,limits)

def main():
    prior = read("Evidence/Sprint4WindowFrames20261118/receipt.json")
    source = ROOT/prior["model"]
    target = source.with_name("House4Entry5RearSprint4FrameJointsV12.blend")
    assert not target.exists() and sha(source)==prior["sha256"]
    evidence = ROOT/"Evidence/Sprint4WindowFrames20261118"
    for record in prior["renders"]:
        assert sha(evidence/record["path"])==record["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before = mesh_state()
    scene = bpy.context.scene
    cells = read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    moves = read("Evidence/Sprint4StaggerCandidate20261118/receipt.json")["moves"]
    by_id = {cell["id"]:cell for cell in cells+moves}
    limits = {}
    original_overlap = {}
    windows = [k for k in by_id if k.startswith(("A-visibleband","B-visibleband"))]+["A-upper-slot","A-low-transom"]
    for name in windows:
        jambs = sorted((o for o in scene.objects if o.name.startswith(name+" jamb")),key=lambda o:o.location.x)
        rails = [o for o in scene.objects if o.name.startswith(name+" head sill")]
        assert len(jambs)==len(rails)==2,(name,len(jambs),len(rails))
        _, left = x_limits(jambs[0])
        right, _ = x_limits(jambs[1])
        assert right>left
        for rail in rails:
            a,b=x_limits(rail)
            assert a<left and b>right
            assert abs(rail.location.x-(left+right)/2)<1e-5
            original_overlap[rail.name]=[left-a,b-right]
            rail.dimensions.x=right-left
            limits[rail.name]=[left,right]
    bpy.context.view_layer.update()
    verify(bpy.data.objects,limits)
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert before.keys()==after.keys()
    assert {n for n in before if before[n]!=after[n]}==limits.keys()
    verify(bpy.data.objects,limits)
    assert all(not wall_hit(bpy.data.objects[WALL],cell) for cell in by_id.values())
    assert sha(source)==prior["sha256"]
    scene=bpy.context.scene
    scene.render.resolution_percentage=100
    scene.render.resolution_x=850
    scene.render.resolution_y=720
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    renders=[]
    for view in prior["renders"]:
        scene.camera.location=view["position"]
        scene.camera.rotation_euler=(Vector(view["focus"])-scene.camera.location).to_track_quat("-Z","Y").to_euler()
        result=OUT/view["path"]
        scene.render.filepath=str(result)
        bpy.ops.render.render(write_still=True)
        renders.append({**view,"before_sha256":view["sha256"],"sha256":sha(result)})
    data=dict(task="H4-003A",model=str(target.relative_to(ROOT)),sha256=sha(target),
              before=prior["model"],before_sha256=prior["sha256"], windows=windows,
              rails_changed=len(limits),limit_x_after_m=limits,overlap_before_m=original_overlap,
              opening_centres_checked=len(by_id),renders=renders,
              limits="Technical frame-corner repair. No changes to architectural positions or profiles beyond targeted rails.")
    (OUT/"receipt.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
    print("FRAME_JOINTS_VERIFIED",len(windows),len(limits),len(by_id),flush=True)

if __name__=="__main__":
    main()
