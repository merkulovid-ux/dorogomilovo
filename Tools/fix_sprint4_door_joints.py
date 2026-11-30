"""Replace overlapping entrance frame bars with closed rectangular surrounds."""
import json
import bmesh
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT, mesh_state, read, sha

OUT = ROOT/"Evidence/Sprint4DoorJoints20261118"
GROUPS = {
    "Leaf 1 glass": ("Entry5V7 Brown frame",0,4),
    "Leaf 1 lower": ("Entry5V7 Brown frame",4,8),
    "Leaf 2 glass": ("Entry5V7 Brown frame",8,12),
    "Leaf 2 lower": ("Entry5V7 Brown frame",12,16),
    "Door transom": ("Entry5V7 Frame white",0,5),
}

def bounds(obj):
    points=[obj.matrix_world @ Vector(p) for p in obj.bound_box]
    return [(min(p[i] for p in points),max(p[i] for p in points)) for i in range(3)]

def name_for(prefix,index):
    return prefix+(f".{index:03}" if index else "")

def make_ring(label,members):
    jambs=sorted(members[:2] if len(members)==4 else [members[0],members[2]],
                 key=lambda obj:obj.location.x)
    rails=sorted(members[-2:],key=lambda obj:obj.location.z)
    all_bounds=[bounds(o) for o in members]
    outer=[(min(b[axis][0] for b in all_bounds),max(b[axis][1] for b in all_bounds)) for axis in range(3)]
    (x0,x1),(y0,y1),(z0,z1)=outer
    ix0,ix1=bounds(jambs[0])[0][1],bounds(jambs[1])[0][0]
    iz0,iz1=bounds(rails[0])[2][1],bounds(rails[1])[2][0]
    assert x0<ix0<ix1<x1 and z0<iz0<iz1<z1
    loops=[[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],
           [(ix0,iz0),(ix1,iz0),(ix1,iz1),(ix0,iz1)]]
    vertices=[(x,y,z) for y in (y0,y1) for loop in loops for x,z in loop]
    faces=[]
    for i in range(4):
        j=(i+1)%4
        faces.extend([(i,j,j+4,i+4),(i+8,i+12,j+12,j+8),
                      (i,i+8,j+8,j),(i+4,j+4,j+12,i+12)])
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(vertices,[],faces)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.to_mesh(mesh)
    bm.free()
    ring=bpy.data.objects.new("Entry5 continuous frame "+label,mesh)
    members[0].users_collection[0].objects.link(ring)
    material=members[0].data.materials[0]
    assert all(o.data.materials[0]==material for o in members)
    mesh.materials.append(material)
    return ring,outer,(iz0,iz1)

def main():
    prior=read("Evidence/Sprint4PeachReturn20261118/receipt.json")
    source=ROOT/prior["model"]
    target=source.with_name("House4Entry5RearSprint4DoorJointsV17.blend")
    assert not target.exists() and sha(source)==prior["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before=mesh_state()
    removed=set()
    records={}
    centre="Entry5V7 Frame white.001"
    for label,(prefix,start,end) in GROUPS.items():
        members=[bpy.data.objects[name_for(prefix,i)] for i in range(start,end)]
        ring,outer,(low,high)=make_ring(label,members)
        records[ring.name]=outer
        for o in members:
            if o.name==centre:
                o.location.z=(low+high)/2
                o.dimensions.z=high-low
            else:
                removed.add(o.name)
                bpy.data.objects.remove(o,do_unlink=True)
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert after.keys()-before.keys()==records.keys()
    assert before.keys()-after.keys()==removed
    assert {n for n in after.keys()&before.keys() if after[n]!=before[n]}=={centre}
    for n,outer in records.items():
        assert all(abs(a-b)<1e-5 for p,q in zip(bounds(bpy.data.objects[n]),outer) for a,b in zip(p,q))
    assert sha(source)==prior["sha256"]
    scene=bpy.context.scene
    scene.render.resolution_percentage=100
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    images=[]
    for view,dimensions in zip(prior["renders"],((1080,800),(900,700))):
        camera=scene.camera
        camera.location=view["position"]
        camera.rotation_euler=(Vector(view["focus"])-camera.location).to_track_quat("-Z","Y").to_euler()
        camera.data.lens=view["lens"]
        scene.render.resolution_x,scene.render.resolution_y=dimensions
        path=OUT/view["path"]
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        images.append({**view,"before_sha256":view["sha256"],"sha256":sha(path)})
    result=dict(task="H4-003A",model=str(target.relative_to(ROOT)),sha256=sha(target),baseline=prior["model"],
                baseline_sha256=prior["sha256"],frame_outer_bounds_preserved=records,
                legacy_bars_removed=sorted(removed),altered_existing=[centre],renders=images,
                consultation="pending")
    (OUT/"receipt.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("DOOR_JOINTS_VERIFIED",len(records),len(removed),flush=True)

if __name__=="__main__":
    main()
