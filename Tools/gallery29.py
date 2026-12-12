from PIL import Image
from pathlib import Path
import numpy as np,sys

from check_sprint28_regions import measure
d=Path("Evidence/Sprint29")
g=d/'GalleryB'
def magenta(folder):
 total=0
 for i in range(6):
  r,green,b=np.array(Image.open(folder/f'env{i}.png').convert('RGB'),float).transpose(2,0,1)
  total+=int(((r>green+40)&(b>green+40)).sum())
 return total
assert magenta(d/'Gallery')>200
assert magenta(g)==0
result=measure(g,'u')
assert result['F'] and result['H']
print(result)
for f in [d/'Visual',g]:
 a=np.asarray(Image.open(f/'u_F_face.png').convert('L'))
 print([int(np.median(a[y:y+52,x:x+16])) for y in [103,411] for x in [237,281,540,601]],int(np.median(a[96:160,10:38])))
sheet=Image.new("RGB",(800,640))
for i,f in enumerate([d/'Visual',g]):
 for j,k in enumerate(['F_face','F_close']):
  sheet.paste(Image.open(f/('u_'+k+'.png')).resize((400,320)),(i*400,j*320))
sheet.save(g/'pair.jpg',quality=93)
