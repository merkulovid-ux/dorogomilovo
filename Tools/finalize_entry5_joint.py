from pathlib import Path
import bpy,bmesh,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Sprint3PreReview20261116';src=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV13.blend';bpy.ops.wm.open_mainfile(filepath=str(src))
parts=[o for o in bpy.context.scene.objects if o.name.startswith(('Entry5 planter flush side','Entry5 planter flush front rear','Entry5 planter flush coping','Entry5 solid inner return','Entry5 perpendicular perforated front'))]
base=next(o for o in parts if o.name.startswith('Entry5 perpendicular'));bpy.ops.object.select_all(action='DESELECT')
for o in parts:
 if o==base:continue
 mod=base.modifiers.new('Solid masonry and coping joint','BOOLEAN');mod.operation='UNION';mod.solver='EXACT';mod.object=o;bpy.context.view_layer.objects.active=base;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(o,do_unlink=True)
base.name='Entry5 joined screen return and flush planter';bm=bmesh.new();bm.from_mesh(base.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(base.data);bm.free()
uv=base.data.uv_layers.active or base.data.uv_layers.new(name='Metre UV')
for p in base.data.polygons:
 for i in p.loop_indices:
  v=base.matrix_world@base.data.vertices[base.data.loops[i].vertex_index].co;a,b=(v.x,v.y) if abs(p.normal.z)>.7 else ((v.y,v.z) if abs(p.normal.x)>.7 else (v.x,v.z));uv.data[i].uv=(a,b/.9000000358)
bpy.context.scene.render.filepath=str(out/'entry5-final-joined.png');bpy.ops.render.render(write_still=True)
target=src.with_name('House4EntryScreenCorrectedV14.blend');bpy.ops.wm.save_as_mainfile(filepath=str(target));print('JOINED_SAVED')
