"""F0009 trial only. Rebuild E6 upper levels in a separate district copy."""
import bpy,bmesh,json,sys,hashlib,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P,world_to_sdz as W,AXIS_ALONG as S
src=Path(bpy.data.filepath)
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
out=src.parent
r=json.loads((out/'report.json').read_text())
assert sha(src)==r['sha']
sc=bpy.context.scene
assert all(sc.objects[k].hide_render for k in r['hidden'])
dg=bpy.context.evaluated_depsgraph_get()
def probe(s,z):
 hit,p,_,_,o,_=sc.ray_cast(dg,P(s,1.4,z),(P(0,-1)-P(0,0)).normalized(),distance=2)
 assert hit,(s,z)
 return o.name
for k,z in enumerate([24.55,27.80]):
 for s in (10.187,6.539,3.36,-2.993,-6.17):
  for h in (1.19,1.91):
   name=probe(s+.13,z+h)
   assert name==('Trial E6 Doors'+str(k)) or (s==10.187 and 'D-walkway-access' in name),(s,z,h,name)
 assert probe(.184,z-.55)=='Trial E6 Stair'+str(k)
assert probe(-9.28,28.5)=='Trial E6 Corner'
for side,modes in [('L','WWWOOWO'),('R','BOOBWWO')]:
 for i,m in enumerate(modes):
  s=35.145 if side=='L' else 24.54
  z=7.16+3.25*i
  k='Trial E6 Short '+side+str(i+1)+' '+m
  assert k in sc.objects
  hit,p,_,_,o,_=sc.ray_cast(dg,P(s+.19,1.5,z+1.67),(P(0,-1)-P(0,0)).normalized(),distance=.67)
  assert hit==(m!='O'),(k,hit,o.name if hit else '')
for z in [23.41,26.66]:
 obj=sc.objects['REF066F']
 xs=[s for s,d,h in (W(obj.matrix_world@v.co) for v in obj.data.vertices) if abs(h-z)<.1]
 assert abs(min(xs)-25.92)<.05 and abs(max(xs)-33.77)<.05
print('E6 and balcony probes passed')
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
sc.display.shading.show_shadows=False
sc.render.resolution_x=1280
sc.render.resolution_y=720
cam.data.sensor_fit='HORIZONTAL'
view('front',(1.1,29,26),(1.1,0,26),41)
view('below',(18,21,12),(1.3,0,26.8),39)
view('end',(-14,12,22),(-6,0,26),35)
view('joint',(12,5,23),(9.8,0,25),30)
view('all',(12,49,17),(12,0,17),30)
view('pair',(30,44,18),(30,0,18),32)
view('tops',(27,19,21),(29.9,0,25.9),42)
view('door',(20.5,8,24),(24.6,0,27.7),39)
print('SUCCESS')