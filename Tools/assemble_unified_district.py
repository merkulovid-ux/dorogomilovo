"""Assemble the district and preserved source variants into one portable Blender file."""
from pathlib import Path
import hashlib, json, math, sys
import bpy, bmesh
from mathutils import Vector, Matrix
root=Path.cwd()
sys.path.insert(0,str(root/'Tools'))
from reconstruction_export_cleanup import remove_replaced_building_details
base=root/'ArtSource/Blender'
studies=base/'Studies'
district=base/'District'
source=district/'Berezhkovskaya800SouthServicesCandidate.blend'
target=district/'DorogomilovoUnified.blend'
report=root/'Evidence/DorogomilovoUnified.json'
if target.exists():
    with target.open('rb') as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==json.loads(report.read_text(encoding='utf-8'))['sha256'], 'Unified file has independent edits'
hashes={}
def track(path):
    with path.open('rb') as stream:
        hashes[str(path.relative_to(root))]=hashlib.file_digest(stream,'sha256').hexdigest()

def center(obj):
    points=[obj.matrix_world@Vector(v) for v in obj.bound_box]
    return sum(points,Vector())/8

def group(scene,name):
    collection=bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return collection

def objects(path, collection, predicate):
    track(path)
    with bpy.data.libraries.load(str(path),link=False) as (available,loaded):
        loaded.objects=[n for n in available.objects if predicate(n)]
    result=[o for o in loaded.objects if o]
    for o in result:
        collection.objects.link(o)
    bpy.context.view_layer.update()
    return result

def pose(parts, matrix):
    transforms=[o.matrix_world.copy() for o in parts]
    for o,w in zip(parts,transforms):
        o.parent=None
        o.matrix_world=matrix@w
    bpy.context.view_layer.update()

def frame(outward,loc):
    right=Vector((-outward.y,outward.x,0))
    return Matrix.Translation(loc) @ Matrix((right,-outward,Vector((0,0,1)))).transposed().to_4x4()

track(source)
bpy.ops.wm.open_mainfile(filepath=str(source))
scene=bpy.context.scene
scene.name='01 District unified'
scene['scope']='Production district with source-backed local additions. Review scenes contain unregistered alternatives.'
house=next(o for o in scene.objects if o.get('osm_id')=='way/35815252')
doors={i:scene.objects[f'House4 entrance {i:02d} — Door'] for i in range(1,7)}
axis=center(doors[6])-center(doors[1]);axis.z=0;axis.normalize()
rear=Vector((-axis.y,axis.x,0))
if rear.dot(center(doors[5])-center(house))<0: rear=-rear
retired=group(scene,'Archive — replaced district geometry')
retired.hide_render=True
retired.hide_viewport=True
def archive(obj):
    for owner in list(obj.users_collection):owner.objects.unlink(obj)
    retired.objects.link(obj)

old4s2=next(o for o in scene.objects if o.get('osm_id')=='way/1043502499')
cleanup=remove_replaced_building_details(scene,old4s2)
archive(old4s2)
garages=objects(base/'CourtyardStudy/GarageCandidates.blend',group(scene,'Courtyard — garages and 4с2'),
    lambda n:n.startswith(('Garage connected','Boilerhouse4s2','G-N ','G-SW ')))
assert sum(o.name.startswith('Garage connected roof') for o in garages)==1

entry=objects(studies/'House4EntryScreenCorrectedV14.blend',group(scene,'Entrance 5 — V14'),
    lambda n:not n.startswith(('Entry wall ','Ground proxy')))
entry=[o for o in entry if o.type=='MESH']
p=center(doors[5])+rear*.08;p.z=-.15
pose(entry,frame(rear,p))
for o in list(scene.objects):
    if o.name.startswith('House4 entrance 05 — ') and not o.name.endswith('Paving'):
        archive(o)

boxes=objects(studies/'Entry1OnlyBoxesUnregistered.blend',group(scene,'Entrance 1 — left and right boxes'),lambda n:True)
assert len(boxes)==4
p=center(doors[1])-rear*.09;p.z=-.12
pose(boxes,frame(rear,p))
right=Vector((-rear.y,rear.x,0))
removed={}
for index in (1,2,3,4,6):
    prefix=f'House4 entrance {index:02d} — '
    for name in ('Signboard','Curtain'):
        ob=scene.objects.get(prefix+name)
        if ob: archive(ob)
    metal=scene.objects[prefix+'Metal']
    p=center(doors[index])-rear*.09;p.z=0
    bm=bmesh.new();bm.from_mesh(metal.data)
    def matches(v):
        d=metal.matrix_world@v.co-p
        return abs(abs(d.dot(right))-.96)<.08 and abs(d.dot(rear)-.1)<.055 and abs(d.z-1.48)<.125
    faces=[f for f in bm.faces if all(matches(v) for v in f.verts)]
    assert len(faces)==6,(index,len(faces))
    bmesh.ops.delete(bm,geom=faces,context='FACES')
    bm.to_mesh(metal.data);bm.free()
    removed[index]=len(faces)


