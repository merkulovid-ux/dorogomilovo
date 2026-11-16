from pathlib import Path
import bpy,bmesh,json,hashlib,math
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5GrilleHeight20261116'
d=json.loads((out/'receipt.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(R/d['source'])==d['source_sha256'];assert sha(R/d['target'])==d['target_sha256']
bpy.ops.wm.open_mainfile(filepath=str(R/d['target']))
def bounds(o):
    p=[o.matrix_world@Vector(v) for v in o.bound_box]
    return [min(v[i] for v in p) for i in range(3)],[max(v[i] for v in p) for i in range(3)]
panes=sorted([o for o in bpy.context.scene.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('Entry5 exterior glass')],key=lambda o:bounds(o)[0][0])
results=[]
for c,pane in zip(d['checks'],panes):
    bars=[o for o in bpy.context.scene.objects if o.name.startswith(f'Entry5 straight vertical bar leaf{c["leaf"]}-')];assert len(bars)==4
    lo,hi=bounds(pane)
    clear=hi[2]-max(bounds(o)[1][2] for o in bars);assert clear>.15
    assert min(bounds(o)[0][1] for o in bars)>hi[1]
    rails=[o for o in bpy.context.scene.objects if o.name.startswith(f'Entry5 rear grille cross rail leaf{c["leaf"]}')]
    assert abs(max(o.location.z for o in rails)-c['new_top_rail_z'])<1e-5
    for o in bars:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
    results.append(dict(leaf=c['leaf'],clear_upper_pane_m=clear,bars_behind_glass=True,upper_mount_at_source_height=True))
assert all(math.isfinite(v) for o in bpy.context.scene.objects if o.type=='MESH' for p in o.data.vertices for v in p.co)
assert not any(n in bpy.context.scene.objects for n in ['Metal.002','Signboard','Curtain','Curtain.001'])
report=dict(status='passed',target_sha256=sha(R/d['target']),checks=results,limits='Geometric/source-relative checks only; no camera/world calibration or human acceptance')
(out/'reopen-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
