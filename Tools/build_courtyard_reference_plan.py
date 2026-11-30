"""Build a north-up, source-separated courtyard review plan, not a new survey."""
from pathlib import Path
from re import search
import hashlib
import html
import json
import math
from urllib.parse import parse_qs, urlsplit
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Evidence/CourtyardPlan/increment09'
OUT.mkdir(parents=True, exist_ok=True)
data = json.loads((ROOT / 'References/OSM/district-normalized.json').read_text(encoding='utf-8'))
yard = json.loads((ROOT / 'References/OSM/house4-courtyard.json').read_text(encoding='utf-8'))
instances = json.loads((ROOT / 'References/Dimensions/model-instances.json').read_text(encoding='utf-8'))['instances']
W, H = 1440, 1120
X0, Y0, SCALE = 65, 80, 3.5
XMIN, YMAX = -140, 165
image = Image.new('RGB', (W, H), '#f4f6f7')
draw = ImageDraw.Draw(image)
fonts = {s: ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', s) for s in [14, 16, 18, 20, 24, 30]}
layers = {key: [] for key in ['grid', 'map', 'model', 'candidates', 'labels']}


def xy(p):
    return X0 + (p[0] - XMIN) * SCALE, Y0 + (YMAX - p[1]) * SCALE


def line(points, color, width=1, layer='map', dash=False):
    q = [xy(p) for p in points]
    draw.line(q, fill=color, width=width)
    pts = ' '.join(f'{x:.2f},{y:.2f}' for x, y in q)
    layers[layer].append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}"' + (' stroke-dasharray="7 5"' if dash else '') + '/>')


def polygon(points, fill, outline='#667780', layer='map', dash=False):
    q = [xy(p) for p in points]
    draw.polygon(q, fill=fill, outline=outline, width=2)
    pts = ' '.join(f'{x:.2f},{y:.2f}' for x, y in q)
    layers[layer].append(f'<polygon points="{pts}" fill="{fill}" stroke="{outline}" stroke-width="2"' + (' stroke-dasharray="7 5"' if dash else '') + '/>')


def text(p, value, size=16, color='#172c39', layer='labels', screen=False):
    x, y = p if screen else xy(p)
    draw.text((x, y), value, font=fonts[size], fill=color)
    layers[layer].append(f'<text x="{x:.2f}" y="{y + size:.2f}" font-size="{size}" fill="{color}">{html.escape(value)}</text>')


def point(p, color, radius=3, layer='model'):
    x, y = xy(p)
    draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=color)
    layers[layer].append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" fill="{color}"/>')


def near(points):
    return any(-140 <= q[0] <= 60 and -85 <= q[1] <= 165 for q in points)


for x in range(-140, 61, 20):
    line([(x, -85), (x, 165)], '#dfe5e8', layer='grid')
for y in range(-75, 166, 20):
    line([(-140, y), (60, y)], '#dfe5e8', layer='grid')

mapped = []
for f in data['features']:
    g, t = f['geometry'], f['tags']
    if g['type'] == 'LineString' and 'highway' in t and near(g['coordinates']):
        line(g['coordinates'], '#c4cbd0', 10 if t['highway']=='service' else 4)
        mapped.append({'id': f['id'], 'kind': 'mapped_route', 'geometry': g, 'width_status': 'display_symbol_only'})
    if g['type'] != 'Polygon' or not near(g['coordinates'][0]):
        continue
    if 'building' in t:
        main = f['id'] == 'way/35815252'
        polygon(g['coordinates'][0], '#7197b3' if main else '#d6dce0', '#2f5675' if main else '#778590')
        mapped.append({'id': f['id'], 'kind': 'mapped_building', 'geometry': g, 'tags': t})
    elif t.get('amenity') == 'parking':
        polygon(g['coordinates'][0], '#e3eaf7', '#94a9c6')
        mapped.append({'id': f['id'], 'kind': 'mapped_parking', 'geometry': g})

for f in yard['features']:
    if f['tags'].get('leisure') == 'playground':
        polygon(f['coordinates'], '#c9e9cf', '#458555')
        mapped.append({'id': f['id'], 'kind': 'mapped_playground', 'coordinates': f['coordinates'], 'area_m2': f['area_m2']})
    elif f['tags'].get('barrier') == 'wall':
        line(f['coordinates'], '#53646b', 3)
    elif f['kind'] == 'node':
        point(f['coordinates'], '#535966', 4, 'map')

