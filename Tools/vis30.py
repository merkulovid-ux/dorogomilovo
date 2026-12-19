"""Audit Cycles controls and maps. Pixel differences are not performance metrics."""
from pathlib import Path
import numpy as np
from PIL import Image
import json,hashlib
p=Path('Evidence/Sprint30/Hinge2')
def read(k):return np.array(Image.open(p/(k+'.png')).convert('RGB')).astype(float)
metrics={}
for a,b in [('original','fixed'),('back_old','back_fixed'),('fixed','baked'),('baked','micro'),('micro','repeat')]:
 delta=np.abs(read(a)-read(b))
 metrics[a+'_'+b]=[float(delta.mean()),float(delta.max())]
assert metrics['micro_repeat'][1]==0
for k in ('AO','NORMAL'):
 a=read(k);assert a.shape==(256,256,3) and np.std(a)>10
im=Image.new('RGB',(1080,640))
for i,k in enumerate(['original','fixed','baked','micro']):
 im.paste(Image.open(p/(k+'.png')).convert('RGB'),(540*(i%2),320*(i//2)))
im.save(p/'compare.jpg',quality=97)
im=Image.new('RGB',(1080,540))
for i,k in enumerate(['G','F_face','H']):
 for j,t in enumerate(['day','dusk']):
  name='lit_'+t+'_'+k
  a=read(name)
  metrics[name]=np.round(np.mean(a,axis=(0,1)),2).tolist()
  im.paste(Image.open(p/(name+'.png')).resize((360,270)),(360*i,j*270))
im.save(p/'glass_lit.jpg',quality=96)
print(metrics)
(p/'metrics.json').write_text(json.dumps(metrics,indent=2))
(p/'sha.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in p.iterdir() if f.suffix in ('.png','.blend')},indent=2))
