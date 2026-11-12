"""Scoped repair of existing master roof caps; root launches Blender explicitly.

Does not rebuild a district, modify heights/materials, or export anything.
Only downward horizontal triangles on mapped body tops and the two known
Roof-material cap groups can change winding. All other data is checked.
"""
from pathlib import Path
from array import array
import bpy
import bmesh
import hashlib
import json
import shutil
import struct

ROOT=Path(__file__).resolve().parents[1]
MASTER=ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend'
EVIDENCE=ROOT/'Evidence/UnityMaterials'
BACKUP=EVIDENCE/'before/Berezhkovskaya800-before-roofs.blend'
REPORT=EVIDENCE/'roof-winding-repair.json'
assert Path(bpy.data.filepath).resolve()==MASTER.resolve(),'Load the actual district master before running this repair'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def raw_array(collection,field,typecode,width):
    values=array(typecode,[0])*(len(collection)*width)
    if values:collection.foreach_get(field,values)
    return hashlib.sha256(memoryview(values).cast('B')).hexdigest()

def mesh_state(me):
    return {'vertices':len(me.vertices),'edges':len(me.edges),'polygons':len(me.polygons),'loops':len(me.loops),
      'coords_sha256':raw_array(me.vertices,'co','f',3),
      'edges_sha256':raw_array(me.edges,'vertices','i',2),
      'loop_vertices_sha256':raw_array(me.loops,'vertex_index','i',1),
      'polygon_starts_sha256':raw_array(me.polygons,'loop_start','i',1),
      'polygon_sizes_sha256':raw_array(me.polygons,'loop_total','i',1),
      'polygon_materials_sha256':raw_array(me.polygons,'material_index','i',1),
      'material_slots':[m.name if m else None for m in me.materials],
      'uv_layers':{uv.name:raw_array(uv.data,'uv','f',2) for uv in me.uv_layers}}

def object_state():
    return {o.name:{'type':o.type,'data':o.data.name if o.data else None,
       'matrix_world':[float(v) for row in o.matrix_world for v in row],
       'collections':sorted(c.name for c in o.users_collection),
       'hide_render':o.hide_render,'hide_viewport':o.hide_viewport,
       'properties':repr(sorted(o.items()))} for o in bpy.data.objects}

def canonical_faces(me):
    # Winding may reverse; vertex-to-UV and material assignment must not change.
    result=[]
    for p in me.polygons:
        uv={layer.name:sorted((me.loops[i].vertex_index,*map(float,layer.data[i].uv)) for i in p.loop_indices)
            for layer in me.uv_layers}
        result.append((tuple(sorted(p.vertices)),p.material_index,uv))
    return sorted(result,key=lambda row:(row[0],row[1]))

def top_indices(obj):
    me=obj.data
    mapped=bool(obj.get('osm_id'))
    group=obj.name in {'District Roof','House4 facade — Roof'}
    if not(mapped or group):return []
    if mapped:
        assert 'height_m' in obj,'Mapped body missing height property: '+obj.name
        top=float(obj['height_m'])
    selected=[]
    for p in me.polygons:
        if len(p.vertices)!=3 or p.normal.z>-.99999:continue
        zs=[me.vertices[i].co.z for i in p.vertices]
        if max(zs)-min(zs)>1e-5:continue
        if mapped and any(abs(z-top)>1e-4 for z in zs):continue
        if group:
            if p.material_index>=len(me.materials):continue
            mat=me.materials[p.material_index]
            if not mat or mat.name!='Roof':continue
        selected.append(p.index)
    return selected