# Cut the same facade curb verified by the Unity ray profile at 2.50–2.60 m.
curb=scene.objects['House4 facade — White stone']
paving=scene.objects['House4 entrance 05 — Paving']
paving.hide_render=False
door_origin=center(doors[5])+rear*.08
bm=bmesh.new();bm.from_mesh(curb.data)
def on_curb(v):
    p=curb.matrix_world@v.co
    return abs((p-door_origin).dot(rear)-2.55)<.10 and .005<=p.z<=.20
faces=[f for f in bm.faces if all(on_curb(v) for v in f.verts)]
assert len(faces)==6,('curb faces',len(faces))
points=[curb.matrix_world@v.co for f in faces for v in f.verts]
lo,hi=min(v.dot(axis) for v in points),max(v.dot(axis) for v in points)
back,front=min(v.dot(rear) for v in points),max(v.dot(rear) for v in points)
bottom,top=min(v.z for v in points),max(v.z for v in points)
path=[(paving.matrix_world@v.co).dot(axis) for v in paving.data.vertices]
left,right=min(path),max(path)
curb_gap_m=right-left
assert lo<left<right<hi and abs(curb_gap_m-1.85)<.005
bmesh.ops.delete(bm,geom=faces,context='FACES')
bm.to_mesh(curb.data);bm.free()
for a,b in ((lo,left),(right,hi)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=axis*((a+b)/2)+rear*((back+front)/2)+Vector((0,0,(bottom+top)/2)))
    segment=bpy.context.object
    segment.name='Courtyard curb beside entrance 5'
    segment.rotation_euler.z=math.atan2(axis.y,axis.x)
    segment.scale=(b-a,front-back,top-bottom)
    segment.data.materials.append(curb.data.materials[0])
print('BLENDER_CURB_GAP',curb_gap_m,flush=True)
old_main=scene.objects['SouthGable gas main — placement prior']
old_valve=scene.objects['SouthGable rounded valve — prior']
gable=axis.copy()
if gable.dot(center(old_main)-center(house))<0:gable=-gable
pipe=objects(studies/'GP09PipeRefinedCandidate.blend',group(scene,'South gable — GP09 pipe'),
    lambda n:n.startswith('STUDY_GP09_') and any(k in n for k in ('gas_','valve_','pipe_clamp_','branch_dark_')))
assert len(pipe)==9
# Append the study root to recover parent transforms before applying the original export offset.
for ob in pipe:
    parent=ob.parent
    while parent:
        if parent.name not in scene.objects: scene.collection.objects.link(parent)
        parent=parent.parent
bpy.context.view_layer.update()
parents={o.parent for o in pipe if o.parent}
valve=next(o for o in pipe if 'valve_' in o.name and 'stub' not in o.name)
transform=frame(gable,Vector())@Matrix.Translation((0,-100,0))
transform.translation+=center(old_valve)-(transform@center(valve))
pose(pipe,transform)
assert (center(valve)-center(old_valve)).length<.005
for parent in parents: archive(parent)
for name in ('gas main','gas service branch','ground riser','dark service band','rounded valve','valve left stub'):
    archive(next(o for o in scene.objects if o.name.startswith('SouthGable '+name)))

variants={}
for path,label in [
    (studies/'House4Entry5RearSprint4LocalDetailsV41.blend','02 Facade 5 V41'),
    (studies/'YardEntryCombinedStudyV5.blend','03 Courtyard entry V5'),
    (studies/'YardEntryMapCandidate.blend','04 Courtyard map candidate'),
    (studies/'TrioPortalNormalized.blend','05 Trio storefront proportions'),
    (studies/'YardDogFenceWicketStudyV2.blend','06 Dog area fence and wicket'),
    (studies/'House4Entry5DaylightStudy.blend','07 Entrance daylight'),
    (studies/'House4Entry5DuskStudy.blend','08 Entrance dusk'),
]:
    track(path)
    with bpy.data.libraries.load(str(path),link=False) as (available,loaded):
        loaded.scenes=[available.scenes[0]]
    variant=loaded.scenes[0]
    variant.name=label
    variants[label]=sum(o.type=='MESH' for o in variant.objects)
    assert variants[label]>0
bpy.context.window.scene=scene
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(target))
bpy.ops.wm.open_mainfile(filepath=str(target))
assert bpy.context.scene.name=='01 District unified'
assert all(name in bpy.data.scenes for name in variants)
assert all(not o.library for o in bpy.context.scene.objects)
with target.open('rb') as stream: digest=hashlib.file_digest(stream,'sha256').hexdigest()
report.write_text(json.dumps(dict(file=str(target.relative_to(root)),sha256=digest,source_hashes=hashes,
    garage_meshes=len(garages),old_4s2_cleanup=cleanup,entrance5_meshes=len(entry),entrance1_box_meshes=len(boxes),
    old_box_faces_removed=removed,curb_gap_m=curb_gap_m,pipe_parts=len(pipe),review_scenes=variants,verified_reopen=True),indent=2,ensure_ascii=False),encoding='utf-8')
print('UNIFIED_BLEND_REOPEN_PASS',digest,flush=True)
