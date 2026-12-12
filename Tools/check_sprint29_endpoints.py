"""Record each route separately. Never let a successful retry mask a missing sample."""
import csv, hashlib, json, re, sys
from pathlib import Path


def inspect_route(folder):
    metrics = folder / 'metrics.csv'
    with metrics.open(encoding='utf-8-sig') as source:
        rows = list(csv.DictReader(source))
    if [int(row['frame']) for row in rows] != list(range(293)):
        raise ValueError('incomplete route')
    log = (folder / 'player.log').read_text(encoding='utf-8', errors='replace')
    poses = dict(re.findall(r'LIGHT026_END (0|292) (.+)', log))
    failures = [int(r['frame']) for r in rows if int(r['pixels_delta_gt_5']) == 0]
    return dict(route=str(folder), sha256=hashlib.sha256(metrics.read_bytes()).hexdigest(),
                poses=poses, same_logged_pose=(poses['0']==poses['292'] if len(poses)==2 else None),
                pixels=[int(rows[i]['pixels_delta_gt_5']) for i in (0,-1)], failures=failures)


if __name__ == '__main__':
    results = [inspect_route(Path(name)) for name in sys.argv[1:]]
    print(json.dumps(results, indent=2))
    sys.exit(1 if not results or any(r['failures'] or not r['same_logged_pose'] for r in results) else 0)
