"""Independent footprint-source comparison. Does not overwrite source/model geometry."""
from pathlib import Path
import json,sys,math
ROOT=Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'Tools/district_vendor'))
from shapely.geometry import shape,mapping
from shapely.ops import transform
from shapely.affinity import translate
from pyproj import Transformer,CRS
raw=json.loads((ROOT/'References/Cadastre/house4-building-response.json').read_text(encoding='utf-8'))
feature=raw['data']['features'][0]
assert feature['properties']['options']['cad_num']=='77:07:0007005:1000'
assert feature['geometry']['crs']['properties']['name']=='EPSG:3857'
inverse=Transformer.from_crs(3857,4326,always_xy=True)
ll=transform(inverse.transform,shape(feature['geometry']))
lon0,lat0=37.567339,55.740482
cad=transform(lambda x,y:((x-lon0)*111320*math.cos(math.radians(lat0)),(y-lat0)*111320),ll)
data=json.loads((ROOT/'References/OSM/district-normalized.json').read_text(encoding='utf-8'))
house=next(f for f in data['features'] if f['id']=='way/35815252');osm=shape(house['geometry'])
ae=CRS.from_proj4(f'+proj=aeqd +lat_0={lat0} +lon_0={lon0} +datum=WGS84 +units=m +no_defs')
project=Transformer.from_crs(4326,ae,always_xy=True);metric=transform(project.transform,ll)
def dimensions(poly):
 points=list(poly.minimum_rotated_rectangle.exterior.coords);edges=[math.dist(a,b) for a,b in zip(points,points[1:])]
 return {'length_m':max(edges),'depth_m':min(edges),'area_m2':poly.area,'centroid_xy_m':list(poly.centroid.coords)[0]}
delta=[osm.centroid.x-cad.centroid.x,osm.centroid.y-cad.centroid.y]
aligned=translate(cad,*delta)
report={'source_crs':'EPSG:3857','comparison_frame':'Current approximate local east/north frame for like-for-like OSM comparison','cadastre_same_frame':dimensions(cad),'osm':dimensions(osm),'cadastre_ellipsoidal_aeqd':dimensions(metric),'centroid_shift_m':cad.centroid.distance(osm.centroid),'hausdorff_distance_m':cad.hausdorff_distance(osm),'hausdorff_after_centroid_translation_m':aligned.hausdorff_distance(osm),'cadastre_to_osm_centroid_translation_m':delta,'model_changed':False,'limitations':['Centroid translation is a diagnostic, not an accepted registration','Cadastral source positional uncertainty unavailable','Length/depth are rotated-envelope dimensions, not architectural dimension chains','Footprint area differs from total floor area11334.5m2','Do not measure WebMercator3857 directly as ground metres at Moscow latitude']}
assert cad.is_valid and osm.is_valid and metric.is_valid
out=ROOT/'Evidence/DistrictFidelity'
(out/'cadastral-footprint-comparison.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
(ROOT/'References/Cadastre/house4-footprint-wgs84.geojson').write_text(json.dumps({'type':'Feature','properties':{'source':'NSPD','cad_num':'77:07:0007005:1000','not_surveyed':True},'geometry':mapping(ll)}),encoding='utf-8')
# Vector diagnostic report: toggles distinguish location discrepancy from shape.
def line(poly,color,ident):
 pts=' '.join(f'{x:.3f},{-y:.3f}' for x,y in poly.exterior.coords)
 return f'<polygon id="{ident}" points="{pts}" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-width=".45"/>'
html='<!doctype html><meta charset="utf-8"><title>House4 footprint sources</title><style>body{font:16px Arial;max-width:1000px;margin:24px auto}svg{height:650px;width:100%;background:#f4f5f7}label{margin-right:20px}</style><h1>Дом4: сравнение контуров</h1><p>Оранжевый — OSM; пурпурный — НСПД. Пунктирный синий — НСПД после диагностического совмещения центров, не принятая привязка.</p>'
html+='<label><input type="checkbox" checked onchange="document.getElementById(\'cad\').style.display=this.checked?\'\':\'none\'">Исходный НСПД</label><label><input type="checkbox" onchange="document.getElementById(\'aligned\').style.display=this.checked?\'\':\'none\'">Совмещение центров</label>'
html+='<svg viewBox="-70 -75 140 150">'+line(osm,'#d97706','osm')+line(cad,'#b026b0','cad')+line(aligned,'#1565c0','aligned')+'<style>#aligned{display:none;stroke-dasharray:2 1}</style><path d="M-58,-50v-15l-2,4m2,-4l2,4" stroke="#333" fill="none"/><text x="-60" y="-67" font-size="4">N</text><path d="M-60,65h10" stroke="#333"/><text x="-60" y="62" font-size="3">10м (прибл.)</text></svg>'
html+=f'<p>Разница центров: {report["centroid_shift_m"]:.2f}м. Длины в одинаковой системе: OSM {report["osm"]["length_m"]:.2f}м, НСПД {report["cadastre_same_frame"]["length_m"]:.2f}м. После совмещения центров максимальное геометрическое расхождение: {report["hausdorff_after_centroid_translation_m"]:.2f}м.</p><p>Это сравнение источников, а не доказательство точности на местности. Модель не изменена.</p>'
(out/'cadastral-footprint-comparison.html').write_text(html,encoding='utf-8')
print(json.dumps({k:report[k] for k in ['cadastre_ellipsoidal_aeqd','centroid_shift_m','hausdorff_after_centroid_translation_m','model_changed']},indent=2))
