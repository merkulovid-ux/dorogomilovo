"""Diagnostic source cameras; no photographic-fit or color-calibration claim."""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'Evidence/UnityMaterials'
master=Path(bpy.data.filepath);before=hashlib.sha256(master.read_bytes()).hexdigest()
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.device='CPU'
s.render.resolution_x=1536;s.render.resolution_y=472;s.render.resolution_percentage=100
s.view_settings.view_transform='Standard';s.view_settings.exposure=0;s.view_settings.gamma=1
camera=s.camera;camera.data.type='PERSP';camera.data.sensor_width=36;camera.data.sensor_fit='HORIZONTAL'
camera.data.lens=36/(2*math.tan(math.radians(123.952185)/2));camera.data.clip_start=.1;camera.data.clip_end=2000
records=[]
for name,xy,yaw,pitch in [('p004',(-7.896008,-73.582520),285,18),('portal',(8.021341,1.669800),288.7737,0)]:
    a,b=map(math.radians,(yaw,pitch));direction=Vector((math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)))
    camera.location=(*xy,2.15);camera.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(O/('blender-district-'+name+'.png'));bpy.ops.render.render(write_still=True)
    records.append({'id':name,'xy':xy,'z':2.15,'yaw_pitch':[yaw,pitch],'resolution':[1536,472],'source_fov':[123.952185,60],'camera_height_status':'2maboveflatmodelground=.15 estimate; notphotofit','master_materials':'sourceproceduralpalettes, notnewvariedhouse4facades'})
assert hashlib.sha256(master.read_bytes()).hexdigest()==before
(O/'blender-district-cameras.json').write_text(json.dumps({'cameras':records,'master_unchanged':True,'limits':'Lightingandtonemappingarenotphotometricallymatched; comparegeometry/materialtransferwithrecordedlimits. No mapimageryusedastexture.'},indent=2),encoding='utf-8')
print('BLENDER_DISTRICT_CAMERAS_PASS',flush=True)
