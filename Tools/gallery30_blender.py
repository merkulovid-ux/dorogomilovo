"""Native rooftop recess study. Preserve the full gallery and all window meshes."""
import bpy,bmesh,sys,hashlib,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P,world_to_sdz as W
src=Path(bpy.data.filepath)
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(src)=='16059eb7e1db599210f2c8ac6482569f058c28314117e5246b26742beb913c38'
sc=bpy.context.scene
o=next(x for x in sc.objects if x.name.startswith('H4010D :: Courtyard Upper'))
def local(v):
 s,d,z=W(o.matrix_world@v.co)
 return s-42.37,d,z
def fits(v,span):
 return all(min(abs(a-b) for b in pair)<.006 for a,pair in zip(local(v),span))
bm=bmesh.new()
bm.from_mesh(o.data)
groups=[]
for span in [((-3.4,3.4),(-4.6,-.11),(31.65,33.10)),((-.34,.34),(-.13,-.06),(31.82,32.82))]:
 faces=[f for f in bm.faces if all(fits(v,span) for v in f.verts)]
 verts={v for f in faces for v in f.verts}
 print(len(faces),len(verts),set(f.material_index for f in faces),flush=True)
 assert sum(len(f.verts)-2 for f in faces)==12 and len(verts)==8
 assert all(f in faces for v in verts for f in v.link_faces)
 groups.append((verts,o.data.materials[faces[0].material_index]))
out=src.parents[1]/'GalleryNative'
out.mkdir(exist_ok=True)
def digest(obj):
 return hashlib.sha256(b''.join(bytes(v.co.to_tuple().__repr__(),'ascii') for v in obj.data.vertices)).hexdigest()
check={x.name:digest(x) for x in sc.objects if x.type=='MESH' and (x.name.startswith('House4 facade —') or x.name in ('REF066F','REF066FDoors'))}
assert len(check)>6
old=len(bm.faces)
for vs,_ in groups:bmesh.ops.delete(bm,geom=list(vs),context='VERTS')
assert len(bm.faces)==old-12
o.data=o.data.copy()
bm.to_mesh(o.data)
bm.free()
bm=bmesh.new()
def loop(a,b,y,c,e):
 return [bm.verts.new(P(42.37+x,y,z)) for x,z in [(a,c),(b,c),(b,e),(a,e)]]
def bridge(a,b):
 for i in range(4):bm.faces.new([a[i-1],a[i],b[i],b[i-1]])
rear=loop(-3.4,3.4,-4.6,31.65,33.10)
front=loop(-3.4,3.4,-.11,31.65,33.10)
rim=loop(-.34,.34,-.11,31.82,32.82)
back=loop(-.34,.34,-.39,31.82,32.82)
bm.faces.new(rear)
bridge(rear,front)
bridge(front,rim)
bridge(rim,back)
bm.faces.new(back).material_index=1
sill=loop(-.38,.38,-.11,31.78,31.82)
edge=loop(-.38,.38,.035,31.766,31.806)
for a in [sill,edge]:bm.faces.new(a).material_index=2
bridge(sill,edge)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert all(e.is_manifold for e in bm.edges)
uv=bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
 if all(v in sill+edge for v in f.verts):f.material_index=2
 points=[W(l.vert.co) for l in f.loops]
 axis=min(range(3),key=lambda j:max(p[j] for p in points)-min(p[j] for p in points))
 for l,p in zip(f.loops,points):
  l[uv].uv=(p[1 if axis==0 else 0]/2.4,p[1 if axis==2 else 2]/2.4)
mesh=bpy.data.meshes.new('S30 Attic recess')
bm.to_mesh(mesh)
bm.free()
for mat in (groups[0][1],groups[1][1],o.data.materials[5]):mesh.materials.append(mat)
n=bpy.data.objects.new(mesh.name,mesh)
sc.collection.objects.link(n)
n['placement']='Provisional S42.37, source 094208 F0009'
dest=out/'District30Gallery.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
(out/'report.json').write_text(json.dumps(dict(parent=sha(src),sha=sha(dest),protected=check,source_faces=old),indent=2))
print('SUCCESS',sha(dest),len(check))
