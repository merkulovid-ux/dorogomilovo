from PIL import Image
from pathlib import Path
import sys
p=Path(sys.argv[1])
sheet=Image.new("RGB",(960,1024))
for i,k in enumerate(['Podium30','Cabinets30','River30B','River30A','River30C']):
 for j,t in enumerate(['day','night']):
  im=Image.open(p/('p_'+k+'_'+t+'.png')).convert('RGB')
  sheet.paste(im.resize((320,256)),(i%3*320,(2*(i//3)+j)*256))
sheet.save(p/'area.jpg',quality=96)
import numpy as np
assert (p/'exit.txt').read_text().strip()=='0'
assert 'Exception:' not in (p/'player.log').read_text(errors='replace')
for k in ('River30A','River30B','River30C','Podium30'):
    im=np.asarray(Image.open(p/f'p_{k}_night.png').convert('RGB'),dtype=float)
    a=im[180:280,350:550] if k=='Podium30' else im[90:155,300:390]
    count=int(((a[:,:,0]-a[:,:,2]>45)&(a[:,:,0]>150)).sum())
    print(k,count)
    assert count>20
