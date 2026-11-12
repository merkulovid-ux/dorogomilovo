"""Read V3, make reversible source-supported no-projecting-steps candidate."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];src=R/'ArtSource/Blender/Studies/Entry5ContextCandidateV3.blend';master=R/'ArtSource/Blender/District/Berezhkovskaya800.blend';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before={str(p):sha(p) for p in [src,master]};out=R/'Evidence/Entry5Approach20261113';out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(src));scene=bpy.context.scene;bpy.context.view_layer.update()
removed=[]
for o in list(scene.objects):
 if o.type!='MESH' or not o.data.materials or o.data.materials[0].name!='Paving':continue
 pts=[o.matrix_world@Vector(v) for v in o.bound_box];lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)));hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)));size=hi-lo
 if abs(size.x-1.75)<.001 and (abs(size.y-.6)<.001 or abs(size.y-.5)<.001):
  removed.append({'name':o.name,'min':list(lo),'max':list(hi)});bpy.data.objects.remove(o,do_unlink=True)
assert len(removed)==3,removed
# Existing approach remains a diagnostic ground proxy. No new surveyed slope is invented.
cam=scene.camera;cam.location=(-.35,-7,2.15);cam.rotation_euler=(Vector((0,0,1.75))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP';cam.data.lens=45
scene.render.resolution_x=900;scene.render.resolution_y=1100;scene.render.resolution_percentage=100;scene.render.filepath=str(out/'door-facing.png');bpy.ops.render.render(write_still=True)
cam.location=(-4,-7,3.3);cam.rotation_euler=(Vector((0,-.3,1.5))-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.filepath=str(out/'approach-overview.png');bpy.ops.render.render(write_still=True)
target=R/'ArtSource/Blender/Studies/Entry5ApproachCandidateV4.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert all(sha(Path(p))==h for p,h in before.items())
(out/'receipt.json').write_text(json.dumps({'task':'H4-005','sources':['REF-023 original06','REF-024 original07'],'removed':removed,'preserved_hashes':before,'candidate':str(target.relative_to(R)),'limits':['No projecting paired steps visible in source06/07; road curb is distinct','Ground and door threshold grades remain provisional; no measured slope','Cameras diagnostic, not calibrated photo registration','No production placement or Unity export']},indent=2),encoding='utf-8')
