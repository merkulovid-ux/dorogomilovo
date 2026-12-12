"""Blender -b Gallery28.blend -P Tools/garage28.py then python Tools/garage28.py."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import world_to_sdz
out=Path('Evidence/Sprint28')
try:
    import bpy
except ImportError:
    bpy=None
if bpy:
    data={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.hide_render or not o.name.startswith(('Garage connected roof','YARD029 :: Green Garage','Boilerhouse4s2','Garage connected provisional wall')):continue
        faces=[]
        for f in o.data.polygons:
            pts=[world_to_sdz(o.matrix_world@o.data.vertices[i].co) for i in f.vertices]
            if max(z for x,y,z in pts)-min(z for x,y,z in pts)<.26 and min(z for x,y,z in pts)>2.1:
                faces.append([(x,y) for x,y,z in pts])
        data[o.name]=faces
    (out/'roofs.json').write_text(json.dumps(data))
else:
    from shapely import Polygon,unary_union
    from PIL import Image,ImageDraw,ImageFont
    def roof(key):
        faces=next(v for k,v in json.loads((out/'roofs.json').read_text()).items() if k.startswith(key))
        return unary_union([Polygon(v).buffer(0) for v in faces]).buffer(.001).buffer(-.001)
    actual=roof('Garage connected roof')
    wall=roof('Garage connected provisional')
    a07=roof('YARD029 :: Green Garage').convex_hull # bounding proxy for corrugated ridges
    candidates=json.loads(Path('References/Courtyard/garage-roof-candidates.geojson').read_text('utf8'))['features']
    shapes={f['id']:Polygon([world_to_sdz((*v[:2],0))[:2] for v in f['properties']['local_xy_m']]) for f in candidates}
    expected=unary_union([shapes[k] for k in ('G-N','G-SW','G-JOIN')])
    for name,p in [('roof',actual),('wall',wall),('A07',a07)]:
        print(name,p.geom_type,round(p.area,3),[round(x,2) for x in p.bounds],flush=True)
    print('area difference',actual.symmetric_difference(expected).area,'A07 gap',a07.distance(actual))
    assert actual.geom_type=='Polygon' and not actual.interiors
    # Sprint 15 YARD032 moved only the NE vertex, leaving the connection under trees.
    from PIL import Image,ImageFont,ImageDraw
    shapes['G-SW']=Polygon([(30.25 if 34.8<x<35 and 41<y<43 else x,y) for x,y in shapes['G-SW'].exterior.coords])
    revised=unary_union([shapes[k] for k in ('G-N','G-SW','G-JOIN')])
    print("S15 adjusted",actual.symmetric_difference(revised).area)
    assert actual.symmetric_difference(revised).area<.02 and actual.symmetric_difference(wall).area<.02
    im=Image.new('RGB',(800,710),'#f5f4ed')
    draw=ImageDraw.Draw(im)
    def label(x,y,t,size=17):
        draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',size),fill='#172e3c')
    def coords(shape):
        return [(100+(x-21)*13,90+(67-y)*13) for x,y in shape.exterior.coords]
    label(35,20,'Гаражи · вид сверху без деревьев и снега',27)
    label(35,58,'Проверка геометрии модели   /   Sprint 28')
    draw.polygon(coords(expected),fill='#efa573')
    draw.polygon(coords(actual),fill='#89beb8',outline='#24595e',width=3)
    draw.polygon(coords(shapes['G-JOIN']),fill='#37978b')
    draw.polygon(coords(shapes['G-E']),fill='#c5ccd1')
    draw.polygon(coords(a07),fill='#abbb88')
    label(125,267,'G-SW')
    label(415,263,'G-N')
    label(298,131,'Стык')
    label(350,516,'4с2 · котельная')
    label(218,562,'A07')
    label(562,160,'Зелёный · общая кровля')
    label(562,197,'Тёмный · стык рядов')
    label(562,234,'Оранжевый · прежний')
    label(562,256,'контур до Sprint 15')
    label(562,300,'A07 · отдельный объект')
    label(562,322,'показан по габариту')
    label(35,651,'Контур стыка под кронами оценочный. Оси S и D в метрах. Длина отрезка — 5 м.',15)
    draw.line((580,600,645,600),fill='#172e3c',width=4)
    im.save(out/'plan.png')
