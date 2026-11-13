from pathlib import Path
import bpy,json,sys,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'Tools'));from retail_portal import build_retail_portal
master=R/'ArtSource/Blender/District/Berezhkovskaya800.blend';before=hashlib.sha256(master.read_bytes()).hexdigest();bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='NONE';out=R/'Evidence/RetailPortal20261113';out.mkdir(exist_ok=True)
colors={'Glass':(.08,.15,.18),'Frame':(.025,.028,.028),'Panel':(.055,.065,.07),'Metal':(.3,.32,.33),'Stone':(.65,.63,.57)};mats={}
for name,c in colors.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);mats[name]=m
made=[]
def box(mat,p,size):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name='Retail '+mat;o.scale=size;o.data.materials.append(mats[mat]);made.append(o)
layout=json.loads((R/'References/Facade/retail-source-layouts.json').read_text(encoding='utf-8'))['layouts'][0];w=1;h=layout['height_width_ratio_candidate'];rows=build_retail_portal(box,w,h,layout['fractions'],'left')
for side in [-1,1]:box('Stone',(side*.56,0,h/2),(.1,.07,h+.1))
box('Stone',(0,0,h+.035),(1.22,.07,.07));box('Stone',(0,-.08,-.035),(1.22,.3,.07))
cam=bpy.data.cameras.new('Normalized source composition');o=bpy.data.objects.new('Normalized source composition',cam);sc.collection.objects.link(o);o.location=(0,-2,h/2);o.rotation_euler=(Vector((0,0,h/2))-o.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=1.4;sc.camera=o;sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.color_type='MATERIAL';sc.render.resolution_x=1400;sc.render.resolution_y=850;sc.render.filepath=str(out/'trio-layout.png');bpy.ops.render.render(write_still=True)
target=R/'ArtSource/Blender/Studies/TrioPortalNormalized.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(master.read_bytes()).hexdigest()==before
(out/'receipt.json').write_text(json.dumps({'task':'H4-004','source_id':'PH-037','composition':rows,'units':'normalized opening width1, NOT meters','meshes':len(made),'source_height_width_ratio':h,'production_master_unchanged':True,'limits':['No production placement or Unity export','Portal depth/hardware/stone border are diagnostic priors','Glass opaque proxy; no interiors or borrowed source texture','Flexform door-right known but proportions not measured']},indent=2),encoding='utf-8')
