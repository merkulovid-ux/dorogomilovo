"""Repair the C frames and re-anchor the two right AC units in the V21 study."""
import json
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT, WALL, mesh_state, read, sha, wall_hit
from fix_sprint4_frame_corners import x_limits, verify
from build_sprint4_equipment import PARTS

OUT=ROOT/"Evidence/Sprint4RightWindowDetails20261118"

def main():
    prior=read("Evidence/Sprint4ApartmentTriads20261118/receipt.json")
    aligned=read("Evidence/Sprint4AlignedWindows20261118/receipt.json")
    source=ROOT/prior["model"]
    target=source.with_name("House4Entry5RearSprint4RightWindowDetailsV22.blend")
    assert not target.exists() and sha(source)==prior["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before=mesh_state()
    scene=bpy.context.scene
    cells=read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    shifts=read("Evidence/Sprint4StaggerCandidate20261118/receipt.json")["moves"]
    windows=aligned["relocated_ordinary_windows"]
    by_id={c["id"]:c for c in cells+shifts+windows+prior["new_openings"]}
    limits={}
    for cell in windows:
        prefix=cell["id"]
        jambs=sorted((o for o in scene.objects if o.name.startswith(prefix+" jamb")),key=lambda o:o.location.x)
        rails=[o for o in scene.objects if o.name.startswith(prefix+" head sill")]
        assert len(jambs)==len(rails)==2,(prefix,len(jambs),len(rails))
        left=x_limits(jambs[0])[1]
        right=x_limits(jambs[1])[0]
        for rail in rails:
            assert abs(rail.location.x-(left+right)/2)<1e-5
            rail.dimensions.x=right-left
            limits[rail.name]=[left,right]
    parts=[o for o in bpy.data.collections["Source observed equipment"].objects if o.name.startswith(PARTS)]
    housings=[o for o in parts if o.name.startswith(PARTS[0])]
    assert len(housings)==5 and len(parts)==50
    groups={h.name:[] for h in housings}
    for obj in parts:
        nearest=min(housings,key=lambda h:(h.location-obj.location).length)
        groups[nearest.name].append(obj)
    assert all(len(g)==10 for g in groups.values())
    moves={}
    placements=[]
    for row,old_z,fraction in ((3,11.9,.47),(4,15.3,.32)):
        key=f"C-visibleband{row:02}"
        h=next(o for o in housings if abs(o.location.x-8.9)<1e-5 and abs(o.location.z-old_z)<1e-5)
        c=by_id[key]
        target_position=Vector((c["x"]+fraction*c["w"],h.location.y,
                                c["z"]-c["h"]/2-h.dimensions.z/2-.07))
        delta=target_position-h.location
        for obj in groups[h.name]:
            obj.location+=delta
            moves[obj.name]=list(delta)
        placements.append(dict(window=key,new_xyz=list(target_position),clearance_model_m=.07))
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert after.keys()==before.keys()
    assert {n for n in before if before[n]!=after[n]}==limits.keys()|moves.keys()
    verify(bpy.data.objects,limits)
    for name,delta in moves.items():
        assert before[name][1:]==after[name][1:]
        shift=Vector([after[name][0][i][3]-before[name][0][i][3] for i in range(3)])
        assert (shift-Vector(delta)).length<1e-5
    assert all(not wall_hit(bpy.data.objects[WALL],c) for c in by_id.values())
    assert sha(source)==prior["sha256"]
    scene=bpy.context.scene
    scene.render.resolution_percentage=100
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    renders=[]
    for view,size in zip(prior["render_pairs"],((1000,1250),(960,1000))):
        scene.camera.location=view["position"]
        scene.camera.rotation_euler=(Vector(view["focus"])-scene.camera.location).to_track_quat("-Z","Y").to_euler()
        scene.camera.data.lens=view["lens"]
        scene.render.resolution_x,scene.render.resolution_y=size
        p=OUT/view["path"]
        scene.render.filepath=str(p)
        bpy.ops.render.render(write_still=True)
        renders.append({**view,"before_sha256":view["sha256"],"sha256":sha(p)})
    result=dict(task="H4-003A",model=str(target.relative_to(ROOT)),sha256=sha(target),baseline=prior["model"],
                 baseline_sha256=prior["sha256"],rail_count=len(limits),translated_equipment_count=len(moves),
                 aperture_centres=len(by_id),placements=placements,render_pairs=renders,
                 limits="Exterior positions and frame joints only. Equipment dimensions and placement offsets are model assumptions.")
    (OUT/"receipt.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("RIGHT_WINDOW_DETAILS_VERIFIED",len(limits),len(moves),len(by_id),flush=True)

if __name__=="__main__":
    main()
