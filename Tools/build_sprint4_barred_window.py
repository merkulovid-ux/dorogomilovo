"""Repair the low window surround and model the diagonal lattice visible in photos 06 and 12."""
import json
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT, mesh_state, read, sha
from fix_sprint4_door_joints import bounds, make_ring

OUT=ROOT/"Evidence/Sprint4BarredWindow20261118"
PREFIX="balcony-low-barred "
GRID_PREFIX="Entry5 window diagonal lattice "

def lines(xmin,xmax,zmin,zmax,slope,spacing):
    width,height=xmax-xmin,zmax-zmin
    for i in range(-16,17):
        offset=i*spacing
        a=max(0,min(-offset/slope,(height-offset)/slope))
        b=min(width,max(-offset/slope,(height-offset)/slope))
        if b-a>.02:
            yield (xmin+a,zmin+offset+slope*a),(xmin+b,zmin+offset+slope*b)

def render(scene,path):
    scene.camera.location=(-4.5,-7.3,5.35)
    scene.camera.rotation_euler=(Vector((-3.35,0,5.55))-scene.camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera.data.lens=85
    scene.render.resolution_x=850
    scene.render.resolution_y=740
    scene.render.resolution_percentage=100
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)

def main():
    prior=read("Evidence/Sprint4DoorJoints20261118/receipt.json")
    source=ROOT/prior["model"]
    target=source.with_name("House4Entry5RearSprint4BarredWindowV18.blend")
    assert not target.exists() and sha(source)==prior["sha256"]
    refs=read("Evidence/Sprint4GroundWindows20261118/observations.json")["views"]
    for ref in refs:
        assert sha(ROOT/ref["path"])==ref["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene=bpy.context.scene
    before=mesh_state()
    OUT.mkdir(exist_ok=True)
    render(scene,OUT/"before.png")
    members=[o for o in scene.objects if o.name.startswith(PREFIX+"jamb")]
    members += [o for o in scene.objects if o.name.startswith(PREFIX+"head sill")]
    assert len(members)==4
    ring,outer,_=make_ring("Low window",members)
    ring.name="Entry5 low window continuous frame"
    old_grid=[o for o in scene.objects if o.name.startswith("BAL-low vertical grille")]
    assert len(old_grid)==7
    steel=old_grid[0].data.materials[0]
    collection=old_grid[0].users_collection[0]
    added={ring.name}
    segments=[]
    for direction,y in ((-1.2,-.101),(1.2,-.109)):
        for a,b in lines(-4.17,-2.53,4.85,6.35,direction,.23):
            start,end=Vector((a[0],y,a[1])),Vector((b[0],y,b[1]))
            delta=end-start
            bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=.006,depth=delta.length,location=(start+end)/2)
            part=bpy.context.object
            part.name=GRID_PREFIX+f"{len(segments)+1:02}"
            part.rotation_euler=delta.to_track_quat("Z","Y").to_euler()
            for owner in list(part.users_collection):
                owner.objects.unlink(part)
            collection.objects.link(part)
            part.data.materials.append(steel)
            added.add(part.name)
            segments.append(dict(name=part.name,start=list(start),end=list(end)))
    removed={o.name for o in members+old_grid}
    for obj in members+old_grid:
        bpy.data.objects.remove(obj,do_unlink=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert after.keys()-before.keys()==added and before.keys()-after.keys()==removed
    assert all(before[k]==after[k] for k in before.keys()&after.keys())
    assert all(abs(a-b)<1e-5 for x,y in zip(bounds(bpy.data.objects["Entry5 low window continuous frame"]),outer) for a,b in zip(x,y))
    glass=bpy.data.objects[PREFIX+"glazing"]
    assert all(bounds(bpy.data.objects[s["name"]])[1][1]<bounds(glass)[1][0] for s in segments)
    assert sha(source)==prior["sha256"]
    render(bpy.context.scene,OUT/"after.png")
    receipt=dict(task="H4-003A",model=str(target.relative_to(ROOT)),sha256=sha(target),
                 baseline=prior["model"],baseline_sha256=prior["sha256"],sources=refs,
                 exterior_lattice_segments=segments,other_meshes_preserved=True,
                 renders={n:sha(OUT/n) for n in ("before.png","after.png")},
                 limits="Diagonal appearance is source-supported, exact mesh pitch, bar profile and attachments are provisional.")
    (OUT/"receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print("BARRED_WINDOW_VERIFIED",len(segments),flush=True)

if __name__=="__main__":
    main()
