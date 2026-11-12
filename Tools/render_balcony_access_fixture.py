"""Isolated window division fixture; dimensions are existing model priors."""
from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Tools'))
from balcony_access import build_balcony_access
master=ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend';before=hashlib.sha256(master.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
out=ROOT/'Evidence/BalconyAccessFixture20261112';out.mkdir(exist_ok=True)
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
white=mat('White estimated',(.75,.75,.73));glass=mat('Glass diagnostic',(.08,.13,.16));wall=mat('Neutral backing',(.40,.39,.36))
def box(name,loc,scale,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(material)
def text(body,x,z):
 curve=bpy.data.curves.new(body,'FONT');curve.body=body;curve.size=.16;curve.align_x='CENTER';o=bpy.data.objects.new(body,curve);scene.collection.objects.link(o);o.location=(x,-.18,z);o.rotation_euler=(math.pi/2,0,0);o.data.materials.append(white)
mats={'Frame white':white,'Glass':glass,'Frame':white,'Metal':white,'Recess':wall}
def obox(material,p,u,n,w,d,h):box(material,tuple(p),(w,d,h),mats[material])
records=[]
for x,side in [(-1.5,'left'),(1.5,'right')]:
 spec={'door_width':.75,'door_height':2.15,'window_width':1.20,'window_height':1.52,'door_side':side,'lower_panel_height':.55}
 records.append(build_balcony_access(obox,Vector((x,0,.45)),Vector((1,0,0)),Vector((0,-1,0)),spec));text('Door '+side+' / candidate',x,.1)
cam=bpy.data.cameras.new('Ortho fixture');o=bpy.data.objects.new('Ortho fixture',cam);scene.collection.objects.link(o);o.location=(.05,-10,1.25);o.rotation_euler=(Vector((.05,0,1.25))-o.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=7.1;scene.camera=o
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1536;scene.render.resolution_y=650;scene.render.resolution_percentage=100;scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.background_type='WORLD';scene.world=bpy.data.worlds.new('Diagnostic world');scene.world.color=(.05,.05,.05);scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/'balcony-access.png');bpy.ops.render.render(write_still=True)
target=ROOT/'ArtSource/Blender/Studies/BalconyAccessFixtureV2.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(master.read_bytes()).hexdigest()==before
(out/'receipt.json').write_text(json.dumps({'task':'H4-003','production_unchanged':True,'master_sha256':before,'records':records,'sources':['REF-019','REF-023'],'limits':['Equal light widths are provisional','Widths reused from model, not measured from photo','Door/window handedness unknown; mirrored candidates only. Wall opening not cut in main building; no placement/export/global replacement']},indent=2),encoding='utf-8');print('WINDOW_FIXTURE_READY',flush=True)
