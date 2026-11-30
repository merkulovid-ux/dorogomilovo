"""Model the short visible stepped paint band between boarding and entrance 5."""
import json
import bmesh
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT, mesh_state, read, sha

OUT=ROOT/"Evidence/Sprint4PeachReturn20261118"
NAME="Entry5 short peach masonry step"
PHOTO="References/Sprint4SourceIntake20261116/gallery18.webp"

def main():
    prior=read("Evidence/Sprint4PeachEntry20261118/receipt.json")
    source=ROOT/prior["model"]
    target=source.with_name("House4Entry5RearSprint4PeachReturnV16.blend")
    assert not target.exists() and sha(source)==prior["sha256"]
    photo=next(v for v in prior["sources"] if v["path"]==PHOTO)
    assert sha(ROOT/PHOTO)==photo["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before=mesh_state()
    wall=bpy.data.objects["Entry wall left"]
    board=bpy.data.objects["Painted sheet below louvred insert"]
    board_right=max((board.matrix_world@Vector(p)).x for p in board.bound_box)
    wall_right=max((wall.matrix_world@Vector(p)).x for p in wall.bound_box)
    start,end=board_right+.012,wall_right-.012
    assert .8<end-start<.92
    # Cross-section in Y/Z, embedded only into the existing masonry.
    profile=[(.009,.754),(-.044,.754),(-.066,.778),(-.066,.853),(-.047,.876),(.009,.876)]
    count=len(profile)
    vertices=[(x,y,z) for x in (start,end) for y,z in profile]
    faces=[tuple(range(count)),tuple(reversed(range(count,count*2)))]
    faces.extend(((i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)))
    mesh=bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices,[],faces)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.to_mesh(mesh)
    bm.free()
    obj=bpy.data.objects.new(NAME,mesh)
    wall.users_collection[0].objects.link(obj)
    mesh.materials.append(wall.data.materials[0])
    obj["scope"]="visible return only; dimensions provisional"
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert after.keys()-before.keys()=={NAME}
    assert all(before[k]==after[k] for k in before)
    assert sha(source)==prior["sha256"]
    scene=bpy.context.scene
    scene.render.resolution_percentage=100
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    renders=[]
    view=prior["reference_view"]
    for name,position,focus,size,lens in (("ground-front",view["position"],view["focus"],(1080,800),scene.camera.data.lens),
                                         ("return-detail",(-.2,-3.4,1.65),(-1.18,0,.86),(900,700),57)):
        scene.camera.location=position
        scene.camera.rotation_euler=(Vector(focus)-scene.camera.location).to_track_quat("-Z","Y").to_euler()
        scene.camera.data.lens=lens
        scene.render.resolution_x,scene.render.resolution_y=size
        output=OUT/(name+".png")
        scene.render.filepath=str(output)
        bpy.ops.render.render(write_still=True)
        renders.append(dict(path=output.name,sha256=sha(output),position=position,focus=focus,lens=lens))
    receipt=dict(task="H4-003A",model=str(target.relative_to(ROOT)),sha256=sha(target),
                 baseline=prior["model"],baseline_sha256=prior["sha256"],source=photo,
                 x_limits_m=[start,end],section_yz_m=profile,metric_status="model priors",
                 consultation="e3a037f0-deaa-43c7-ae88-ba54e7f322a5",renders=renders,
                 scope="Short exposed return between boards and door. The under-window continuation and hidden bounds remain open.")
    (OUT/"receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print("PEACH_RETURN_VERIFIED",flush=True)

if __name__=="__main__":
    main()
