"""PHOT-052: visual-review classifications, not automatic entrance recognition."""
import html
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'References/Facade/Entrances'
catalog_path = ROOT / 'References/PhotoExpansion20261110/review-catalog.json'
catalog = json.loads(catalog_path.read_text(encoding='utf-8'))
by_id = {r['review_id']: r for r in catalog['records'] if r.get('review_id')}
labels = {
    'PH-020': ('storefront', 'Речной фасад: коммерческий вход и ступени; номер жилого подъезда не показан.'),
    'PH-021': ('address_sign', 'Адресная табличка дома4 на коммерческой облицовке; не номер подъезда.'),
    'PH-022': ('address_sign', 'Адресная табличка и балконы над витриной; не жилой вход.'),
    'PH-023': ('storefront', 'Коммерческий портал Flexform, широкие ступени и полусферы; не жилой подъезд.'),
    'PH-024': ('address_sign', 'Фронтальный вид адресной таблички; нет номера жилого подъезда.'),
    'PH-025': ('residential_entrance', 'ВходA: тёмная двойная дверь, белая фрамуга, перфорированный простенок, скамейка и швеллеры. Кандидат№1, не подтверждён.'),
    'PH-026': ('residential_entrance', 'Другой ракурс того же входаA; не считать вторым отдельным подъездом.'),
    'PH-027': ('end_facade', 'Торец дома, ограда и остеклённый коммерческий угол. Жилой вход не виден.')
}
cards = []
records = []
for pid, (kind, observation) in labels.items():
    source = by_id[pid]
    path = ROOT / source['local_file']
    assert path.is_file(), path
    rel = Path(os.path.relpath(path, OUT)).as_posix()
    record = {'photo_id': pid, 'classification': kind, 'observation': observation,
              'source_page': source['source_page'], 'local_file': source['local_file'],
              'entrance_number_confirmed': False, 'date': 'unknown'}
    records.append(record)
    cards.append(f'<article><h2>{pid}</h2><p>{html.escape(observation)}</p>'
                 f'<a href="{html.escape(rel)}"><img src="{html.escape(rel)}" alt="{pid}" loading="lazy"></a>'
                 f'<p><a href="{html.escape(source["source_page"], quote=True)}">Страница источника</a> · '
                 'Нажмите фото для исходного размера.</p></article>')
report = {
    'task': 'PHOT-052', 'reviewed': '2026-11-10',
    'lead_skill': 'game-reference-cameras', 'supporting_skills': ['grill-me', 'grilling', 'evidence-driven-delivery'],
    'method': 'Human-model visual inspection of original local images; no metric measurement or OCR claim.',
    'records': records,
    'result': {'photos_reviewed': 8, 'direct_residential_entrance_photos': 2,
               'distinct_residential_entrance_groups': 1, 'confirmed_entrance_numbers': 0},
    'decision': 'Retain PHOT-052 in_progress. Limit its direct new-photo inputs to PH-025/026; other six belong to commercial/end-facade context.',
    'geometry_changed_this_increment': False,
    'next': 'Find readable ordinal plaque or independent facade-to-entrance sequence before applying individual door variants.'
}
(OUT / 'photo-role-review.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
page = '''<!doctype html><html lang="ru"><meta charset="utf-8"><title>PHOT-052 — Проверка входов</title>
<style>body{font:17px/1.5 system-ui;margin:32px auto;padding:0 20px;max-width:1200px;background:#f2f1ed;color:#212a31}h1{font-size:30px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:20px}article{background:white;padding:18px;border:1px solid #ccc;border-radius:10px}img{width:100%;height:360px;object-fit:contain;background:#e8e8e8}a{color:#174e87}.warning{background:#fff0cb;padding:18px}</style>
<h1>PHOT-052: какие фотографии действительно показывают жилой вход</h1>
<p class="warning">Проверены 8 новых снимков: 2 показывают один и тот же жилой вход, 5 — витрины/адрес дома, 1 — торец. Подтверждённых номеров подъездов: 0. Кандидат №1 остаётся гипотезой. Даты неизвестны; размеры по пикселям не назначались.</p>
<p>Шесть новых снимков не доказывают шесть разных подъездов. Старый Domclick07 — дополнительная семья вида двери; её номер и связь с входомA ещё не установлены. Текущая модель использует общий шаблон; индивидуальная точность не принята.</p>
<div class="grid">''' + ''.join(cards) + '</div></html>'
(OUT / 'index.html').write_text(page, encoding='utf-8')
backlog_path = ROOT / 'BACKLOG.json'
backlog = json.loads(backlog_path.read_text(encoding='utf-8'))
task = next(t for t in backlog['tasks'] if t['id'] == 'PHOT-052')
task['photo_ids'] = ['PH-025', 'PH-026']
task['context_photo_ids'] = ['PH-020', 'PH-021', 'PH-022', 'PH-023', 'PH-024', 'PH-027']
task['progress'] += ' Eight photo roles audited: only PH025/026 show one residential entrance; no confirmed ordinal. Reference board saved.'
for p in ['References/Facade/Entrances/photo-role-review.json', 'References/Facade/Entrances/index.html']:
    if p not in task['evidence']:
        task['evidence'].append(p)
backlog_path.write_text(json.dumps(backlog, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
photo_backlog = ROOT / 'References/PhotoExpansion20261110/PHOTO_BACKLOG.md'
text = photo_backlog.read_text(encoding='utf-8')
section = text.index('## PHOT-052')
end = text.index('## PHOT-053')
part = text[section:end].replace('статусtodo', 'статусin_progress')
part = part.replace('Фото: PH-020, PH-021, PH-022, PH-023, PH-024, PH-025, PH-026, PH-027',
                    'Прямые фото жилого входа: PH-025, PH-026 (один вход). Контекст витрин/торца: PH-020…024, PH-027. Номера не подтверждены. Проверка: ../../Facade/Entrances/index.html.')
text = text[:section] + part + text[end:]
photo_backlog.write_text(text, encoding='utf-8')
note = '\n\n2026-11-10 PHOT-052 photo-role audit: all8 assigned new photos inspected at original size. PH025/026 are2views of1residential entrance; PH020/023 storefronts, PH021/022/024 address signs, PH027 end facade. No confirmed entrance ordinal. Corrected active task photo links, preserved6context links; source-linked zoomable board References/Facade/Entrances/index.html and photo-role-review.json saved. No geometry or dimensions changed. WIP1 remains PHOT-052. Next: independent entrance sequence/readable plaque; do not distribute one photographed door across six entrances as established fact.\n'
for p in ['BACKLOG.md', '.ai-workspace/CURRENT_STATE.md', '.ai-workspace/HANDOFF.md']:
    with (ROOT / p).open('a', encoding='utf-8') as f:
        f.write(note)
assert len(records) == 8 and sum(r['classification'] == 'residential_entrance' for r in records) == 2
assert [t['id'] for t in backlog['tasks'] if t['status'] == 'in_progress'] == ['PHOT-052']
print('PHOTO_ROLE_REVIEW_PASS:8linked images;2views/1entry;0confirmed ordinals;WIP1')
