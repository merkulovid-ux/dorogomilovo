"""Render the reviewed facade register; never infer positions or edit observations."""
from pathlib import Path
import json
import hashlib

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'References/Facade/correspondence.json'
data = json.loads(source.read_text(encoding='utf-8'))
lines = ['# H4-002 — соответствие источников фасадам', '',
         f"Пересмотр: {data['review_date']}. Карта источников, не обмер и не приёмка модели.", '',
         data['segmentation'], '',
         'Сведения «в модели» по фасадам опираются на чтение генератора и прежние записи. Шесть входных групп отдельно проверены в самом master без сохранения; результат приведён ниже. Остальные элементы этим аудитом не измерялись.', '',
         '## Источники, исключённые из детализации дома 4', '']
for item in data['excluded_house4_sources']:
    lines += [f"- **{item['id']} → {item['correct_object']}**: {item['reason']}. [{Path(item['path']).name}](../../{item['path']})"]
for region in data['regions']:
    lines += ['', f"## {region['id']} — {region['region']}", '',
              '**Наблюдение:** ' + region['observed'], '',
              '**Запись о модели:** ' + region['modeled'], '',
              '**Расхождение:** ' + region['remaining_difference'], '',
              '**Уверенность:** ' + region['confidence'] + '. Задачи: ' + region['backlog_tasks'] + '.', '',
              'Источники:', '']
    for record in region['source_records']:
        path = ROOT / record['path']
        assert path.is_file(), path
        assert hashlib.sha256(path.read_bytes()).hexdigest() == record['sha256'], path
        label = record['id'] or path.name
        lines.append(f"- [{label}](../../{record['path']}) — {record['review']}; SHA-256 `{record['sha256']}`.")
lines += ['', '## Шесть подъездов — отдельный реестр', '',
          'Количество подтверждено пользователем. Фото 06/07/21 показывают семейство входов дома 4, но не дают надёжной номерной привязки каждого входа. Шесть равномерных позиций модели не считаются измерением.', '']
for entry in data['entrance_register']:
    lines.append(f"- Подъезд {entry['entrance_number']}: точная координата и уникальные источники пока не привязаны; копирование всех деталей одного входа не разрешено этой картой.")
    candidate = entry.get('map_label_candidate')
    if candidate:
        lines.append(f"  Кандидат: [REF-052](../../{candidate['source']}), якорь подписи в пикселях {candidate['label_anchor_pixel']}; это позиция значка UI, не координата двери. На карте1север→6юг; независимая проверка на земле pending.")
    for photo in entry.get('photo_candidates', []):
        lines.append('  Фото-кандидат: ' + ', '.join(photo['ids']) + '. ' + photo['reason'] + '; ' + photo['identity_status'] + '.')
lines += ['', data['user_anchor_limits'], '', '## Проверка влияния ошибочных источников', '',
          data['model_trace']['confirmed'], '', data['model_trace']['not_proven'], '',
          '## Открытые вопросы', '']
lines += ['- ' + text for text in data['unresolved']]
audit = data.get('actual_model_audit')
if audit:
    lines += ['', '## Проверка фактического master Blender', '',
              'Модельные индексы с севера на юг: ' + ' → '.join(map(str, audit['model_indices_north_to_south'])) + '.', '',
              'Подписи карты-кандидата: 1 → 2 → 3 → 4 → 5 → 6. Имя коллекции не является доказательством настоящего номера.', '',
              audit['same_template_geometry'], '',
              '[Проверяемый отчёт](../../' + audit['source'] + ') · [Схема](../../Evidence/FacadeCorrespondence20261111/entrance-identity-review.png)', '',
              'Исходный master SHA-256 сохранён: `' + audit['master_sha256'] + '`. Никакая перенумерация, перемещение или экспорт не выполнены.']
lines += ['', 'Ни одно фото не используется как игровая текстура. Сохранённые координаты панорам — позиции камеры из интерфейса Яндекса, а не геодезия.', '']
(source.parent / 'CORRESPONDENCE.md').write_text('\n'.join(lines), encoding='utf-8')
print('FACADE_REGISTER_PASS', len(data['regions']), 'zones;', sum(len(r['source_records']) for r in data['regions']), 'source links and hashes')
