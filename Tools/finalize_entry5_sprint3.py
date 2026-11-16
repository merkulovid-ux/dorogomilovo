from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Sprint3PreReview20261116';out.mkdir(exist_ok=True)
src=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV12.blend';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(src)
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
mat=bpy.data.materials['House4 entry uniform painted masonry — prior'];n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n.get('Principled BSDF');removed=[]
for link in list(l):
 if link.to_node==bs and link.to_socket==bs.inputs['Normal']:removed.append(link.from_node.name);l.remove(link)
bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.0015;l.new(n.get('Brick Texture').outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
# Reference07 shows a separately painted lower wall band; conservative colour wash.
old=next(link.from_socket for link in l if link.to_socket==bs.inputs['Base Color'])
geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0]);mask=n.new('ShaderNodeMath');mask.operation='LESS_THAN';mask.inputs[1].default_value=.75;l.new(sep.outputs['Z'],mask.inputs[0]);factor=n.new('ShaderNodeMath');factor.operation='MULTIPLY';factor.inputs[1].default_value=.18;l.new(mask.outputs[0],factor.inputs[0]);mix=n.new('ShaderNodeMixRGB');mix.inputs[2].default_value=(.55,.35,.16,1);l.new(factor.outputs[0],mix.inputs[0]);l.new(old,mix.inputs[1]);l.new(mix.outputs[0],bs.inputs['Base Color'])
s.render.filepath=str(out/'entry5-final-neutral.png');bpy.ops.render.render(write_still=True)
c=s.camera;matrix=c.matrix_world.copy();lens=c.data.lens;c.location=(4,-4,2);c.rotation_euler=(Vector((1,-.9,.6))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=65;s.render.filepath=str(out/'entry5-final-joint.png');bpy.ops.render.render(write_still=True);c.matrix_world=matrix;c.data.lens=lens
p=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV13.blend';bpy.ops.wm.save_as_mainfile(filepath=str(p));assert sha(src)==before
(out/'receipt.json').write_text(json.dumps(dict(source_sha256=before,target=str(p.relative_to(R)),target_sha256=sha(p),removed_incompatible_normal_links=removed,bump_distance_prior_m=.0015,lower_paint_band_prior_z_m=.75,limits=['Paint boundary and colour are source-based estimates','No metric/world calibration or Unity import','Neighbouring volume and bench-side box remain parent backlog scope']),indent=2),encoding='utf-8')
