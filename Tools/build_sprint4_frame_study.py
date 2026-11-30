"""Source06 window frame variants on the V10 rear facade."""
import json
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT, WALL, mesh_state, read, sha, wall_hit

OUT = ROOT / "Evidence/Sprint4WindowFrames20261118"

def select_members(prefix, role):
    return sorted((o for o in bpy.context.scene.objects if o.name.startswith(prefix+" "+role)),key=lambda o:o.location.x)

def add_rail(template,name,x,z,width):
    rail=template.copy()
    rail.data=template.data.copy()
    rail.name=name
    template.users_collection[0].objects.link(rail)
    rail.location.x=x
    rail.location.z=z
    rail.dimensions.x=width
    return rail.name

def main():
    prior=read("Evidence/Sprint4WindowTerminations20261118/receipt.json")
    source=ROOT/prior["model"]
    target=source.with_name("House4Entry5RearSprint4FrameStudyV11.blend")
    assert not target.exists() and sha(source)==prior["sha256"]
    for ref in prior["sources"]:
        assert sha(ROOT/ref["path"])==ref["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before=mesh_state()
    cells=read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    stagger=read("Evidence/Sprint4StaggerCandidate20261118/receipt.json")
    by_id={c["id"]:c for c in cells+stagger["moves"]}
    a=by_id["A-visibleband07"]
    b=by_id["B-visibleband07"]
    b2=by_id["B-visibleband02"]
    template,=select_members(a["id"],"upper sash division")
    added=set()
    for index in (1,2):
        added.add(add_rail(template,a["id"]+f" transom panel {index+1}",
                           a["x"]+(index-1)*a["w"]/3,template.location.z,a["w"]/3))
    added.add(add_rail(template,b2["id"]+" left sash transom",
                       b2["x"]-b2["w"]/3,b2["z"]+b2["h"]*.21,b2["w"]/3))
    left,right=select_members(b["id"],"mullion")
    removed=right.name
    changed=left.name
    bpy.data.objects.remove(right,do_unlink=True)
    left.location.x=b["x"]+b["w"]*(.29-.5)
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert before.keys()-after.keys()=={removed}
    assert after.keys()-before.keys()==added
    assert {n for n in before.keys() & after.keys() if before[n]!=after[n]}=={changed}
    assert before[changed][1:]==after[changed][1:]
    assert len(select_members(b["id"],"mullion"))==1
    wall=bpy.data.objects[WALL]
    assert all(not wall_hit(wall,c) for c in by_id.values())
    assert sha(source)==prior["sha256"]
    scene=bpy.context.scene
    scene.render.resolution_percentage=100
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    images=[]
    for name,pos,focus in (("upper-frames",(5.8,-12,24),(2.6,0,25.5)),
                           ("lower-frame",(5,-11,8),(3.5,0,9.45))):
        scene.camera.location=pos
        scene.camera.rotation_euler=(Vector(focus)-scene.camera.location).to_track_quat("-Z","Y").to_euler()
        scene.render.resolution_x=850
        scene.render.resolution_y=720
        render=OUT/(name+".png")
        scene.render.filepath=str(render)
        bpy.ops.render.render(write_still=True)
        images.append(dict(path=render.name,sha256=sha(render),position=pos,focus=focus))
    data=dict(task="H4-003A",model=str(target.relative_to(ROOT)),sha256=sha(target),
              baseline=prior["model"],base_sha256=prior["sha256"],sources=prior["sources"],
              changes={"A7":"Three-part top band; visible on photo 06 above the cable.",
                       "B7":"Narrow left sash and wide right sash; divider fraction .29 is approximate.",
                       "B2":"Short upper subdivision in left sash, visible in photo 06."},
              aperture_centres_checked=len(by_id),modified_mesh_objects=[changed],
              added=sorted(added),removed=removed,renders=images,
              limits=["Frame geometry only. Source12 has limited pixels at these heights.",
                      "Opening size, window recess, AC placement and hidden fittings remain prior.",
                      "C/D ladder-side units remain deferred. Diagnostic cameras are uncalibrated."])
    (OUT/"receipt.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
    print("FRAME_STUDY_VERIFIED",len(by_id),flush=True)

if __name__=="__main__":
    main()
