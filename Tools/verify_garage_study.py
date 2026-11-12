"""Verify the reopened study's actual mesh extents against source-backed library parameters."""
from pathlib import Path
import json
import math
import sys
import bpy

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools/district_vendor'))
from shapely.geometry import shape, Polygon
from shapely.ops import unary_union
lib={r['key']:r for r in json.loads((ROOT/'References/Dimensions/library.json').read_text(encoding='utf-8'))['records']}
ob=bpy.data.objects['Neighbour way/35815253']
actual=max(v.co.z for v in ob.data.vertices)-min(v.co.z for v in ob.data.vertices)
assert abs(actual-lib['neighbor6.study_height']['value'])<.001
assert ob['reported_floors']==lib['neighbor6.floors']['value']==5
roofs=[ob for ob in bpy.context.scene.objects if ob.name.endswith(' roof')]
assert len(roofs)==2
roof=bpy.data.objects['Garage connected roof']
face=roof.data.polygons[1]
actual_garage=Polygon([(roof.data.vertices[i].co.x,roof.data.vertices[i].co.y) for i in face.vertices])
source=json.loads((ROOT/'References/Courtyard/garage-roof-candidates.geojson').read_text(encoding='utf-8'))
expected_garage=unary_union([Polygon(f['properties']['local_xy_m']) for f in source['features'] if f['properties'].get('building_role') in ['garage','garage_connector']])
assert actual_garage.is_valid and actual_garage.geom_type=='Polygon'
assert expected_garage.symmetric_difference(actual_garage).area<.002
assert not any(ob.name.startswith('G-E gate') for ob in bpy.context.scene.objects)
assert bpy.data.objects['Boilerhouse4s2 provisional wall envelope']['building_role']=='boilerhouse'
assert all(math.isfinite(c) for ob in bpy.context.scene.objects if ob.type=='MESH' for v in ob.data.vertices for c in v.co)
data=json.loads((ROOT/'References/OSM/district-normalized.json').read_text(encoding='utf-8'))
buildings=unary_union([shape(f['geometry']) for f in data['features'] if 'building' in f['tags']])
surfaces=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and ob.name.startswith(('Mapped service drives','Mapped parking '))]
assert surfaces
overlap=0.
for ob in surfaces:
    for face in ob.data.polygons:
        polygon=Polygon([(ob.data.vertices[i].co.x,ob.data.vertices[i].co.y) for i in face.vertices])
        overlap+=polygon.intersection(buildings).area
assert overlap<.002,overlap
result={'reopened_file':bpy.data.filepath,'neighbor6_reported_floors':5,'neighbor6_actual_model_height_m':actual,'expected_height_m':lib['neighbor6.study_height']['value'],'physical_height_status':'estimated_from_reported_floors_not_surveyed','roof_parts':2,'garage_connected_components':1,'boilerhouse4s2_classification':'user_confirmed','boilerhouse_garage_gates':0,'connector_shape_status':'estimated; physical_connection_user_confirmed','nonfinite_vertices':False,'master_merged':False,'accepted_camera_fit':False}
result['mapped_surface_meshes']=len(surfaces);result['surface_overlap_with_mapped_buildings_m2']=overlap
(ROOT/'Evidence/CourtyardStudy/reopened-geometry-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('GARAGE_STUDY_REOPEN_PASS',result,flush=True)