model = []
for item in instances:
    if item['owner'] != 'house4_courtyard':
        continue
    kind = item['kind']
    p = item['position_m']
    if kind in ['basketball_court', 'workout_analogue']:
        d, u, n = item['dimensions_m'], item['axis_u'], item['axis_outward']
        lx, ly = (d['length'], d['width']) if kind == 'basketball_court' else (6, 5)
        pts = [[p[0]+u[0]*x+n[0]*y, p[1]+u[1]*x+n[1]*y] for x,y in [(-lx/2,-ly/2),(lx/2,-ly/2),(lx/2,ly/2),(-lx/2,ly/2)]]
        polygon(pts, '#ffe5bb', '#bc772b', 'model', True)
        model.append({'kind': kind, 'geometry': {'type':'Polygon','coordinates':[pts+[pts[0]]]}, 'status':'estimated_existing_model_placement'})
    elif kind in ['birch', 'deciduous_tree', 'bench']:
        point(p, '#459274' if kind != 'bench' else '#a06936', 3)
        model.append({'kind':kind, 'position_m':p, 'status':'estimated_existing_model_placement'})

roof_path = ROOT / 'References/Courtyard/garage-roof-candidates.geojson'
roof_candidates = json.loads(roof_path.read_text(encoding='utf-8'))['features'] if roof_path.exists() else []
for roof in roof_candidates:
    pts = roof['properties']['local_xy_m']
    role=roof['properties'].get('building_role','garage')
    fill,stroke=('#cbd8e5','#536e89') if role=='boilerhouse' else ('#f4dfb9','#a67b31') if role=='garage_connector' else ('#dfc7ec','#874b9f')
    polygon(pts, fill, stroke, 'candidates', True)
    cx = sum(p[0] for p in pts[:-1])/(len(pts)-1)
    cy = sum(p[1] for p in pts[:-1])/(len(pts)-1)
    text((cx-3, cy+2), roof['properties'].get('display_id',roof['id']), 14, stroke, 'candidates')
ballerinas_path=ROOT/'References/Courtyard/ballerinas-anchor.json'
ballerinas_anchor=json.loads(ballerinas_path.read_text(encoding='utf-8')) if ballerinas_path.exists() else None
if ballerinas_anchor:
    p=ballerinas_anchor['local_xy_m']
    point(p,'#a52b56',6,'candidates')
    text((p[0]+3,p[1]+6),'БАЛЕРИНЫ',16,'#8b2448','candidates')
# Clip the raster map to the same panel as the SVG before adding labels.
map_panel = image.crop((60, 75, 785, 965))
image.paste('#f4f6f7', (0, 0, W, H))
image.paste(map_panel, (60, 75))
draw = ImageDraw.Draw(image)
# Labels use map coordinates; the garage hypothesis is intentionally not drawn as a garage polygon.
text((-3, 28), 'ДОМ 4', 20, '#163d5a')
text((-112, -35), 'Дом 6 — «Экономика»', 16)
text((-30, 102), '2А / Т-17', 16)
text((-128, 120), 'Соседняя застройка', 16)
text((-107, -9), 'Кровли гаражей: кандидат', 16, '#613377')
text((-107, -15), '4с2 — котельная перед гаражами', 14)
line([(-48, 4), (-40, 10)], '#734773', 2, 'labels')
text((-81, 46), 'Площадка OSM', 16, '#27623c')
line([(-48, 43), (-40, 34)], '#27623c', 2, 'labels')
text((-16, 43), 'Спорт: оценка модели', 14, '#92540e')
text((-103, 20), 'Турники: оценка модели', 14, '#92540e')
text((-5, -57), 'К набережной / реке →', 16)
line([(-133, 140), (-133, 156)], '#172c39', 3, 'labels')
line([(-136, 151), (-133, 156), (-130, 151)], '#172c39', 3, 'labels')
text((-139, 162), 'С', 18)

text((65, 22), 'Бережковская, 4 — опорный план двора / инкремент 09', 30, screen=True)
text((65, 58), 'Балерины: точка Яндекс + привязка пользователя к подъезду5, дороге к гаражам и котельной.', 18, screen=True)
text((800, 100), 'СЛОИ И ДОСТОВЕРНОСТЬ', 24, screen=True)
notes = [
    'Синий — дом 4 по контуру OSM.',
    'Серый — соседние здания и проезды OSM.',
    'Зелёный полигон — детская площадка OSM.',
    'Голубой — парковки, отмеченные на карте.',
    'Оранжевый — спорт / турники в модели;',
    'их точное положение ещё не подтверждено.',
    'Мелкие точки — деревья и скамейки модели;',
    'это не инвентаризация реальных деревьев.',
    'Фиолетовый — гаражи; синий — котельная4с2.',
]
for k, value in enumerate(notes):
    text((800, 145+k*26), value, 16, screen=True)
