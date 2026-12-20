"""Blender background, run on the saved PathsV2 candidate. Summer massing only."""
from pathlib import Path
import bpy, bmesh, json, hashlib, random, math
from mathutils import Vector,Matrix
root=Path.cwd()
out=root/'Evidence/Sprint30/Grove'
out.mkdir(exist_ok=True)
sc=bpy.context.scene
src=Path(bpy.data.filepath)
dest=out/'District30Grove.blend'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
prior=json.loads((out.parent/'PathsV2/ledger.json').read_bytes())
data=root/'References/OSM/district-normalized.json'
assert not dest.exists() and sha(src)==prior['sha'] and sha(data)==prior['source']
trees={f['id']:f['geometry']['coordinates'] for f in json.loads(data.read_bytes())['features'] if f['tags'].get('natural')=='tree'}
assert len(trees)==45
# Ray test the existing scene before adding any instances. Exclude hidden archive objects.
hidden=[o for o in sc.objects if o.hide_render and not o.hide_viewport and o.type=='MESH']
for o in hidden:o.hide_viewport=True
dg=bpy.context.evaluated_depsgraph_get()
accepted={}
rejected={}
for k,(x,y) in trees.items():
 for dx,dy in [(0,0),(.45,0),(-.45,0),(0,.45),(0,-.45)]:
  ok,p,n,i,o,m=sc.ray_cast(dg,Vector((x+dx,y+dy,110)),Vector((0,0,-1)))
  if not ok or o.name!='District Ground' or abs(p.z+.15)>.01:
   rejected[k]=o.name if ok else 'void'
   break
 else:accepted[k]=(x,y,-.15)
for o in hidden:o.hide_viewport=False
print('SITES',len(accepted),rejected)
assert accepted
col=bpy.data.collections.new('S30 | OSM trees summer')
sc.collection.children.link(col)
col['source']=sc.objects['S30 | Mapped walks']['source']
mats=[]
for name,rgb in [('bark',(.12,.078,.048)),('shade',(.052,.126,.034)),('leaf',(.107,.195,.054)),('tips',(.16,.244,.082))]:
 mat=bpy.data.materials.new('S30 Grove '+name)
 mat.diffuse_color=(*rgb,1)
 mats.append(mat)
def prototype(j):
 rng=random.Random(310+j)
 bm=bmesh.new()
 def branch(a,b,r):
  d=b-a
  mat=Matrix.Translation((a+b)*.5)@d.to_track_quat('Z','Y').to_matrix().to_4x4()
  bmesh.ops.create_cone(bm,cap_ends=True,segments=7,radius1=r,radius2=r*.58,depth=d.length,matrix=mat)
 branch(Vector((0,0,0)),Vector((.12,0,6)),.19)
 for i in range(8):
  a=i*2.4
  b=Vector((math.cos(a)*1.25,math.sin(a)*1.25,4.2+i*.42))
  branch(Vector((.06,0,b.z-2.2)),b,.087)
  vs=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)['verts']
  for v in vs:
   v.co=b+Vector((v.co.x*1.67,v.co.y*1.67,v.co.z*2.05))*rng.uniform(.83,1.12)
  for f in {f for v in vs for f in v.link_faces}:f.material_index=1+int(i>=3)+int(i>=6)
 mesh=bpy.data.meshes.new('S30 Grove type '+str(j))
 bm.to_mesh(mesh)
 bm.free()
 for m in mats:mesh.materials.append(m)
 return mesh
types=[prototype(j) for j in range(3)]
for i,(k,p) in enumerate(accepted.items()):
 rng=random.Random(k)
 o=bpy.data.objects.new('S30 tree '+k,types[i%3])
 col.objects.link(o)
 o['tree_id']=k
 o.location=p
 o.rotation_euler.z=rng.random()*math.tau
 w=rng.uniform(.72,.93)
 o.scale=(w,w,rng.uniform(.78,1.17))
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
(out/'trees.json').write_text(json.dumps(dict(parent=sha(src),sha=sha(dest),accepted=accepted,rejected=rejected),indent=2))
print('SUCCESS',len(accepted))