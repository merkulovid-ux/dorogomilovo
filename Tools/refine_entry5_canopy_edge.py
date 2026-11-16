"""Source06 whole-entry review: add distinct metal canopy edge, preserve slab."""
from pathlib import Path
import bpy,bmesh,json,hashlib,struct,math
from mathutils import Vector,Matrix,Quaternion
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5WholeReview20261116';out.mkdir(exist_ok=True)
source=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV8.blend';target=source.with_name('House4EntryScreenCorrectedV9.blend');assert not target.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();original=sha(source)
bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene
def bounds(o):
    ps=[o.matrix_world@Vector(v) for v in o.bound_box]
    return [min(v[i] for v in ps) for i in range(3)],[max(v[i] for v in ps) for i in range(3)]
def sig(o):
    h=hashlib.sha256()
    for row in o.matrix_world:
        for x in row:h.update(struct.pack('d',x))
    for v in o.data.vertices:
        for x in v.co:h.update(struct.pack('d',x))
    return h.hexdigest()
protected={o.name:sig(o) for o in s.objects if o.type=='MESH'}
roof=next(o for o in s.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='Concrete')
lo,hi=bounds(roof);w=hi[0]-lo[0];d=hi[1]-lo[1];cx=(lo[0]+hi[0])/2;cy=(lo[1]+hi[1])/2
mat=bpy.data.materials.new('Entry5 canopy grey metal — source06 appearance prior');mat.diffuse_color=(.31,.34,.35,1);mat.use_nodes=True
bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=mat.diffuse_color;bs.inputs['Metallic'].default_value=.5;bs.inputs['Roughness'].default_value=.55
collection=bpy.data.collections.new('Entry5 canopy edge — source06');s.collection.children.link(collection)
created=[]
def box(name,center,dimensions):
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.name=name;o.dimensions=dimensions
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for c in list(o.users_collection):c.objects.unlink(o)
    collection.objects.link(o);o.data.materials.append(mat);created.append(o)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(o.data);bm.free()
box('Entry5 canopy metal cap',(cx,cy,hi[2]+.006),(w+.030,d+.030,.012))
box('Entry5 canopy front metal lip',(cx,lo[1]-.0075,hi[2]-.025),(w+.030,.015,.050))
for x in [lo[0]-.0075,hi[0]+.0075]:box('Entry5 canopy side metal lip',(x,cy,hi[2]-.025),(.015,d,.050))
assert all(sig(bpy.data.objects[n])==h for n,h in protected.items())
cam=s.camera;overview=cam.matrix_world.copy();lens=cam.data.lens
s.render.filepath=str(out/'v9-overview.png');bpy.ops.render.render(write_still=True)
c=json.loads((R/'Evidence/Entry5Sprint3/screen-plane-comparison.json').read_text())['L_front_1p1m'];p=c['parameters'];rv=Vector(p[:3]);rot=Quaternion(rv.normalized(),rv.length).to_matrix().transposed()@Matrix.Diagonal(Vector((1,-1,-1)))
m=Matrix.Identity(4)
for i in range(3):
    for j in range(3):m[i][j]=rot[i][j]
    m[i][3]=c['camera_position'][i]
cam.matrix_world=m;cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36;cam.data.lens=c['focal_pixels']*36/270
cam.data.shift_x=(135-(255.5-100))/270;cam.data.shift_y=((540-520)-107.5)/270
s.render.resolution_x=810;s.render.resolution_y=645;s.render.filepath=str(out/'v9-source06-candidate.png');bpy.ops.render.render(write_still=True)
cam.matrix_world=overview;cam.data.lens=lens;cam.data.shift_x=cam.data.shift_y=0;s.render.resolution_x=1000;s.render.resolution_y=900
bpy.ops.wm.save_as_mainfile(filepath=str(target));assert sha(source)==original
report=dict(task='H4-005A',source=str(source.relative_to(R)),source_sha256=original,target=str(target.relative_to(R)),target_sha256=sha(target),
    source_photo='References/Facade/SourceReview20261112/rear-gallery-06.webp',source_photo_sha256=sha(R/'References/Facade/SourceReview20261112/rear-gallery-06.webp'),
    unchanged_meshes=len(protected),added_meshes=[o.name for o in created],slab_bounds_preserved=[lo,hi],
    priors=dict(cap_thickness=.012,lip_height=.050,lip_thickness=.015,overhang_each=.015,metallic=.5,roughness=.55),
    observations=[dict(element='canopy edge',status='visible',action='separate neutral grey metal cap/lip; slab retained'),
                  dict(element='canopy left continuation',status='unresolved_context',action='extends over adjacent white service volume; do not extrapolate isolated slab length'),
                  dict(element='planter versus screen',status='visible_relation',action='existing widened planter extends beyond panel; metric depth still prior'),
                  dict(element='painted lower plinth and bench end planter',status='backlog_refinement',action='source06/07 distinguish paint boundary and separate low box left of bench; not reconstructed by this increment')],
    limits=['Grey appearance visible; alloy/profile dimensions chosen, not surveyed','Source06 camera is old six-control candidate, not independent match',
            'Cutout at left is isolated-study boundary, not reconstruction of adjacent room','No Unity/main-world change; human acceptance pending'])
(out/'receipt.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('CANOPY_EDGE_PASS',len(protected),len(created))
