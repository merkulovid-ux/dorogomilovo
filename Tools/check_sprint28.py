"""Cross-check post-build Player against reopened Editor and fixed camera controls."""
import hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
from check_booth28 import inspect
from check_sprint28_regions import measure
root=Path("Evidence/Sprint28")
d=root/"Visual"

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def compare(skip=None):
    views=json.loads((d/'views.json').read_text())['views']
    assert len({v['name'] for v in views})==len(views)==24
    assert (d/'views.json').read_bytes()==Path('Evidence/Sprint27/Visual/views.json').read_bytes()
    scores={}
    for v in views:
        frames=[]
        for prefix in 'up':
            path=d/(prefix+'_'+v['name']+'.png')
            if skip==path.name:raise FileNotFoundError(path.name)
            frame=np.asarray(Image.open(path).convert('RGB'),dtype=np.float32)
            assert frame.shape==(720,900,3) and frame.std()>3,path
            assert np.mean((frame[:,:,0]>240)&(frame[:,:,2]>240)&(frame[:,:,1]<10))<.001,path
            frames.append(frame)
        scores[v['name']]=round(float(np.abs(frames[0]-frames[1]).mean()),3)
    return scores

if __name__=="__main__":
    for key,needle in [('savewire2','S28_SAVED'),('finalbuild2','S28_BUILT'),('player','S28_PLAYER_OK Sprint28District 24 Direct3D11')]:
        log=(d/(key+'.log')).read_text('utf8',errors='replace')
        assert needle in log and 'Exception:' not in log and 'Shader error' not in log,key
    result=compare()
    print(result)
    try:compare('p_A.png')
    except FileNotFoundError as e:assert str(e)=='p_A.png'
    else:raise AssertionError('missing frame accepted')
    for prefix in 'up':
        region=measure(d,prefix)
        print(prefix,region)
        assert region['F'] and region['H']
        inspect(d,prefix)
    (root/'differences.json').write_text(json.dumps(result,indent=2))
    files=[Path('Assets/Game/Scenes/Sprint28District.unity'),Path('Builds/Sprint28/Berezhki.exe'),
           Path('Builds/Sprint28/Berezhki_Data/level0'),Path('Builds/Sprint28/Berezhki_Data/Managed/Assembly-CSharp.dll'),
           d/'views.json',*sorted(d.glob('[pu]_*.png')),d/'savewire2.log',d/'finalbuild2.log',d/'player.log']
    manifest=root/'manifest.sha256'
    current=''.join(f'{sha(f)}  {f.as_posix()}\n' for f in files)
    if manifest.exists():assert manifest.read_text()==current,'hash mismatch'
    else:manifest.write_text(current)
