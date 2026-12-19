import bpy,json,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P,world_to_sdz
sc=bpy.context.scene
out=Path('Evidence/Sprint30/Garage').resolve()
out.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='District30Garage.blend'
import bmesh,math,random,hashlib
from collections import Counter
def get(prefix):return next(o for o in sc.objects if o.name.startswith(prefix))
def material(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 n.inputs['Base Color'].default_value=m.diffuse_color;n.inputs['Roughness'].default_value=.68
 return m
def groups(bm):
 seen=set()
 for v in bm.verts:
  if v in seen:continue
  g={v};st=[v]
  while st:
   for e in st.pop().link_edges:
    for q in e.verts:
     if q not in g:g.add(q);st.append(q)
  seen.update(g);yield g
f=get('YARD010A :: Fence with single entrance')
before=[tuple(v.co) for v in f.data.vertices]
f.data.materials.append(material('S30 faded rose posts',(.318,.135,.141)))
f.data.materials.append(material('S30 graphite infill',(.053,.046,.048)))
bm=bmesh.new();bm.from_mesh(f.data)
counts=Counter()
for g in groups(bm):
 pts=[world_to_sdz(f.matrix_world@v.co) for v in g]
 if min(s for s,d,z in pts)<2.7:continue
 dim=tuple(round(max(l)-min(l),3) for l in zip(*pts))
 idx=2 if dim[0]==.02 else 1
 counts[idx]+=1
 for v in g:
  for face in v.link_faces:face.material_index=idx
assert counts=={1:23,2:189},counts
bm.to_mesh(f.data);bm.free()
assert before==[tuple(v.co) for v in f.data.vertices]
# Legacy boards and supports overlap both new boards. Keep separate assets hidden for rollback.
hidden=[]
for o in sc.objects:
 if o.type!='MESH' or not o.name.startswith(('Target vertical','Target horizontal','Edge vertical','Edge horizontal','Backboard','YARD010B :: Court Metal','YARD010B :: Court Red roof')):continue
 if all(57<s<74 and 29<d<31 and -.01<z<3.41 for s,d,z in (world_to_sdz(o.matrix_world@v.co) for v in o.data.vertices)):
  o.hide_render=True;o.hide_set(True);hidden.append(o.name)
assert len(hidden)==11,hidden
south=get('YARD017 :: Footpath, Thuja, Birch Curb & South Backboard')
south.data=south.data.copy()
bm=bmesh.new();bm.from_mesh(south.data)
old=[v for v in bm.verts if (lambda s,d,z:57<s<59 and 29<d<31 and 2.5<z<3.41)(*world_to_sdz(south.matrix_world@v.co))]
assert len(old)==72 and all(all(q in old for q in e.verts) for v in old for e in v.link_edges)
bmesh.ops.delete(bm,geom=old,context='VERTS');bm.to_mesh(south.data);bm.free()
court=get('YARD034 :: Sports Court')
court.data.materials[0].diffuse_color=(.042,.045,.049,1)
court.data.materials[1].diffuse_color=(.031,.034,.037,1)
court.data.materials[3].diffuse_color=(.64,.148,.023,1)
# Replace the two solid rim plates with open hoops, retaining the board position.
bm=bmesh.new();bm.from_mesh(court.data)
rims=[g for g in groups(bm) if all(p.material_index==3 for v in g for p in v.link_faces)]
assert len(rims)==2
inv=court.matrix_world.inverted()
for g in rims:
 assert len(g)==8
 center=sum((court.matrix_world@v.co for v in g),Vector())/8
 print('RIM',world_to_sdz(center))
 bmesh.ops.delete(bm,geom=list(g),context='VERTS')
 rings=[]
 for i in range(32):
  t=math.tau*i/32;r=[]
  for j in range(8):
   a=math.tau*j/8;rad=.22+.011*math.cos(a)
   r.append(bm.verts.new(inv@(center+Vector((rad*math.cos(t),rad*math.sin(t),.011*math.sin(a))))))
  rings.append(r)
 for i in range(32):
  for j in range(8):
   bm.faces.new((rings[i-1][j-1],rings[i][j-1],rings[i][j],rings[i-1][j])).material_index=3
# Complete the two missing vertical sides of each painted target.
for x,sign in ((57.14,1),(74.13,-1)):
 for offset in (-.255,.255):
  verts=bmesh.ops.create_cube(bm,size=1)['verts']
  for v in verts:
   a,b,z=v.co
   v.co=inv@P(x+sign*.036+.02*a,30.17+offset+.05*b,3.18+.36*z)
  for face in {p for v in verts for p in v.link_faces}:face.material_index=2
bm.to_mesh(court.data);bm.free()
a=get('YARD029 :: Green Garage')
verts={i for p in a.data.polygons if p.material_index==6 for i in p.vertices}
assert len(verts)==8
for i in verts:
 v=a.data.vertices[i];x,y,z=world_to_sdz(a.matrix_world@v.co)
 v.co=a.matrix_world.inverted()@P(x,y,.19 if z<.5 else 1.04)
a.data.materials[6].diffuse_color=(.62,.39,.044,1)
post=get('REF066D')
for v in post.data.vertices:
 x,y,z=world_to_sdz(post.matrix_world@v.co)
 if x>30 and y>32.6:
  if abs(z-.149)<.004:z=.20
  elif abs(z-1.07)<.004:z=1.03
  v.co=post.matrix_world.inverted()@P(x,y,z)
post.data.materials[0].diffuse_color=(.32,.34,.34,1)
# Broken border around the existing birch. Do not scatter props across the road.
random.seed(30)
bm=bmesh.new()
for i in range(24):
 if i in (0,1,6,9,10,16,19,23):continue
 t=math.tau*i/24
 r=1.14+random.uniform(-.13,.13)
 c=P(76.65+r*math.cos(t),23.56+r*math.sin(t),.067)
 scale=Vector((random.uniform(.11,.18),random.uniform(.08,.14),random.uniform(.074,.115)))
 for v in bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)['verts']:
  v.co=c+(v.co*scale)*random.uniform(.84,1.12)
mesh=bpy.data.meshes.new('S30 interrupted stone edging');bm.to_mesh(mesh);bm.free()
mesh.materials.append(material('S30 rough grey stone',(.215,.181,.159)))
stones=bpy.data.objects.new(mesh.name,mesh);sc.collection.objects.link(stones)
dest=out/'District30Court.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.color_type='MATERIAL';sc.display.shading.show_cavity=True
sc.render.resolution_percentage=80
cam=sc.camera
for key,eye,aim in [('barrier',(28.2,34.35,1.18),(30.13,32.66,1.02)),('posts',(6.7,30,1.6),(2.87,33,1.3)),('board',(58,20,1.64),(70,29,2.25)),('south',(61,29,2.32),(57,30,3.16)),('hoop',(70,30,2.25),(74,30,3.2)),('rocks',(74,20,1.56),(76.6,23.5,.4)),('approach',(14,34,1.58),(2.9,34,1.5))]:
 cam.data.angle_y=.88;cam.location=P(*eye)
 cam.rotation_euler=(P(*aim)-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.display.shading.color_type='TEXTURE' if key=='barrier' else 'MATERIAL'
 sc.render.filepath=str(out/(key+'.png'));bpy.ops.render.render(write_still=True)
print('SUCCESS',counts,hashlib.sha256(dest.read_bytes()).hexdigest())
