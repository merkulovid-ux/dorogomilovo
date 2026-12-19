import bpy,bmesh,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P
src=Path(bpy.data.filepath);out=src.parents[1]/'Hinge2'
assert hashlib.sha256(src.read_bytes()).hexdigest()==json.loads((src.parent/'court.json').read_text())[src.name]
sc=bpy.context.scene
o=sc.objects['S30 Garage end and hinges']
m=o.data

assert len(m.vertices)==32*32+16,len(m.vertices)
import bmesh
bm=bmesh.new();bm.from_mesh(m)
groups=[];seen=set()
for v in bm.verts:
 if v in seen:continue
 g={v};st=[v]
 while st:
  a=st.pop()
  for e in a.link_edges:
   q=e.other_vert(a)
   if q not in g:g.add(q);st.append(q)
 seen.update(g)
 if all(f.material_index==2 for x in g for f in x.link_faces):groups.append(sorted(x.index for x in g))
def long_axis(plate,center):
 a=max((m.vertices[e.vertices[0]].co-m.vertices[e.vertices[1]].co for e in m.edges if all(i in plate for i in e.vertices)),key=lambda v:v.length)
 assert abs(a.length-.17)<.0001
 a.normalize()
 return a if a.dot(mid(plate)-center)>0 else -a
def mid(g):return sum((m.vertices[i].co for i in g),Vector())/len(g)
pins=[g for g in groups if len(g)==24]
plates=[g for g in groups if len(g)==8]
assert len(pins)==len(plates)==32
before=[v.co.copy() for v in m.vertices]
seen=set()
for pin in pins:
 center=mid(pin)
 plate=min(plates,key=lambda g:(mid(g)-center).length)
 assert .07<(mid(plate)-center).length<.074
 axis=long_axis(plate,center)
 for i in plate:
  v=m.vertices[i];x=(v.co-center).dot(axis)
  if x<0:
   assert -.0141<x<-.0139 and i not in seen
   seen.add(i);v.co-=axis*x
assert len(seen)==128 and sum(v.co!=before[v.index] for v in m.vertices)==128
m.update();bm.free()
dest=out/'District30Hardware.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
print('SUCCESS',len(seen),hashlib.sha256(dest.read_bytes()).hexdigest())
cam=sc.camera
sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_cavity=True
sc.render.resolution_percentage=85
cam.data.clip_start=.01;cam.data.angle_y=.59
for label,d in [('first',42.12),('last',62.38)]:
 x=30.25+2.473982*(d-41.97347)/20.564775
 cam.location=P(x+.82,d+.3,1.86)
 cam.rotation_euler=(P(x+.15,d,1.77)-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