def orientation_inventory():
    out={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        if not(o.get('osm_id') or o.name in {'District Roof','House4 facade — Roof'}):continue
        down=top_indices(o)
        horizontal=sum(1 for p in o.data.polygons if len(p.vertices)==3 and abs(p.normal.z)>.99999)
        out[o.name]={'osm_id':o.get('osm_id',''),'horizontal_triangles':horizontal,'downward_target_triangles':len(down)}
    return out

before_hash=sha(MASTER)
before_objects=object_state()
before_meshes={me.name:mesh_state(me) for me in bpy.data.meshes}
before_inventory=orientation_inventory()
targets=[(o,top_indices(o)) for o in bpy.context.scene.objects if o.type=='MESH']
targets=[(o,indices) for o,indices in targets if indices]
assert targets,'No downward roof-cap triangles found; do not repeat an already completed repair'
assert len({o.data.as_pointer() for o,_ in targets})==len(targets),'Shared target mesh needs explicit handling before repair'
BACKUP.parent.mkdir(parents=True,exist_ok=True)
if BACKUP.exists():
    assert sha(BACKUP)==before_hash,'Existing roof backup differs; preserve it and stop before edits'
else:
    shutil.copy2(MASTER,BACKUP)
assert sha(BACKUP)==before_hash,'Master backup hash mismatch'
library_path=ROOT/'References/Dimensions/library.json'
dimension_hash=sha(library_path)
changes=[]
for obj,indices in targets:
    me=obj.data
    old_canonical=canonical_faces(me)
    untouched={p.index:tuple(p.vertices) for p in me.polygons if p.index not in set(indices)}
    bm=bmesh.new()
    try:
        bm.from_mesh(me);bm.faces.ensure_lookup_table()
        bmesh.ops.reverse_faces(bm,faces=[bm.faces[i] for i in indices])
        bm.to_mesh(me)
    finally:
        bm.free()
    me.update()
    assert canonical_faces(me)==old_canonical,('Vertex/UV/material association changed',obj.name)
    assert all(tuple(me.polygons[i].vertices)==vertices for i,vertices in untouched.items()),('Non-target polygon winding changed',obj.name)
    assert all(me.polygons[i].normal.z>.99999 for i in indices),('Roof still points down',obj.name)
    old=before_meshes[me.name];new=mesh_state(me)
    for field in ['vertices','edges','polygons','loops','coords_sha256','edges_sha256','polygon_starts_sha256','polygon_sizes_sha256','polygon_materials_sha256','material_slots']:
        assert new[field]==old[field],('Geometry/material invariant changed',obj.name,field)
    changes.append({'object':obj.name,'mesh':me.name,'osm_id':obj.get('osm_id',''),'flipped_polygons':indices,'count':len(indices)})

after_meshes={me.name:mesh_state(me) for me in bpy.data.meshes}
target_meshes={o.data.name for o,_ in targets}
assert set(before_meshes)==set(after_meshes),'Mesh datablock set changed'
assert all(before_meshes[name]==after_meshes[name] for name in before_meshes if name not in target_meshes),'Non-target mesh changed'
assert object_state()==before_objects,'Object transform/collection/property/visibility changed'
assert sha(library_path)==dimension_hash,'Dimension library changed'
after_inventory=orientation_inventory()
assert all(row['downward_target_triangles']==0 for row in after_inventory.values()),'Downward targeted roof triangles remain'
old_save_versions=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),check_existing=False)
finally:
    bpy.context.preferences.filepaths.save_version=old_save_versions

report={'task':'VIS-001','scope':'Mapped body tops + known flat triangular Roof-material cap groups only',
  'master':str(MASTER.relative_to(ROOT)),'backup':str(BACKUP.relative_to(ROOT)),
  'master_before_sha256':before_hash,'backup_sha256':sha(BACKUP),'master_after_sha256':sha(MASTER),
  'objects_changed':len(changes),'triangles_flipped':sum(r['count'] for r in changes),'changes':changes,
  'before':before_inventory,'after':after_inventory,
  'preservation':{'all_vertex_coordinates_unchanged':True,'all_edge_indices_unchanged':True,
    'all_non_target_face_winding_unchanged':True,'all_vertex_UV_associations_unchanged':True,
    'all_material_slots_and_face_assignments_unchanged':True,'all_other_meshes_unchanged':True,
    'all_object_transforms_collections_properties_visibility_unchanged':True,'dimension_library_sha256_unchanged':dimension_hash},
  'exports_run':False,'unity_run':False,'visual_acceptance':False,
  'next':'Reopen saved master and inspect target counts, rebake dependent maps because source master hash changed, re-export and verify actual FBX caps; do not claim all scene fidelity fixed.'}
REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('ROOF_WINDING_REPAIR_PASS',report['objects_changed'],'objects',report['triangles_flipped'],'triangles',flush=True)
