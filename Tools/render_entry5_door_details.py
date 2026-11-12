"""Isolated entrance5 band comparison; relative photo candidate at existing model scale."""
from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Tools'))
from entry5_front import build_entry5_front
master=ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend';before=hashlib.sha256(master.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
out=ROOT/'Evidence/Entry5DoorDetails20261113';out.mkdir(exist_ok=True)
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
details=json.loads((ROOT/'References/Facade/entry5-door-detail-proportions.json').read_text(encoding='utf-8'))['features']
for x,label,extra in [(-1.25,'PRIOR',{}),(1.25,'PHOTO RATIOS',{'detail_ratios':details})]:
 build_entry5_front(obox,beam,Vector((x,0,0)),Vector((1,0,0)),Vector((0,-1,0)),{'width':1.4,'height':2.95,'fractions':fractions,**extra});text(label,x,3.2)
cam=bpy.data.cameras.new('Detail comparison');o=bpy.data.objects.new('Detail comparison',cam);scene.collection.objects.link(o);o.location=(0,-8,1.65);o.rotation_euler=(Vector((0,0,1.65))-o.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=5.1;scene.camera=o
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1400;scene.render.resolution_y=1100;scene.display.shading.color_type='MATERIAL';scene.render.filepath=str(out/'comparison.png');bpy.ops.render.render(write_still=True)
target=ROOT/'ArtSource/Blender/Studies/Entry5DoorDetailRatios.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(master.read_bytes()).hexdigest()==before
(out/'receipt.json').write_text(json.dumps({'task':'H4-005','source_id':'REF-024','details':details,'production_unchanged':True,'master_sha256':before,'scope':'optional detail_ratios only; no production caller enabled','limits':['Manual approximate ratios, no metric calibration','Hardware and grille curves still approximate']},indent=2),encoding='utf-8')
