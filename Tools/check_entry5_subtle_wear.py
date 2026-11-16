from pathlib import Path
import bpy,json,hashlib,struct
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5SubtleWear20261116';r=json.loads((out/'receipt.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def signatures():
    result={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        h=hashlib.sha256()
        for row in o.matrix_world:
            for x in row:h.update(struct.pack('d',x))
        for v in o.data.vertices:
            for x in v.co:h.update(struct.pack('d',x))
        for p in o.data.polygons:
            for x in p.vertices:h.update(struct.pack('i',x))
        result[o.name]=h.hexdigest()
    return result
bpy.ops.wm.open_mainfile(filepath=str(R/r['source']));before=signatures()
bpy.ops.wm.open_mainfile(filepath=str(R/r['target']));assert signatures()==before
for name in ['Entry5V7 Door','Entry5V7 Door.001']:
    mat=bpy.data.objects[name].data.materials[0];assert 'subtle lower door paint wear' in mat.name
    bs=mat.node_tree.nodes.get('Principled BSDF');assert bs.inputs['Base Color'].is_linked and bs.inputs['Roughness'].is_linked
def xbounds(objects):
    p=[o.matrix_world@Vector(v) for o in objects for v in o.bound_box];return [min(v.x for v in p),max(v.x for v in p)]
planter=xbounds([o for o in bpy.context.scene.objects if o.name.startswith('Entry5 planter ')])
screen=xbounds([o for o in bpy.context.scene.objects if o.name.startswith('Entry5 perpendicular perforated front')])
assert all(abs(a-b)<1e-5 for a,b in zip(planter,screen))
assert sha(R/r['source'])==r['source_sha256'];assert sha(R/r['target'])==r['target_sha256']
result=dict(status='passed',unchanged_mesh_geometry=len(before),door_materials_linked=True,planter_screen_x_limits=planter,target_sha256=r['target_sha256'],limits='Procedural wear appearance and exact weathering remain review candidates; Unity baking not done')
(out/'reopen-check.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
