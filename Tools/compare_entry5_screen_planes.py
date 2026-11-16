"""Same visible controls, alternative screen planes; a diagnostic, not acceptance."""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5Sprint3'
pixels=np.array([[215,586],[262,586],[267,691],[215,694],[278,562],[322,566]],float)
door=[[-.7,-.05,3.07],[.7,-.05,3.07],[.7,-.05,.1459176],[-.7,-.05,.1459176]]
cases={'old_inline':[[1.445,-.125,3.54],[1.445,-1.205,3.54]],
       'L_front_1m':[[1.445,-1.205,3.54],[2.445,-1.205,3.54]],
       'L_front_1p1m':[[1.445,-1.205,3.54],[2.545,-1.205,3.54]]}
results={}
for label,screen in cases.items():
    world=np.array(door+screen)
    def project(p):
        q=Rotation.from_rotvec(p[:3]).apply(world)+p[3:6]
        return q[:,:2]/np.maximum(q[:,2:],.001)*np.exp(p[6])+[255.5,540]
    fits=[]
    for distance in [8,15,30]:
        p=[np.pi/2,0,0,0,1.7,distance,np.log(distance*47/1.4)]
        fits.append(least_squares(lambda p:(project(p)-pixels).ravel(),p,
            bounds=([-3.14,-3.14,-3.14,-100,-100,.5,np.log(100)],[3.14,3.14,3.14,100,100,200,np.log(12000)]),max_nfev=2500))
    f=min(fits,key=lambda f:np.linalg.norm(f.fun));rotation=Rotation.from_rotvec(f.x[:3]).as_matrix()
    results[label]=dict(rmse_px=float(np.sqrt(np.mean(f.fun**2))),projected=project(f.x).tolist(),
        camera_position=(-rotation.T@f.x[3:6]).tolist(),focal_pixels=float(np.exp(f.x[6])),
        control_pixels=pixels.tolist(),world=world.tolist(),parameters=f.x.tolist(),
        limits='Same6manualcontrols used to fit each pose; no independent metric validation')
(out/'screen-plane-comparison.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps({k:{'rmse_px':v['rmse_px'],'camera_position':v['camera_position']} for k,v in results.items()}))
