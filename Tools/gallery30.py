from pathlib import Path
from PIL import Image
import numpy as np
import sys
p=Path(sys.argv[1])
sheet=Image.new("RGB",(960,768))
for i,k in enumerate(['wide','niche','lower','upper']):
 im=Image.open(p/('p_F30_'+k+'.png')).convert('RGB')
 assert np.asarray(im.convert('L')).std()>10
 sheet.paste(im.resize((480,384)),(480*(i%2),384*(i//2)))
sheet.save(p/'gallery.jpg',quality=96)
for k in ['F_face','F_close','F_e5']:
 def a(folder):return np.array(Image.open(folder/('p_'+k+'.png')).convert('L'),dtype=float)
 err=np.abs(a(p)-a(p.parent/'RightAngle')).mean()
 print(k,err)
 assert err<1, (k,err)
