"""Cross-check the re-opened Sprint29 scene, controller walk and Player captures."""
import json
from pathlib import Path
import check_sprint28 as qa

root = Path("Evidence/Sprint29")
d = qa.d = root / "Visual"
for file, marker in [('inspect','S29_REOPENED'), ('walk3','S29_CANDIDATE_BUILT'),
                     ('player','S29_PLAYER_OK Sprint29District 24 Direct3D11')]:
    log = (d / (file+'.log')).read_text(encoding="utf-8", errors="replace")
    assert marker in log and 'Exception:' not in log and 'Shader error' not in log, file
scores = qa.compare()
assert max(scores.values()) < 2, scores
try:
    qa.compare('p_A.png')
except FileNotFoundError as e:
    assert str(e) == 'p_A.png'
else:
    raise AssertionError('missing frame accepted')
for prefix in 'up':
    regions = qa.measure(d, prefix)
    assert regions['F'] and regions['H']
    qa.inspect(d, prefix)
for line in (root/'lens.sha256').read_text().splitlines():
    digest, filename = line.split('  ')
    assert qa.sha(Path(filename)) == digest, filename
files = [*d.glob('[up]_*.png'), d/'views.json', d/'player.log', d/'inspect.log',
         Path('Builds/Sprint29Walk/Berezhki_Data/level0'),
         Path('Builds/Sprint29Walk/Berezhki_Data/Managed/Assembly-CSharp.dll')]
(root/'views.sha256').write_text(''.join(f'{qa.sha(f)}  {f}\n' for f in files))
(root/'differences.json').write_text(json.dumps(scores,indent=2))
print(len(scores), min(scores.values()), max(scores.values()))
