"""Fresh-file verification of actual pane/grille/bolt layers and entrance exceptions."""
from pathlib import Path
import bpy, bmesh, json, math, hashlib
from mathutils import Vector
R = Path(__file__).resolve().parents[1]
out = R / 'Evidence/Entry5RearGrilles20261116'
receipt = json.loads((out/'v7-receipt.json').read_text(encoding='utf-8'))
bpy.ops.wm.open_mainfile(filepath=str(R/receipt['target']))
s = bpy.context.scene
def bounds(o):
    ps = [o.matrix_world @ Vector(p) for p in o.bound_box]
    return [min(p[i] for p in ps) for i in range(3)], [max(p[i] for p in ps) for i in range(3)]
bars = [o for o in s.objects if o.name.startswith('Entry5 straight vertical bar')]
glass = [o for o in s.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('Entry5 exterior glass')]
heads = [o for o in s.objects if o.name.startswith('Entry5 rear HEX bolt head')]
assert len(bars)==8 and len(glass)==2 and len(heads)==8
assert min(bounds(o)[0][1] for o in bars) > max(bounds(o)[1][1] for o in glass)
door_back = max(bounds(bpy.data.objects[n])[1][1] for n in ['Entry5V7 Door','Entry5V7 Door.001'])
assert min(bounds(o)[0][1] for o in heads) > door_back
for o in bars + heads + [bpy.data.objects[n] for n in ['Entry5V7 Door','Entry5V7 Door.001']]:
    bm=bmesh.new(); bm.from_mesh(o.data); assert all(e.is_manifold for e in bm.edges), o.name; bm.free()
assert all(math.isfinite(x) for o in s.objects if o.type=='MESH' for v in o.data.vertices for x in v.co)
assert not any(n in s.objects for n in receipt['removed_objects'])
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV6.blend')==receipt['source_sha256']
assert sha(R/receipt['target'])==receipt['target_sha256']
report=dict(status='passed', bars_behind_glass=True, bolts_rear_of_leaf=True, first_entry_only_boxes_absent=True,
    bars=8, bolt_heads=8, metric_and_count_status='model priors, not surveyed', target_sha256=receipt['target_sha256'])
(out/'v7-reopen-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))
