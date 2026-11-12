import bpy,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def snapshot(path):
 bpy.ops.wm.open_mainfile(filepath=str(path))
 result={}
 for obj in bpy.context.scene.objects:
  if obj.type=='MESH' and obj.get('osm_id'):
   xy=sorted((round(v.co.x,5),round(v.co.y,5)) for v in obj.data.vertices)
   result[obj['osm_id']]={'xy_sha256':hashlib.sha256(json.dumps(xy).encode()).hexdigest(),'height_m':obj.dimensions.z}
 return result
before=snapshot(ROOT/'Evidence/DistrictFidelity/before/Berezhkovskaya800.blend')
after=snapshot(ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend')
missing=sorted(set(before)-set(after));changed_xy=[k for k in before if k in after and before[k]['xy_sha256']!=after[k]['xy_sha256']]
height_changes=[{'id':k,'before':before[k]['height_m'],'after':after[k]['height_m']} for k in before if k in after and abs(before[k]['height_m']-after[k]['height_m'])>.01]
assert not missing and not changed_xy,(missing,changed_xy)
assert all(x['id']=='way/35815252' for x in height_changes),height_changes
report={'building_bodies_before':len(before),'building_bodies_after':len(after),'missing':missing,'changed_xy':changed_xy,'height_changes':height_changes,'result':'PASS'}
(ROOT/'Evidence/DistrictFidelity/footprint-preservation.json').write_text(json.dumps(report,indent=2))
print('FOOTPRINT_PRESERVATION_PASS',report)
