from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];src=R/'ArtSource/Blender/Studies/Entry5ConsolidatedV7.blend';h=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(src));bpy.context.view_layer.update();out=R/'Evidence/Entry5GroundSurface20261113';out.mkdir(exist_ok=True)
def bb(o):
 ps=[o.matrix_world@Vector(v) for v in o.bound_box];return [min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]
g=bpy.data.objects['Ground proxy'];gl,gh=bb(g);removed=[]
for o in list(bpy.context.scene.objects):
 if o.type!='MESH' or not o.data.materials or o.data.materials[0].name.split('.')[0]!='Paving':continue
 a,b=bb(o);inside=all(gl[i]<=a[i]+.001 and b[i]<=gh[i]+.001 for i in [0,1]);same=abs(b[2]-gh[2])<.001
 if inside and same:removed.append({'name':o.name,'min':a,'max':b,'surface_delta_model_m':b[2]-gh[2]});bpy.data.objects.remove(o,do_unlink=True)
assert len(removed)==1,removed
sc=bpy.context.scene;sc.render.filepath=str(out/'no-overlap.png');bpy.ops.render.render(write_still=True);target=R/'ArtSource/Blender/Studies/Entry5ConsolidatedV8.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(src.read_bytes()).hexdigest()==h
(out/'receipt.json').write_text(json.dumps({'task':'H4-005','removed_coplanar_contained_surfaces':removed,'source_preserved_sha256':h,'scope':'redundant diagnostic apron removed; ground remains, no material palette change','candidate':str(target.relative_to(R))},indent=2),encoding='utf-8')
