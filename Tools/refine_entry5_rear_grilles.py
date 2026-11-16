"""User correction: grille behind glazing, bolt-mounted to rear door face.
Models door components only, no apartment/corridor interior.
"""
import bpy,bmesh,json,hashlib,math,struct
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5RearGrilles20261116';out.mkdir(exist_ok=True)
source=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV5.blend'
target=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV6.blend';assert not target.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();source_sha=sha(source)
bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene
def bounds(o):
    points=[o.matrix_world@Vector(p) for p in o.bound_box]
    return Vector([min(p[i] for p in points) for i in range(3)]),Vector([max(p[i] for p in points) for i in range(3)])
def signature(o):
    h=hashlib.sha256()
    for row in o.matrix_world:
        for x in row:h.update(struct.pack('d',x))
    for v in o.data.vertices:
        for x in v.co:h.update(struct.pack('d',x))
    for p in o.data.polygons:
        for i in p.vertices:h.update(struct.pack('i',i))
    return h.hexdigest()
door_names=['Entry5V7 Door','Entry5V7 Door.001']
protected={o.name:signature(o) for o in s.objects if o.type=='MESH' and o.name not in door_names and not o.name.startswith('Entry5 straight vertical bar')}
glasses=sorted([o for o in s.objects if o.type=='MESH' and o.name.startswith('Entry5V7') and o.data.materials and o.data.materials[0].name=='Glass dark'],key=lambda o:o.location.x)
assert len(glasses)==2
bars=[o for o in s.objects if o.name.startswith('Entry5 straight vertical bar')];assert len(bars)==8
metal=bars[0].data.materials[0];hardware=bpy.data.collections.new('Entry5 rear-bolted grille — user-confirmed layer order');s.collection.children.link(hardware)
def own(o):
    for c in list(o.users_collection):c.objects.unlink(o)
    hardware.objects.link(o);o.data.materials.append(metal);return o
def box(name,center,size):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return own(o)
def cylinder(name,center,radius,depth,sides=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides,radius=radius,depth=depth,location=center,rotation=(math.pi/2,0,0))
    o=bpy.context.object;o.name=name;return own(o)
glassmat=glasses[0].data.materials[0].copy();glassmat.name='Entry5 exterior glass — grille behind pane'
glassmat.use_nodes=True;shader=glassmat.node_tree.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value=(.88,.93,.96,1);shader.inputs['Roughness'].default_value=.08
shader.inputs['Metallic'].default_value=0;shader.inputs['Transmission Weight'].default_value=1;shader.inputs['IOR'].default_value=1.45
checks=[]
for index,(glass,doorname) in enumerate(zip(glasses,door_names),1):
    low,high=bounds(glass);glass.data.materials[0]=glassmat
    door=bpy.data.objects[doorname];door.data=door.data.copy();doorlow,doorhigh=bounds(door)
    # The former opaque leaf used surface overlays. Cut a real aperture so the
    # newly rear-mounted rods do not disappear into the solid door proxy.
    bpy.ops.mesh.primitive_cube_add(size=1,location=((low.x+high.x)/2,0,(low.z+high.z)/2))
    cutter=bpy.context.object;cutter.name='Temporary window aperture';cutter.dimensions=(high.x-low.x,.5,high.z-low.z)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    mod=door.modifiers.new('Real exterior glazing aperture','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.context.view_layer.objects.active=door;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
    for bar in bars:
        if bar.name.startswith(f'Entry5 straight vertical bar leaf{index}-'):bar.location.y=.025
    for z in [low.z-.020,high.z+.020]:
        box(f'Entry5 rear grille cross rail leaf{index}',((low.x+high.x)/2,.046,z),(high.x-low.x+.09,.018,.040))
        for x in [low.x-.026,high.x+.026]:
            box('Entry5 rear mounting plate',(x,.052,z),(.034,.012,.045))
            cylinder('Entry5 rear bolt shank',(x,.043,z),.004,.040)
            cylinder('Entry5 rear washer',(x,.061,z),.011,.003,16)
            cylinder('Entry5 rear HEX bolt head',(x,.067,z),.008,.008,6)
    checks.append(dict(leaf=index,glass_rear_y=high.y,grille_front_y=.015,clearance_m=.015-high.y,
                       mounting_side='positiveY rear of exterior door',rear_door_face_y=doorhigh.y,bolt_head_y=.067))
assert all(c['clearance_m']>.001 and c['bolt_head_y']>c['rear_door_face_y'] for c in checks)
for o in list(hardware.objects)+[bpy.data.objects[n] for n in door_names]:
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges),o.name
    bm.to_mesh(o.data);bm.free()
assert all(signature(bpy.data.objects[n])==h for n,h in protected.items())
camera=s.camera;matrix=camera.matrix_world.copy();lens=camera.data.lens
s.render.filepath=str(out/'v6-overview.png');bpy.ops.render.render(write_still=True)
pose=json.loads((R/'Evidence/Entry5Sprint3/door-plane-camera.json').read_text());m=Matrix.Identity(4)
for i in range(3):
    for j in range(3):m[i][j]=pose['camera_rotation'][i][j]
    m[i][3]=pose['camera_position'][i]
camera.matrix_world=m;camera.data.lens=pose['focal_pixels']*36/640;s.render.resolution_x=640;s.render.resolution_y=853
s.render.filepath=str(out/'v6-bars-through-glass.png');bpy.ops.render.render(write_still=True)
camera.location=(1.3,2.3,1.65);camera.rotation_euler=(Vector((.35,.04,1.35))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=60
data=bpy.data.lights.new('Temporary rear hardware inspection light','AREA');data.energy=140;data.size=2
light=bpy.data.objects.new(data.name,data);s.collection.objects.link(light);light.location=(0,2.5,3)
light.rotation_euler=(Vector((0,0,1.4))-light.location).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x=800;s.render.resolution_y=850;s.render.filepath=str(out/'v6-rear-bolt-inspection.png');bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(light,do_unlink=True);camera.matrix_world=matrix;camera.data.lens=lens;s.render.resolution_x=1000;s.render.resolution_y=900
bpy.ops.wm.save_as_mainfile(filepath=str(target));assert sha(source)==source_sha
report=dict(task='H4-005A',source_preserved_sha256=source_sha,target=str(target.relative_to(R)),target_sha256=sha(target),
    user_confirmed='grille behind glazing, bolts attached from rear',layer_checks=checks,
    unchanged_protected_meshes=len(protected),new_hardware_meshes=len(hardware.objects),bars=8,
    glass_material='physical transmissive Principled; alpha1 does not mean opaque transmission',
    model_priors=dict(bar_y=.025,bolt_shank_diameter=.008,bolt_head_width=.016,washer_diameter=.022,bolts_per_window=4,glass_ior=1.45),
    limits=['Bolt count/layout and dimensions are model priors, not user-provided measurements','Apertures are door-component geometry, no room/corridor modeled',
            'Transmission requires explicit material transfer before Unity adoption','Existing camera/global-registration uncertainties remain','No Unity/main-master changes'])
(out/'v6-receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('REAR_GRILLE_LAYER_CHECK_PASS',checks,flush=True)
