"""Read the five existing Area30 meshes without running Unity."""
import bpy,bmesh,sys,struct,re,json,hashlib
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P,world_to_sdz as W
src=Path(bpy.data.filepath)
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(src)=='f7498846c2cd45f3dcbdb392034a07a0a8c9e81ad87e1f47d156b4a7d5de0078'
sc=bpy.context.scene
coords=dict(Podium30=(138,37.48,1.44),River30A=(21,-36.34,.065),River30B=(55,-36.34,.065),River30C=(88,-36.34,.065),Cabinets30=(53,-30,.065))
dg=bpy.context.evaluated_depsgraph_get()
def below(s,d,z):
 hit,p,_,_,o,_=sc.ray_cast(dg,P(s,d,z),Vector((0,0,-1)),distance=18)
 return (o.name,round(p.z,4)) if hit else (None,None)
for k,(s,d,z) in coords.items():
 print(k,below(s,d,14),below(s,d,z+.5),flush=True)
out=src.parents[1]/'Area'
out.mkdir(exist_ok=True)
report={'parent':sha(src),'objects':{}}
col=bpy.data.collections.new('S30 Area30')
sc.collection.children.link(col)
mats=[]
for name,rgb in [('Dark',(.043,.047,.058)),('Grey',(.31,.33,.32)),('Opal',(.9,.89,.82)),('Enamel',(.25,.32,.28))]:
 m=bpy.data.materials.new('Area30 '+name)
 m.diffuse_color=(*rgb,1)
 m.use_nodes=True
 node=m.node_tree.nodes.get('Principled BSDF')
 node.inputs['Base Color'].default_value=m.diffuse_color
 node.inputs['Roughness'].default_value=.56
 if name=='Opal':
  node.inputs['Emission Color'].default_value=(1,.89,.72,1)
  dr=node.inputs['Emission Strength'].driver_add('default_value').driver
  v=dr.variables.new()
  v.name='dusk'
  v.targets[0].id_type='SCENE'
  v.targets[0].id=sc
  v.targets[0].data_path='["ShopDusk"]'
  dr.expression='6*dusk'
 mats.append(m)
for key,(s,d,z) in coords.items():
 assert 'S30 '+key not in sc.objects
 support,h=below(s,d,14)
 assert abs(h-z)<.021
 path=Path('Assets/Game/Art/Entry30')/(key+'.asset')
 data=path.read_text()
 def field(k):return re.search(r'(?m)^ +'+k+r': (\w+)',data)[1]
 assert field('m_IndexFormat')=='0' and field('m_Name')==key
 raw=bytes.fromhex(field('_typelessdata'))
 assert len(raw)==24*int(field('m_VertexCount'))==int(field('m_DataSize'))
 verts=[(-x,-u,y) for x,y,u in struct.iter_unpack('<3f12x',raw)]
 buf=bytes.fromhex(field('m_IndexBuffer'))
 faces=[];slots=[]
 for slot,(start,count) in enumerate(re.findall(r'firstByte: (\d+)\s+indexCount: (\d+)',data)):
  assert int(start)==len(faces)*6
  for a,b,c in struct.iter_unpack('<3H',buf[int(start):int(start)+2*int(count)]):
   faces.append((a,c,b))
   slots.append(slot)
 assert len(faces)*6==len(buf) and slot==3
 mesh=bpy.data.meshes.new(key)
 mesh.from_pydata(verts,[],faces)
 for mat in mats:mesh.materials.append(mat)
 for p,i in zip(mesh.polygons,slots):
  p.material_index=i
  p.use_smooth=key=='Podium30' and i==2
 bm=bmesh.new()
 bm.from_mesh(mesh)
 assert all(e.is_manifold for e in bm.edges)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.to_mesh(mesh)
 bm.free()
 assert not mesh.validate()
 obj=bpy.data.objects.new('S30 '+key,mesh)
 col.objects.link(obj)
 obj.location=P(s,d,h)
 report['objects'][key]=dict(asset=sha(path),sdz=[s,d,h],support=support,tris=len(faces),slots=[slots.count(i) for i in range(4)])
dest=out/'District30Area.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
report['sha']=sha(dest)
(out/'report.json').write_text(json.dumps(report,indent=2))
print('SUCCESS',report['sha'])
