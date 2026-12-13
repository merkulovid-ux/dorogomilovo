import csv,json,sys
from pathlib import Path
from collections import Counter
from itertools import groupby

root=Path(sys.argv[1])
rows=list(csv.DictReader((root/'walk.csv').open()))
log=(root/'player.log').read_text(encoding='utf8',errors='replace')
assert 'WALK29_COMPLETE' in log and 'Exception:' not in log and 'LIGHT029_FORCE' not in log
assert len(rows)==len({(r['leg'],r['frame'],r['lamp']) for r in rows})
report={}
for leg in range(2):
    for lamp in range(1,6):
        group=[r for r in rows if int(r['leg'])==leg and int(r['lamp'])==lamp and int(r['luma'])>=0]
        assert group and all(float(r['distance'])>0 for r in group)
        masks=Counter(int(r['lodMask']) for r in group)
        sequence=[k for k,_ in groupby(int(r['lodMask']) for r in group)]
        if sequence!=([1] if (leg,lamp) in [(0,5),(1,1)] else [4,2,1]):
            raise SystemExit(f'Unexpected LOD sequence {leg}/{lamp}: {sequence}')
        report[f'{leg}/{lamp}']=dict(sequence=sequence,samples=len(group),camera=masks,
            visibility=Counter(int(r['visibleMask']) for r in group),
            distance=[min(float(r['distance']) for r in group),max(float(r['distance']) for r in group)],
            min_luma=min(int(r['luma']) for r in group),
            weak=sum(int(r['peak'])<22 for r in group))
(root/'lights.json').write_text(json.dumps(report,indent=2))
for k,v in report.items():print(k,dict(v['camera']),dict(v['visibility']),v['min_luma'],v['weak'])
if any(0 in v['camera'] or v['weak'] for v in report.values()):
    raise SystemExit('Inspect missing renderer callbacks or weak lamp samples')
