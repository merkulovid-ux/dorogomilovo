"""Check generated instance locations against independently mapped footprints."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Tools/district_vendor'))
from shapely.geometry import Polygon,Point,shape
data=json.loads((ROOT/'References/OSM/district-normalized.json').read_text(encoding='utf-8'))
buildings={f['id']:shape(f['geometry']) for f in data['features'] if 'building'in f['tags']}
instances=json.loads((ROOT/'References/Dimensions/model-instances.json').read_text())['instances']
collisions=[];checked=[]
for item in instances:
 if item['kind']=='basketball_court':
  p,u,n=item['position_m'],item['axis_u'],item['axis_outward'];d=item['dimensions_m'];hx=d['length']/2;hy=d['width']/2
  geometry=Polygon([(p[0]+u[0]*x+n[0]*y,p[1]+u[1]*x+n[1]*y) for x,y in [(-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)]])
 elif item['kind'] in ['birch','deciduous_tree','bench']:
  geometry=Point(item['position_m'][:2]).buffer(.10)
 else:continue
 hits=[key for key,footprint in buildings.items() if geometry.intersection(footprint).area>.01]
 checked.append({'kind':item['kind'],'position_m':item['position_m'],'building_intersections':hits})
 if hits:collisions.append(checked[-1])
assert not collisions,collisions
result={'result':'PASS','checked_instances':len(checked),'collisions':collisions,'instances':checked,'limits':'Checks against mapped building footprints only; does not prove exact placement, ownership, tree-crown clearance, accessibility or equipment safety.'}
(ROOT/'Evidence/DistrictFidelity/courtyard-layout-check.json').write_text(json.dumps(result,indent=2))
print('COURTYARD_LAYOUT_PASS',len(checked))
