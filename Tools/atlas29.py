"""Compare matched Unity camera captures, including high-contrast boundaries."""
from pathlib import Path
import json
import hashlib
import numpy as np
from PIL import Image

root = Path('Evidence/Sprint29/Atlas')
report = {}
for view in ('near','flank','inside'):
    paths = [root/f'{mode}_{view}.png' for mode in ('base','atlas')]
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
    print(view,report[view]['maximum'],report[view]['over3'],report[view]['edge_mean'])
(root/'compare.json').write_text(json.dumps(report,indent=2))
