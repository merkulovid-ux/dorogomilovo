"""Add the reviewed missing southern shell without rebuilding existing district meshes."""
from pathlib import Path
import json,hashlib,sys,array
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Tools'))
from south_gable_enclosure import build_south_gable_enclosure
from south_lower_details import build_south_lower_details
CANDIDATE_LOWER='--candidate-lower' in sys.argv
MASTER=ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend'
OUT=ROOT/'Evidence/SouthGableIncrement20261111';OUT.mkdir(exist_ok=True)
if CANDIDATE_LOWER:OUT=ROOT/'Evidence/SouthLowerCandidate20261111';OUT.mkdir(exist_ok=True)
before_hash=hashlib.sha256(MASTER.read_bytes()).hexdigest()
expected='29413d4539773c3dd38997b74affc959e65f4f755ca700c74f951ac332d395a4' if CANDIDATE_LOWER else '5fca25d7583c033ad26c42e28183407d5120e6fdcdecc5a74974cc884b25ce33'
assert before_hash==expected,'Review changed source before applying'
bpy.ops.wm.open_mainfile(filepath=str(MASTER));scene=bpy.context.scene
collection_name='House4 southern lower study — H4-006 candidate' if CANDIDATE_LOWER else 'House4 southern low enclosure — H4-006'
assert bpy.data.collections.get(collection_name) is None
def mesh_hash(mesh):
    vertices=array.array('f',[0])*(len(mesh.vertices)*3);mesh.vertices.foreach_get('co',vertices)
    return hashlib.sha256(vertices.tobytes()).hexdigest()
old={m.name:mesh_hash(m) for m in bpy.data.meshes}
old_objects={o.name:tuple(v for row in o.matrix_world for v in row) for o in scene.objects}
data=json.loads((ROOT/'References/OSM/district-normalized.json').read_text(encoding='utf-8'))
feature=next(f for f in data['features'] if f['id']=='way/35815252')
rect=[Vector((x,y,0)) for x,y in feature['rectangle'][:4]]
edges=[(rect[(i+1)%4]-rect[i]).length for i in range(4)];i=max(range(4),key=lambda j:edges[j])
u=(rect[(i+1)%4]-rect[i]).normalized()
if u.y<0:u=-u
n=Vector((u.y,-u.x,0));c=sum(rect,Vector())/4
dims={r['key']:r['value'] for r in json.loads((ROOT/'References/Dimensions/library.json').read_text(encoding='utf-8'))['records']}
ground=dims['house4.ground_floor_height'];pitch=(dims['house4.height']-ground-dims['house4.parapet_allowance'])/(dims['house4.floors']-1)
groups={}
def quad(material,points):
    vertices,faces=groups.setdefault(material,([],[]));start=len(vertices);vertices.extend(points);faces.append(tuple(range(start,start+len(points))))
if CANDIDATE_LOWER:
    priors={key:dims['house4.south_gable.lower.'+key] for key in ['window_width','window_height','window_center_height','gaspipe_height','gaspipe_radius','cable_radius']}
    record=build_south_lower_details(quad,c,u,n,edges[i],min(edges),dims['house4.height'],priors)
else:
    priors={key:dims['house4.south_gable.enclosure.'+key] for key in ['width','projection','parapet_height']}
    record=build_south_gable_enclosure(quad,c,u,n,edges[i],min(edges),ground,pitch,priors)
col=bpy.data.collections.new(collection_name);scene.collection.children.link(col)
col['source_ids']='PANO-P001-B;PANO-P003-UP';col['dimensions_status']='estimated existing balcony-family priors'
created=[]
for material,(vertices,faces) in groups.items():
    mesh=bpy.data.meshes.new('South enclosure '+material);mesh.from_pydata(vertices,[],faces);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);volume=bm.calc_volume(signed=True);bm.free();assert volume>0,(material,volume)
    mesh.materials.append(bpy.data.materials[material]);uv=mesh.uv_layers.new(name='Metres')
    for poly in mesh.polygons:
        horizontal=Vector((poly.normal.y,-poly.normal.x,0))
        if horizontal.length>.01:horizontal.normalize()
        if horizontal.y<0:horizontal=-horizontal
        for idx in poly.loop_indices:
            v=mesh.vertices[mesh.loops[idx].vertex_index].co
            uv.data[idx].uv=(v.dot(horizontal),v.z) if horizontal.length>.01 else (v.x,v.y)
    prefix='House4 facade south lower candidate — ' if CANDIDATE_LOWER else 'House4 facade south enclosure — '
    obj=bpy.data.objects.new(prefix+material,mesh);col.objects.link(obj)
    obj['owner']='house4';obj['source_ids']='PANO-P001-B;PANO-P003-UP';obj['dimension_status']='model_prior_not_surveyed'
    created.append({'name':obj.name,'vertices':len(mesh.vertices),'polygons':len(mesh.polygons),'positive_volume_m3':volume})
assert all(mesh_hash(bpy.data.meshes[name])==value for name,value in old.items())
assert all(tuple(v for row in scene.objects[name].matrix_world for v in row)==value for name,value in old_objects.items())
assert len(scene.objects)==len(old_objects)+len(created)
target=ROOT/'ArtSource/Blender/Studies/SouthLowerDetailsCandidate.blend' if CANDIDATE_LOWER else MASTER
target.parent.mkdir(parents=True,exist_ok=True)
assert not CANDIDATE_LOWER or not target.exists(),'Do not overwrite an existing candidate'
bpy.ops.wm.save_as_mainfile(filepath=str(target))
if CANDIDATE_LOWER:assert hashlib.sha256(MASTER.read_bytes()).hexdigest()==before_hash
receipt={'task':'H4-006','status':'master_patched','before_sha256':before_hash,'after_sha256':hashlib.sha256(MASTER.read_bytes()).hexdigest(),
         'added':created,'parameters':record,'existing_mesh_coordinates_unchanged':True,'existing_object_transforms_unchanged':True,
         'existing_objects_preserved':len(old_objects),'existing_meshes_preserved':len(old),'materials_added':0,
         'unity_export':'pending','brick_material_provenance':'stale_until_rebake_for_new_master_hash','visual_review':'pending'}
if CANDIDATE_LOWER:receipt.update(status='candidate_only',candidate=target.relative_to(ROOT).as_posix(),candidate_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),master_unchanged=True,unity_export='not_requested_until_candidate_review',brick_material_provenance='production_master_and_maps_unchanged')
(OUT/'master-patch.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('SOUTH_GABLE_MASTER_PATCHED',len(created),'EXISTING_PRESERVED',len(old_objects),flush=True)
