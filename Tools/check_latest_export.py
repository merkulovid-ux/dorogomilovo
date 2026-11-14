import bpy
import json
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
out = ROOT/'Evidence/GarageLatestFix20261114'
data = json.loads((out/'export-cleanup.json').read_text(encoding='utf-8'))
polygon = data['cleanup']['footprint_xy']

def inside(x, y):
    value = False
    for a,b in zip(polygon,polygon[1:]+polygon[:1]):
        if (a[1]>y)!=(b[1]>y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: value=not value
    return value

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(ROOT/'Assets/Game/Art/Reconstruction/Reconstruction.fbx'))
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
latest=[o for o in meshes if o.name.startswith('Latest source study')]
assert len(latest)==44,len(latest)
assert not any(o.name=='Бережковская набережная 4 с2' for o in meshes)
remnants=[]
for ob in meshes:
    if not ob.name.startswith(('District Roof','District Glass','District Frame')):continue
    ob.data.calc_loop_triangles()
    for triangle in ob.data.loop_triangles:
        points=[ob.matrix_world@ob.data.vertices[i].co for i in triangle.vertices]
        center=sum(points,Vector())/3
        if 3<center.z<16 and inside(center.x,center.y):remnants.append([ob.name,list(center)])
assert not remnants,remnants[:10]
source=json.loads((out/'source-bounds.json').read_text(encoding='utf-8'))
expected={r['name']:r for r in source['latest'] if r['name'].startswith('SouthGable')}
actual_bounds={}
for ob in latest:
    points=[ob.matrix_world@Vector(c) for c in ob.bound_box]
    low=[min(p[i] for p in points) for i in range(3)];high=[max(p[i] for p in points) for i in range(3)]
    actual_bounds[ob.name]=low+high
errors={};matches={};used=set()
for name,record in expected.items():
    candidates=[(max(abs(a-b) for a,b in zip(bounds,record['min']+record['max'])),actual)
                for actual,bounds in actual_bounds.items() if actual not in used]
    error,actual=min(candidates)
    errors[name]=error;matches[name]=actual;used.add(actual)
assert len(errors)==17 and max(errors.values())<.002,(len(errors),errors)
report=dict(status='passed',mesh_count=len(meshes),latest_parts=len(latest),
            independently_matched_source_meshes=len(errors),max_source_bounds_error_m=max(errors.values()),
            source_geometry_correspondence=matches,
            tall_old_building_remnants=len(remnants),removed_faces=data['cleanup']['removed_faces'])
(out/'fbx-roundtrip.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report),flush=True)
