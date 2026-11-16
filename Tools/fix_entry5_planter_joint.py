"""Remove coincident planter/screen surfaces revealed by flush alignment."""
from pathlib import Path
import bpy,bmesh,json,hashlib
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5FlushPlanter20261116'
source=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV10.blend';target=source.with_name('House4EntryScreenCorrectedV11.blend');assert not target.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(source)
bpy.ops.wm.open_mainfile(filepath=str(source))
walls=[o for o in bpy.context.scene.objects if o.name.startswith(('Entry5 solid inner return','Entry5 perpendicular perforated front'))]
parts=[o for o in bpy.context.scene.objects if o.name.startswith('Entry5 planter flush')]
for wall in walls:
    cutter=wall.copy();cutter.data=wall.data.copy();bpy.context.scene.collection.objects.link(cutter)
    # Expand only in X for a concealed .5mm joint allowance; removes coplanar
    # side faces while retaining the existing structural screen untouched.
    cutter.scale.x*=1.001
    for o in parts:
        mod=o.modifiers.new('Remove concealed wall overlap','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
        bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
for o in parts:
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges),o.name;bm.to_mesh(o.data);bm.free()
bpy.context.scene.render.filepath=str(out/'v11-overview.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target));assert sha(source)==before
d=json.loads((out/'receipt.json').read_text());d.update(target=str(target.relative_to(R)),target_sha256=sha(target),joint_fix='Subtracted concealed structural wall overlap from planter; original walls unchanged; .1% X cutter allowance')
(out/'v11-receipt.json').write_text(json.dumps(d,indent=2),encoding='utf-8');print('PLANTER_JOINT_FIXED')
