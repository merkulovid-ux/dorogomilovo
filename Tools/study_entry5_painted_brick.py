from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];src=R/'ArtSource/Blender/Studies/Entry5ConsolidatedV8.blend';h=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(src));out=R/'Evidence/Entry5PaintedBrick20261113';out.mkdir(exist_ok=True)
for old in bpy.data.materials:
 old.use_nodes=True;old.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=old.diffuse_color;old.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.8
manifest=json.loads((R/'Assets/Game/Art/Reconstruction/BrickMaps/brick-materials.json').read_text());record=next(m for m in manifest['materials'] if m['name']=='Light brick');normal=R/record['normal_texture'];assert hashlib.sha256(normal.read_bytes()).hexdigest()==record['file_hashes']['normal_texture'];tile=record['tile_metres']
m=bpy.data.materials.new('Entry5 painted brick — candidate');m.diffuse_color=(.62,.51,.36,1);m.use_nodes=True;n=m.node_tree.nodes;bs=n.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.85;t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(normal));t.image.colorspace_settings.name='Non-Color';t.image.pack();nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=1.0;m.node_tree.links.new(t.outputs['Color'],nm.inputs['Color']);m.node_tree.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
changed=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH' or not o.data.materials or o.data.materials[0].name!='Painted courtyard wall study':continue
 o.data.materials[0]=m;uv=o.data.uv_layers.active or o.data.uv_layers.new(name='Metre brick UV')
 for poly in o.data.polygons:
  axis=0 if abs(poly.normal.x)>abs(poly.normal.y) else 1
  for li in poly.loop_indices:
   p=o.matrix_world@o.data.vertices[o.data.loops[li].vertex_index].co;uv.data[li].uv=((p.y if axis==0 else p.x)/tile[0],p.z/tile[1])
 changed.append(o.name)
assert len(changed)==4,changed
# Control rendering uses real material normals; workbench cannot show them.
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=16;sc.render.resolution_x=900;sc.render.resolution_y=1100
sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.7,.7,.7,1);sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5
bpy.ops.object.light_add(type='AREA',location=(-3,-4,5));bpy.context.object.data.energy=450;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=1.5;bpy.context.object.rotation_euler=(Vector((0,0,1.8))-bpy.context.object.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=str(out/'painted-brick-controlled.png');bpy.ops.render.render(write_still=True);target=R/'ArtSource/Blender/Studies/Entry5PaintedBrickCandidateV10.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(src.read_bytes()).hexdigest()==h
(out/'receipt.json').write_text(json.dumps({'task':'H4-005','changed_walls':changed,'normal_source':record['normal_texture'],'normal_sha256':record['file_hashes']['normal_texture'],'normal_strength_prior':1.0,'tile_metres':tile,'base_color':'uniform existing painted wall color; no random brick palette','source_preserved':h,'limits':['Brick dimensions analogue prior, not house measurement','Normal response and painted color require source-camera review','Do not export via constant-color-only profile: linked normal would be lost','No production changes']},indent=2),encoding='utf-8')
