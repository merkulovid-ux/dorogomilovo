"""Source07-guided light paint wear at door feet; no arbitrary facade stains."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5SubtleWear20261116';out.mkdir(exist_ok=True)
source=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV11.blend';target=source.with_name('House4EntryScreenCorrectedV12.blend');assert not target.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(source)
bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene
leaves=[bpy.data.objects[n] for n in ['Entry5V7 Door','Entry5V7 Door.001']]
mat=leaves[0].data.materials[0].copy();mat.name='Entry5 subtle lower door paint wear — source07 candidate';mat.use_nodes=True
n=mat.node_tree.nodes;links=mat.node_tree.links;bs=n.get('Principled BSDF');assert not bs.inputs['Base Color'].is_linked
base=tuple(bs.inputs['Base Color'].default_value);rough=bs.inputs['Roughness'].default_value
geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');links.new(geo.outputs['Position'],sep.inputs[0])
height=n.new('ShaderNodeMapRange');height.label='Source07 lower paint wear; local scene metres';height.clamp=True
height.inputs['From Min'].default_value=.145917594;height.inputs['From Max'].default_value=.345917594
height.inputs['To Min'].default_value=1;height.inputs['To Max'].default_value=0;links.new(sep.outputs['Z'],height.inputs['Value'])
noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=65;noise.inputs['Detail'].default_value=2;links.new(geo.outputs['Position'],noise.inputs['Vector'])
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.48;ramp.color_ramp.elements[1].position=.7;links.new(noise.outputs['Fac'],ramp.inputs[0])
mask=n.new('ShaderNodeMath');mask.operation='MULTIPLY';links.new(height.outputs['Result'],mask.inputs[0]);links.new(ramp.outputs[0],mask.inputs[1])
strength=n.new('ShaderNodeMath');strength.operation='MULTIPLY';strength.inputs[1].default_value=.55;links.new(mask.outputs[0],strength.inputs[0])
mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[1].default_value=base;mix.inputs[2].default_value=tuple(min(1,x*1.35+.018) for x in base[:3])+(1,)
links.new(strength.outputs[0],mix.inputs[0]);links.new(mix.outputs[0],bs.inputs['Base Color'])
rmix=n.new('ShaderNodeMapRange');rmix.inputs['From Min'].default_value=0;rmix.inputs['From Max'].default_value=1;rmix.inputs['To Min'].default_value=rough;rmix.inputs['To Max'].default_value=.8;links.new(mask.outputs[0],rmix.inputs['Value']);links.new(rmix.outputs[0],bs.inputs['Roughness'])
for o in leaves:o.data.materials[0]=mat
s.render.filepath=str(out/'v12-overview.png');bpy.ops.render.render(write_still=True)
cam=s.camera;matrix=cam.matrix_world.copy();lens=cam.data.lens
cam.location=(1,-3.2,.82);cam.rotation_euler=(Vector((0,0,.62))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=60
s.render.resolution_x=900;s.render.resolution_y=700;s.render.filepath=str(out/'v12-door-foot-detail.png');bpy.ops.render.render(write_still=True)
cam.matrix_world=matrix;cam.data.lens=lens;s.render.resolution_x=1000;s.render.resolution_y=900
bpy.ops.wm.save_as_mainfile(filepath=str(target));assert sha(source)==before
photo=R/'References/Facade/SourceReview20261112/rear-gallery-07.webp'
report=dict(task='H4-005A',source=str(source.relative_to(R)),source_sha256=before,target=str(target.relative_to(R)),target_sha256=sha(target),photo_sha256=sha(photo),
    observed='Source07 faint chipped/scuffed paint along bottom of burgundy door',scope='Material on two exterior door leaves only; all geometry unchanged',
    model_priors=dict(wear_band_height_m=.20,maximum_mask_strength=.55,noise_scale_per_m=65,roughness_worn=.8),
    limits=['Distribution is a subtle procedural approximation within observed lower band, not copied exact chips','No invented rust/material substrate','Linked shader requires baking or explicit equivalent before Unity export','No facade-wide palette variation or world changes'])
(out/'receipt.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('SUBTLE_WEAR_SAVED')
