from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];src=R/'ArtSource/Blender/Studies/Entry5ApproachCandidateV4.blend';master=R/'ArtSource/Blender/District/Berezhkovskaya800.blend';hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [src,master]};out=R/'Evidence/Entry5Approach20261113';bpy.ops.wm.open_mainfile(filepath=str(src));bpy.context.view_layer.update()
def bounds(o):
 v=[o.matrix_world@Vector(c) for c in o.bound_box];return Vector([min(p[i] for p in v) for i in range(3)]),Vector([max(p[i] for p in v) for i in range(3)])
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH'];door=min(bounds(o)[0].z for o in meshes if o.data.materials and o.data.materials[0].name=='Door');ground=bpy.data.objects['Ground proxy'];top=bounds(ground)[1].z;delta=door-top
bench=[o for o in meshes if bounds(o)[1].x<-1.3 and bounds(o)[1].z<1.4 and o!=ground];assert len(bench)>10
changed=[]
for o in [ground]+bench+[o for o in meshes if o.data.materials and o.data.materials[0].name=='Paving']:
 o.location.z+=delta;changed.append(o.name)
bpy.context.view_layer.update();legs=[]
for o in bench:
 if not o.name.startswith('Cylinder'):continue
 a,b=bounds(o);axis=(o.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
 if abs(axis.z)>.99999 and b.x-a.x<.1 and b.y-a.y<.1 and .2<b.z-a.z<.6:legs.append(a.z-bounds(ground)[1].z)
assert len(legs)==4 and max(abs(g) for g in legs)<.001,legs
assert abs(door-bounds(ground)[1].z)<.001
cam=bpy.context.scene.camera;cam.location=(-.35,-7,2.15);cam.rotation_euler=(Vector((0,0,1.75))-cam.location).to_track_quat('-Z','Y').to_euler();sc=bpy.context.scene;sc.render.resolution_x=900;sc.render.resolution_y=1100;sc.render.filepath=str(out/'approach-v5.png');bpy.ops.render.render(write_still=True)
target=R/'ArtSource/Blender/Studies/Entry5ApproachCandidateV5.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items())
(out/'v5-checks.json').write_text(json.dumps({'task':'H4-005','ground_datum_delta_model_m':delta,'door_ground_gap_model_m':door-bounds(ground)[1].z,'bench_leg_gaps_model_m':legs,'changed_objects':changed,'preserved_hashes':hashes,'status':'candidate_continuity_pass','limits':['Flat apron is a diagnostic model constraint, not a surveyed courtyard level','Road curb and actual terrain slope excluded; photo plane matching pending','No production or Unity replacement']},indent=2),encoding='utf-8')
