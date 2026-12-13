"""Measure conservative clearance between seat parts and both Q07 segments."""
from pathlib import Path
import bpy,json
from mathutils import Vector
root=Path.cwd()/'Evidence/Sprint29'
s=Vector((53.57,91.37,0)).normalized()
d=Vector((-91.37,53.57,0)).normalized()
def load(path):
    with bpy.data.libraries.load(str(root/path)) as (src,dst):
        dst.objects=src.objects
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    return dst.objects
seats=load('Arms/Seats.blend')
curbs=load('BenchFixed/Q07All.blend')
def span(o,axis):
    a=[(o.matrix_world@v.co).dot(axis) for v in o.data.vertices]
    return min(a),max(a)
report={}
for curb in curbs:
    parts=[o for o in seats if o.name.startswith(curb.name[:3]+' ::')]
    assert len(parts)==18
    end=max(span(o,s)[1] for o in parts)
    front=max(span(o,d)[1] for o in parts)
    side=span(curb,s)[1]-.18-end
    turn=span(curb,d)[1]-.35-front
    z=Vector((0,0,1))
    top=span(curb,z)[1]
    wall=span(curb,s)[1]-.18
    legs=min(wall-span(o,s)[1] for o in parts if span(o,z)[0]<=top)
    above=min(span(o,z)[0]-top for o in parts if span(o,s)[1]>=wall)
    report[curb.name[:3]]=dict(plan=round(side,4),returnGap=round(turn,4),legGap=round(legs,4),vertical=round(above,4))
print(report)
assert len(report)==6
(root/'Arms/clearance.json').write_text(json.dumps(report))
assert all(min(v["legGap"],v["vertical"],v["returnGap"])>0 for v in report.values())
