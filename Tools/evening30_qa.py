from pathlib import Path
import numpy as np
from PIL import Image
import hashlib,json
p=Path('Evidence/Sprint30/EveningC')
def frame(k):
 return np.asarray(Image.open(p/(k+'.png')).convert('RGB'),dtype=float)
a,b,c=map(frame,['before','after','control'])
assert a.shape==b.shape==c.shape==(390,520,3)
diff=np.abs(a-c)
results={'return_max':float(diff.max()),'return_mean':float(diff.mean())}
assert diff.mean()<.2
for k,x,y in [('front',105,202),('side',322,195),('sign',165,40)]:
 results[k]=[round(float(z[y-10:y+10,x-9:x+9].mean()),2) for z in [a,b]]
assert all(results[k][1]>results[k][0]+10 for k in ['front','side'])
im=Image.new('RGB',(1040,780))
for i,k in enumerate(['before','after','walk0','walk2']):
 im.paste(Image.open(p/(k+'.png')),(520*(i%2),390*(i//2)))
im.save(p/'compare.jpg',quality=96)
print(results)
results['hashes']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in p.iterdir() if f.suffix in ('.png','.blend')}
(p/'report.json').write_text(json.dumps(results,indent=2))
