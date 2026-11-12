from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];source=ROOT/'ArtSource/Blender/Studies/Entry5ContextCandidateV3.blend';h=hashlib.sha256(source.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(source))
def bounds(o):
 pts=[o.matrix_world@Vector(v) for v in o.bound_box];return [min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]
ground=bpy.data.objects['Ground proxy'];low,high=bounds(ground);legs=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH' or not o.name.startswith('Cylinder'):continue
 a,b=bounds(o)
 axis=(o.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
 if abs(axis.z)>.99999 and b[0]<-1.3 and b[0]-a[0]<.1 and b[1]-a[1]<.1 and .2<b[2]-a[2]<.6:legs.append({'name':o.name,'bottom_z':a[2],'gap_from_ground':a[2]-high[2]})
assert len(legs)==4,legs
assert all(abs(r['gap_from_ground'])<.001 for r in legs),legs
assert hashlib.sha256(source.read_bytes()).hexdigest()==h
(ROOT/'Evidence/Entry5Context20261112/ground-checks.json').write_text(json.dumps({'task':'H4-005','source_sha256':h,'source_unchanged':True,'bench_vertical_leg_count':len(legs),'legs':legs,'ground_top_prior':high[2],'status':'model_supports_pass','limits':'Diagnostic flat ground only, not surveyed yard terrain or actual house placement'},indent=2),encoding='utf-8');print('BENCH_GROUND_PASS',flush=True)
