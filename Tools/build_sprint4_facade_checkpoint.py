"""Capture the grille ends in a side border and render the current facade as a whole."""
import json
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT, mesh_state, read, sha
from build_sprint4_barred_window import render
from fix_sprint4_door_joints import bounds

OUT=ROOT/"Evidence/Sprint4FacadeCheckpoint20261118"

def main():
    prior=read("Evidence/Sprint4BarredWindow20261118/receipt.json")
    source=ROOT/prior["model"]
    target=source.with_name("House4Entry5RearSprint4FacadeCheckpointV19.blend")
    assert not target.exists() and sha(source)==prior["sha256"]
    for ref in prior["sources"]:
        assert sha(ROOT/ref["path"])==ref["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before=mesh_state()
    diagonal=prior["exterior_lattice_segments"]
    points=[segment[key] for segment in diagonal for key in ("start","end")]
    xl,xr=min(p[0] for p in points),max(p[0] for p in points)
    zl,zh=min(p[2] for p in points),max(p[2] for p in points)
    sample=bpy.data.objects[diagonal[0]["name"]]
    names=set()
    for label,x in (("left",xl),("right",xr)):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,-.105,(zl+zh)/2))
        obj=bpy.context.object
        obj.name="Entry5 diagonal grille side border "+label
        obj.dimensions=(.027,.027,zh-zl)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        for owner in list(obj.users_collection):
            owner.objects.unlink(obj)
        sample.users_collection[0].objects.link(obj)
        obj.data.materials.append(sample.data.materials[0])
        names.add(obj.name)
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert after.keys()-before.keys()==names
    assert all(before[k]==after[k] for k in before)
    scene=bpy.context.scene
    rails=[o for o in scene.objects if o.name.startswith("BAL-low grille rail")]
    assert len(rails)==2
    border=[bpy.data.objects[n] for n in sorted(names)]+rails
    outline=[bounds(o) for o in border]
    def contained(point,box):
        return all(lo-1e-5<=v<=hi+1e-5 for v,(lo,hi) in zip(point,box))
    assert all(any(contained(p,box) for box in outline) for p in points)
    glass=bounds(bpy.data.objects["balcony-low-barred glazing"])
    assert all(box[1][1]<glass[1][0] for box in outline)
    assert sha(source)==prior["sha256"]
    render(scene,OUT/"window-detail.png")
    for name,pos,focus,lens in (
        ("entrance-context",(-2.5,-11,3.0),(-1.4,0,3.9),39),
        ("facade-overview",(7,-34,14),(2.8,0,15),43),
    ):
        scene.camera.location=pos
        scene.camera.rotation_euler=(Vector(focus)-scene.camera.location).to_track_quat("-Z","Y").to_euler()
        scene.camera.data.lens=lens
        scene.render.resolution_x,scene.render.resolution_y=1000,1250
        scene.render.filepath=str(OUT/(name+".png"))
        bpy.ops.render.render(write_still=True)
    receipt=dict(task="H4-003A",model=str(target.relative_to(ROOT)),sha256=sha(target),
                 baseline=prior["model"],baseline_sha256=prior["sha256"],sources=prior["sources"],
                 captured_endpoints=len(points),border_parts_added=sorted(names),
                 render_sha256={n:sha(OUT/n) for n in ("window-detail.png","entrance-context.png","facade-overview.png")},
                 limits=["Endpoint capture verified against border bounding volumes. Fasteners are unobserved.",
                         "Camera is diagnostic. Lower opening, full ledge and deferred ladder-side windows remain open."])
    (OUT/"receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print("FACADE_CHECKPOINT_VERIFIED",len(points),flush=True)

if __name__=="__main__":
    main()
