from pathlib import Path
import bpy,json
R=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True)
image=bpy.data.images.load(str(R/'ArtSource/Textures/Higgsfield/blue-painted-steel-zimage-welcome.png'));image.colorspace_settings.name='sRGB';image.pack()
m=bpy.data.materials.new('Higgsfield welcome steel — DIAGNOSTIC NOT PRODUCTION');m.use_nodes=True;n=m.node_tree.nodes;t=n.new('ShaderNodeTexImage');t.image=image;p=n.get('Principled BSDF');m.node_tree.links.new(t.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.8;p.inputs['Metallic'].default_value=0
# Plain single-use panel and repeated UV control expose generated border; no pixel alteration.
for x,repeat,label in [(-1.2,1,'Single panel diagnostic'),(1.2,2,'Repeat seam diagnostic')]:
 bpy.ops.mesh.primitive_plane_add(size=2,location=(x,0,0));o=bpy.context.object;o.name=label;o.data.materials.append(m)
 for uv in o.data.uv_layers.active.data:uv.uv*=repeat
out=R/'ArtSource/Blender/Studies/HiggsfieldWelcomeMaterial.blend';assert not out.exists();bpy.ops.wm.save_as_mainfile(filepath=str(out))
assert image.packed_file and p.inputs['Base Color'].is_linked
(R/'Evidence/HiggsfieldAudit/material-study.json').write_text(json.dumps({'task':'TOOLS-063','image_packed':True,'color_space':'sRGB','base_color_linked':True,'test_surfaces':['single panel','2x2 UV repeat'],'roughness':'.8 diagnostic prior','metallic':'0 painted-coating diagnostic prior','production_applied':False,'quality_gate':'Generated border/shading prevents seamless albedo acceptance','next':'Use only as isolated material experiment; no further credits spent'},indent=2),encoding='utf-8')
