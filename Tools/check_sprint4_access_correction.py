"""Actual file QA, distinct from source likeness/camera acceptance."""
from pathlib import Path
import bpy,bmesh,json,hashlib,math
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Sprint4RearSection20261116';r=json.loads((out/'access-correction-receipt.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
path=R/r['target'];assert sha(path)==r['target_sha256'];bpy.ops.wm.open_mainfile(filepath=str(path));s=bpy.context.scene
assert all(sha(R/p)==h for p,h in r['protected_files'].items())
root=bpy.data.collections['H4-003A rear field — source06 user-confirmed entrance5'];meshes=[o for o in root.all_objects if o.type=='MESH']
bad=[];instances=[]
for o in meshes:
    bm=bmesh.new();bm.from_mesh(o.data);count=sum(not e.is_manifold for e in bm.edges)
    if count:bad.append(dict(name=o.name,nonmanifold=count))
    bm.free();assert all(math.isfinite(x) for v in o.data.vertices for x in v.co)
    pts=[o.matrix_world@Vector(v) for v in o.bound_box];lo=[min(v[i] for v in pts) for i in range(3)];hi=[max(v[i] for v in pts) for i in range(3)]
    instances.append(dict(name=o.name,bounds_min=lo,bounds_max=hi,dimensions=[b-a for a,b in zip(lo,hi)],metric_status='actual model dimensions, not survey'))
assert not bad,bad
wall=bpy.data.objects['Rear06 wall with actual openings'];occluded=[]
for c in r['opening_cells']:
    origin=wall.matrix_world.inverted()@Vector((c['x'],-1,c['z']))
    hit=wall.ray_cast(origin,Vector((0,1,0)),distance=2)[0]
    if hit:occluded.append(c['id'])
assert not occluded,occluded
rungs=[o for o in root.all_objects if o.name.startswith('Fire ladder rung')];assert len(rungs)>70
zs=sorted(o.location.z for o in rungs);assert max(abs((b-a)-.29) for a,b in zip(zs,zs[1:]))<1e-4
assert all(len([o for o in root.all_objects if o.name.startswith(f'BAL-{i:02} ')])>6 for i in range(1,7))
# Door thresholds meet the top of the relevant landing within10cm model tolerance.
door_thresholds={c['id']:c['z']-c['h']/2 for c in r['opening_cells'] if c['kind']=='access_door_candidate'}
assert abs(door_thresholds['D-walkway-access-1']-24.515)<.1
assert abs(door_thresholds['D-walkway-access-2']-27.765)<.1
sourcecam=json.loads((out/'source06-camera.json').read_text())
result=dict(geometry_status='passed',target_sha256=sha(path),new_field_meshes=len(meshes),nonmanifold_edges=0,finite_vertices=True,actual_openings=len(r['opening_cells']),wall_blocked_openings=occluded,rung_count=len(rungs),rung_spacing_model_m=.29,landing_thresholds=door_thresholds,protected_source_files_preserved=True,
    source_comparison=dict(status='not_passed',camera_coordinate_rmse_px=sourcecam['rmse_coordinate_px'],max_centre_error_px=sourcecam['max_centre_error_px'],independent_upper_view='not_registered'),
    human_acceptance='pending',world_placement='not_verified',unity='not_run_out_of_scope')
(out/'access-correction-qa.json').write_text(json.dumps(result,indent=2),encoding='utf-8');(out/'access-correction-instances.json').write_text(json.dumps(dict(frame=r['local_frame'],instances=instances),indent=2),encoding='utf-8');print(json.dumps(result))
