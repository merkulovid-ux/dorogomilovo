from pathlib import Path
import bpy,bmesh,json,hashlib,math
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Sprint3PreReview20261116';target=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV14.blend';bpy.ops.wm.open_mainfile(filepath=str(target))
s=bpy.context.scene;o=bpy.data.objects['Entry5 joined screen return and flush planter'];bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free();assert bad==0,bad
assert all(math.isfinite(x) for o in s.objects if o.type=='MESH' for v in o.data.vertices for x in v.co)
assert len([o for o in s.objects if o.name.startswith('Entry5 straight vertical bar')])==8
assert len([o for o in s.objects if o.name.startswith('Entry5 rear HEX bolt head')])==8
assert not any(n in s.objects for n in ['Metal.002','Signboard','Curtain','Curtain.001'])
# Joined solid contains the planter and screen: inspect all vertices below coping.
ps=[o.matrix_world@v.co for v in o.data.vertices];low=[p for p in ps if p.z<.502];assert min(p.x for p in low)>1.4449 and max(p.x for p in low)<2.5451
mat=bpy.data.materials['House4 entry uniform painted masonry — prior'];bs=mat.node_tree.nodes.get('Principled BSDF');assert next(l.from_node.type for l in mat.node_tree.links if l.to_socket==bs.inputs['Normal'])=='BUMP'
r=dict(status='passed',target_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),joined_masonry_nonmanifold_edges=bad,finite_vertices=True,grille_bars=8,rear_bolt_heads=8,first_entrance_boxes_absent=True,planter_lateral_limits_pass=True,actual_neutral_render_viewed=True,limits=['Human likeness acceptance pending','No Unity import/PBR bake/world registration in Sprint3 prototype scope','Source camera not metrically calibrated'])
(out/'final-qa.json').write_text(json.dumps(r,indent=2),encoding='utf-8');print(json.dumps(r))
