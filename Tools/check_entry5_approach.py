from pathlib import Path
import bpy,json
from mathutils import Vector
R=Path(__file__).resolve().parents[1];p=R/'ArtSource/Blender/Studies/Entry5ApproachCandidateV4.blend';bpy.ops.wm.open_mainfile(filepath=str(p));bpy.context.view_layer.update()
def bounds(o):
 v=[o.matrix_world@Vector(c) for c in o.bound_box];return [min(p.z for p in v),max(p.z for p in v)]
doors=[bounds(o) for o in bpy.context.scene.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='Door'];ground=bpy.data.objects['Ground proxy'];g=bounds(ground);bottom=min(x[0] for x in doors)
assert len(doors)>=2
(R/'Evidence/Entry5Approach20261113/reopen-check.json').write_text(json.dumps({'reopened':True,'door_bottom_model_m':bottom,'ground_top_model_m':g[1],'gap_model_m':bottom-g[1],'status':'candidate_rejected_for_ground_gap','metric_status':'existing model coordinates only; not surveyed dimensions'},indent=2),encoding='utf-8')
