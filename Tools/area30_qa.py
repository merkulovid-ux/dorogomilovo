"""Read the five existing Area30 meshes without running Unity."""
import bpy,bmesh,sys,struct,re,json,hashlib
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P,world_to_sdz as W
src=Path(bpy.data.filepath)
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
out=src.parent
r=json.loads((out/'report.json').read_text())
assert sha(src)==r['sha']
sc=bpy.context.scene
assert len(bpy.data.collections['S30 Area30'].objects)==5
for key,entry in r['objects'].items():
 o=sc.objects['S30 '+key]
 assert (o.location-P(*entry['sdz'])).length<.001
 assert abs(min(v.co.z for v in o.data.vertices))<.001
 assert len(o.data.polygons)==entry['tris']
 assert [sum(p.material_index==i for p in o.data.polygons) for i in range(4)]==entry['slots']
 if key.startswith('River'):
  assert 10.74<o.dimensions.z<10.78
  assert max(W(o.matrix_world@v.co)[0] for v in o.data.vertices)<90.5
 if key=='Podium30':assert entry['slots'][2]==4*288
 if key=='Cabinets30':assert entry['slots'][3]==4*12
for k in (0,.5,1,0):
 sc['ShopDusk']=k
 sc.update_tag()
 sc.frame_set(sc.frame_current)
 assert abs(bpy.data.materials['Area30 Opal'].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value-6*k)<.001
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'
sc.display.shading.color_type='MATERIAL'
sc.display.shading.show_cavity=True
sc.display.shading.cavity_type='BOTH'
sc.display.render_aa='8'
sc.render.resolution_x=800
sc.render.resolution_y=480
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
cam=sc.camera
def view(name,pos,aim,lens):
 cam.data.type='PERSP'
 cam.data.lens=lens
 cam.location=P(*pos)
 cam.rotation_euler=(P(*aim)-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
import math
dg=bpy.context.evaluated_depsgraph_get()
choices=[]
for j in range(24):
 a=(j+.5)*math.pi/12
 pos=(138+5*math.cos(a),37.48+5*math.sin(a),3.12)
 ok=True
 for x,y,z in [(0,0,2.1),(0,0,4.1),(.59,0,4.963),(-.59,0,4.963),(0,.59,4.963),(0,-.59,4.963)]:
  v=P(138+x,37.48+y,z)-P(*pos)
  hit,_,_,_,o,_=sc.ray_cast(dg,P(*pos),v.normalized(),distance=v.length+.1)
  if not hit or o.name!='S30 Podium30':ok=False;break
 if ok:choices.append((abs(abs(math.sin(a)*math.cos(a))-.35),j,pos))
print('angles',[j for _,j,_ in choices],flush=True)
_,j,pos=min(choices)
view('podium',pos,(138,37.48,3.54),27)
view('globes',pos,(138,37.48,4.73),74)
print('SUCCESS',pos)
view('boxes',(51,-34.2,1.56),(53,-30,.81),44)
for l,s in zip('ABC',[21,55,88]):
 view(l,(s-9,-47,1.65),(s,-37,5.4),25)
view('overview',(12,-61,14),(65,-35,4),31)
print('SUCCESS')
