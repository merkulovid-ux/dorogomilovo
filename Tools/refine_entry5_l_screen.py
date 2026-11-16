"""Alternative source-backed L-screen candidate; preserves V2/V3/House8."""
import bpy,bmesh,json,hashlib,math
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5Sprint3'
src=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV3.blend'
target=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV4.blend'
assert not target.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(src)
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
paint=bpy.data.materials['House4 entry uniform painted masonry — prior']
soil=bpy.data.materials['House4 planter dark soil'];green=bpy.data.materials['House4 planter foliage proxy']
for o in list(s.objects):
    if o.name.startswith(('House4 continuous perforated','Entry5 planter ')):
        bpy.data.objects.remove(o,do_unlink=True)
collection=bpy.data.collections.new('Entry5 L-screen and planter — plane hypothesis');s.collection.children.link(collection)
def box(name,center,size,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for c in list(o.users_collection):c.objects.unlink(o)
    collection.objects.link(o);o.data.materials.append(mat);return o
g=.145917594;top=3.54;x0=1.445;x1=2.545;y_front=-1.205;thickness=.16
box('Entry5 solid inner return — board face',(1.58,(-1.125+.125)/2,(g+top)/2),(.27,1.25,top-g),paint)
holes=[]
for row in range(13):
    z=top-.15-row*(top-.15-(g+.25))/12
    for fraction in ([.22,.78] if row%2==0 else [.5]):
        x=x0+(x1-x0)*fraction;holes.append((x-.065,x+.065,z-.09,z+.09))
xs=sorted(set([x0,x1]+[x for h in holes for x in h[:2]]));zs=sorted(set([g,top]+[z for h in holes for z in h[2:]]))
filled={(i,j) for i in range(len(xs)-1) for j in range(len(zs)-1)
        if not any(a<(xs[i]+xs[i+1])/2<b and c<(zs[j]+zs[j+1])/2<d for a,b,c,d in holes)}
verts=[];faces=[];lookup={};ya=y_front-thickness/2;yb=y_front+thickness/2
def face(ps):
    ids=[]
    for p in ps:
        if p not in lookup:lookup[p]=len(verts);verts.append(p)
        ids.append(lookup[p])
    faces.append(ids)
for i,j in filled:
    a,b=xs[i:i+2];c,d=zs[j:j+2]
    face([(a,ya,c),(b,ya,c),(b,ya,d),(a,ya,d)]);face([(a,yb,c),(a,yb,d),(b,yb,d),(b,yb,c)])
    if (i-1,j) not in filled:face([(a,ya,c),(a,ya,d),(a,yb,d),(a,yb,c)])
    if (i+1,j) not in filled:face([(b,ya,c),(b,yb,c),(b,yb,d),(b,ya,d)])
    if (i,j-1) not in filled:face([(a,ya,c),(a,yb,c),(b,yb,c),(b,ya,c)])
    if (i,j+1) not in filled:face([(a,ya,d),(b,ya,d),(b,yb,d),(a,yb,d)])
mesh=bpy.data.meshes.new('Perforated front screen on separate plane');mesh.from_pydata(verts,[],faces);mesh.update()
panel=bpy.data.objects.new('Entry5 perpendicular perforated front — CANDIDATE',mesh);collection.objects.link(panel);mesh.materials.append(paint)
cx=(x0+x1)/2;w=1.32;depth=.52;height=.32;wall=.08
for x in [cx-w/2+wall/2,cx+w/2-wall/2]:box('Entry5 planter side',(x,y_front,g+height/2),(wall,depth,height),paint)
for y in [y_front-depth/2+wall/2,y_front+depth/2-wall/2]:box('Entry5 planter front rear',(cx,y,g+height/2),(w-2*wall,wall,height),paint)
for x in [cx-w/2+wall/2,cx+w/2-wall/2]:box('Entry5 planter rim side',(x,y_front,g+height+.0175),(wall+.025,depth+.025,.035),paint)
for y in [y_front-depth/2+wall/2,y_front+depth/2-wall/2]:box('Entry5 planter rim front rear',(cx,y,g+height+.0175),(w-2*wall,wall+.025,.035),paint)
box('Entry5 planter visible front soil',(cx,y_front-depth/2+.12,g+height-.025),(w-2*wall,.10,.025),soil)
for i in range(9):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.06,location=(cx+(i-4)*.12,y_front-depth/2+.12,g+height+.025))
    o=bpy.context.object;o.name='Entry5 planter leaf massing';o.scale=(1,.7,.6);o.data.materials.append(green)
    for c in list(o.users_collection):c.objects.unlink(o)
    collection.objects.link(o)
