"""Reversible B/C floor alignment study using the seven photo-supported pairs."""
import json
import bmesh
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT, WALL, boolean, mesh_state, read, sha, wall_hit

OUT=ROOT/"Evidence/Sprint4AlignedWindows20261118"

def main():
    base=read("Evidence/Sprint4FacadeCheckpoint20261118/receipt.json")
    pairs=read("Evidence/Sprint4FloorPairs20261118/report.json")
    clearance=read("Evidence/Sprint4WalkwayClearance20261118/report.json")
    source=ROOT/base["model"]
    target=source.with_name("House4Entry5RearSprint4AlignedWindowsV20.blend")
    assert not target.exists() and sha(source)==base["sha256"]==clearance["model_sha256"]
    for ref in pairs["views"]:
        assert sha(ROOT/ref["path"])==ref["sha256"]
        assert all(row["nearest"]["B"]==row["c_ordinal"] for row in ref["residuals"])
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before=mesh_state()
    scene=bpy.context.scene
    wall=scene.objects[WALL]
    cells=read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    shift=read("Evidence/Sprint4StaggerCandidate20261118/receipt.json")["moves"]
    by_id={cell["id"]:cell for cell in cells+shift}
    proposed=next(v["openings"] for v in clearance["variants"] if v["variant"]=="move_all_seven")
    assert len(proposed)==7 and all(not v["projected_walkway_overlaps"]["deck"] and
                                    not v["projected_walkway_overlaps"]["guard"] for v in proposed)
    old=[by_id[v["id"]] for v in proposed]
    assert all(c["kind"]=="window" and c["id"].startswith("C-visibleband") for c in old)
    assert all(not wall_hit(wall,c) for c in by_id.values())
    for cell in old:
        boolean(wall,cell,"UNION")
    moved={}
    for old_cell,trial in zip(old,proposed):
        key=old_cell["id"]
        z=trial["center_model_m"]
        assert z==by_id[key.replace("C-","B-",1)]["z"]
        new={**old_cell,"z":z}
        by_id[key]=new
        boolean(wall,new,"DIFFERENCE")
        parts=[o for o in scene.objects if o.name.startswith(key+" ")]
        assert parts
        for part in parts:
            delta=z-old_cell["z"]
            part.location.z+=delta
            moved[part.name]=delta
    bm=bmesh.new()
    bm.from_mesh(wall.data)
    assert all(e.is_manifold for e in bm.edges)
    assert all(f.calc_area()>1e-10 for f in bm.faces)
    bm.free()
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert before.keys()==after.keys()
    assert {n for n in before if before[n]!=after[n]}==moved.keys()|{WALL}
    for name,delta in moved.items():
        assert before[name][1:]==after[name][1:]
        diff=Vector([after[name][0][i][3]-before[name][0][i][3] for i in range(3)])
        assert (diff-Vector((0,0,delta))).length<1e-5
    wall=bpy.data.objects[WALL]
    assert all(not wall_hit(wall,c) for c in by_id.values())
    assert all(wall_hit(wall,c) for c in old)
    assert sha(source)==base["sha256"]
    scene=bpy.context.scene
    scene.render.resolution_percentage=100
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    renders=[]
    for name,pos,focus,lens,size in (
        ("facade-overview",(7,-34,14),(2.8,0,15),43,(1000,1250)),
        ("paired-window-detail",(9,-18,20),(6.7,0,19),42,(900,1200)),
    ):
        scene.camera.location=pos
        scene.camera.rotation_euler=(Vector(focus)-scene.camera.location).to_track_quat("-Z","Y").to_euler()
        scene.camera.data.lens=lens
        scene.render.resolution_x,scene.render.resolution_y=size
        p=OUT/(name+".png")
        scene.render.filepath=str(p)
        bpy.ops.render.render(write_still=True)
        renders.append(dict(path=p.name,sha256=sha(p),location=pos,focus=focus,lens_mm=lens))
    receipt=dict(task="H4-003A",model=str(target.relative_to(ROOT)),sha256=sha(target),
                 baseline=base["model"],baseline_sha256=base["sha256"],render_pairs=renders,
                 relocated_ordinary_windows=[by_id[v["id"]] for v in proposed],
                 translated_components=len(moved),opening_centres_checked=len(by_id),
                 old_centres_filled=len(old),protected_access_meshes=True,
                 limits=["B/C common levels are a source-supported study; metric levels remain priors.",
                         "Upper access doors, decks, rails and braces preserved, as are AC placements.",
                         "Sash and width estimates remain to be checked by opening."])
    (OUT/"receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print("PAIRED_WINDOWS_VERIFIED",len(old),len(moved),len(by_id),flush=True)

if __name__=="__main__":
    main()
