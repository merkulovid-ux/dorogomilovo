"""Export latest district plus separate provisional garage study without changing masters."""
import bpy, json, sys, hashlib, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from blender_export import export_fbx
OUT=ROOT/'Assets/Game/Art/Reconstruction';OUT.mkdir(parents=True,exist_ok=True)
MATERIALS_ONLY='--materials-only' in sys.argv
brick_source=OUT/'BrickMaps/brick-materials.json'
assert brick_source.exists(),'Run Tools/bake_brick_materials.py on the master first; shared OriginalBrick fallback is disabled.'
brick_data=json.loads(brick_source.read_text(encoding='utf-8'))
brick_records={r['name']:r for r in brick_data['materials']}
assert set(brick_records)=={'Ochre brick','Light brick','Warm brick'},'Expected three independently baked master brick palettes'
master=ROOT/brick_data['source_master']
assert Path(bpy.data.filepath).resolve()==master.resolve(),'Export must load the same district master used for the material bake'
assert hashlib.sha256(master.read_bytes()).hexdigest()==brick_data['source_master_sha256'],'Brick maps are stale for this master; bake again before export'
for record in brick_records.values():
    for field in ['base_color_texture','normal_texture','roughness_texture']:
        path=(ROOT/record[field]).resolve()
        assert path.is_relative_to(ROOT.resolve()) and path.exists(),('Missing brick map',record['name'],field)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==record['file_hashes'][field],('Brick map hash mismatch',record['name'],field)
    assert record['normal_nonflat_check'] and all(v>0 for v in record['texture_scale'])
print('BRICK_MAP_HASHES_PASS',len(brick_records)*3,flush=True)
scene=bpy.context.scene
body=next(o for o in scene.objects if o.get('osm_id')=='way/35815252')
centre=sum((v.co for v in body.data.vertices),__import__('mathutils').Vector())/len(body.data.vertices)
walls=[p for p in body.data.polygons if abs(p.normal.z)<.1]
inward=[p.index for p in walls if p.normal.dot(p.center-centre)<=0]
assert len(walls)>=4 and not inward,('House4 inward walls',inward)
print('HOUSE4_OUTWARD_WALLS_PASS',len(walls),flush=True)
cleanup_report = None
for obj in list(scene.objects):
    if obj.get('osm_id')=='way/1043502499':
        from reconstruction_export_cleanup import remove_replaced_building_details
        cleanup_report=remove_replaced_building_details(scene,obj)
        bpy.data.objects.remove(obj,do_unlink=True)
latest_source = ROOT/'ArtSource/Blender/District/Berezhkovskaya800SouthServicesCandidate.blend'
with bpy.data.libraries.load(str(latest_source),link=False) as (source,target):
    target.collections=[name for name in source.collections if name.startswith('House4 south services')]
latest_objects=[]
latest_name_map={}
for collection in target.collections:
    scene.collection.children.link(collection)
    for obj in collection.all_objects:
        original_name=obj.name
        obj.name='Latest source study — '+obj.name
        latest_name_map[original_name]=obj.name
        latest_objects.append(obj)
assert len(latest_objects)==44,('Expected44 source candidate objects',len(latest_objects))
bpy.ops.object.select_all(action='DESELECT')
curves=[o for o in latest_objects if o.type=='CURVE']
for obj in curves:obj.select_set(True)
if curves:
    bpy.context.view_layer.objects.active=curves[0]
    bpy.ops.object.convert(target='MESH')
cleanup_dir=ROOT/'Evidence/GarageLatestFix20261114';cleanup_dir.mkdir(exist_ok=True)
(cleanup_dir/'export-cleanup.json').write_text(json.dumps(dict(cleanup=cleanup_report,latest_source=str(latest_source.relative_to(ROOT)),latest_source_sha256=hashlib.sha256(latest_source.read_bytes()).hexdigest(),latest_objects=[o.name for o in latest_objects],latest_name_map=latest_name_map),ensure_ascii=False,indent=2),encoding='utf-8')
study=ROOT/'ArtSource/Blender/CourtyardStudy/GarageCandidates.blend'
with bpy.data.libraries.load(str(study),link=False) as (source,target):
    target.objects=[name for name in source.objects if name.startswith(('Garage connected','Boilerhouse4s2','G-N ','G-SW '))]
for obj in target.objects:
    if obj:
        scene.collection.objects.link(obj)
        # Historical study prisms may have inherited clockwise traced contours.
        import bmesh
        bm=bmesh.new();bm.from_mesh(obj.data)
        if bm.calc_volume(signed=True)<0:
            bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(obj.data);obj.data.update()
        bm.free()
selected=[]
bpy.ops.object.select_all(action='DESELECT')
for obj in scene.objects:
    if obj.type=='MESH' and not any(c.get('location_status')=='unconfirmed' for c in obj.users_collection):
        obj.select_set(True);selected.append(obj)
