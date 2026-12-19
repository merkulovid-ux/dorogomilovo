"""Native rooftop recess study. Preserve the full gallery and all window meshes."""
import bpy,bmesh,sys,hashlib,json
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
def digest(obj):
 return hashlib.sha256(b''.join(bytes(v.co.to_tuple().__repr__(),'ascii') for v in obj.data.vertices)).hexdigest()
check={x.name:digest(x) for x in sc.objects if x.type=='MESH' and (x.name.startswith('House4 facade —') or x.name in ('REF066F','REF066FDoors'))}
assert len(check)>6
assert check==r['protected']
o=next(x for x in sc.objects if x.name.startswith('H4010D :: Courtyard Upper'))
assert len(o.data.polygons)==r['source_faces']-12
dg=bpy.context.evaluated_depsgraph_get()
for x,z,depth in [(0,32.31,-.39),(-.35,32.31,-.11),(.35,32.31,-.11),(0,32.83,-.11),(0,31.79,.035)]:
 hit,p,_,_,obj,_=sc.ray_cast(dg,P(42.37+x,.1,z),(P(0,-1)-P(0,0)).normalized(),distance=1)
 print('probe',x,z,obj.name if hit else '-',W(p),flush=True)
 assert hit and abs(W(p)[1]-depth)<.001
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
view('detail',(44.1,3.8,31.72),(42.37,-.15,32.32),59)
view('long',(47,20,20),(42.37,0,26.8),32)
view('short',(26,13,22),(30,0,26.3),30)
view('e5',(18,21,17),(19,0,23),26)
cam.data.type='ORTHO'
cam.data.sensor_fit='HORIZONTAL'
cam.data.ortho_scale=122
cam.data.shift_y=0
cam.data.shift_x=0
cam.location=P(53,15,26)
cam.rotation_euler=(P(53,0,26)-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=3600
sc.render.resolution_y=550
sc.render.filepath=str(out/'axes.png')
bpy.ops.render.render(write_still=True)
print('SUCCESS')
