"""Blender counterpart of Park30.cs. Coordinates estimated from 210725."""
from pathlib import Path
import bpy,bmesh,sys,math,json,hashlib
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P
src=Path(bpy.data.filepath)
out=src.parent
sc=bpy.context.scene
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(src)==json.loads((out/'report.json').read_text())['sha']
assert 'S30 Park lamp' not in sc.objects
origin=P(-7.8,29.12,.046)
bm=bmesh.new()
def profile(n,rings,slot=0,spoke=None):
 prev=None
 for i,(z,r) in enumerate(rings):
  ring=[]
  for j in range(n):
   a=math.tau*(j+.5)/n
   p=Vector((math.cos(a)*r,math.sin(a)*r,z))
   if spoke is not None:p+=spoke*(.205 if i else .135)
   ring.append(bm.verts.new(p))
  if prev:
   for j in range(n):
    f=bm.faces.new([prev[j-1],prev[j],ring[j],ring[j-1]])
    f.material_index=slot
    f.smooth=n==12
  else:bm.faces.new(ring[::-1]).material_index=slot
  prev=ring
 bm.faces.new(ring).material_index=slot
profile(12,[(0,.148),(.13,.148),(.18,.109),(.45,.085),(.49,.096),(.55,.056),(2.47,.042),(2.5,.069),(2.56,.063),(2.65,.14)])
profile(6,[(2.64,.159),(2.71,.159)])
profile(6,[(2.71,.134),(3.04,.201)],1)
for i in range(6):
 a=math.tau*(i+.5)/6
 profile(6,[(2.703,.012),(3.052,.014)],spoke=Vector((math.cos(a),math.sin(a),0)))
profile(6,[(3.04,.238),(3.079,.238),(3.21,.048)])
profile(8,[(3.207,.047),(3.26,.032),(3.33,.008)])
assert all(e.is_manifold for e in bm.edges)
mesh=bpy.data.meshes.new('S30 Park lamp')
bm.to_mesh(mesh)
bm.free()
obj=bpy.data.objects.new(mesh.name,mesh)
sc.collection.objects.link(obj)
obj.location=origin
for name,color in [('Iron',(.026,.031,.034,1)),('Glass',(.71,.74,.68,1))]:
 m=bpy.data.materials.new('S30 Park '+name)
 m.diffuse_color=color
 m.use_nodes=True
 node=m.node_tree.nodes.get('Principled BSDF')
 node.inputs['Base Color'].default_value=color
 if name=='Iron':node.inputs['Metallic'].default_value=.65
 else:
  node.inputs['Emission Color'].default_value=(1,.72,.4,1)
  driver=node.inputs['Emission Strength'].driver_add('default_value').driver
  v=driver.variables.new()
  v.name='dusk'
  v.targets[0].id_type='SCENE'
  v.targets[0].id=sc
  v.targets[0].data_path='["ShopDusk"]'
  driver.expression='5*dusk'
 mesh.materials.append(m)
dest=out/'District30Park.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
print('SUCCESS',sha(dest))