text((800, 390), 'ОБЪЕКТЫ ПО ФОТО', 24, screen=True)
items = [
    ('G1', 'Гаражи: примыкающие ряды кровель.', '20200808_202936.jpg', 'YARD-002'),
    ('G2', 'Та же группа на повторном верхнем виде.', '20230722_205014.jpg', 'YARD-002'),
    ('D1', 'Собачья площадка слева от въезда.', '20220530_195712.jpg', 'YARD-003'),
    ('D2', 'Розовая ограда опознана; контур открыт.', '20220530_195712.jpg', 'YARD-003'),
    ('S1', 'Баскетбольный щит, дорожка, лавки.', '20201010_103226.jpg', 'YARD-005'),
    ('T1', 'Деревья закрывают часть гаражей и двора.', '20230722_205014.jpg', 'YARD-007'),
]
for k, (code, value, source, task) in enumerate(items):
    text((800, 437+k*48), f'{code}  {value}', 16, screen=True)
    text((830, 459+k*48), f'{task} / {source}', 14, '#647480', screen=True)
text((800, 775), 'НУЖНО УТОЧНИТЬ', 24, screen=True)
for k, value in enumerate(['1. Балерины справа от подъезда5 и дороги.', '2. Котельная за ними — слова пользователя.', '3. Точная привязка подъезда5 ещё уточняется.', '4. Размеры и форма скульптуры не измерены.', 'G-N / G-SW — гаражи, B-4S2 — котельная.', 'Бежевый стык — оценка формы, связь известна.']):
    text((800, 819+k*28), value, 16, screen=True)
line([(-128,-70),(-108,-70)], '#172c39', 4, 'labels')
text((-128,-74), '20 м — шкала координат карты', 14)
text((65, 1010), 'Источник плана: OpenStreetMap contributors / ODbL. Локальная проекция проекта, X восток / Y север.', 16, screen=True)
text((65, 1040), 'Фото — пользователя. Даты взяты из имён файлов; точность геодезической съёмки не заявляется.', 16, screen=True)
text((65, 1070), 'Это обзор источников и расхождений, а не утверждённая схема размещения объектов.', 16, screen=True)

camera_record = 'References/PanoramaAudit20261110/P001-sweep.json'
camera_view = json.loads((ROOT / camera_record).read_text(encoding='utf-8'))['views'][0]
lon, lat = map(float, parse_qs(urlsplit(camera_view['url']).query)['panorama[point]'][0].split(','))
east = (lon - 37.567339) * 111320 * math.cos(math.radians(55.740482))
north = (lat - 55.740482) * 111320
point((east, north), '#165e82', 7, 'labels')
text((east - 36, north - 7), 'P001 — камера въезда', 16, '#165e82')
reverse_record = 'References/PanoramaAudit20261110/P005-round.json'
reverse_text = (ROOT / reverse_record).read_text(encoding='utf-8')
reverse_point = search(r'panorama%5Bpoint%5D=([0-9.]+)%2C([0-9.]+)', reverse_text)
reverse_lon, reverse_lat = map(float, reverse_point.groups())
reverse_east = (reverse_lon - 37.567339) * 111320 * math.cos(math.radians(55.740482))
reverse_north = (reverse_lat - 55.740482) * 111320
point((reverse_east, reverse_north), '#165e82', 7, 'labels')
text((reverse_east - 20, reverse_north + 8), 'P005 — у дома 6', 16, '#165e82')
barrier_id = 'node/3719079987'
barrier = next(feature for feature in yard['features'] if feature['id'] == barrier_id)
assert barrier['tags']['barrier'] == 'lift_gate'
barrier_xy = barrier['coordinates']
barrier_observation = {'id': barrier_id, 'source_tag': 'lift_gate',
                       'coordinates': barrier_xy, 'status': 'identity_unresolved',
                       'distance_from_p001_m': round(math.dist(barrier_xy, (east, north)), 1)}
approach_id, courtyard_road_id = 'way/368047469', 'way/367698718'
roads = {f['id']: f['geometry']['coordinates'] for f in data['features']
         if f['id'] in (approach_id, courtyard_road_id)}
assert all(barrier_xy in road for road in roads.values()) and len(roads) == 2
barrier_observation['mapped_service_roads_meet_here'] = [approach_id, courtyard_road_id]
p001_reference = 'References/PanoramaAudit20261110/observations.json'
observations = (ROOT / p001_reference).read_text(encoding='utf-8')
yaw = float(search(r'panorama%5Bdirection%5D=([0-9.]+)%2C', observations).group(1))
bearing = math.degrees(math.atan2(barrier_xy[0] - east, barrier_xy[1] - north)) % 360
barrier_observation['orientation_check'] = {
    'source': p001_reference, 'p001_center_yaw_deg': yaw,
    'bearing_from_p001_deg': round(bearing, 1),
    'bearing_minus_center_deg': round((bearing - yaw + 180) % 360 - 180, 1),
    'scope': 'directional consistency only; no pixel ray calibration or identity claim',
}
point(barrier_xy, '#b96e21', 5, 'labels')
text((barrier_xy[0] + 5, barrier_xy[1] + 5), 'OSM: объект не опознан', 14, '#8b5018')
text((800, 980), 'P001 и P005 — камеры; отметка OSM не опознана.', 16, '#165e82', screen=True)

