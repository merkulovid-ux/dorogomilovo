"""Record PHOT-052 transom increment after the actual Blender review/export."""
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))
def write(path, data):
    (ROOT / path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

log = (ROOT / 'Evidence/DistrictFidelity/entrance-transom-review.log').read_text(encoding='utf-8')
assert 'FIDELITY_GEOMETRY_VALID' in log and 'HOUSE4_FOCUS_SAVED' in log and 'Blender quit' in log
assert '\nError:' not in log
render = 'Evidence/DistrictFidelity/entrance-transom.png'
shutil.copy2(ROOT / 'Evidence/DistrictFidelity/entrance.png', ROOT / render)
paths = [render, 'Tools/district_fidelity.py',
         'ArtSource/Blender/District/Berezhkovskaya800.blend',
         'ArtSource/Blender/House4Courtyard/House4Courtyard.blend',
         'ArtSource/Blender/House4Courtyard/House4Courtyard.fbx']
record = {
    'task': 'PHOT-052', 'recorded_utc': datetime.now(timezone.utc).isoformat(),
    'status': 'partial',
    'sources': ['PH-025', 'PH-026', 'References/Photos/domclick-07-entrance.png'],
    'observations': 'Two reference families show two-light white entrance transoms without domestic curtains.',
    'change': 'Replaced generic residential-window variant3 at entrance transoms with explicit glass and centered white divider; existing six template instances regenerated.',
    'scope_limit': 'Shared template correction; not proof that all six actual entrances are identical. No entrance placement, door color or dimensions changed.',
    'checks': {
        'blender_review': 'passed; six entrances, finite geometry and UV checks',
        'export_geometry': 'EXPORTED_GEOMETRY_PASS; length127.0943121m depth12.5946025m height30.3500004m',
        'visual': 'Fresh render inspected: centered two-light transom, no curtain. Entrance remains dark; overall fidelity not accepted.',
        'unity_runtime': 'not_run',
        'resource_warning': 'Nonfatal add-on ImagePreviewCollection cleanup warnings at Blender shutdown'
    },
    'unresolved': ['Reliable ordinal mapping of all six entrances', 'Dates and door-color variants', 'Individual rail, step and wall dimensions'],
    'artifacts': [{
        'path': p,
        'sha256': hashlib.file_digest((ROOT / p).open('rb'), 'sha256').hexdigest(),
        'bytes': (ROOT / p).stat().st_size
    } for p in paths]
}
write('Evidence/DistrictFidelity/entrance-transom-increment.json', record)
obs_path = 'References/Facade/Entrances/source-observations.json'
obs = read(obs_path)
obs.pop('confirmed_universal_correction', None)
obs['shared_template_correction'] = record['observations'] + ' Applied to generated template; individual six-entrance correspondence remains unconfirmed.'
obs['increment_evidence'] = 'Evidence/DistrictFidelity/entrance-transom-increment.json'
write(obs_path, obs)
backlog = read('BACKLOG.json')
assert backlog['active_task'] == 'PHOT-052'
task = next(t for t in backlog['tasks'] if t['id'] == 'PHOT-052')
assert task['status'] == 'in_progress'
for p in [obs_path, 'Evidence/DistrictFidelity/entrance-transom-increment.json', render]:
    if p not in task.setdefault('evidence', []):
        task['evidence'].append(p)
task['progress'] = 'Two source families inspected. Shared two-light transom corrected and rendered/exported. Exact six-entrance mapping incomplete.'
backlog['next_task'] = 'PHOT-052'
backlog['development_model']['next_increment'] = 'PHOT-052: corroborate individual entrance numbering before distinct geometry or colors'
write('BACKLOG.json', backlog)
note = '\n\n2026-11-10 PHOT-052 partial increment: PH-025/026 and old Domclick07 inspected; white two-light transom has no domestic curtain. Replaced generic residential window with explicit entrance transom in shared template; six generated instances refreshed. Door colors, sizes and positions preserved. Blender review passed, fresh entrance-transom.png visually inspected, master/focused blend and FBX saved, export geometry check passed. Entrance render is dark; overall likeness not accepted. Exact entrance numbers and time/color variants remain unresolved. Evidence/DistrictFidelity/entrance-transom-increment.json includes hashes and limits. PHOT-052 remains sole in_progress; next: corroborate entrance numbering from facade context/plaque, do not guess ordinal or alter disputed garage junction. Latest Unity runtime not_run.\n'
for p in ['BACKLOG.md', '.ai-workspace/CURRENT_STATE.md', '.ai-workspace/HANDOFF.md']:
    with (ROOT / p).open('a', encoding='utf-8') as f:
        f.write(note)
md = ROOT / 'BACKLOG.md'
text = md.read_text(encoding='utf-8')
text = text.replace('АктивнаPHOT-050; YARD-001 временно в очереди. Рабочая подборка36пригодных записей;50не достигнуто.',
                    'PHOT-050 завершена: 50 отобранных фотографий. Активна PHOT-052; YARD-001 временно в очереди.')
md.write_text(text, encoding='utf-8')
sources = read('.ai-workspace/data/sources.json')
sid = 'entrance-reference-review-20261110'
if not any(s.get('id') == sid for s in sources['sources']):
    sources['sources'].append({'id': sid, 'path': obs_path, 'role': 'visual_reference_observations', 'rights': 'reference_only', 'uncertainty': 'dates and individual entrance mapping unknown'})
write('.ai-workspace/data/sources.json', sources)
artifacts = read('.ai-workspace/data/artifacts.json')
item = {'path': 'Evidence/DistrictFidelity/entrance-transom-increment.json', 'source_ids': [sid], 'validation': 'Blender review and export geometry passed; render inspected; six-entrance mapping incomplete; Unity not_run'}
if not any(a.get('path') == item['path'] for a in artifacts['artifacts']):
    artifacts['artifacts'].append(item)
write('.ai-workspace/data/artifacts.json', artifacts)
assert [t['id'] for t in backlog['tasks'] if t['status'] == 'in_progress'] == ['PHOT-052']
print('ENTRANCE_INCREMENT_RECORDED: WIP=1; hashes recorded; mapping remains partial')