roof=next(o for o in s.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='Concrete')
roof.location.x=.475;roof.dimensions.x=4.45;bpy.context.view_layer.update()
for o in collection.objects:
    if o.type!='MESH':continue
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),o.name
    bm.to_mesh(o.data);bm.free()
    if o.data.materials[0]!=paint:continue
    uv=o.data.uv_layers.active or o.data.uv_layers.new(name='Painted metre UV')
    for p in o.data.polygons:
        for i in p.loop_indices:
            v=o.matrix_world@o.data.vertices[o.data.loops[i].vertex_index].co
            a,b=(v.x,v.y) if abs(p.normal.z)>.7 else ((v.y,v.z) if abs(p.normal.x)>.7 else (v.x,v.z))
            uv.data[i].uv=(a,b/0.9000000358)
    o['status']='source_plane_hypothesis_not_metric_calibration'
camera=s.camera;fixed=json.loads((out/'door-plane-camera.json').read_text())
def camera_pose(rotation,position,lens,width,height,shift=(0,0)):
    m=Matrix.Identity(4)
    for i in range(3):
        for j in range(3):m[i][j]=rotation[i][j]
        m[i][3]=position[i]
    camera.matrix_world=m;camera.data.sensor_fit='HORIZONTAL';camera.data.sensor_width=36;camera.data.lens=lens
    camera.data.shift_x=shift[0];camera.data.shift_y=shift[1];s.render.resolution_x=width;s.render.resolution_y=height
camera_pose(fixed['camera_rotation'],fixed['camera_position'],fixed['focal_pixels']*36/640,640,853)
s.render.filepath=str(out/'v4-source07.png');bpy.ops.render.render(write_still=True)
comparison=json.loads((out/'screen-plane-comparison.json').read_text())['L_front_1p1m'];p=comparison['parameters']
rotation_vector=Vector(p[:3])
rotation=Quaternion(rotation_vector.normalized(),rotation_vector.length).to_matrix().transposed()@Matrix.Diagonal(Vector((1,-1,-1)))
# Render the mathematically cropped source06 viewport [100,520,370,735], scale3.
camera_pose(rotation,comparison['camera_position'],comparison['focal_pixels']*36/270,810,645,
            shift=((135-(255.5-100))/270,((540-520)-107.5)/270))
s.render.filepath=str(out/'v4-source06-entry-region.png');bpy.ops.render.render(write_still=True)
camera.data.shift_x=0;camera.data.shift_y=0;camera.location=(-4.5,-6.5,2.5)
camera.rotation_euler=(Vector((.5,-.5,1.75))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=43
s.render.resolution_x=1000;s.render.resolution_y=900;s.render.filepath=str(out/'v4-overview.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target));assert sha(src)==before
report=dict(task='H4-005A',status='L_plane_candidate_for_review',target=str(target.relative_to(R)),target_sha256=sha(target),
            source_v3_preserved=before,planter_dimensions_m=[w,depth,height],planter_center_xy=[cx,y_front],
            screen_front_width_prior_m=x1-x0,solid_return_depth_prior_m=1.25,holes_candidate=len(holes),
            normal_checks='new meshes manifold and outward recalculated',camera_comparison=comparison,
            limits=['Lshape better matches two-photo topology, not confirmed metric placement','Same6points fitted;1.56px is not independent validation',
                    'Door-plane division residual6to10px remains','Planter/canopy dimensions are priors; canopy extent not fully photo-fitted',
                    'No district/master/Unity replacement'])
(out/'v4-receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('ENTRY5_L_SCREEN_SAVED',flush=True)
