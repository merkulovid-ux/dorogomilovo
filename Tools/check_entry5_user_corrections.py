from pathlib import Path
import bpy,bmesh,json,math,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5UserCorrections20261116'
receipt=json.loads((out/'v5-receipt.json').read_text(encoding='utf-8'))
target=R/receipt['target'];bpy.ops.wm.open_mainfile(filepath=str(target))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV4.blend')==receipt['source_preserved_sha256']
bars=[o for o in bpy.context.scene.objects if o.name.startswith('Entry5 straight vertical bar')]
assert len(bars)==8
assert not any(o.name.startswith('Entry5V7 grille') for o in bpy.context.scene.objects)
for o in bars:
    assert abs(o.dimensions.x-.020)<1e-5 and abs(o.dimensions.y-.020)<1e-5
    assert abs(o.rotation_euler.x)<1e-6 and abs(o.rotation_euler.y)<1e-6
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
body=[o for o in bpy.context.scene.objects if o.name.startswith(('Entry5 planter widened side','Entry5 planter widened front rear'))]
points=[o.matrix_world@Vector(p) for o in body for p in o.bound_box]
size=[max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)]
assert all(abs(a-b)<1e-5 for a,b in zip(size,[1.60,.76,.32]))
assert all(math.isfinite(x) for o in bpy.context.scene.objects if o.type=='MESH' for v in o.data.vertices for x in v.co)
result=dict(status='passed',source_v4_preserved=True,straight_vertical_bars=8,rod_diameter_m=.020,
            planter_body_dimensions_m=size,other_protected_meshes_unchanged=receipt['protected_meshes_unchanged'],
            target_sha256=sha(target),metric_accuracy='prior_not_surveyed')
(out/'reopen-check.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
