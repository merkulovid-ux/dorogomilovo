from pathlib import Path
import bpy,bmesh,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5FlushPlanter20261116';r=json.loads((out/'receipt.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(R/r['source'])==r['source_sha256'];assert sha(R/r['target'])==r['target_sha256']
bpy.ops.wm.open_mainfile(filepath=str(R/r['target']))
def bounds(objects):
    ps=[o.matrix_world@Vector(p) for o in objects for p in o.bound_box]
    return [min(p.x for p in ps),max(p.x for p in ps)]
planter=[o for o in bpy.context.scene.objects if o.name.startswith('Entry5 planter ')]
screen=[o for o in bpy.context.scene.objects if o.name.startswith('Entry5 perpendicular perforated front')]
actual=bounds(planter);limits=bounds(screen);assert all(abs(a-b)<1e-5 for a,b in zip(actual,limits))
for o in planter:
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
assert len([o for o in bpy.context.scene.objects if o.name.startswith('Entry5 straight vertical bar')])==8
assert not any(n in bpy.context.scene.objects for n in ['Metal.002','Signboard','Curtain','Curtain.001'])
report=dict(status='passed',planter_including_coping_and_foliage_x=actual,screen_x=limits,maximum_lateral_overrun_m=max(actual[1]-limits[1],limits[0]-actual[0],0),target_sha256=sha(R/r['target']),limits='Lateral relationship only; dimensions not surveyed, no Unity transfer')
(out/'reopen-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