for name,loc in [('Export origin',(0,0,.5)),('Export east',(10,0,.5)),('Export north',(0,10,.5))]:
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);obj=bpy.context.object;obj.name=name;selected.append(obj)
bpy.ops.object.select_all(action='DESELECT')
for obj in selected:obj.select_set(True)
materials={}
for obj in selected:
    for mat in obj.data.materials:
        if not mat or mat.name in materials:continue
        bsdf=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if mat.use_nodes else None
        is_brick=bool(mat.use_nodes and any(n.type=='TEX_BRICK' for n in mat.node_tree.nodes))
        if is_brick:
            assert mat.name in brick_records,('Unbaked procedural brick material',mat.name)
            materials[mat.name]=dict(brick_records[mat.name])
            materials[mat.name].update(alpha=1.0,alpha_mode='OPAQUE',alpha_source='baked opaque brick profile')
            continue
        if mat.use_nodes:
            assert bsdf is not None,('Unsupported non-Principled shader; add an explicit transfer profile',mat.name)
            linked=[field for field in ['Base Color','Roughness','Metallic','Alpha'] if bsdf.inputs[field].is_linked]
            assert not linked,('Unsupported linked material inputs require baking or a verified profile',mat.name,linked)
        color=list(bsdf.inputs['Base Color'].default_value if bsdf else mat.diffuse_color)
        alpha=float(bsdf.inputs['Alpha'].default_value) if bsdf else float(mat.diffuse_color[3])
        assert all(math.isfinite(v) for v in color) and math.isfinite(alpha),('Non-finite material',mat.name)
        assert 0<=alpha<=1,('Alpha outside supported range',mat.name,alpha)
        materials[mat.name]={'name':mat.name,'color':color,'roughness':float(bsdf.inputs['Roughness'].default_value) if bsdf else .8,
          'metallic':float(bsdf.inputs['Metallic'].default_value) if bsdf else 0,
          'alpha':alpha,'alpha_mode':'BLEND' if alpha<.9999 else 'OPAQUE',
          'alpha_source':'Principled BSDF Alpha constant' if bsdf else 'Material diffuse alpha',
          'original_brick':False}
assert set(brick_records).issubset(materials),'All three baked palettes must remain present in the selected export'
if not MATERIALS_ONLY:
    export_fbx(OUT/'Reconstruction.fbx')
manifest={'materials':list(materials.values()),'mesh_count':len(selected),'source_master':'ArtSource/Blender/District/Berezhkovskaya800.blend',
  'study_source':str(study.relative_to(ROOT)),'limits':'Garage connection topology user-confirmed; hidden contour, heights and gate counts remain provisional. No invented sculpture geometry. Building heights and repeated facade details approximate.',
  'objects':[{'name':o.name,'osm_id':o.get('osm_id',''),'bounds_blender':[list(o.matrix_world@__import__('mathutils').Vector(p)) for p in o.bound_box]} for o in selected],
  'brick_tile_metres':brick_records['Ochre brick']['tile_metres'],
  'brick_materials_source':str(brick_source.relative_to(ROOT)),
  'brick_materials_sha256':hashlib.sha256(brick_source.read_bytes()).hexdigest(),
  'brick_transfer':'Three source-specific BaseColor/Normal/Roughness maps; shared OriginalBrick fallback disabled.',
  'axis_probes':['Export origin','Export east','Export north']}
manifest.update(schema_version=2,color_space='linear',material_profile='fbx_urp_explicit_pbr_v2',
  alpha_contract='Surface opacity comes from the separate constant BSDF Alpha socket, not Base Color alpha or material name.',
  source_master_sha256=hashlib.sha256(master.read_bytes()).hexdigest(),
  study_source_sha256=hashlib.sha256(study.read_bytes()).hexdigest(),
  latest_study_source=latest_source.relative_to(ROOT).as_posix(),
  latest_study_sha256=hashlib.sha256(latest_source.read_bytes()).hexdigest(),
  latest_study_object_count=len(latest_objects),
  replaced_building_cleanup=cleanup_report,
  geometry_sha256=hashlib.sha256((OUT/'Reconstruction.fbx').read_bytes()).hexdigest())
if MATERIALS_ONLY:
    previous=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
    old={m['name']:m for m in previous['materials']}
    assert set(old)==set(materials),('Material-only upgrade cannot change material names',set(old)^set(materials))
    assert previous['mesh_count']==len(selected),'Material-only upgrade cannot change mesh count'
    for name,new in materials.items():
        assert all(abs(a-b)<1e-6 for a,b in zip(old[name]['color'][:3],new['color'][:3])),('Source RGB changed during contract-only upgrade',name)
        assert all(abs(old[name][key]-new[key])<1e-6 for key in ['roughness','metallic']),('Source PBR changed during contract-only upgrade',name)
    # Keep the geometry description and binary exactly as previously exported.
    manifest['objects']=previous['objects']
    manifest['geometry_export']='unchanged; material contract refreshed from source only'
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('UNITY_EXPORT_READY',len(selected),'meshes',len(materials),'materials','materials_only='+str(MATERIALS_ONLY),flush=True)
