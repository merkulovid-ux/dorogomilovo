"""Normalize OSM into an 800m square in a local east/north metre frame."""
import sys, json, math, hashlib, xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'district_vendor'))
from shapely.geometry import Polygon, LineString, box, mapping
from shapely.ops import polygonize, unary_union
from shapely import constrained_delaunay_triangles
from shapely.geometry import shape
ROOT=Path(__file__).resolve().parents[1]
nodes={}; ways={}; relations={}
for source in ['district','river','station','extra']:
    for e in ET.parse(ROOT/f'References/OSM/{source}.osm').getroot():
        if e.tag=='node': nodes[e.get('id')]=(float(e.get('lon')),float(e.get('lat')))
        elif e.tag=='way': ways[e.get('id')]=e
        elif e.tag=='relation': relations[e.get('id')]=e
def tags(e): return {v.get('k'):v.get('v') for v in e.findall('tag')}
def xy(p): return ((p[0]-37.567339)*111320*math.cos(math.radians(55.740482)),(p[1]-55.740482)*111320)
def pts(w): return [xy(nodes[n.get('ref')]) for n in w.findall('nd') if n.get('ref') in nodes]
extent=box(-400,-400,400,400)
features=[]; consumed=set(); omissions=[]
def add(id,t,g):
    g=g.intersection(extent)
    if not g.is_empty:
        features.append({'id':id,'tags':t,'geometry':mapping(g)})
for id,r in relations.items():
    t=tags(r)
    if not ('building'in t or t.get('natural')=='water'): continue
    groups={'outer':[],'inner':[]}
    for m in r.findall('member'):
        if m.get('type')!='way' or m.get('role') not in groups: continue
        w=ways.get(m.get('ref'))
        if w is None: continue
        p=pts(w)
        if len(p)>1: groups[m.get('role')].append(LineString(p)); consumed.add(m.get('ref'))
    shells=list(polygonize(unary_union(groups['outer'])))
    if not shells: omissions.append('relation/'+id); continue
    g=unary_union(shells)
    holes=list(polygonize(unary_union(groups['inner'])))
    if holes:g=g.difference(unary_union(holes))
    add('relation/'+id,t,g)
for id,w in ways.items():
    t=tags(w); p=pts(w)
    if len(p)<2:continue
    if id not in consumed and len(p)>3 and p[0]==p[-1] and ('building'in t or 'building:part'in t or t.get('amenity')=='parking' or t.get('natural')=='water' or t.get('landuse') in ['grass','forest','meadow'] or t.get('leisure') in ['park','garden'] or t.get('landcover')=='grass'):
        g=Polygon(p)
        if not g.is_valid:g=g.buffer(0)
        add('way/'+id,t,g)
    elif 'highway'in t or t.get('railway') in ['rail','light_rail','tram']:
        if t.get('tunnel')=='yes' or t.get('location')=='underground': continue
        add('way/'+id,t,LineString(p))
for e in ET.parse(ROOT/'References/OSM/district.osm').getroot().findall('node'):
    t=tags(e)
    if t.get('natural')=='tree' or t.get('highway')=='street_lamp':
        x,y=xy(nodes[e.get('id')])
        if abs(x)<=400 and abs(y)<=400:features.append({'id':'node/'+e.get('id'),'tags':t,'geometry':{'type':'Point','coordinates':[x,y]}})
water=unary_union([shape(f['geometry']) for f in features if f['tags'].get('water')=='river'])
features.append({'id':'land-base','tags':{'land-base':'yes'},'geometry':mapping(extent.difference(water))})
for f in features:
 g=shape(f['geometry'])
 if g.geom_type in ['Polygon','MultiPolygon']:
  f['triangles']=[list(p.exterior.coords)[:3] for p in constrained_delaunay_triangles(g).geoms]
  f['rectangle']=list(g.minimum_rotated_rectangle.exterior.coords)
data={'origin':[37.567339,55.740482],'extent_m':800,'axes':'X east, Y north, Z up','attribution':'© OpenStreetMap contributors; ODbL 1.0; https://www.openstreetmap.org/copyright','features':features,'omitted_unclosed_relations':omissions}
(ROOT/'References/OSM/district-normalized.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
print('FEATURES',len(features),'UNRESOLVED',omissions)
for f in features:
 if f['tags'].get('addr:street')=='Бережковская набережная' and f['tags'].get('addr:housenumber')=='4':print('HOUSE4',f['id'],Polygon(f['geometry']['coordinates'][0]).minimum_rotated_rectangle.wkt)
