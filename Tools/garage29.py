"""Cross-check exported triangle projections against Blender, in metres."""
import csv,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from shapely import Polygon,unary_union
from PIL import Image

base=Path('Evidence/Sprint29/Garage')
d=base.parent/'Aligned'
def groups(folder):
    result=defaultdict(list)
    with (folder/'geometry.csv').open(encoding='utf-8-sig') as file:
        for name,*row in csv.reader(file,delimiter=';'):
            result[name].extend(np.array(row,float).reshape(3,3))
    return {name:np.array(points) for name,points in result.items()}
before,after=groups(base),groups(d)
assert before.keys()==after.keys()
for name,points in after.items():
    old=before[name]
    if 'Courtyard - garages' not in name:
        assert np.allclose(points,old,atol=.0001,rtol=0),name
        continue
    mask=old[:,0]<36
    assert np.allclose(points[~mask],old[~mask],atol=.0001,rtol=0)
    def gap(v):
        x,y,_=v[mask].T
        return x-(30.25+(32.723982-30.25)*(y-41.97347)/(62.538245-41.97347))
    print(name,gap(old).max(),gap(points).min(),gap(points).max())
    # Compare each vertex to its original signed depth, including protruding hardware.
    x,y,_=old[mask].T
    depth=x-(34.89602+(32.723982-34.89602)*(y-41.97347)/(62.538245-41.97347))
    assert gap(old).max()>4.6 and np.max(np.abs(gap(points)-depth))<.0001
    if 'Dark metal seam' not in name:
        assert 0<gap(points).min() and gap(points).max()<.14
    assert np.allclose(points[mask,1:],old[mask,1:],rtol=0,atol=.0001)

src=json.loads(Path('Evidence/Sprint28/roofs.json').read_text())
parts=defaultdict(list)
with (d/'geometry.csv').open(encoding='utf-8-sig') as file:
    for name,*row in csv.reader(file,delimiter=';'):
        xyz=np.array(row,float).reshape(3,3)
        if xyz[:,2].min()>2.1 and np.ptp(xyz[:,2])<.26:
            parts[name].append(Polygon(xyz[:,:2]).buffer(0))
def merge(items):
    return unary_union(items).buffer(.001).buffer(-.001)
metrics={}
for name,items in parts.items():
    shape=merge(items)
    if shape.is_empty:continue
    print(name,round(shape.area,2),tuple(round(x,2) for x in shape.bounds))
    if name.startswith('Garage connected'):
        ref=merge([Polygon(pts).buffer(0) for pts in src[name]])
        metrics[name]=dict(area=shape.area,delta=shape.symmetric_difference(ref).area,connected=shape.geom_type=='Polygon')
sheet=Image.new("RGB",(800,600))
for i,k in enumerate(['plan','approach','inside','reverse']):
    sheet.paste(Image.open(d/(k+'.png')).resize((400,300)),(400*(i%2),300*(i//2)))
sheet.save(d/'sheet.jpg',quality=92)
print(metrics)
(d/'metrics.json').write_text(json.dumps(metrics,indent=2))
assert len(metrics)==2 and all(r['connected'] and r['delta']<.02 for r in metrics.values())
