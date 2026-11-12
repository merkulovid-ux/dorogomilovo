"""Generate reproducible Sapling templates; no downloaded tree meshes/textures."""
import bpy,addon_utils,importlib,json,sys
from pathlib import Path
from mathutils import Matrix
ROOT=Path(__file__).resolve().parents[1]
module='bl_ext.user_default.sapling_tree_gen'
assert addon_utils.enable(module,default_set=False) is not None
PresetStore=importlib.import_module(module+'.presets').PresetStore
TreeProperties=importlib.import_module(module+'.ui.properties').TreeProperties
TreeSettings=importlib.import_module(module+'.settings').TreeSettings
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
report=[]
for preset,name in [('white_birch','Template Birch'),('small_maple','Template Maple')]:
 before=set(bpy.data.objects)
 defaults=TreeSettings.defaults_from_rna(bpy.ops.curve.tree_add.get_rna_type().properties,TreeProperties.generation_names()).values
 settings=PresetStore.for_addon().load(preset).complete(defaults).values
 settings.update(bevelRes=0,scaleV=0.0,seed=0,baseSplits=0)
 result=bpy.ops.curve.tree_add(**settings,limitImport=False)
 assert result=={'FINISHED'},result
 made=[o for o in bpy.data.objects if o not in before]
 bpy.ops.object.select_all(action='DESELECT')
 for o in made:
  if o.type in ['MESH','CURVE']:o.select_set(True)
 bpy.context.view_layer.objects.active=next(o for o in made if o.type=='CURVE')
 bpy.ops.object.convert(target='MESH')
 parts=list(bpy.context.selected_objects)
 for o in parts:o.parent=None
 bpy.ops.object.join();obj=bpy.context.object;obj.name=name
 # Apply all transforms into mesh, then normalize its actual total height.
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 zs=[v.co.z for v in obj.data.vertices];low=min(zs);height=max(zs)-low
 obj.data.transform(Matrix.Translation((0,0,-low)))
 obj.data.transform(Matrix.Scale(1/height,4));obj.location=(0,0,0)
 obj['template_height_m']=1.0;obj['source']='Sapling Tree Gen v0.4.0 '+preset;obj['seed']=0
 # Give each species a bark material; preserve the thin-wall leaf shader.
 for slot in obj.material_slots:
  if slot.material and 'Bark' in slot.material.name:
   m=slot.material.copy();m.name=name+' Bark';slot.material=m
   p=m.node_tree.nodes.get('Principled BSDF') or next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
   p.inputs['Base Color'].default_value=(.68,.67,.60,1) if preset=='white_birch' else (.17,.12,.075,1)
  elif slot.material and 'Leaf' in slot.material.name:
   p=next(n for n in slot.material.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(.11,.25,.035,1);p.inputs['Subsurface Weight'].default_value=.25
 report.append({'preset':preset,'object':name,'vertices':len(obj.data.vertices),'materials':[m.name for m in obj.data.materials],'normalized_height_m':max(v.co.z for v in obj.data.vertices)-min(v.co.z for v in obj.data.vertices)})
 for o in list(bpy.data.objects):
  if o in made and o!=obj and o.type not in ['MESH']:bpy.data.objects.remove(o,do_unlink=True)
 obj.select_set(False)
out=ROOT/'ArtSource/Blender/Library';out.mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Vegetation.blend'))
(ROOT/'Evidence/DistrictFidelity/sapling-templates.json').write_text(json.dumps(report,indent=2))
print('SAPLING_TEMPLATES_READY',report)
if '--preview' in sys.argv:
 from mathutils import Vector
 for i,obj in enumerate([bpy.data.objects['Template Birch'],bpy.data.objects['Template Maple']]):obj.scale=(10,10,10);obj.location=(i*9,0,0)
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=True
 scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.32,.44,.64,1);bg.inputs[1].default_value=.8
 bpy.ops.object.light_add(type='SUN');bpy.context.object.rotation_euler=Vector((-12,16,-15)).to_track_quat('-Z','Y').to_euler();bpy.context.object.data.energy=2.5
 bpy.ops.object.camera_add(location=(16,-24,9));camera=bpy.context.object;camera.rotation_euler=(Vector((4.5,0,5))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=45;scene.camera=camera
 scene.render.resolution_x=960;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.filepath=str(ROOT/'Evidence/DistrictFidelity/vegetation-preview.png');bpy.ops.render.render(write_still=True)
