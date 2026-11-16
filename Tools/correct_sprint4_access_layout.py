"""QA correction of landing access apertures in detailed candidate; dimensions remain priors."""
from pathlib import Path
import bpy,bmesh,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Sprint4RearSection20261116'
src=R/'ArtSource/Blender/Studies/House4Entry5RearDetailedCandidateV2.blend';target=src.with_name('House4Entry5RearDetailedCandidateV3.blend');assert not target.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(src)
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
report=json.loads((out/'final-receipt.json').read_text());wall=bpy.data.objects['Rear06 wall with actual openings'];brick=wall.data.materials[0]
group=bpy.data.collections['Window cells'];white=bpy.data.materials['Rear06 aged white frame'];glass=bpy.data.materials['Rear06 exterior glass'];shade=bpy.data.materials['Rear06 occlusion backing no interior'];blue=bpy.data.materials['Rear06 blue-grey parapet']
def box(name,pos,size,mat):
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for c in list(o.users_collection):c.objects.unlink(o)
    group.objects.link(o)
    if mat:o.data.materials.append(mat)
    return o
def boolean(o,cutter,operation):
    mod=o.modifiers.new('QA actual landing aperture','BOOLEAN');mod.solver='EXACT';mod.operation=operation;mod.object=cutter;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
def restore_old(cell):
    fill=box('temporary restore old aperture',(cell['x'],.2,cell['z']),(cell['w']+.02,.4,cell['h']+.02),brick);boolean(wall,fill,'UNION');bpy.data.objects.remove(fill,do_unlink=True)
def cut(cell):
    cutter=box('temporary new aperture',(cell['x'],.2,cell['z']),(cell['w'],.8,cell['h']),None);boolean(wall,cutter,'DIFFERENCE');bpy.data.objects.remove(cutter,do_unlink=True)
def rebuild(cell):
    name=cell['id'];x,z,w,h=cell['x'],cell['z'],cell['w'],cell['h']
    for o in list(s.objects):
        if o.name.startswith(name+' '):bpy.data.objects.remove(o,do_unlink=True)
    box(name+' occlusion backing',(x,.21,z),(w-.015,.02,h-.015),shade)
    box(name+' glazing',(x,.14,z),(w-.08,.018,h-.08),glass)
    for xx in [x-w/2+.0275,x+w/2-.0275]:box(name+' jamb',(xx,.055,z),(.055,.12,h),white)
    for zz in [z-h/2+.0275,z+h/2-.0275]:box(name+' head sill',(x,.055,zz),(w,.12,.055),white)
    box(name+' mullion',(x,.047,z),(.0385,.1,h-.055),white)
    if cell['kind'].startswith('access'):
        box(name+' uncertain lower access panel',(x,.02,z-h/2+.64),(w-.1,.04,1.28),blue)
        cell['source_status']='Access existence inferred from source walkway; exact door size/handedness still candidate'
for name,z,h,kind in [('C-visibleband07',25.1,1.58,'window')]:
    cell=next(c for c in report['opening_cells'] if c['id']==name);restore_old(cell);cell.update(z=z,h=h,kind=kind);cut(cell);rebuild(cell)
old=next(c for c in report['opening_cells'] if c['id']=='C-upper-walkway-access');restore_old(old)
for o in list(s.objects):
    if o.name.startswith('C-upper-walkway-access '):bpy.data.objects.remove(o,do_unlink=True)
report['opening_cells'].remove(old)
# Source06: the column nearest the ladder is ordinary windows. Accesses are
# farther right. One narrow glazed leaf is a candidate; equal double doors were unsupported.
for idx,z in enumerate([25.60,28.85],1):
    cell=dict(id=f'D-walkway-access-{idx}',x=11.0,z=z,w=.95,h=2.10,parts=1,kind='access_door_candidate',source_status='Source06 farther-right landing access; width and hidden lower leaf remain prior')
    cut(cell);rebuild(cell);report['opening_cells'].append(cell)
    for o in list(s.objects):
        if o.name.startswith(cell['id']+' mullion'):bpy.data.objects.remove(o,do_unlink=True)
    box(cell['id']+' upper leaf division',(11.0,.025,z+.06),(.85,.07,.045),white)
    report['dimensions'][f'D_access_{idx}_x']=dict(value=11.0,unit='m',note='Farther-right access position prior, source06; not world-registered')
    report['dimensions'][f'D_access_{idx}_width']=dict(value=.95,unit='m',note='Single narrow leaf candidate; not surveyed')
# Join front/side parapets so flat plates do not produce false dark corner seams.
for i in range(1,7):
    parts=[o for o in s.objects if o.name.startswith(f'BAL-{i:02} ') and 'parapet' in o.name]
    if not parts:continue
    base=next(o for o in parts if 'blue parapet' in o.name)
    for o in parts:
        if o==base:continue
        boolean(base,o,'UNION');bpy.data.objects.remove(o,do_unlink=True)
# Appearance-only light backing where light curtains/opaque reflections are visible.
mat=bpy.data.materials.new('Rear06 pale glazing backing — appearance proxy');mat.diffuse_color=(.42,.44,.40,1);mat.use_nodes=True;mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color
for o in s.objects:
    if o.type=='MESH' and ('dark reveal' in o.name or 'occlusion backing' in o.name) and o.name.startswith(('A-visibleband','B-visibleband')):
        o.data.materials[0]=mat
bad=[]
for o in bpy.data.collections['H4-003A rear field — source06 user-confirmed entrance5'].all_objects:
    if o.type!='MESH':continue
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));n=sum(not e.is_manifold for e in bm.edges)
    if n:bad.append((o.name,n))
    bm.to_mesh(o.data);bm.free()
assert not bad,bad
cam=s.camera;views=[('corrected-overview',(21,-35,18),(2,0,15),1000,1400),('corrected-access',(13,-11,26),(8,-.3,26),1100,1100),('corrected-balconies',(-10,-13,16),(-3,0,15),1000,1200)]
for name,pos,look,w,h in views:
    cam.location=pos;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);print('VIEW_DONE',name,flush=True)
cam.location=views[0][1];cam.rotation_euler=(Vector(views[0][2])-cam.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=1000;s.render.resolution_y=1400
bpy.ops.wm.save_as_mainfile(filepath=str(target));assert sha(src)==before
report.update(target=str(target.relative_to(R)),target_sha256=sha(target),candidate_v1_preserved_sha256=before,qa_corrections=['User rejection corrected: near-ladder C column regular windows; access leaves farther right at D, no unsupported symmetric double doors','Parapet plate corners joined','Light window backing appearance proxy; no interior modeled'],views=[v[0] for v in views])
(out/'access-correction-receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('FINAL_CONNECTIONS_SAVED')
