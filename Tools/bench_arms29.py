"""Make one additive bench support mesh for the six modeled benches in Gallery28."""
import bpy, json, math
from mathutils import Vector
from pathlib import Path
assert Path(bpy.data.filepath).name=='Gallery28.blend'
out=Path.cwd()/Path('Evidence/Sprint29/Arms')
out.mkdir(exist_ok=True)
s=Vector((53.57,91.37,0)).normalized()
d=Vector((-91.37,53.57,0)).normalized()
up=Vector((0,0,1))
vertices=[]
faces=[]
def bounds(o,axis):
    a=[(o.matrix_world@v.co).dot(axis) for v in o.data.vertices]
    return min(a),max(a)
def sweep(center,path,r):
    n=10
    start=len(vertices)
    for i,(y,z) in enumerate(path):
        a,b=path[max(i-1,0)],path[min(i+1,len(path)-1)]
        normal=(d*(a[1]-b[1])+up*(b[0]-a[0])).normalized()
        for j in range(n):
            angle=math.tau*j/n
            vertices.append(s*center+d*y+up*z+r*(s*math.cos(angle)+normal*math.sin(angle)))
        if i:
            k=start+(i-1)*n
            for j in range(n):
                u,v=k+j,k+(j+1)%n
                faces.append((u,u+n,v+n,v))
    faces.extend([tuple(range(start,start+n)),tuple(reversed(range(len(vertices)-n,len(vertices))))])
for key in ['V41','E01','E02','E03','E04','E06']:
    def obj(name):
        return bpy.data.objects[key+' :: '+name]
    for num in (4,8):
        arm=obj('Cylinder.%03d'%num)
        leg=obj('Cylinder.%03d'%(num-2))
        center=sum(bounds(arm,s))/2
        y=bounds(arm,d)[1]
        z=sum(bounds(arm,up))/2
        foot=sum(bounds(leg,d))/2
        seat=bounds(obj('Bark.015'),up)[1]
        assert abs(foot-y+.1)<.002 and abs(z-seat-.1975)<.002
        # Rounded return penetrates the front slat and meets the front leg.
        path=[(y-.012,z)]
        for i in range(13):
            t=math.pi*i/12
            path.append((y+.072*math.sin(t),z-.073*(1-math.cos(t))))
        path.extend([(y-.035,z-.15),(foot+.017,seat+.036),(foot,seat+.017),(foot,seat-.064)])
        sweep(center,path,.019)
        # Under-seat rail joins the two existing legs to the slats.
        sweep(center,[(foot-.397,seat-.059),(foot+.035,seat-.059)],.024)
mesh=bpy.data.meshes.new('Q07 bench arm returns')
mesh.from_pydata(vertices,[],faces)
mesh.update()
import bmesh
bm=bmesh.new()
bm.from_mesh(mesh)
assert all(e.is_manifold for e in bm.edges)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
mesh.calc_loop_triangles()
o=bpy.data.objects.new(mesh.name,mesh)
mesh.materials.append(arm.data.materials[0])
bpy.data.libraries.write(str(out/'Supports.blend'),{o},compress=True)
payload=dict(vertices=[dict(x=-p.x,y=p.z,z=-p.y) for p in vertices],
             indices=[i for tri in mesh.loop_triangles for i in reversed(tri.vertices)])
(out/'supports.json').write_text(json.dumps(payload))
print(len(vertices),len(payload['indices'])//3)

# Library for replacement, not an overlay on the old wood and iron.
parts={o}
for item in bpy.context.scene.objects:
    if item.name[:3] in ('V41','E01','E02','E03','E04','E06') and (' :: Cylinder.' in item.name or ' :: Bark.' in item.name):
        tr=item.matrix_world.copy()
        item.parent=None
        item.matrix_world=tr
        parts.add(item)
assert len(parts)==109
for item in parts:
    item.location+=.145*d
bpy.data.libraries.write(str(out/'Seats.blend'),parts,compress=True)
