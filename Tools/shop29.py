from PIL import Image
import numpy as np
from pathlib import Path
root=Path("Evidence/Sprint29")
d=root/"ShopReview"
def frame(p):return np.array(Image.open(p).convert("RGB"),float)
for k in ["F_face","F_close","H_side","H"]:
    err=np.abs(frame(root/"GalleryB"/f"u_{k}.png")-frame(d/f"u_{k}.png")).mean()
    assert err<.1,(k,err)
for k in ["F_face","H_side","H"]:
    off,on=[frame(d/f"u_{k}_{s}.png") for s in ("off","night")]
    err=np.abs(on-off).mean()
    print(k,round(err,3))
    if k=="F_face":assert err<.1
    else:assert err>3
    if k=="H_side":
        for a in (off,on):
            patch=a[240:540,475:585]
            print(patch.mean((0,1)).round(1),patch.std((0,1)).round(1))
        assert on[240:540,475:585,0].mean()>off[240:540,475:585,0].mean()+25
s=Image.new("RGB",(800,640))
for j,k in enumerate(["H_side","H"]):
    for i,tag in enumerate(["off","night"]):
        s.paste(Image.open(d/f'u_{k}_{tag}.png').resize((400,320)),(i*400,j*320))
s.save(d/'pair.jpg',quality=95)
