"""Two guarded standalone Player traversals, with immutable per-sprint evidence."""
import csv, hashlib, json, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone

ROUTES=[{'yard','park','bench','garage','north','river','quay','gate'},
        {'wicket','south','glass1','glass2','glass3','glass4','guard','seat'}]
BUILD=['Berezhki.exe','Berezhki_Data/level0','Berezhki_Data/Managed/Assembly-CSharp.dll']

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def fingerprint(root):
    return {f:digest(root/'Builds/Berezhki'/f) for f in BUILD}

def evidence(folder):
    files=[]
    for i,expected in enumerate(ROUTES):
        run=folder/str(i)
        log=(run/'player.log').read_text(errors='replace')
        if 'TOUR30_COMPLETE' not in log or 'Exception:' in log or (run/'exit.txt').read_text().strip()!='0':
            raise ValueError('Player failed')
        with (run/'tour.csv').open() as source:
            names={r['route'] for r in csv.DictReader(source)}
        if names!=expected or set(json.loads((run/'result.json').read_text()))!=expected:
            raise ValueError('Incomplete route coverage')
        for name in expected:
            for angle in ('ahead','left','right'):
                if not any(run.glob(name+'_*_'+angle+'.jpg')):raise ValueError('Missing view '+name+angle)
        files.extend(run/k for k in ('tour.csv','result.json','player.log','exit.txt','overview.jpg'))
        files.extend(run.glob('*_*_*.jpg'))
    if any(not p.stat().st_size for p in files):raise ValueError('Empty Player evidence')
    return {p.relative_to(folder).as_posix():digest(p) for p in files}

def validate(root,n,qa,live):
    t=qa.get('tour')
    if not isinstance(t,dict) or not str(t.get('observed') or '').strip() or not str(t.get('followup') or '').strip():
        return ['Missing Player tour findings or disposition']
    try:
        folder=(root/t['folder']).resolve()
        if not folder.is_relative_to((root/f'Evidence/Sprint{n}').resolve()):return ['Wrong tour sprint']
        path=folder/'receipt.json'
        if digest(path)!=t['sha256']:return ['Stale tour receipt']
        data=json.loads(path.read_text())
        if data['sprint']!=n or datetime.fromisoformat(data['at'])>datetime.fromisoformat(qa['at']):return ['Invalid tour time or sprint']
        if data['files']!=evidence(folder):return ['Changed tour evidence']
        if live and data['build']!=fingerprint(root):return ['Player changed after tour']
    except (OSError,ValueError,TypeError,KeyError) as e:
        return ['Invalid tour: '+str(e)]
    return []

def run(root,n):
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    folder=root/f'Evidence/Sprint{n}/Tour{stamp}'
    build=fingerprint(root)
    for i in range(2):
        subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process Unity,Blender,Berezhki -ErrorAction SilentlyContinue){exit 1}'],check=True)
        run=folder/str(i)
        run.mkdir(parents=True)
        args=[str(root/'Builds/Berezhki/Berezhki.exe'),'-force-d3d11','-screen-fullscreen','0','-screen-width','960','-screen-height','720','-qa-light-dir='+str(run),'-tour30','-logFile',str(run/'player.log')]
        if i:args.append('-open30')
        info=subprocess.STARTUPINFO()
        info.dwFlags|=subprocess.STARTF_USESHOWWINDOW
        info.wShowWindow=subprocess.SW_HIDE
        code=subprocess.run(args,startupinfo=info).returncode
        (run/'exit.txt').write_text(str(code))
        if code:raise RuntimeError('Player failed')
        subprocess.run([sys.executable,str(root/'Tools/tour30.py'),str(run)],check=True)
    if fingerprint(root)!=build:raise RuntimeError('Build changed during tour')
    receipt=folder/'receipt.json'
    receipt.write_text(json.dumps(dict(sprint=n,build=build,files=evidence(folder),at=datetime.now(timezone.utc).isoformat()),indent=2))
    print(folder.relative_to(root).as_posix(),digest(receipt))

if __name__=='__main__':run(Path(__file__).resolve().parents[1],int(sys.argv[1]))
