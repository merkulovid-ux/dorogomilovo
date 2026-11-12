"""Compare current approximate map distances with ellipsoidal WGS84 distances.
Does not assess OSM source accuracy, elevation, cadastral boundaries or survey control.
"""
from pathlib import Path
import json,math,xml.etree.ElementTree as ET
from pyproj import Geod
ROOT=Path(__file__).resolve().parents[1]
nodes={};way=None
for name in ['district','river','station','extra']:
 root=ET.parse(ROOT/f'References/OSM/{name}.osm').getroot()
 for e in root:
  if e.tag=='node':nodes[e.get('id')]=(float(e.get('lon')),float(e.get('lat')))
  if e.tag=='way' and e.get('id')=='35815252':way=e
assert way is not None
pts=[nodes[e.get('ref')] for e in way.findall('nd')]
lon0,lat0=37.567339,55.740482
geod=Geod(ellps='WGS84')
def xy(q):return ((q[0]-lon0)*111320*math.cos(math.radians(lat0)),(q[1]-lat0)*111320)
checks=[]
for i,(a,b) in enumerate(zip(pts,pts[1:])):
 x,y=xy(a);xx,yy=xy(b);old=math.hypot(xx-x,yy-y)
 _,_,true=geod.inv(*a,*b)
 if true>.1:checks.append({'edge':i,'approximate_m':old,'ellipsoidal_m':true,'difference_m':old-true,'relative_percent':100*(old/true-1)})
report={'origin_wgs84_lon_lat':[lon0,lat0],'source':'Original OSM way35815252 node coordinates','reference':'pyproj.Geod WGS84 inverse geodesic','edges':checks,'max_absolute_edge_difference_m':max(abs(x['difference_m']) for x in checks),'max_relative_percent':max(abs(x['relative_percent']) for x in checks),'limits':['Ellipsoid distance is not sloped ground distance','OSM positional accuracy unknown','No vertical datum or real terrain heights established','Current111320*cos(latitude) projection is approximate; source error independent of projection error'],'geometry_changed':False}
(ROOT/'Evidence/DistrictFidelity/map-projection-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ['edges','limits']},indent=2))
