"""Merge saved UI panorama captures; preserve source facts and explicit coverage gaps.

This script never visits maps, downloads media, modifies the model, or closes a task.
Run after capture/review JSON is saved. Historical source IDs remain stable.
"""
from __future__ import annotations

import hashlib
import html
import json
import math
from pathlib import Path
import re
import shutil
import struct
from urllib.parse import parse_qs, urlparse
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / 'References/PanoramaAudit20261110'
CAPTURE_DIR = Path('C:/Users/U_M16X2/Documents/ПрП/Встречи/.playwright-mcp')
EPS = 1e-7


def read(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path: Path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pair(query, key):
    value = query.get(key, [None])[0]
    if value is None:
        return None
    result = [float(v) for v in value.split(',')]
    if len(result) != 2 or not all(math.isfinite(v) for v in result):
        raise ValueError(f'Invalid {key}: {value}')
    return result


def dimensions(path: Path):
    with path.open('rb') as source:
        head = source.read(24)
    if head.startswith(b'\x89PNG\r\n\x1a\n'):
        return list(struct.unpack('>II', head[16:24]))
    return None


def reviewed_views():
    result = {}
    point_gaps = {}
    for path in sorted(AUDIT.glob('P*-review.json')):
        review = read(path)
        point_id = review.get('point_id', path.name.split('-')[0])
        coverage = review.get('coverage', {})
        point_gaps[point_id] = coverage.get('gaps', []) if isinstance(coverage, dict) else []
        for view in review.get('views', []):
            ident = view.get('id')
            if not ident and view.get('file'):
                ident = 'PANO-' + Path(view['file']).stem
            if ident:
                result[ident] = (view, path.relative_to(ROOT).as_posix())
    return result, point_gaps


def horizon_intervals(view):
    """Yaw ranges of horizon seen by a near-level rectilinear viewport.

    Limit calculation to pitch within1degree: historical P001 pitch=.770428.
    Pitch compensation gives halfwidth atan(tan(hfov/2)*cos(pitch)). This is
    angular metadata coverage only; occlusion and stitched regions stay gaps.
    """
    yaw, pitch = view['direction_yaw_pitch_deg']
    hfov, vfov = view['span_deg']
    if abs(pitch) > 1 or not (0 < hfov < 180) or abs(pitch) >= vfov / 2:
        return []
    half = math.degrees(math.atan(math.tan(math.radians(hfov / 2)) * math.cos(math.radians(pitch))))
    lo = (yaw - half) % 360
    hi = (yaw + half) % 360
    return [(lo, hi)] if lo <= hi else [(0, hi), (lo, 360)]


def angular_coverage(views):
    intervals = sorted(segment for v in views for segment in horizon_intervals(v))
    merged = []
    for lo, hi in intervals:
        if merged and lo <= merged[-1][1] + EPS:
            merged[-1][1] = max(hi, merged[-1][1])
        else:
            merged.append([lo, hi])
    gaps = []
    end = 0.0
    for lo, hi in merged:
        if lo > end + EPS:
            gaps.append([end, lo])
        end = hi
    if end < 360 - EPS:
        gaps.append([end, 360.0])
    covered = sum(hi - lo for lo, hi in merged)
    return {'horizontal_union_deg': round(covered, 6),
            'horizontal_complete': covered >= 360 - EPS,
            'horizontal_gaps_yaw_deg': [[round(a, 6), round(b, 6)] for a, b in gaps],
            'near_level_source_ids': [v['id'] for v in views if horizon_intervals(v)],
            'targeted_up_source_ids': [v['id'] for v in views if v['direction_yaw_pitch_deg'][1] > 1],
            'targeted_down_source_ids': [v['id'] for v in views if v['direction_yaw_pitch_deg'][1] < -1],
            'vertical_status': 'targeted_views_only_not_full_sphere',
            'method': 'Union of yaw intervals from saved UI hfov/pitch; near-level pitch<=1degree with cosine correction. Does not measure visible ground or remove occlusions.'}


def render_map(points):
    """Plot observed camera positions and raw OSM building ways, no route lines.

    Local equirectangular model uses WGS84 radius and fixed latitude55.74.
    Drawing scale is approximate ground scale, not survey accuracy.
    """
    source = ROOT / 'References/OSM/district.osm'
    if not source.exists() or not points:
        return {'status': 'not_generated', 'reason': 'OSM source or camera points missing'}
    osm = ET.parse(source).getroot()
    node_xy = {n.get('id'): (float(n.get('lon')), float(n.get('lat'))) for n in osm.findall('node')}
    ways = []
    for way in osm.findall('way'):
        tags = {tag.get('k'): tag.get('v') for tag in way.findall('tag')}
        if not tags.get('building') or tags['building'] == 'no':
            continue
        refs = [nd.get('ref') for nd in way.findall('nd')]
        if len(refs) < 4 or refs[0] != refs[-1] or not all(ref in node_xy for ref in refs):
            continue
        ways.append({'osm_way_id': way.get('id'), 'tags': tags, 'lonlat': [node_xy[ref] for ref in refs]})
    lon_origin = sum(point['camera_lonlat'][0] for point in points) / len(points)
    lat_origin = 55.74
    metres_per_degree = math.pi * 6378137.0 / 180
    longitude_factor = metres_per_degree * math.cos(math.radians(lat_origin))

    def local(lonlat):
        return ((lonlat[0] - lon_origin) * longitude_factor,
                (lonlat[1] - lat_origin) * metres_per_degree)

    anchors = [local(point['camera_lonlat']) for point in points]
    for way in ways:
        way['local'] = [local(lonlat) for lonlat in way['lonlat']]
        tags = way['tags']
        if tags.get('addr:housenumber') == '4' and tags.get('addr:street') == 'Бережковская набережная':
            anchors.extend(way['local'])
    xmin = min(x for x, y in anchors) - 20
    xmax = max(x for x, y in anchors) + 20
    ymin = min(y for x, y in anchors) - 20
    ymax = max(y for x, y in anchors) + 20
    width, height = 1100, 850
    scale = min(1000 / (xmax - xmin), 620 / (ymax - ymin))
    left = (width - (xmax - xmin) * scale) / 2
    top = 95

    def pixel(xy):
        return left + (xy[0] - xmin) * scale, top + (ymax - xy[1]) * scale

    esc = lambda value: html.escape(str(value), quote=True)
    polygons, labels = [], []
    rendered_way_ids = []
    for way in ways:
        xy = way['local']
        if max(x for x, y in xy) < xmin or min(x for x, y in xy) > xmax or max(y for x, y in xy) < ymin or min(y for x, y in xy) > ymax:
            continue
        rendered_way_ids.append(way['osm_way_id'])
        number = way['tags'].get('addr:housenumber', '')
        house4 = number == '4' and way['tags'].get('addr:street') == 'Бережковская набережная'
        fill, stroke = ('#d4e7fa', '#2365a5') if house4 else ('#e0e3e7', '#a5adb5')
        polygon = ' '.join(f'{x:.2f},{y:.2f}' for x, y in map(pixel, xy))
        title = f'OSM way{way["osm_way_id"]}' + (f' · {number}' if number else '')
        polygons.append(f'<polygon points="{polygon}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"><title>{esc(title)}</title></polygon>')
        # Labels come only from source address tags; no inferred functional name.
        if number:
            centroid = (sum(x for x, y in xy[:-1]) / (len(xy) - 1), sum(y for x, y in xy[:-1]) / (len(xy) - 1))
            x, y = pixel(centroid)
            labels.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="middle" class="addr">{esc(number)}</text>')
    cameras = []
    for point in points:
        x, y = pixel(local(point['camera_lonlat']))
        color = '#16834b' if point['horizontal_complete'] else '#c97700'
        label = point['point_id']
        cameras.append(f'<g><title>{esc(label)} · {esc(point["camera_lonlat"])} · {point["horizontal_union_deg"]}deg horizontal</title><circle cx="{x:.2f}" cy="{y:.2f}" r="8" fill="{color}" stroke="white" stroke-width="2.5"/><text x="{x+11:.2f}" y="{y-9:.2f}" class="point">{esc(label)}</text></g>')
    plot_width, plot_height = (xmax - xmin) * scale, (ymax - ymin) * scale
    bar_length = 20 * scale
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="850" viewBox="0 0 1100 850" role="img" aria-labelledby="map-title map-description"><title id="map-title">Проверенные точки панорам вокруг дома4</title><desc id="map-description">Только фактически выбранные камеры и контуры зданий из локального OpenStreetMap. Линий маршрута нет. Полный горизонтальный угловой охват не означает видимость каждого объекта.</desc><style>text{{font-family:Arial,sans-serif;fill:#243746}}.point{{font-size:16px;font-weight:bold;paint-order:stroke;stroke:white;stroke-width:4px;stroke-linejoin:round}}.addr{{font-size:17px;paint-order:stroke;stroke:#fff;stroke-width:3px}}.small{{font-size:15px}}</style><rect width="1100" height="850" fill="#f4f7fa"/><text x="32" y="32" font-size="23" font-weight="bold">Фактически просмотренные точки: {len(points)}</text><text x="32" y="60" class="small">Контуры OSM; камеры Яндекс. Положение объектов внутри закрытого двора не дорисовано.</text><defs><clipPath id="plot"><rect x="{left:.2f}" y="{top}" width="{plot_width:.2f}" height="{plot_height:.2f}"/></clipPath></defs><g clip-path="url(#plot)">{''.join(polygons)}{''.join(labels)}{''.join(cameras)}</g><g transform="translate(1020,105)"><path d="M0,50 L0,0 M-9,16 L0,0 L9,16" fill="none" stroke="#243746" stroke-width="3"/><text x="0" y="-10" text-anchor="middle" font-size="19">С</text></g><circle cx="40" cy="746" r="7" fill="#16834b"/><text x="56" y="751" class="small">Полный горизонтальный угловой охват</text><circle cx="470" cy="746" r="7" fill="#c97700"/><text x="486" y="751" class="small">Есть угловой пробел</text><path d="M40,779 H{40+bar_length:.2f} M40,773 V785 M{40+bar_length:.2f},773 V785" stroke="#243746" stroke-width="3"/><text x="{52+bar_length:.2f}" y="784" class="small">20м в локальной проекции; не геодезическая точность</text><text x="32" y="817" class="small">© OpenStreetMap contributors · ODbL · References/OSM/district.osm</text><text x="32" y="840" font-size="13">Локальная равнопромежуточная проекция на широте55.74°; линии пути и доступность прохода не выводятся из точек.</text></svg>'''
    (AUDIT / 'coverage.svg').write_text(svg, encoding='utf-8')
    return {'status': 'generated', 'path': 'References/PanoramaAudit20261110/coverage.svg',
            'building_source': source.relative_to(ROOT).as_posix(), 'building_way_ids': rendered_way_ids,
            'projection': {'kind': 'local_equirectangular', 'origin_lonlat': [lon_origin, lat_origin],
                           'earth_radius_m': 6378137.0, 'bounds_local_metres': [xmin, ymin, xmax, ymax]},
            'limits': 'Only closed building ways; relation-only footprints omitted. Source address tags only. No road/path/access lines or inferred hidden objects.'}


def main():
    index_path = AUDIT / 'view-index.json'
    old = read(index_path)
    existing = {v['id']: dict(v) for v in old['views']}
    original_ids = set(existing)
    reviews, point_gaps = reviewed_views()
    capture_files = sorted(set(AUDIT.glob('P*-round.json')) | set(AUDIT.glob('P*-extra.json')))
    errors, warnings = [], []
    for capture_file in capture_files:
        captures = read(capture_file)
        if not isinstance(captures, list):
            raise ValueError(f'Expected capture list: {capture_file}')
        point_id = capture_file.name.split('-')[0]
        for capture in captures:
            ident = f'PANO-{point_id}-{capture["label"]}'
            filename = Path(capture['file']).name
            destination = AUDIT / filename
            source = CAPTURE_DIR / filename
            if source.exists():
                if not destination.exists() or sha(source) != sha(destination):
                    shutil.copy2(source, destination)
            if not destination.exists():
                errors.append(f'Missing screenshot: {ident} / {filename}')
                continue
            query = parse_qs(urlparse(capture['url']).query)
            xy = pair(query, 'panorama[point]')
            direction = pair(query, 'panorama[direction]')
            span = pair(query, 'panorama[span]')
            if None in (xy, direction, span):
                errors.append(f'Missing UI metadata: {ident}')
                continue
            labels = capture.get('labels', '')
            years = re.findall(r'(?m)^\s*(20\d{2})\s*$', labels)
            record = dict(existing.get(ident, {}))
            record.update({'id': ident, 'point_id': point_id,
                           'path': destination.relative_to(ROOT).as_posix(),
                           'sha256': sha(destination), 'camera_lonlat': xy,
                           'direction_yaw_pitch_deg': direction, 'span_deg': span,
                           'visible_year': int(years[-1]) if years else record.get('visible_year'),
                           'panorama_id': query.get('panorama[id]', [None])[0],
                           'source_url': capture['url'], 'ui_labels_tail': labels,
                           'capture_metadata': capture_file.relative_to(ROOT).as_posix(),
                           'screenshot_pixels': dimensions(destination),
                           'rights': 'Reference screenshot only; not a game texture or redistributable asset.',
                           'coordinate_status': 'Yandex UI panorama camera position; not survey.',
                           'selection': 'User-visible blue map point; direction adjusted at same camera.'})
            if not years:
                warnings.append(f'No standalone visible-year label: {ident}')
            existing[ident] = record
    for ident, record in existing.items():
        path = ROOT / record['path']
        if not path.exists():
            errors.append(f'Missing indexed screenshot: {ident}')
            continue
        if sha(path) != record['sha256']:
            errors.append(f'Screenshot hash mismatch: {ident}')
        record.setdefault('screenshot_pixels', dimensions(path))
        if ident in reviews:
            view, review_path = reviews[ident]
            observed = view.get('observed', [])
            limits = view.get('inference_limits', [])
            record.update({'visual_review_status': 'visually_reviewed', 'review_file': review_path,
                           'observed': observed, 'inference_limits': limits,
                           'notes': ' '.join(observed) + (' Limits: ' + ' '.join(limits) if limits else '')})
        elif ident in original_ids and record.get('notes'):
            record.setdefault('visual_review_status', 'historical_visually_reviewed')
        else:
            record.setdefault('visual_review_status', 'pending_visual_review')
            record.setdefault('notes', 'Скриншот сохранён; визуальный разбор ещё не записан.')
    views = sorted(existing.values(), key=lambda v: (v['point_id'], v['id']))
    groups = {}
    for view in views:
        groups.setdefault(view['point_id'], []).append(view)
    points = []
    for point_id, group in sorted(groups.items()):
        coords = {tuple(round(x, 6) for x in v['camera_lonlat']) for v in group}
        if len(coords) > 1:
            errors.append(f'Point ID has different camera positions: {point_id} / {coords}')
        point = {'point_id': point_id, 'camera_lonlat': group[0]['camera_lonlat'],
                 'years': sorted({v['visible_year'] for v in group if v.get('visible_year')}),
                 'view_count': len(group),
                 'unreviewed_ids': [v['id'] for v in group if v['visual_review_status'] == 'pending_visual_review'],
                 'source_occlusion_gaps': point_gaps.get(point_id, [])}
        point.update(angular_coverage(group))
        points.append(point)
    coverage = {'task': 'PANO-059', 'camera_point_count': len(points), 'saved_view_count': len(views),
                'horizontal_complete_point_count': sum(p['horizontal_complete'] for p in points),
                'scope_status': 'bounded_increment_not_all_map_blue_points_exhausted',
                'global_limits': ['Interior/private-yard camera availability remains unresolved.',
                                  'Tree canopy, vehicles, fences and stitched/blurred regions hide real details.',
                                  'Upper/lower targeted views are not a complete sphere or roof survey.',
                                  'UI camera coordinates and angular coverage are not geodetic measurements.',
                                  'No model acceptance or exact dog-area footprint inferred from these images.'],
                'points': points}
    coverage['map'] = render_map(points)
    hashes = {}
    for view in views:
        hashes.setdefault(view['sha256'], []).append(view['id'])
    duplicates = [ids for ids in hashes.values() if len(ids) > 1]
    active = [t['id'] for t in read(ROOT / 'BACKLOG.json')['tasks'] if t['status'] == 'in_progress']
    if len(active) > 1:
        errors.append(f'WIP exceeds1: {active}')
    validation = {'status': 'pass' if not errors else 'fail', 'task': 'PANO-059',
                  'saved_view_count': len(views), 'camera_point_count': len(points),
                  'preserved_previous_ids': sorted(original_ids), 'missing_previous_ids': sorted(original_ids - set(existing)),
                  'unique_ids': len(existing), 'hash_file_checks': 'pass' if not errors else 'see_errors',
                  'exact_duplicate_capture_groups': duplicates,
                  'unreviewed_ids': [v['id'] for v in views if v['visual_review_status'] == 'pending_visual_review'],
                  'wip': active, 'errors': errors, 'warnings': warnings,
                  'browser_gallery_status': 'not_run_by_generator'}
    if errors:
        write(AUDIT / 'validation.json', validation)
        raise RuntimeError('; '.join(errors))
    write(index_path, {**old, 'views': views, 'coverage': coverage['scope_status'],
                       'coverage_file': 'References/PanoramaAudit20261110/coverage.json'})
    write(AUDIT / 'coverage.json', coverage)
    write(AUDIT / 'validation.json', validation)
    render_gallery(points, groups)
    print(f'PANORAMA_AUDIT_PASS points={len(points)} views={len(views)} horizontal_complete={coverage["horizontal_complete_point_count"]} unreviewed={len(validation["unreviewed_ids"])}')


def render_gallery(points, groups):
    esc = lambda value: html.escape(str(value), quote=True)
    count = sum(p['view_count'] for p in points)
    rows, sections = [], []
    for point in points:
        pid = point['point_id']
        complete = 'полный угловой охват' if point['horizontal_complete'] else f'пробелы {point["horizontal_gaps_yaw_deg"]}'
        rows.append(f'<tr><td><a href="#{pid}">{pid}</a></td><td>{esc(point["camera_lonlat"])}</td><td>{esc(point["years"])}</td><td>{point["view_count"]}</td><td>{esc(complete)}</td></tr>')
        cards = []
        for view in groups[pid]:
            image = esc(Path(view['path']).name)
            limit = '<ul>' + ''.join(f'<li>{esc(s)}</li>' for s in view.get('inference_limits', [])) + '</ul>' if view.get('inference_limits') else ''
            observed = '<ul>' + ''.join(f'<li>{esc(s)}</li>' for s in view.get('observed', [])) + '</ul>' if view.get('observed') else f'<p>{esc(view.get("notes", ""))}</p>'
            cards.append(f'<article><h3>{esc(view["id"])}</h3><a href="{image}" target="_blank"><img src="{image}" loading="lazy" alt="{esc(view["id"])}"></a><p class="meta">{esc(view.get("visible_year"))} · yaw/pitch {esc(view["direction_yaw_pitch_deg"])} · FOV {esc(view["span_deg"])} · {esc(view["visual_review_status"])}</p>{observed}{limit}<a href="{esc(view["source_url"])}" target="_blank" rel="noopener">Открыть исходную панораму</a></article>')
        gaps = ''.join(f'<li>{esc(gap)}</li>' for gap in point['source_occlusion_gaps'])
        sections.append(f'<section id="{pid}"><h2>{pid} · {point["view_count"]} кадров</h2><p>{esc(complete)}; вверх/вниз — целевые ракурсы, не полная сфера.</p><ul>{gaps}</ul><div class="grid">{"".join(cards)}</div></section>')
    map_link = '<p><a href="coverage.svg">Карта проверенных точек и контуров OSM</a></p><a href="coverage.svg"><img src="coverage.svg" alt="Фактически просмотренные точки панорам; угловое покрытие и контуры зданий" style="max-width:1100px"></a>' if (AUDIT / 'coverage.svg').exists() else ''
    document = f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Панорамы вокруг дома4</title><style>body{{font:16px/1.5 system-ui,sans-serif;background:#eef1f4;color:#17212c;margin:24px}}a{{color:#0759a5}}table{{border-collapse:collapse;background:white}}td,th{{border:1px solid #ccd3dc;padding:8px}}article{{background:white;padding:16px;border-radius:8px}}img{{width:100%;height:auto}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:18px}}.meta{{font-size:13px;color:#516171}}section{{margin:32px 0}}@media(max-width:500px){{body{{margin:12px}}.grid{{grid-template-columns:1fr}}table{{font-size:12px}}td,th{{padding:4px}}}}</style></head><body><h1>Обход панорам: {len(points)} точек, {count} сохранённых кадров</h1><p>Круговой угловой охват не означает, что видна каждая поверхность. Это проверяемый инкремент; все синие точки карты ещё не объявлены исчерпанными. Координаты из интерфейса Яндекса не являются геодезической съёмкой.</p><p><strong>Факт пользователя:</strong> слева на P001 — собачья площадка; соответствующий забор на фото REF-008 также опознан пользователем. <strong>Открытые вопросы:</strong> полный периметр, размеры, скрытое оборудование и назначение небольшой крытой конструкции.</p><p><a href="../../BACKLOG.html">Бэклог Example Mapping</a> · <a href="coverage.json">Покрытие и пробелы JSON</a> · <a href="view-index.json">Источники и SHA256</a> · <a href="validation.json">Проверки файлов</a></p>{map_link}<table><thead><tr><th>Точка</th><th>Координаты камеры</th><th>Годы</th><th>Кадры</th><th>Горизонтальный охват</th></tr></thead><tbody>{''.join(rows)}</tbody></table>{''.join(sections)}</body></html>'''
    document = document.replace('<strong>Открытые вопросы:</strong> полный периметр, размеры, скрытое оборудование и назначение небольшой крытой конструкции.', '<strong>Покрытие источниками:</strong> есть виды от дома4 и от Экономики6; ограда, разные калитки/створки, лавки, дорожка и участки травы/грунта уже показаны. Уточнить остаётся отдельные скрытые стыки, размеры, количества и назначение малой крытой конструкции. <a href="../Courtyard/DogArea/index.html">Сопоставление обеих сторон площадки</a>.')
    (AUDIT / 'index.html').write_text(document, encoding='utf-8')


if __name__ == '__main__':
    main()
