import bpy,json,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P,world_to_sdz
sc=bpy.context.scene
out=Path('Evidence/Sprint30/Garage').resolve()
out.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='District30Store.blend'
import bmesh,hashlib
from math import sin,cos,pi
def mat(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 n.inputs['Base Color'].default_value=m.diffuse_color
 n.inputs['Roughness'].default_value=.65
 return m
blue=mat('S30 faded blue steel',(.174,.236,.275))
green=mat('S30 eave',(.055,.105,.079))
hinge=mat('S30 hinge',(.12,.128,.116))
paint=mat('S30 warm grey leaf',(.52,.502,.45))
up=Vector((0,0,1))
bm=bmesh.new()
def box(c,x,y,w,d,h,i):
 r=bmesh.ops.create_cube(bm,size=1)
 for v in r['verts']:
  a,b,z=v.co;v.co=c+x*(a*w)+y*(b*d)+up*(z*h)
 for f in {f for v in r['verts'] for f in v.link_faces}:f.material_index=i
def wall(d):return 30.25+2.473982*(d-41.97347)/20.564775
count=0;gaps=[];doors=[]
for o in sc.objects:
 if not o.name.startswith(('G-SW gate ','G-SW vertical gate seam')):continue
 assert len(o.data.vertices)==8
 o.data=o.data.copy()
 inv=o.matrix_world.inverted()
 pts=[]
 for v in o.data.vertices:
  s,d,z=world_to_sdz(o.matrix_world@v.co)
  assert 32<s<36 and 41.9<d<62.6
  s-=4.64602*(62.538245-d)/20.564775
  v.co=inv@P(s,d,z);pts.append(d);gaps.append(s-wall(d))
 o.data.update();count+=1
 if 'placeholder' in o.name:
  doors.append((min(pts),max(pts)))
  o.data.materials[0]=paint
assert count==48 and len(doors)==8,(count,len(doors))
print('GAPS',min(gaps),max(gaps))
assert min(gaps)>-.01 and max(gaps)<.16
axis=(P(wall(60),60,0)-P(wall(44),44,0)).normalized()
normal=axis.cross(up)
if normal.dot(P(1,0,0)-P(0,0,0))<0:normal=-normal
for lo,hi in doors:
 for d,sign in [(lo+.065,1),(hi-.065,-1)]:
  for z in (.45,1.77):
   c=P(wall(d),d,z)+normal*.126
   box(c+axis*(.071*sign),axis,normal,.17,.028,.068,2)
   r=bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=.028,radius2=.028,depth=.17)
   for v in r['verts']:v.co+=c+normal*.013
   for f in {f for v in r['verts'] for f in v.link_faces}:f.material_index=2
# Remove only the two former applied panels and the small hood. Keep the lamp and all cables.
for prefix,indices in [('YARD013 :: Garage Roofs',range(264,270)),('YARD029 :: Face2',range(12))]:
 o=next(o for o in sc.objects if o.name.startswith(prefix))
 b=bmesh.new();b.from_mesh(o.data);b.faces.ensure_lookup_table()
 vs={v for i in indices for v in b.faces[i].verts}
 assert len(vs)==(8 if prefix.startswith('YARD013') else 16)
 assert all(23.9<s<30 and 40.9<d<41.8 and .07<z<2.36 for s,d,z in (world_to_sdz(o.matrix_world@v.co) for v in vs))
 bmesh.ops.delete(b,geom=list(vs),context='VERTS');b.to_mesh(o.data);b.free()
roof=next(o for o in sc.objects if o.name.startswith('YARD013 :: Garage Roofs'))
r=bmesh.new();r.from_mesh(roof.data)
seen=set();trimmed=0;removed=0
for v in list(r.verts):
 if v in seen:continue
 group={v};stack=[v]
 while stack:
  for edge in stack.pop().link_edges:
   for q in edge.verts:
    if q not in group:group.add(q);stack.append(q)
 seen.update(group)
 pts=[world_to_sdz(roof.matrix_world@q.co) for q in group]
 if all(26.9<s<29.7 and 41.1<d<41.95 and z<2.36 for s,d,z in pts):
  assert len(group)==8
  bmesh.ops.delete(r,geom=list(group),context='VERTS');removed+=1
 elif all(21<s<36 and 41.3<d<62.54 and z>2.45 for s,d,z in pts):
  limit=wall(min(d for s,d,z in pts))-.08
  for q,(s,d,z) in zip(group,pts):
   if s>limit:trimmed+=1
   q.co=roof.matrix_world.inverted()@P(min(s,limit),d,z-.012)
print('ROOF',trimmed,removed)
assert trimmed>=12 and removed==2
r.to_mesh(roof.data);r.free()
a=P(23.895,41.285,0);b=P(30.25,41.97347,0);x=(b-a).normalized();y=(P(0,1,0)-P(0,0,0)).normalized()
for z,h,i in ((1.02,2.04,0),(2.195,.31,1)):
 box((a+b)/2+up*z-y*.044,x,y,(b-a).length,.096,h,i)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert all(e.is_manifold for e in bm.edges)
mesh=bpy.data.meshes.new("S30 Garage end and hinges");bm.to_mesh(mesh);bm.free()
for m in [blue,green,hinge]:mesh.materials.append(m)
obj=bpy.data.objects.new(mesh.name,mesh);sc.collection.objects.link(obj)
bev=obj.modifiers.new('Edges','BEVEL');bev.width=.003;bev.segments=2
dest=out/'District30Garage.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.color_type='MATERIAL';sc.display.shading.show_cavity=True
sc.render.resolution_percentage=80
cam=sc.camera
for key,eye,aim in [('turn',(35,36,1.63),(30,42,1.45)),('end',(26.6,34.4,1.6),(26.6,41.4,1.25)),('inside',(37,49,1.64),(31,48,1.25)),('hinges',(32,43.5,1.63),(30.5,44.5,1.5)),('back',(34.7,55,1.8),(31,47,1.3))]:
 cam.data.angle_y=.95;cam.location=P(*eye)
 cam.rotation_euler=(P(*aim)-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(out/(key+'.png'));bpy.ops.render.render(write_still=True)
print('SUCCESS',count,len(doors),hashlib.sha256(dest.read_bytes()).hexdigest())
