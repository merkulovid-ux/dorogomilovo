from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];p=R/'ArtSource/ExternalStudies/Higgsfield/SyntheticCityBlockAuto.glb';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p));bpy.context.view_layer.update()
def bounds(o):
 pts=[o.matrix_world@Vector(c) for c in o.bound_box];lo=Vector([min(v[i] for v in pts) for i in range(3)]);hi=Vector([max(v[i] for v in pts) for i in range(3)]);return {'min':list(lo),'max':list(hi),'size':list(hi-lo)}
objects=[o for o in bpy.context.scene.objects if o.type=='MESH'];records={o.name:bounds(o) for o in objects}
checks={}
for name,expected in [('ENV_ground',[60,40]),('BLDG_apartment_body',[40,10,25]),('BLDG_utility_body',[8,5,4])]:
 matching=[o for o in objects if o.name==name];checks[name]={'found':len(matching)==1,'expected_m':expected}
 if matching:
  actual=bounds(matching[0])['size'];checks[name].update(actual_m=actual,pass_dimensions=max(abs(a-b) for a,b in zip(actual,expected))<.02)
trees=[o for o in objects if o.name.startswith('VEG_tree_mesh')];empties=[o.name for o in bpy.context.scene.objects if o.type=='EMPTY' and o.name.startswith('VEG_tree_')];tree_data=len({o.data.as_pointer() for o in trees})
a=next((o for o in objects if o.name=='BLDG_garage_rowA_body'),None);b=next((o for o in objects if o.name=='BLDG_garage_rowB_body'),None);garage=None
if a and b:
 aa=bounds(a);bb=bounds(b);gaps=[max(aa['min'][i]-bb['max'][i],bb['min'][i]-aa['max'][i],0) for i in range(3)];garage={'aabb_axis_gaps_m':gaps,'aabb_touch_or_overlap':max(gaps)<.02,'limits':'AABB contact alone does not prove traversable physical joint'}
out=R/'Evidence/HiggsfieldJutsu20261113';receipt={'status':'imported_readable_scene','mesh_objects':len(objects),'material_count':len(bpy.data.materials),'dimensions':checks,'tree_groups':empties,'tree_mesh_objects':len(trees),'tree_unique_mesh_data':tree_data,'garage_contact':garage,'object_bounds':records,'glb_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'scope':'Synthetic external AI pipeline test, not real district dimensions','limits':['No source fidelity or full game readiness claimed','Colliders and real road widths not verified']};(out/'blender-import.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');target=R/'ArtSource/Blender/Studies/HiggsfieldSyntheticCityBlock.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));print('HIGGSFIELD_GLB_IMPORTED',len(objects),'meshes',checks)
