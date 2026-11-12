"""Isolated entrance5 band comparison; relative photo candidate at existing model scale."""
from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Tools'))
from entry5_front import build_entry5_front
master=ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend';before=hashlib.sha256(master.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
out=ROOT/'Evidence/Entry5FrontFixture20261112';out.mkdir(exist_ok=True)
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
white=mat('White estimated',(.75,.75,.73));glass=mat('Glass diagnostic',(.08,.13,.16));wall=mat('Neutral backing',(.40,.39,.36))
def box(name,loc,scale,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(material)
def text(body,x,z):
 curve=bpy.data.curves.new(body,'FONT');curve.body=body;curve.size=.16;curve.align_x='CENTER';o=bpy.data.objects.new(body,curve);scene.collection.objects.link(o);o.location=(x,-.18,z);o.rotation_euler=(math.pi/2,0,0);o.data.materials.append(white)
brown=mat('Door red-brown estimate',(.23,.045,.025));trim=mat('Brown trim',(.14,.035,.022));metal=mat('Metal',(.15,.15,.14))
mats={'Frame white':white,'Glass dark':glass,'Glass pale':glass,'Door':brown,'Brown frame':trim,'Metal':metal}
def obox(material,p,u,n,w,d,h):box(material,tuple(p),(w,d,h),mats[material])
def beam(material,a,b,r):
 delta=Vector(b)-Vector(a);bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,depth=delta.length,location=(Vector(a)+Vector(b))/2);o=bpy.context.object;o.rotation_euler=delta.to_track_quat('Z','Y').to_euler();o.data.materials.append(mats[material])
fractions=json.loads((ROOT/'References/Facade/entry5-proportions-candidate.json').read_text(encoding='utf-8'))['relative_height_fractions']
records=[]
for x,fs,label in [(-1.2,{'white_transom':.8/2.95,'fixed_header':.0001,'leaf':2.15/2.95-.0001},'Previous band proportions'),(1.2,fractions,'Entrance 5 / candidate')]:
 records.append(build_entry5_front(obox,beam,Vector((x,0,.30)),Vector((1,0,0)),Vector((0,-1,0)),{'width':1.4,'height':2.95,'fractions':fs}));text(label,x,.05)
cam=bpy.data.cameras.new('Ortho fixture');o=bpy.data.objects.new('Ortho fixture',cam);scene.collection.objects.link(o);o.location=(0,-10,1.65);o.rotation_euler=(Vector((0,0,1.65))-o.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=5.6;scene.camera=o
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1536;scene.render.resolution_y=1050;scene.render.resolution_percentage=100;scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.background_type='WORLD';scene.world=bpy.data.worlds.new('Diagnostic world');scene.world.color=(.05,.05,.05);scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/'entry5-front.png');bpy.ops.render.render(write_still=True)
target=ROOT/'ArtSource/Blender/Studies/Entry5FrontFixture.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(master.read_bytes()).hexdigest()==before
(out/'receipt.json').write_text(json.dumps({'task':'H4-005','production_unchanged':True,'master_sha256':before,'records':records,'sources':['REF-024'],'limits':['Band proportions from manual homography candidate; not calibrated metrics','Overall1.4x2.95 reused model prior','Details/hardware are provisional; not a complete source reproduction','Left block compares band heights only, not actual old master geometry','No production placement or export']},indent=2),encoding='utf-8');print('WINDOW_FIXTURE_READY',flush=True)
