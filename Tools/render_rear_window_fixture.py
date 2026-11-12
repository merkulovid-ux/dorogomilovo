"""Isolated window division fixture; dimensions are existing model priors."""
from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Tools'))
from window_divisions import mullion_offsets
master=ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend';before=hashlib.sha256(master.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
out=ROOT/'Evidence/RearWindowFixture20261112';out.mkdir(exist_ok=True)
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
white=mat('White estimated',(.75,.75,.73));glass=mat('Glass diagnostic',(.08,.13,.16));wall=mat('Neutral backing',(.40,.39,.36))
def box(name,loc,scale,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(material)
def text(body,x,z):
 curve=bpy.data.curves.new(body,'FONT');curve.body=body;curve.size=.16;curve.align_x='CENTER';o=bpy.data.objects.new(body,curve);scene.collection.objects.link(o);o.location=(x,-.18,z);o.rotation_euler=(math.pi/2,0,0);o.data.materials.append(white)
records=[]
for x,w,count,label in [(-2.0,1.15,2,'2 lights / 1.15 m prior'),(0,1.45,2,'legacy 2 / 1.45 m prior'),(2.1,1.45,3,'3 lights / 1.45 m prior')]:
 box(label+' backing',(x,.08,1.3),(w+.3,.10,1.8),wall);box(label+' glass',(x,-.015,1.3),(w,.04,1.52),glass)
 offsets=mullion_offsets(w,count)
 for dx in offsets:box(label+' mullion',(x+dx,-.07,1.3),(.045,.08,1.58),white)
 for dz in [-.76,.76]:box(label+' rail',(x,-.07,1.3+dz),(w+.08,.08,.05),white)
 box(label+' sill',(x,-.12,.48),(w+.22,.30,.055),white);text(label,x,.1)
 records.append({'label':label,'width_model_prior':w,'light_count':count,'mullion_offsets':offsets,'status':'study_only_not_positioned_on_house'})
cam=bpy.data.cameras.new('Ortho fixture');o=bpy.data.objects.new('Ortho fixture',cam);scene.collection.objects.link(o);o.location=(.05,-10,1.25);o.rotation_euler=(Vector((.05,0,1.25))-o.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=6.7;scene.camera=o
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1536;scene.render.resolution_y=650;scene.render.resolution_percentage=100;scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.background_type='WORLD';scene.world=bpy.data.worlds.new('Diagnostic world');scene.world.color=(.05,.05,.05);scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/'window-divisions.png');bpy.ops.render.render(write_still=True)
target=ROOT/'ArtSource/Blender/Studies/RearWindowDivisionsFixture.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(master.read_bytes()).hexdigest()==before
(out/'receipt.json').write_text(json.dumps({'task':'H4-003','production_unchanged':True,'master_sha256':before,'records':records,'sources':['REF-019','REF-023'],'limits':['Equal light widths are provisional','Widths reused from model, not measured from photo','No facade placement, no export or global replacement']},indent=2),encoding='utf-8');print('WINDOW_FIXTURE_READY',flush=True)
