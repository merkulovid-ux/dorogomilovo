"""Reopen V9 and retest canopy plus the previous entrance corrections."""
from pathlib import Path
import bpy,bmesh,json,hashlib,math
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5WholeReview20261116'
r=json.loads((out/'receipt.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(R/r['source'])==r['source_sha256'];assert sha(R/r['target'])==r['target_sha256']
bpy.ops.wm.open_mainfile(filepath=str(R/r['target']))
def bounds(o):
    ps=[o.matrix_world@Vector(v) for v in o.bound_box]
    return [min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]
for n in r['added_meshes']:
    o=bpy.data.objects[n];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
    assert o.data.materials[0].name.startswith('Entry5 canopy grey metal')
roof=bpy.data.objects['Concrete'];actual=bounds(roof)
assert all(abs(a-b)<1e-5 for aa,bb in zip(actual,r['slab_bounds_preserved']) for a,b in zip(aa,bb))
panes=sorted([o for o in bpy.context.scene.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('Entry5 exterior glass')],key=lambda o:bounds(o)[0][0]);assert len(panes)==2
for i,pane in enumerate(panes,1):
    bars=[o for o in bpy.context.scene.objects if o.name.startswith(f'Entry5 straight vertical bar leaf{i}-')];assert len(bars)==4
    assert min(bounds(o)[0][1] for o in bars)>bounds(pane)[1][1]
    assert bounds(pane)[1][2]-max(bounds(o)[1][2] for o in bars)>.15
assert not any(n in bpy.context.scene.objects for n in ['Metal.002','Signboard','Curtain','Curtain.001'])
assert all(math.isfinite(x) for o in bpy.context.scene.objects if o.type=='MESH' for v in o.data.vertices for x in v.co)
report=dict(status='passed',target_sha256=sha(R/r['target']),canopy_added_meshes=4,slab_bounds_preserved=True,previous_grille_and_box_corrections_preserved=True,limits='No world/camera calibration, Unity import or human acceptance inferred')
(out/'reopen-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
