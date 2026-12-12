from PIL import Image
from pathlib import Path
import numpy as np,json
d=Path("Evidence/Sprint29/DriveNeutral")
def lum(im):
 return np.asarray(im.convert("RGB")) @ [.2126,.7152,.0722]
sheet=Image.new("RGB",(640,540))
scores={}
for i in [1,-1]:
 for m in [0,19,40,61,79]:
  key=f"{i}_{m}"
  frames=[Image.open(d/(tag+key+'.png')) for tag in ('old','new')]
  assert all(f.size==(960,540) for f in frames)
  a,b=map(lum,frames)
  road=np.s_[410:525,385:575]
  scores[key]=[round(float(x[road].mean()),2) for x in (a,b)]
  if (i,m) in [(1,19),(1,40),(-1,19)]:
   row=[(1,19),(1,40),(-1,19)].index((i,m))
   for j,f in enumerate(frames):sheet.paste(f.resize((320,180)),(320*j,180*row))
sheet.save(d/'compare.jpg',quality=93)
assert len(scores)==10
print(scores)
(d/'road.json').write_text(json.dumps(scores,indent=2))
