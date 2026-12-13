from PIL import Image
import sys
from pathlib import Path
p=Path(sys.argv[1])
sheet=Image.new("RGB",(900,720))
for i,code in enumerate(['E06','E02','E04','E03','V41','E01']):
 im=Image.open(p/('p_Board_'+code+'.png')).convert('RGB')
 sheet.paste(im.resize((300,240)),(i%3*300,i//3*240))
im=Image.open(p/'p_Street_E01.png')
sheet.paste(im.resize((300,240)),(0,480))
sheet.paste(im.crop((400,100,900,340)),(300,480))
sheet.save(p/'boards.jpg',quality=96)
import numpy as np
import json
def orientation(im,key,box):
    crop=np.array(im.crop(box).convert('L'),dtype=float)
    ref=np.array(Image.open('Assets/Game/Art/Entry30/'+key+'.png').convert('L').resize((crop.shape[1],crop.shape[0])),dtype=float)
    def score(a):
        return float(np.corrcoef(crop.flatten(),a.flatten())[0,1])
    return [round(score(ref),3),round(score(ref[::-1,::-1]),3)]
checks={}
for i,code in enumerate(['E06','E02','E04','E03','V41','E01']):
    im=Image.open(p/('p_Board_'+code+'.png'))
    dx=-26 if i==0 else 0
    checks[code]=orientation(im,'Notice',(183+dx,236,401+dx,511))
checks['address']=orientation(Image.open(p/'p_Street_E01.png'),'Street',(501,249,686,285))
print(checks)
(p/'orientation.json').write_text(json.dumps(checks))
assert all(a>b and a>0.15 for a,b in checks.values())