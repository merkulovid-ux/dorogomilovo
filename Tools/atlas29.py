"""Compare matched Unity camera captures, including high-contrast boundaries."""
from pathlib import Path
import json
import sys
import hashlib
import numpy as np
from PIL import Image

root = Path('Evidence/Sprint29') / ('AtlasControl' if '--control' in sys.argv else 'AtlasLinear')
report = {}
for mode_a,mode_b in [('base','restore'),('base','atlas'),('plain','flat'),('warm','base')]:
  for view in ('near','flank','inside'):
    paths = [root/f'{mode}_{view}.png' for mode in (mode_a,mode_b)]
    view = mode_a+"_"+mode_b+"_"+view
    a,b = [np.asarray(Image.open(p).convert('RGB'),dtype=np.int16) for p in paths]
    assert a.shape == b.shape == (720,960,3) and a.std()>5
    delta = np.abs(a-b).max(axis=2)
    edges = np.abs(np.diff(a,axis=1)).max(axis=2)>20
    assert edges.any()
    report[view] = dict(mean=float(delta.mean()),maximum=int(delta.max()),
                        edge_mean=float(delta[:,1:][edges].mean()),
                        over3=int((delta>3).sum()),
                        hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths])
    Image.fromarray(np.minimum(delta*12,255).astype('uint8')).save(root/f'diff_{view}.png')
    if mode_a=='base' and mode_b=='restore':
        assert not delta.any(), 'Unstable reference '+view
    if '--control' not in sys.argv and mode_b in ('flat','atlas'):
        assert delta.max()<=1, 'Atlas color regression '+view
    print(view,report[view]['maximum'],report[view]['over3'],round(report[view]['edge_mean'],3))
(root/'compare.json').write_text(json.dumps(report,indent=2))
