"""Anchor two AC assemblies to source-confirmed windows on the V12 facade."""
import json
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT, WALL, mesh_state, read, sha, wall_hit

OUT=ROOT/"Evidence/Sprint4Equipment20261118"
PARTS=("Observed AC housing candidate","Torus","AC fan grille","AC support bracket")

def main():
    prior=read("Evidence/Sprint4FrameCorners20261118/receipt.json")
    source=ROOT/prior["model"]
    target=source.with_name("House4Entry5RearSprint4EquipmentV13.blend")
    assert not target.exists() and sha(source)==prior["sha256"]
    refs=read("Evidence/Sprint4StaggerCandidate20261118/receipt.json")
    for ref in refs["sources"]:
        assert sha(ROOT/ref["path"])==ref["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before=mesh_state()
    scene=bpy.context.scene
    cells=read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    by_id={c["id"]:c for c in cells+refs["moves"]}
    parts=[o for o in bpy.data.collections["Source observed equipment"].objects if o.name.startswith(PARTS)]
    housings=[o for o in parts if o.name.startswith(PARTS[0])]
    assert len(housings)==5 and len(parts)==50
    groups={h.name:[] for h in housings}
    for obj in parts:
        closest=min(housings,key=lambda h:(h.location-obj.location).length)
        assert (closest.location-obj.location).length<1
        groups[closest.name].append(obj)
    assert all(len(group)==10 for group in groups.values())
    changed={}
    placements=[]
    for old, anchor, fraction, source06, source12 in (
        ((3,12),"B-visibleband03",.50,[364,321],[356,188]),
        ((2.9,21.7),"A-visibleband06",-.37,[228,132],[278,117]),
    ):
        housing=min(housings,key=lambda h:abs(h.location.x-old[0])+abs(h.location.z-old[1]))
        assert abs(housing.location.x-old[0])+abs(housing.location.z-old[1])<1e-5
        cell=by_id[anchor]
        old_location=housing.location.copy()
        desired=Vector((cell["x"]+cell["w"]*fraction,old_location.y,
                        cell["z"]-cell["h"]/2-housing.dimensions.z/2-.07))
        delta=desired-old_location
        for part in groups[housing.name]:
            changed[part.name]=list(delta)
            part.location+=delta
        placements.append(dict(window=anchor,old_xyz=list(old_location),new_xyz=list(desired),
                               approx_photo06_px=source06,approx_photo12_px=source12,
                               relative_x_fraction=fraction,model_window_clearance_m=.07))
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert before.keys()==after.keys()
    assert {n for n in before if before[n]!=after[n]}==changed.keys()
    for name, expected in changed.items():
        assert before[name][1:]==after[name][1:]
        shift=Vector([after[name][0][i][3]-before[name][0][i][3] for i in range(3)])
        assert (shift-Vector(expected)).length<1e-5
    assert all(not wall_hit(bpy.data.objects[WALL],c) for c in by_id.values())
    assert sha(source)==prior["sha256"]
    scene=bpy.context.scene
    camera=scene.camera
    camera.location=(7,-31,12)
    focus=(2.5,0,15)
    camera.rotation_euler=(Vector(focus)-camera.location).to_track_quat("-Z","Y").to_euler()
    scene.render.resolution_x=880
    scene.render.resolution_y=1150
    scene.render.resolution_percentage=100
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    render=OUT/"equipment.png"
    scene.render.filepath=str(render)
    bpy.ops.render.render(write_still=True)
    data=dict(task="H4-003A",model=str(target.relative_to(ROOT)),sha256=sha(target),
              baseline=prior["model"],baseline_sha256=prior["sha256"],sources=refs["sources"],
              placements=placements,translated_parts=len(changed),open_centres=len(by_id),
              render=render.name,render_sha256=sha(render),camera_location=list(camera.location),
              look_at=focus,camera_mode="uncalibrated diagnostic",
              limits="Approximate offsets around source-visible features. Three existing assemblies and ladder-side geometry retain their prior placements.")
    (OUT/"receipt.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
    print("EQUIPMENT_VERIFIED",len(changed),len(by_id),flush=True)

if __name__=="__main__":
    main()
