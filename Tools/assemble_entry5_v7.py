from pathlib import Path
import bpy,json,hashlib,sys
from mathutils import Vector
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'Tools'));from entry5_front import build_entry5_front
src=R/'ArtSource/Blender/Studies/Entry5DetailCandidateV6.blend';master=R/'ArtSource/Blender/District/Berezhkovskaya800.blend';before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [src,master]};bpy.ops.wm.open_mainfile(filepath=str(src));bpy.context.view_layer.update();out=R/'Evidence/Entry5Consolidated20261113';out.mkdir(exist_ok=True)
def bounds(o):
 ps=[o.matrix_world@Vector(v) for v in o.bound_box];return Vector([min(p[i] for p in ps) for i in range(3)]),Vector([max(p[i] for p in ps) for i in range(3)])
removed=[];protected={}
for o in list(bpy.context.scene.objects):
 if o.type!='MESH':continue
 a,b=bounds(o);mat=o.data.materials[0].name.split('.')[0] if o.data.materials else ''
 if mat in ['Door','Brown frame','Glass dark','Glass pale','Frame white','Metal'] and a.x>-.76 and b.x<.76 and a.y>-.21 and b.y<.21 and b.z<3.1:
  removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
 else:protected[o.name]=[list(a),list(b)]
assert len(removed)>50,removed
mats={m.name.split('.')[0]:m for m in bpy.data.materials}
def obox(material,p,u,n,w,d,h):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name='Entry5V7 '+material;o.scale=(w,d,h);o.data.materials.append(mats[material])
def beam(material,a,b,r):
 v=Vector(b)-Vector(a);bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,depth=v.length,location=(Vector(a)+Vector(b))/2);o=bpy.context.object;o.name='Entry5V7 grille';o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.data.materials.append(mats[material])
f=json.loads((R/'References/Facade/entry5-proportions-candidate.json').read_text(encoding='utf-8'))['relative_height_fractions'];details=json.loads((R/'References/Facade/entry5-door-detail-proportions.json').read_text(encoding='utf-8'))['features'];record=build_entry5_front(obox,beam,Vector((0,0,.12)),Vector((1,0,0)),Vector((0,-1,0)),{'width':1.4,'height':2.95,'fractions':f,'detail_ratios':details})
bpy.context.view_layer.update();assert all([list(bounds(bpy.data.objects[n])[0]),list(bounds(bpy.data.objects[n])[1])]==v for n,v in protected.items())
ground=bounds(bpy.data.objects['Ground proxy'])[1].z;bottom=min(bounds(o)[0].z for o in bpy.context.scene.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.split('.')[0]=='Door');assert abs(bottom-ground)<.001,(bottom,ground)
sc=bpy.context.scene;sc.render.filepath=str(out/'entry5-v7.png');bpy.ops.render.render(write_still=True);target=R/'ArtSource/Blender/Studies/Entry5ConsolidatedV7.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in before.items())
(out/'receipt.json').write_text(json.dumps({'task':'H4-005','status':'consolidation_checks_pass','door_record':record,'removed_front_meshes':len(removed),'protected_meshes_unchanged':len(protected),'door_ground_gap':bottom-ground,'preserved_hashes':before,'source_ids':['REF-023','REF-024'],'limits':['Isolated candidate; no world registration or metric calibration','Brick/communications/inner screen/hardware not fully reconstructed','No main scene placement']},indent=2),encoding='utf-8')
