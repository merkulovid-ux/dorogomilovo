"""Recover courtyard features omitted by the initial district normalizer."""
import json,math,xml.etree.ElementTree as ET,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools/district_vendor'))
from shapely.geometry import Polygon,shape
from shapely import constrained_delaunay_triangles
r=ET.parse(ROOT/'References/OSM/district.osm').getroot()
nodes={e.get('id'):e for e in r.findall('node')}
def xy(e):return [(float(e.get('lon'))-37.567339)*111320*math.cos(math.radians(55.740482)),(float(e.get('lat'))-55.740482)*111320]
features=[]
ids={'1262306780','368025554','368025557','368025558','368025559','3715894959','3719079987'}
for e in r:
 if e.get('id') not in ids:continue
 tags={t.get('k'):t.get('v') for t in e.findall('tag')}
 coords=xy(e) if e.tag=='node' else [xy(nodes[n.get('ref')]) for n in e.findall('nd')]
 f={'id':e.tag+'/'+e.get('id'),'tags':tags,'coordinates':coords,'kind':e.tag}
 if tags.get('leisure')=='playground':
  poly=Polygon(coords);f['triangles']=[list(t.exterior.coords)[:3] for t in constrained_delaunay_triangles(poly).geoms];f['centroid']=list(poly.centroid.coords)[0];f['area_m2']=poly.area
 features.append(f)
assert len(features)==len(ids)
(ROOT/'References/OSM/house4-courtyard.json').write_text(json.dumps({'source':'district.osm','attribution':'OpenStreetMap contributors, ODbL 1.0','features':features},indent=2),encoding='utf-8')
print('COURTYARD_SOURCE',[(f['id'],f.get('area_m2')) for f in features])
