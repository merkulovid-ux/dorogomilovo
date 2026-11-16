"""One entrance study: source-shaped planter and coherent painted masonry.
The fixed door camera is a diagnostic, not registration to the district.
"""
from pathlib import Path
import bpy,bmesh,json,hashlib,math,sys
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5Sprint3'
source=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV2.blend'
house8=R/'ArtSource/Blender/Studies/Entry5ConsolidatedV8.blend'
target=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV3.blend'
assert not target.exists() or '--refresh-unaccepted' in sys.argv,'Preserve existing version; select next version explicitly'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={str(p.relative_to(R)):sha(p) for p in [source,house8]}
bpy.ops.wm.open_mainfile(filepath=str(source));sc=bpy.context.scene;bpy.context.view_layer.update()
for layer in sc.view_layers:layer.material_override=None
# The old workbench fixture used diffuse colors; initialize real render shaders explicitly.
for m in bpy.data.materials:
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    if p:
        p.inputs['Base Color'].default_value=m.diffuse_color
        p.inputs['Roughness'].default_value=.8
new=bpy.data.collections.new('House4 entry5 planter — source shape, metric PRIOR');sc.collection.children.link(new)
def material(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=.85
    return m
paint=bpy.data.materials['Painted courtyard wall study'].copy();paint.name='House4 entry uniform painted masonry — prior'
paint.use_nodes=True;nodes=paint.node_tree.nodes;links=paint.node_tree.links
bsdf=nodes.get('Principled BSDF')
for link in list(links):
    if link.to_node==bsdf:links.remove(link)
maps=json.loads((R/'Assets/Game/Art/Reconstruction/BrickMaps/brick-materials.json').read_text())
record=next(m for m in maps['materials'] if m['name']=='Light brick')
image_path=R/record['normal_texture'];assert sha(image_path)==record['file_hashes']['normal_texture']
texture=nodes.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(str(image_path),check_existing=True)
texture.image.colorspace_settings.name='Non-Color';normal=nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.65
links.new(texture.outputs['Color'],normal.inputs['Color']);links.new(normal.outputs['Normal'],bsdf.inputs['Normal'])
coordinates=nodes.new('ShaderNodeTexCoord');metres=nodes.new('ShaderNodeVectorMath');metres.operation='MULTIPLY'
metres.inputs[1].default_value=(1/record['texture_scale'][0],1/record['texture_scale'][1],1)
links.new(coordinates.outputs['UV'],metres.inputs[0])
brick=nodes.new('ShaderNodeTexBrick');brick.inputs['Scale'].default_value=1
brick.inputs['Brick Width'].default_value=.25;brick.inputs['Row Height'].default_value=.065;brick.inputs['Mortar Size'].default_value=.003
brick.inputs['Color1'].default_value=paint.diffuse_color;brick.inputs['Color2'].default_value=paint.diffuse_color
brick.inputs['Mortar'].default_value=tuple(c*.88 for c in paint.diffuse_color[:3])+(1,)
links.new(metres.outputs[0],brick.inputs['Vector']);links.new(brick.outputs['Color'],bsdf.inputs['Base Color'])
soil=material('House4 planter dark soil',(.055,.038,.020));foliage=material('House4 planter foliage proxy',(.085,.16,.045))
params=dict(width=.72,depth=1.55,height=.32,wall=.08,coping=.035,ground=.145917594)
cx=1.58;cy=-.575
def box(name,center,size,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for c in list(o.users_collection):c.objects.unlink(o)
    new.objects.link(o);o.data.materials.append(mat)
    o['source']='rear-gallery-06.webp; rear-gallery-07.webp';o['metric_status']='candidate_model_prior_not_surveyed'
    return o
g=params['ground'];w=params['width'];d=params['depth'];h=params['height'];t=params['wall']
box('Entry5 planter long side left',(cx-w/2+t/2,cy,g+h/2),(t,d,h),paint)
box('Entry5 planter long side right',(cx+w/2-t/2,cy,g+h/2),(t,d,h),paint)
box('Entry5 planter front',(cx,cy-d/2+t/2,g+h/2),(w-2*t,t,h),paint)
box('Entry5 planter rear',(cx,cy+d/2-t/2,g+h/2),(w-2*t,t,h),paint)
for x in [cx-w/2+t/2,cx+w/2-t/2]:box('Entry5 planter coping side',(x,cy,g+h+.0175),(t+.025,d+.025,.035),paint)
for y in [cy-d/2+t/2,cy+d/2-t/2]:box('Entry5 planter coping end',(cx,y,g+h+.0175),(w-2*t,t+.025,.035),paint)
# Soil belongs only to the visible strip in front of the screen, not through masonry.
box('Entry5 planter visible soil',(cx,cy-d/2+.15,g+h-.025),(w-2*t,.18,.025),soil)
for i in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.075,location=(cx+(i-2)*.095,cy-d/2+.15,g+h+.035))
    o=bpy.context.object;o.name='Entry5 planter vegetation MASSING not individual plants';o.scale=(1,.65,.6);o.data.materials.append(foliage)
    for c in list(o.users_collection):c.objects.unlink(o)
    new.objects.link(o)
changed=[]
for o in sc.objects:
    if o.type!='MESH' or not o.data.materials:continue
    if o.data.materials[0].name not in ['Painted courtyard wall study','Light brick',paint.name]:continue
    o.data=o.data.copy();o.data.materials[0]=paint;uv=o.data.uv_layers.active or o.data.uv_layers.new(name='Physical paint joint UV')
    for face in o.data.polygons:
        for li in face.loop_indices:
            p=o.matrix_world@o.data.vertices[o.data.loops[li].vertex_index].co
            u,v=(p.x,p.y) if abs(face.normal.z)>.7 else ((p.y,p.z) if abs(face.normal.x)>.7 else (p.x,p.z))
            uv.data[li].uv=(u*record['texture_scale'][0],v*record['texture_scale'][1])
    changed.append(o.name)
for o in list(sc.objects):
    if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
for name,loc,power,size in [('Neutral key',(-3,-6,6),650,5),('Neutral fill',(5,-3,4),180,4)]:
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
    obj=bpy.data.objects.new(name,data);sc.collection.objects.link(obj);obj.location=loc;obj.rotation_euler=(Vector((.5,-.3,1.7))-obj.location).to_track_quat('-Z','Y').to_euler()
sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.16,.16,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.6
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=16;sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0
camera=sc.camera;fit=json.loads((out/'door-plane-camera.json').read_text())
matrix=Matrix.Identity(4)
for i in range(3):
    for j in range(3):matrix[i][j]=fit['camera_rotation'][i][j]
    matrix[i][3]=fit['camera_position'][i]
camera.matrix_world=matrix;camera.data.type='PERSP';camera.data.sensor_fit='HORIZONTAL';camera.data.sensor_width=36
camera.data.lens=fit['focal_pixels']*36/640;camera.data.dof.use_dof=False
sc.render.resolution_percentage=100;sc.render.resolution_x=640;sc.render.resolution_y=853
sc.render.filepath=str(out/'entry5-source07.png');bpy.ops.render.render(write_still=True)
camera.location=(-4.5,-6.5,2.5);camera.rotation_euler=(Vector((.25,-.35,1.75))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=43
sc.render.resolution_x=1000;sc.render.resolution_y=900;sc.render.filepath=str(out/'entry5-planter-overview.png');bpy.ops.render.render(write_still=True)
bad=[]
for o in sc.objects:
    if o.type!='MESH':continue
    if any(not math.isfinite(v) for p in o.data.vertices for v in p.co):bad.append(o.name)
assert not bad,bad
for o in new.objects:
    if o.type!='MESH':continue
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),o.name
    bm.to_mesh(o.data);bm.free()
bpy.ops.wm.save_as_mainfile(filepath=str(target))
assert all(sha(R/path)==value for path,value in before.items())
report=dict(task='H4-005A',status='rendered_candidate_pending_source_review',source_hashes=before,
            photo_sources=['References/Facade/SourceReview20261112/rear-gallery-06.webp','References/Facade/SourceReview20261112/rear-gallery-07.webp'],
            target=str(target.relative_to(R)),target_sha256=sha(target),planter_dimensions=params,new_objects=len(new.objects),painted_meshes=changed,
            normal_source=record['normal_texture'],normal_sha256=sha(image_path),normal_strength_prior=.65,
            painted_joint_model_priors_m=dict(brick_width=.25,row_height=.065,mortar=.003),
            source_camera_fit=fit,world_registration='not_performed',house8_unchanged=True,
            limits=['All planter metre dimensions are priors; source shape only','Vegetation is massing, not exact plants',
                    'Paint RGB and normal strength uncalibrated','Door-camera holdouts6to10px fail3px target; no metric or full-entry acceptance',
                    'No Unity/main-master replacement'])
(out/'v3-receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('ENTRY5_V3_SAVED',target,flush=True)
