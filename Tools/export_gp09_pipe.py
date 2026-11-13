"""Export pipe components only, normalized to study origin; round-trip FBX check."""
from pathlib import Path
import sys,bpy,json,hashlib,math
from mathutils import Vector
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'Tools'));from blender_export import export_fbx
source=R/'ArtSource/Blender/Studies/GP09PipeRefinedCandidate.blend';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();original_sha=sha(source)
bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene
keep=[o for o in s.objects if o.name.startswith('STUDY_GP09_') and any(part in o.name for part in ['gas_','valve_','pipe_clamp_','branch_dark_'])]
assert len(keep)==9,(len(keep),[o.name for o in keep])
# Preserve world pose before removing the imported study root. Otherwise old parented
# meshes and new unparented curves end up100m apart despite a self-consistent roundtrip.
for o in keep:
 world=o.matrix_world.copy();o.parent=None;o.matrix_world=world
bpy.context.view_layer.update()
for o in list(s.objects):
 if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=keep[0];bpy.ops.object.convert(target='MESH');keep=list(s.objects)
for o in keep:o.matrix_world.translation-=Vector((0,100,0))
bpy.context.view_layer.update()
def bounds(objects):
 pts=[o.matrix_world@v.co for o in objects for v in o.data.vertices];return [[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]]
before=bounds(keep);assert before[1][1]-before[0][1]<.5,before;assert before[1][0]-before[0][0]<6 and before[1][2]<4,before;materials={}
for o in keep:
 for m in o.data.materials:
  if not m:continue
  bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m.use_nodes else None
  materials[m.name]={'name':m.name,'color':list(bs.inputs['Base Color'].default_value if bs else m.diffuse_color),'roughness':float(bs.inputs['Roughness'].default_value) if bs else .7,'metallic':float(bs.inputs['Metallic'].default_value) if bs else 0,'alpha':1,'alpha_mode':'OPAQUE','original_brick':False}
out=R/'Assets/Game/Art/Studies/GP09Pipe';out.mkdir(parents=True,exist_ok=True);export_fbx(out/'GP09Pipe.fbx')
manifest={'schema_version':2,'color_space':'linear','material_profile':'fbx_urp_explicit_pbr_v2','materials':list(materials.values()),'mesh_count':len(keep),'bounds_min':before[0],'bounds_max':before[1],'source':source.relative_to(R).as_posix(),'source_sha256':original_sha,'study_origin_removed_m':[0,100,0],'limits':'Unregistered pipe-only source candidate. No metric survey, no production placement. Wall and basement cover intentionally excluded.'}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(out/'GP09Pipe.fbx'));bpy.context.view_layer.update();imported=[o for o in bpy.context.scene.objects if o.type=='MESH'];after=bounds(imported);error=max(abs(a-b) for x,y in zip(before,after) for a,b in zip(x,y));assert error<1e-4,error;assert len(imported)==manifest['mesh_count'];assert sha(source)==original_sha
receipt={'status':'fbx_roundtrip_pass','mesh_count':len(imported),'materials':len(materials),'max_bounds_error_m':error,'source_preserved':True,'fbx_sha256':sha(out/'GP09Pipe.fbx'),'unity_import':'not_run','production_placement':'not_run','human_acceptance':'pending'}
(R/'Evidence/GP09PipeRefinement20261113/export-check.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');print('GP09_EXPORT',receipt)
