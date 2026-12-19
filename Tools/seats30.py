"""Restore Sprint 29 benches and apply Seat30/ParkBench30 in the native district."""
from pathlib import Path
import bpy, bmesh, sys, math, hashlib, json
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P,world_to_sdz as W,AXIS_ALONG as S,AXIS_OUT as D,UP as Z
src=Path(bpy.data.filepath)
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(src)=='d202648154394c60a295ca78f3ede0f7f09ad86d031335ae7660ab4526636896'
out=src.parents[1]/'NativeSeats'
out.mkdir(exist_ok=True)
sc=bpy.context.scene
keys=['V41','E01','E02','E03','E04','E06']
def bounds(o):
 return [(min(a),max(a)) for a in zip(*(W(o.matrix_world@v.co) for v in o.data.vertices))]
def center(o): return Vector([sum(a)/2 for a in bounds(o)])
def one(prefix):
 a=[o for o in sc.objects if o.name.startswith(prefix) and not o.hide_render]
 assert len(a)==1,(prefix,len(a))
 return a[0]
park=one('YARD033 :: DogPark Sand')
park.data=park.data.copy()
picked={}
for v in park.data.vertices:
 s,d,z=W(park.matrix_world@v.co)
 x,y=s+6.45,d-31.50
 if -1.47<=x<=.9 and abs(y)<=.29 and .005<=z<=.91:
  picked[v.index]=x
  v.co=park.matrix_world.inverted()@P(-6.66-y,28.67+x,z)
assert all(len({i in picked for i in p.vertices})==1 for p in park.data.polygons)
tris=sum(len(p.vertices)-2 for p in park.data.polygons if p.vertices[0] in picked)
print('park',len(picked),tris,flush=True)
assert tris==164 and sum(x<-1 for x in picked.values())>=12
park.data.update()
# The Sprint20 winter cap was already offset from the old bench.
snow=one('Season_Winter_Snow :: SEASON003 :: Roof, Canopy, Bench')
snow.data=snow.data.copy()
cap=set()
for v in snow.data.vertices:
 s,d,z=W(snow.matrix_world@v.co)
 if abs(s+5.8)<.85 and abs(d-31.8)<.23 and .46<z<.6:
  cap.add(v.index)
  v.co=snow.matrix_world.inverted()@P(-6.62-(d-31.8)*.85,28.67+s+5.8,z-.01)
assert len(cap)==8
assert all(len({i in cap for i in p.vertices})==1 for p in snow.data.polygons)
snow.data.update()
sources={}
def library(path):
 f=src.parents[2]/'Sprint29'/path
 sources[path]=sha(f)
 with bpy.data.libraries.load(str(f)) as (lib,dst):
  names=list(lib.objects)
  dst.objects=names[:]
 return dict(zip(names,dst.objects))
parts=library('Arms/Seats.blend')
curbs=library('BenchFixed/Q07All.blend')
assert len(parts)==109
arms=next(o for n,o in parts.items() if ' :: Cylinder.' not in n and ' :: Bark.' not in n)
sc.collection.objects.link(arms)
bpy.context.view_layer.update()
bm=bmesh.new()
bm.from_mesh(arms.data)
bm.verts.ensure_lookup_table()
assert len(bm.verts)==2400
bmesh.ops.delete(bm,geom=list(bm.verts)[400:800],context='VERTS')
bm.to_mesh(arms.data)
bm.free()
arms.name='S30 Curved rails E1-E5'
profile=[(0,.044,.042),(.024,.044,.042),(.05,.012,.026),(.11,-.008,.023),(.19,-.012,.023),(.27,.002,.027),(.33,.027,.036),(.38,.024,.043),(.422,0,.033)]
def attach(bm,name,mat):
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges)
 mesh=bpy.data.meshes.new(name)
 bm.to_mesh(mesh)
 bm.free()
 mesh.materials.append(mat)
 obj=bpy.data.objects.new(name,mesh)
 sc.collection.objects.link(obj)
 return obj
centers={}
for key in keys:
 border=one(key+' :: Q07 lawn')
 old=center(border)
 m=curbs[border.name].data
 m.materials.clear()
 for mat in border.data.materials:m.materials.append(mat)
 border.data=m
 assert (center(border)-old+Vector((.5,0,0))).length<.001,(key,center(border),old)
 s,d,z=[a[1] for a in bounds(border)]
 bm=bmesh.new()
 def tile(x,y,w,l):
  for v in bmesh.ops.create_cube(bm,size=1)['verts']:
   a,b,h=v.co
   v.co=P(x+a*(w-.004),y+b*(l-.004),z+.006+h*.012)
 for j in range(4):tile(s-.09,d-.35-(j+.5)*.19,.18,.19)
 for j in range(3):
  for k in range(2):tile(s-(j+.5)*.68/3,d-(k+.5)*.175,.68/3,.175)
 attach(bm,'S30 Coping '+key,border.data.materials[0])
 centers[key]=list(center(one(key+' :: Bark.015')))
 count=0
 for n,part in parts.items():
  if not n.startswith(key+' :: '):continue
  o=sc.objects[n]
  count+=1
  if key=='E01':
   o.hide_render=o.hide_viewport=True
   continue
  t=o.matrix_world.copy()
  t.translation+=D*.145
  o.matrix_world=t
 assert count==18
 bpy.context.view_layer.update()
 if key=='E01':continue
 bm=bmesh.new()
 for num in (1,2,5,6):
  leg=one(key+' :: Cylinder.%03d'%num)
  a,b,_=center(leg)
  h=bounds(leg)[2][0]
  assert abs(h-.14592)<.001
  leg.hide_viewport=leg.hide_render=True
  prev=None
  for level,bend,r in profile:
   ring=[bm.verts.new(P(a+r*math.cos(j*math.pi/6),b+bend*(1 if num%2==0 else -.55)+r*math.sin(j*math.pi/6),h+level)) for j in range(12)]
   if prev is None:bm.faces.new(ring)
   else:
    for j in range(12):bm.faces.new([prev[j-1],prev[j],ring[j],ring[j-1]]).smooth=True
   prev=ring
  bm.faces.new(ring)
 feet=attach(bm,'S30 Feet '+key,arms.data.materials[0])
 assert abs(s-.18-bounds(feet)[0][1]-.072)<.002
 assert abs(d-.35-bounds(feet)[1][1]-.389)<.002
bpy.context.preferences.filepaths.save_version=0
dest=out/'District30Seats.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
(out/'report.json').write_text(json.dumps(dict(source=sha(src),libraries=sources,sha=sha(dest),centers=centers,parkTris=tris,indices=list(picked),snow=sorted(cap)),indent=2))
print('SUCCESS',sha(dest))
