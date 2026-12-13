from PIL import Image
from pathlib import Path
import sys
import numpy as np
p=Path(sys.argv[1])
sheet=Image.new("RGB",(960,512))
for i,k in enumerate(['_E06','_E02','_E04','_E03','','_E01']):
 im=Image.open(p/('p_Q07'+k+'.png')).convert('RGB')
 sheet.paste(im.resize((320,256)),(i%3*320,i//3*256))
 a=np.asarray(im.convert('L'))
 count=int((a[135:320,575:880]<55).sum())
 print(i+1,count)
 assert (count<1000 if i==5 else count>20000),k
sheet.save(p/'corners.jpg',quality=95)