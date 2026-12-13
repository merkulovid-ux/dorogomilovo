"""Bounded local startup report. Does not replace rules or live GitHub checks."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CONTEXT = ['.ai-workspace/CURRENT_STATE.md', '.ai-workspace/HANDOFF.md',
           '00_Admin/memory-bank/activeContext.md']


def read(path):
    return (ROOT / path).read_text(encoding='utf-8-sig')


def verify_history():
    sizes = [0, 0]
    for name in CONTEXT:
        path = ROOT / name
        matches = re.findall(r'\(([^()/]+\.history-[0-9]+\.md)\) · SHA256 ([a-f0-9]{64})', read(name))
        if not matches:
            raise ValueError(f'History reference missing in {name}')
        for archive, expected in matches:
            data = path.with_name(archive).read_bytes()
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError(f'History changed: {archive}')
            sizes[0] += len(data)
        sizes[1] += path.stat().st_size
    return sizes


def brief():
    old, new = verify_history()
    n = json.loads(read('00_Admin/SPRINT_EVENTS.json'))['current_sprint']
    plan = read(f'SPRINT_{n}.md')
    rows = [[x.strip() for x in line.strip('|').split('|')]
            for line in plan.splitlines() if line.startswith(f'| S{n}-')]
    if len(rows) != 10 or any(len(row)!=5 for row in rows):
        raise ValueError('Check sprint table and capacity')
    active = [r for r in rows if r[-1]=='in_progress']
    if len(active)>1:
        raise ValueError('WIP exceeded')
    backlog = read('BACKLOG.md')
    print(f'Sprint {n} | WIP {len(active)} | context bytes {old} -> {new} | archives SHA256 OK')
    if active:
        task = active[0][1]
        parts = re.split(r'(?m)^## ', backlog)
        cards = [p for p in parts if p.startswith(task+' —')]
        if len(cards)!=1 or not re.search(r'(?m)^Статус: in_progress\.', cards[0]):
            raise ValueError('Check active backlog card against GitHub')
        print(' | '.join(active[0])[:320])
        print(f'BACKLOG.md → ## {task} | 00_Admin/SPRINT_{n}_CRITERIA.md')
    print('Local only. Verify GitHub before transitions.')


if __name__ == '__main__':
    check = subprocess.run([sys.executable, 'Tools/sprint_process.py', 'current'],
                           cwd=ROOT, capture_output=True)
    if check.returncode:
        print((check.stdout+check.stderr).decode('utf8','replace')[-700:])
        raise SystemExit(check.returncode)
    brief()