image.save(OUT / 'courtyard-reference-plan.png')
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 1120" font-family="Arial,sans-serif"><rect width="1440" height="1120" fill="#f4f6f7"/>'
svg += '<defs><clipPath id="mapclip"><rect x="60" y="75" width="725" height="890"/></clipPath></defs>'
for key, fragments in layers.items():
    svg += f'<g id="{key}"' + (' clip-path="url(#mapclip)"' if key in ['grid','map','model','candidates'] else '') + '>' + ''.join(fragments) + '</g>'
svg += '</svg>'
(OUT / 'courtyard-reference-plan.svg').write_text(svg, encoding='utf-8')
controls = ''.join(f'<label><input type="checkbox" checked data-layer="{k}">{label}</label> ' for k,label in [('map','Карта'),('model','Модель: приблизительно'),('candidates','Кандидаты кровель'),('labels','Подписи'),('grid','Сетка 20 м')])
links = ''.join(f'<li><a href="../../../References/UserPhotos/Berezhki/{source}">{code}: {html.escape(value)}</a> — {task}</li>' for code,value,source,task in items)
page = '<!doctype html><html lang="ru"><meta charset="utf-8"><title>Двор дома 4 — инкремент 09</title><style>body{font:16px Arial;background:#edf1f4;margin:20px}label{margin-right:20px}svg{width:100%;max-width:1500px}li{margin:12px}</style><h1>Опорный план двора</h1><p>Пользователь уточнил: балерины справа от подъезда5 и дороги к гаражам; котельная за ними. Красная точка — POI Яндекс, а не геодезический обмер. Гаражи физически соединены,4с2 — котельная.</p>' + controls + svg + '<h2>Исходные фотографии — открыть и увеличить</h2><ul>' + links + '</ul><p><a href="../yard-entry-topology.png">Схема въезда</a></p><script>document.querySelectorAll("[data-layer]").forEach(x=>x.onchange=()=>document.getElementById(x.dataset.layer).style.display=x.checked?"":"none")</script></html>'
(OUT / 'index.html').write_text(page, encoding='utf-8')
inventory = {'task':'YARD-001','increment':9,'nearby_osm_barrier':barrier_observation,'camera_p005':{'source':reverse_record,'lon_lat':[reverse_lon,reverse_lat],'kind':'panorama_camera'},'camera_p001':{'source':camera_record,'lon_lat':[lon,lat],'kind':'panorama_camera'},'status':'user_topology_correction_applied_metric_geometry_pending','user_confirmed':['Garage rows physically connected','4с2 boilerhouse, not garage','Ballerinas right of entrance5 and garage road, boilerhouse behind them'],'ballerinas_anchor':ballerinas_anchor,'axes':'X east, Y north, metres; existing approximate projection, not survey','mapped_features':mapped,'model_features':model,'satellite_roof_candidates':roof_candidates,'photo_observations':[{'id':code,'observation':value,'source':'References/UserPhotos/Berezhki/'+source,'task':task,'metric_location':None,'status':'photo_observation_not_registered'} for code,value,source,task in items], 'missing':['Exact entrance5 registration','Exact obscured garage junction contour','Validate roof-to-ground footprint registration','Dog area boundaries','Current-state dates','Actual tree and bench positions'], 'house4_footprint_changed':False}
(OUT / 'inventory.json').write_text(json.dumps(inventory, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
for _,_,source,_ in items:
    assert (ROOT / 'References/UserPhotos/Berezhki' / source).is_file(), source
assert len([f for f in mapped if f['id']=='way/35815252']) == 1
assert len([f for f in mapped if f['kind']=='mapped_playground']) == 1
checks = {'source_links_exist':True,'house4_count':1,'mapped_playground_count':1,'garage_metric_location_claimed':False,'mapped_features':len(mapped),'model_features':len(model),'artifacts':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in OUT.iterdir() if f.is_file() and f.name!='checks.json'},'limits':'Source coverage and separation checks only; visual review and user feedback are separate.'}
(OUT / 'checks.json').write_text(json.dumps(checks, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print('COURTYARD_PLAN_READY', len(mapped), 'mapped features;', len(model), 'provisional model features')
