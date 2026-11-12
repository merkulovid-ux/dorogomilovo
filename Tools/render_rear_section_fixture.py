"""Isolated window division fixture; dimensions are existing model priors."""
from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Tools'))
from window_divisions import mullion_offsets
master=ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend';before=hashlib.sha256(master.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
out=ROOT/'Evidence/RearSectionFixture20261112';out.mkdir(exist_ok=True)
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
white=mat('White estimated',(.75,.75,.73));glass=mat('Glass diagnostic',(.08,.13,.16));wall=mat('Neutral backing',(.40,.39,.36))
def box(name,loc,scale,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(material)
def text(body,x,z):
 curve=bpy.data.curves.new(body,'FONT');curve.body=body;curve.size=.16;curve.align_x='CENTER';o=bpy.data.objects.new(body,curve);scene.collection.objects.link(o);o.location=(x,-.18,z);o.rotation_euler=(math.pi/2,0,0);o.data.materials.append(white)
records=[]
columns=[(-2.7,1.15,2,'A'),(-.6,1.15,2,'B'),(1.6,1.45,3,'C'),(3.9,1.45,3,'D')]
# Three diagnostic rows only: not real floor labels or surveyed spacing.
for x,w,count,label in columns:
 for row in range(3):
  z=1.25+row*3.25
  box(label+' recess',(x,.08,z),(w+.3,.10,1.8),wall);box(label+' glass',(x,-.015,z),(w,.04,1.52),glass)
  for dx in mullion_offsets(w,count):box(label+' mullion',(x+dx,-.07,z),(.045,.08,1.58),white)
  for dz in [-.76,.76]:box(label+' rail',(x,-.07,z+dz),(w+.08,.08,.05),white)
  box(label+' sill',(x,-.12,z-.82),(w+.22,.30,.055),white)
 records.append({'local_source_column':label,'light_count':count,'width_prior':w,'diagnostic_x':x,'actual_house_position':None})
 text(label+': '+str(count)+' lights',x,-.15)
# Visible balcony stack at source-left, shown as a separate projecting family.
for row in range(3):
 z=1.25+row*3.25
 box('Balcony slab',(-5,-.45,z-.86),(2.3,1.15,.13),wall)
 box('Balcony opaque parapet',(-5,-1.0,z-.45),(2.3,.1,.67),wall)
 box('Balcony diagnostic glazing',(-5,-1.0,z+.34),(2.2,.04,.88),glass)
 for dx in [-1.10,-.37,.37,1.1]:box('Balcony front frame',(-5+dx,-1.04,z+.34),(.045,.08,.94),white)
# Upper walkway is observed; extent/level/spacing below remain diagnostic priors.
for x in [-4+i*.8 for i in range(12)]:box('Walkway support',(x,-.32,9.15),(.04,.65,.04),white)
for y in [-.25,-.65]:box('Walkway longitudinal rail',(.4,y,9.45),(9.0,.04,.04),white)
text('Entrance 5 view / source-local study',-.5,10.0)
cam=bpy.data.cameras.new('Ortho fixture');o=bpy.data.objects.new('Ortho fixture',cam);scene.collection.objects.link(o);o.location=(-.7,-22,5.0);o.rotation_euler=(Vector((-.7,0,5.0))-o.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=13.2;scene.camera=o
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1536;scene.render.resolution_y=1300;scene.render.resolution_percentage=100;scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.background_type='WORLD';scene.world=bpy.data.worlds.new('Diagnostic world');scene.world.color=(.05,.05,.05);scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/'rear-section.png');bpy.ops.render.render(write_still=True)
target=ROOT/'ArtSource/Blender/Studies/RearSectionFixture.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(master.read_bytes()).hexdigest()==before
(out/'receipt.json').write_text(json.dumps({'task':'H4-003','production_unchanged':True,'master_sha256':before,'records':records,'sources':['REF-019'], 'user_anchor':'View towards entrance5 from garage approach', 'section_status':'Source-local diagnostic; not a registered house section','limits':['Three rows are diagnostic, not actual floor numbers','Widths/gaps/storey pitch/walkway extent are model priors','No source-specific balcony door handedness visible; no fake door location assigned','No production placement or export']},indent=2),encoding='utf-8');print('WINDOW_FIXTURE_READY',flush=True)
