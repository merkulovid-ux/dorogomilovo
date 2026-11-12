"""Visualize measured model indices versus unconfirmed map labels, without remapping."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Evidence/FacadeCorrespondence20261111'
report = json.loads((OUT/'actual-entrance-instances.json').read_text(encoding='utf-8'))
assert report['master_sha256_before'] == report['master_sha256_after']
assert report['model_indices_north_to_south'] == [6,5,4,3,2,1]
assert len(report['entries']) == 6
assert all(e['same_vertex_order_count'] and e['max_translation_normalized_vertex_delta_m'] < .001 for e in report['entries'])
font_path = 'C:/Windows/Fonts/arial.ttf'
def font(size):
    return ImageFont.truetype(font_path, size)
im = Image.new('RGB',(1100,720),'#f3f3ef')
draw = ImageDraw.Draw(im)
draw.text((35,25),'Дом 4: модельный индекс ≠ номер подъезда',font=font(32),fill='#182d3b')
draw.text((35,75),'Фактический master Blender и подписи карты REF-052. Геометрия не изменена.',font=font(20),fill='#425663')
draw.text((35,115),'СЕВЕР → ЮГ',font=font(20),fill='#182d3b')
draw.text((240,115),'Индекс в Blender',font=font(20),fill='#182d3b')
draw.text((595,115),'Кандидат по карте',font=font(20),fill='#182d3b')
for row,model_index in enumerate(report['model_indices_north_to_south']):
    y=155+row*63
    draw.rounded_rectangle((230,y,510,y+48),radius=6,fill='#dbeefd')
    draw.text((255,y+10),f'House4 entrance {model_index:02d}',font=font(23),fill='#173b55')
    draw.line((525,y+24,575,y+24),fill='#777d78',width=2)
    draw.rounded_rectangle((590,y,1000,y+48),radius=6,fill='#ffe89c')
    draw.text((615,y+10),f'Подъезд {row+1} — НЕ подтверждён',font=font(22),fill='#55421b')
draw.text((35,565),'Все шесть групп повторяют одну геометрию с точностью < 0,001 м.',font=font(23),fill='#182d3b')
draw.text((35,605),'Это не доказательство одинаковых реальных входов. Фото показывают разные детали.',font=font(20),fill='#425663')
draw.text((35,642),'Не переносить якорь квартиры / подъезда 5 по имени объекта entrance 05.',font=font(22),fill='#9a3030')
draw.text((35,682),'Проверка: actual-entrance-instances.json • без сохранения .blend • H4-002',font=font(17),fill='#425663')
im.save(OUT/'entrance-identity-review.png')
print('ENTRANCE_IDENTITY_REVIEW_PASS; read-only master, six repeated groups, direction mismatch explicit')
