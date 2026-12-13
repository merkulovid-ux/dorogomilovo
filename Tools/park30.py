from PIL import Image
import numpy as np
from pathlib import Path
import sys,json
p=Path(sys.argv[1])
assert (p/'exit.txt').read_text().strip()=='0'
log=(p/'player.log').read_text(errors='replace')
assert 'Exception:' not in log and 'Shader error' not in log
ims=[Image.open(p/('p_Park30_'+k+'.png')).convert('RGB') for k in ('day','night','off')]
out=Image.new('RGB',(960,384))
for i,im in enumerate(ims[:2]):
    out.paste(im.resize((480,384)),(i*480,0))
out.save(p/'park.jpg',quality=95)
day,night,off=[np.asarray(im.convert('L'),dtype=float) for im in ims]
delta=night-off
print('max',delta.max(),'lit',int((delta>4).sum()))

stats={}
for name,roi in [('glass',np.s_[202:231,178:201]),('bench',np.s_[508:538,100:305]),('ground',np.s_[536:599,65:327]),('far',np.s_[80:180,600:760])]:
    stats[name]=dict(day=float(day[roi].mean()),night=float(night[roi].mean()),delta=float(delta[roi].mean()),lit=int((delta[roi]>4).sum()))
print(stats)
(p/'park.json').write_text(json.dumps(stats,indent=2))

assert stats['bench']['delta']>3 and stats['ground']['delta']>3
assert abs(stats['far']['delta'])<1
def warmth(im):
    rgb=np.asarray(im,dtype=float)[202:231,178:201,:]
    return (rgb[:,:,0]-rgb[:,:,2]).mean()
assert warmth(ims[1])-warmth(ims[0])>25
