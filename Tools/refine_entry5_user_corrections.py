"""H4-005A: user asks wider planter and thicker straight vertical bars only."""
from pathlib import Path
import bpy,bmesh,json,hashlib,math,struct
from mathutils import Vector,Matrix,Quaternion
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5UserCorrections20261116';out.mkdir(exist_ok=True)
source=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV4.blend'
target=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV5.blend'
assert not target.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();source_sha=sha(source)
bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene
def signature(o):
    h=hashlib.sha256()
    for row in o.matrix_world:
        for v in row:h.update(struct.pack('d',v))
    for v in o.data.vertices:
        for x in v.co:h.update(struct.pack('d',x))
    for p in o.data.polygons:
        for i in p.vertices:h.update(struct.pack('i',i))
    return h.hexdigest()
protected={o.name:signature(o) for o in s.objects if o.type=='MESH' and not o.name.startswith(('Entry5 planter ','Entry5V7 grille'))}
old_grilles=[o for o in s.objects if o.name.startswith('Entry5V7 grille')]
metal=old_grilles[0].data.materials[0]
removed_bars=len(old_grilles)
for o in list(s.objects):
    if o.name.startswith(('Entry5 planter ','Entry5V7 grille')):bpy.data.objects.remove(o,do_unlink=True)
collection=bpy.data.collections.new('Entry5 user corrections — planter and straight bars');s.collection.children.link(collection)
paint=bpy.data.materials['House4 entry uniform painted masonry — prior'];soil=bpy.data.materials['House4 planter dark soil'];green=bpy.data.materials['House4 planter foliage proxy']
def move_to_collection(o):
    for c in list(o.users_collection):c.objects.unlink(o)
    collection.objects.link(o)
def box(name,center,size,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);move_to_collection(o);o.data.materials.append(mat);return o
g=.145917594;cx=1.995;cy=-1.205;w=1.60;d=.76;height=.32;wall=.10;rim=.035
for x in [cx-w/2+wall/2,cx+w/2-wall/2]:box('Entry5 planter widened side',(x,cy,g+height/2),(wall,d,height),paint)
for y in [cy-d/2+wall/2,cy+d/2-wall/2]:box('Entry5 planter widened front rear',(cx,y,g+height/2),(w-2*wall,wall,height),paint)
for x in [cx-w/2+wall/2,cx+w/2-wall/2]:box('Entry5 planter widened coping side',(x,cy,g+height+rim/2),(wall+.04,d+.04,rim),paint)
for y in [cy-d/2+wall/2,cy+d/2-wall/2]:box('Entry5 planter widened coping front rear',(cx,y,g+height+rim/2),(w-2*wall,wall+.04,rim),paint)
soil_y=cy-d/2+wall+.095
box('Entry5 planter widened visible soil',(cx,soil_y,g+height-.025),(w-2*wall,.19,.025),soil)
for i in range(9):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.06,location=(cx+(i-4)*.15,soil_y,g+height+.025))
    o=bpy.context.object;o.name='Entry5 planter foliage MASSING';o.scale=(1,.7,.6);move_to_collection(o);o.data.materials.append(green)
glasses=[o for o in s.objects if o.type=='MESH' and o.name.startswith('Entry5V7') and o.data.materials and o.data.materials[0].name=='Glass dark']
assert len(glasses)==2,len(glasses)
new_bars=[]
for leaf,glass in enumerate(sorted(glasses,key=lambda o:o.location.x)):
    points=[glass.matrix_world@Vector(p) for p in glass.bound_box]
    low=Vector([min(p[i] for p in points) for i in range(3)]);high=Vector([max(p[i] for p in points) for i in range(3)])
    # Four straight rods are the current source-shaped count; only direction/thickening user-confirmed.
    for i in range(4):
        x=low.x+(high.x-low.x)*(i+1)/5
        bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.010,depth=high.z-low.z-.025,
                                           location=(x,low.y-.025,(low.z+high.z)/2))
        o=bpy.context.object;o.name=f'Entry5 straight vertical bar leaf{leaf+1}-{i+1}';move_to_collection(o);o.data.materials.append(metal)
        o['shape_source']='User2026-11-16: straight vertical and slightly thicker';o['diameter_status']='20mm model prior, not measured'
        new_bars.append(o)
