"""User correction: planter including coping stays within screen side edges."""
from pathlib import Path
import bpy,bmesh,json,hashlib,struct
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5FlushPlanter20261116';out.mkdir(exist_ok=True)
source=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV9.blend';target=source.with_name('House4EntryScreenCorrectedV10.blend');assert not target.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(source)
bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene
def bounds(o):
    ps=[o.matrix_world@Vector(v) for v in o.bound_box]
    return [min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]
def sig(o):
    h=hashlib.sha256()
    for row in o.matrix_world:
        for x in row:h.update(struct.pack('d',x))
    for v in o.data.vertices:
        for x in v.co:h.update(struct.pack('d',x))
    return h.hexdigest()
protected={o.name:sig(o) for o in s.objects if o.type=='MESH' and not o.name.startswith('Entry5 planter ')}
screen=next(o for o in s.objects if o.name.startswith('Entry5 perpendicular perforated front'))
lo,hi=bounds(screen);cx=(lo[0]+hi[0])/2;outer=hi[0]-lo[0];overhang=.02;w=outer-2*overhang
cy=-1.205;d=.76;g=.145917594;height=.32;wall=.10;rim=.035
paint=bpy.data.materials['House4 entry uniform painted masonry — prior'];soil=bpy.data.materials['House4 planter dark soil'];green=bpy.data.materials['House4 planter foliage proxy']
for o in list(s.objects):
    if o.name.startswith('Entry5 planter '):bpy.data.objects.remove(o,do_unlink=True)
created=[]
def box(name,center,size,mat):
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);created.append(o)
    if mat==paint:
        uv=o.data.uv_layers.new(name='Painted metre UV')
        for p in o.data.polygons:
            for i in p.loop_indices:
                v=o.matrix_world@o.data.vertices[o.data.loops[i].vertex_index].co
                a,b=(v.x,v.y) if abs(p.normal.z)>.7 else ((v.y,v.z) if abs(p.normal.x)>.7 else (v.x,v.z));uv.data[i].uv=(a,b/.9000000358)
    return o
for x in [cx-w/2+wall/2,cx+w/2-wall/2]:box('Entry5 planter flush side',(x,cy,g+height/2),(wall,d,height),paint)
for y in [cy-d/2+wall/2,cy+d/2-wall/2]:box('Entry5 planter flush front rear',(cx,y,g+height/2),(w-2*wall,wall,height),paint)
for x in [cx-w/2+wall/2,cx+w/2-wall/2]:box('Entry5 planter flush coping side',(x,cy,g+height+rim/2),(wall+.04,d+.04,rim),paint)
for y in [cy-d/2+wall/2,cy+d/2-wall/2]:box('Entry5 planter flush coping front rear',(cx,y,g+height+rim/2),(w-2*wall,wall+.04,rim),paint)
soil_y=cy-d/2+wall+.095
box('Entry5 planter flush visible soil',(cx,soil_y,g+height-.025),(w-2*wall,.19,.025),soil)
for i in range(7):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.05,location=(cx+(i-3)*(w-2*wall-.12)/6,soil_y,g+height+.025));o=bpy.context.object;o.name='Entry5 planter foliage MASSING';o.scale=(1,.7,.6);o.data.materials.append(green);created.append(o)
bpy.context.view_layer.update();allpts=[o.matrix_world@Vector(p) for o in created for p in o.bound_box]
actual=[min(p.x for p in allpts),max(p.x for p in allpts)]
assert abs(actual[0]-lo[0])<1e-5 and abs(actual[1]-hi[0])<1e-5
assert all(sig(bpy.data.objects[n])==h for n,h in protected.items())
for o in created:
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
s.render.filepath=str(out/'v10-overview.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target));assert sha(source)==before
report=dict(task='H4-005A',user_confirmed='Planter does not project beyond screen side edges, including coping',source=str(source.relative_to(R)),source_sha256=before,target=str(target.relative_to(R)),target_sha256=sha(target),screen_x_limits=[lo[0],hi[0]],planter_outer_x_limits=actual,protected_meshes=len(protected),
    model_priors=dict(body_width=w,outer_width=outer,body_depth=d,body_height=height,coping_height=rim,wall_thickness=wall,coping_local_overhang=overhang),
    limits=['User confirms relation, not surveyed metre width','Depth unchanged and remains prior; statement interpreted as lateral screen edges','No Unity/main-world change'])
(out/'receipt.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('FLUSH_PLANTER_PASS',actual)
