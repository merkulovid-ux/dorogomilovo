"""Storefront QA. Check preserved views and expose detail cameras for visual comparison."""
from pathlib import Path
import numpy as np
from PIL import Image
import sys,json,hashlib
p=Path(sys.argv[1])
sheet=Image.new("RGB",(960,768))
result={}
for i,k in enumerate(['portal','pipe','soffit','corner']):
 f=p/('p_H30_'+k+'.png')
 im=Image.open(f).convert('RGB')
 assert np.asarray(im.convert('L')).std()>8,k
 sheet.paste(im.resize((480,384)),(480*(i%2),384*(i//2)))
 result[k]=hashlib.sha256(f.read_bytes()).hexdigest()
sheet.save(p/'store.jpg',quality=96)
for k in ['H','H_side','F_face','F_e5']:
 def a(folder):return np.array(Image.open(folder/('p_'+k+'.png')).convert('L'),dtype=float)
 err=np.abs(a(p)-a(p.parent/'Gallery2')).mean()
 result[k]=round(float(err),3)
 print(k,err)
 assert err<1,(k,err)
(p/'store.json').write_text(json.dumps(result,indent=2))
