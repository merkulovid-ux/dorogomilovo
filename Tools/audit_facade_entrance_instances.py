"""Read-only inspection of the actual district master. Never save the blend."""
from pathlib import Path
import json
import hashlib
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / 'ArtSource/Blender/District/Berezhkovskaya800.blend'
OUT = ROOT / 'Evidence/FacadeCorrespondence20261111'
OUT.mkdir(exist_ok=True)
before = hashlib.sha256(MASTER.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
entries = []
clouds = []
for number in range(1, 7):
    collection = bpy.data.collections.get(f'House4 entrance {number:02d}')
    assert collection is not None, number
    objects = sorted((o for o in collection.all_objects if o.type == 'MESH'), key=lambda o: o.name)
    assert objects
    vertices = [o.matrix_world @ v.co for o in objects for v in o.data.vertices]
    low = Vector(tuple(min(v[a] for v in vertices) for a in range(3)))
    high = Vector(tuple(max(v[a] for v in vertices) for a in range(3)))
    center = (low + high) / 2
    clouds.append([v - center for v in vertices])
    entries.append({'model_index': number, 'collection': collection.name,
                    'custom_properties': {k: str(v) for k, v in collection.items()},
                    'world_bbox_center_m': list(center), 'world_bbox_size_m': list(high-low),
                    'mesh_objects': len(objects), 'vertices': len(vertices),
                    'polygons': sum(len(o.data.polygons) for o in objects),
                    'materials': sorted({m.name for o in objects for m in o.data.materials if m}),
                    'ordinal_identity': 'model index only; not confirmed real entrance number'})
base = clouds[0]
for entry, cloud in zip(entries, clouds):
    entry['same_vertex_order_count'] = len(cloud) == len(base)
    entry['max_translation_normalized_vertex_delta_m'] = max((a-b).length for a,b in zip(base, cloud)) if len(cloud)==len(base) else None
order = [e['model_index'] for e in sorted(entries, key=lambda e: e['world_bbox_center_m'][1], reverse=True)]
assert hashlib.sha256(MASTER.read_bytes()).hexdigest() == before
report = {'task': 'H4-002', 'blender_version': bpy.app.version_string, 'master': MASTER.relative_to(ROOT).as_posix(),
          'master_sha256_before': before, 'master_sha256_after': before,
          'axes': 'Blender X east/Y north/Z up, existing project coordinates, not surveyed',
          'entries': entries, 'model_indices_north_to_south': order,
          'map_UI_candidate_numbers_north_to_south': [1,2,3,4,5,6],
          'index_direction_matches_map_candidate': order == [1,2,3,4,5,6],
          'geometry_changed': False, 'source_saved': False,
          'limits': ['The center is a generated object bounds center, not a real door coordinate.',
                     'Matching map direction would not prove exact positions or real numbering.',
                     'Translation-normalized equality proves repeated model geometry, not identical real entrances.']}
(OUT/'actual-entrance-instances.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('ACTUAL_ENTRANCE_AUDIT_PASS', order, flush=True)