for o in collection.objects:
    if o.type!='MESH':continue
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges),o.name
    bm.to_mesh(o.data);bm.free()
    if o.data.materials[0]!=paint:continue
    uv=o.data.uv_layers.active or o.data.uv_layers.new(name='Painted metre UV')
    for p in o.data.polygons:
        for i in p.loop_indices:
            v=o.matrix_world@o.data.vertices[o.data.loops[i].vertex_index].co
            a,b=(v.x,v.y) if abs(p.normal.z)>.7 else ((v.y,v.z) if abs(p.normal.x)>.7 else (v.x,v.z))
            uv.data[i].uv=(a,b/.9000000358)
assert all(signature(bpy.data.objects[name])==value for name,value in protected.items())
camera=s.camera;overview_matrix=camera.matrix_world.copy();overview_lens=camera.data.lens
s.render.filepath=str(out/'v5-overview.png');bpy.ops.render.render(write_still=True)
fit=json.loads((R/'Evidence/Entry5Sprint3/door-plane-camera.json').read_text());m=Matrix.Identity(4)
for i in range(3):
    for j in range(3):m[i][j]=fit['camera_rotation'][i][j]
    m[i][3]=fit['camera_position'][i]
camera.matrix_world=m;camera.data.lens=fit['focal_pixels']*36/640;s.render.resolution_x=640;s.render.resolution_y=853
s.render.filepath=str(out/'v5-door-bars.png');bpy.ops.render.render(write_still=True)
camera.matrix_world=overview_matrix;camera.data.lens=overview_lens;s.render.resolution_x=1000;s.render.resolution_y=900
bpy.ops.wm.save_as_mainfile(filepath=str(target));assert sha(source)==source_sha
pose=json.loads((R/'Evidence/Entry5Sprint3/screen-plane-comparison.json').read_text())['L_front_1p1m'];p=pose['parameters']
vec=Vector(p[:3]);rotation=Quaternion(vec.normalized(),vec.length).to_matrix()
def projected_width(width,depth):
    pixels=[]
    for x in [cx-width/2,cx+width/2]:
        for y in [cy-depth/2,cy+depth/2]:
            for z in [g,g+height+rim]:
                q=rotation@Vector((x,y,z))+Vector(p[3:6]);pixels.append(math.exp(p[6])*q.x/q.z+255.5)
    return max(pixels)-min(pixels)
report=dict(task='H4-005A',source_preserved_sha256=source_sha,target=str(target.relative_to(R)),target_sha256=sha(target),
            scope='Only planter/rim and door-window bars changed',protected_meshes_unchanged=len(protected),
            planter_body_before_m=[1.32,.52,.32],planter_body_after_m=[w,d,height],rim_outer_after_m=[w+.04,d+.04,height+rim],
            planter_width_source='User says wider; source06 right planter extends beyond screen/roof edge; metre values remain priors',
            projected_source06_width_before_px=projected_width(1.32,.52),projected_source06_width_after_px=projected_width(w,d),
            removed_old_grille_parts=removed_bars,new_straight_bars=len(new_bars),bars_per_window_model_count=4,
            bar_diameter_before_m=.016,bar_diameter_after_m=.020,
            verification='new meshes manifold; protected geometry unchanged; fresh fixed-camera renders',
            limits=['Width/depth20mm diameter and4bar count are model choices, not surveyed dimensions',
                    'User confirms straight vertical shape and relative thickening only','Existing camera/calibration uncertainties remain','No Unity/main-master replacement'])
(out/'v5-receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:report[k] for k in ['protected_meshes_unchanged','new_straight_bars','projected_source06_width_before_px','projected_source06_width_after_px']}),flush=True)
