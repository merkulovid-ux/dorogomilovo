import bpy, addon_utils, json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
from TexTools.op_texel_density_get import get_texel_density
assert all(addon_utils.check(n)[1] for n in ['TexTools','dcc_mcp_blender','BlenderGIS','fspy_blender'])
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_plane_add(size=2)
obj=bpy.context.object;obj.name='WorkflowFixture'
pair=get_texel_density(None,bpy.context,False,'SIZE')
assert pair[0]>0 and pair[1]>0, pair
bpy.ops.object.mode_set(mode='OBJECT')
mat=bpy.data.materials.new('FixturePBR');mat.use_nodes=True
bsdf=mat.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Base Color'].default_value=(0.2,0.4,0.6,1);bsdf.inputs['Roughness'].default_value=0.7
obj.data.materials.append(mat)
out=ROOT/'Assets/WorkflowValidation/fixture.glb';out.parent.mkdir(exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True)
report={'blender':bpy.app.version_string,'enabled_addons':[n for n in ['TexTools','dcc_mcp_blender','BlenderGIS','fspy_blender'] if addon_utils.check(n)[1]],'textools_uv_measurement':pair,'glb_bytes':out.stat().st_size}
(ROOT/'Evidence/ToolSetup/blender-validation.json').write_text(json.dumps(report,indent=2))
print('WORKFLOW_BLENDER_CHECK_OK',report)
