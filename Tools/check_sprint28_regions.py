"""Known-bad controls from the saved day route. Fixed camera, resolution and season."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from PIL import Image

def measure(folder):
    def luminance(name):
        img=Image.open(folder/('p_'+name+'.png'))
        if img.size!=(900,720):raise ValueError(img.size)
        return np.asarray(img.convert('L'))
    facade=luminance('F_face')
    bars=[]
    for y in (100,400):
        for x in (260,550):
            profile=facade[y:y+60,x:x+66].mean(axis=0)
            peaks=profile>np.median(profile)+30
            bars.append(int(np.count_nonzero(np.diff(np.r_[False,peaks,False].astype(int))==1)))
    pane=luminance('H_side')[240:540,475:585]
    spread=float(np.percentile(pane,95)-np.percentile(pane,5))
    return dict(bars=bars,spread=spread,F=bars==[1]*4,H=spread>4)

if __name__=='__main__':
    base=Path('Evidence/Sprint27/Visual')
    hashes=Path('Evidence/Sprint27/manifest.sha256').read_text().splitlines()
    for name in ['F_face','H_side']:
        p=base/f'p_{name}.png'
        assert hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.as_posix() in hashes
    old=measure(base)
    assert old['bars']==[2,1,1,2] and not old['F'] and not old['H'],old
    print('Known defects rejected',old)
    if len(sys.argv)>1:
        result=measure(Path(sys.argv[1]))
        print(json.dumps(result))
        sys.exit(0 if result['F'] and result['H'] else 1)
