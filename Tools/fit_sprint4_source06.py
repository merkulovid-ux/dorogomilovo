"""Fit candidate-camera to source06 visible window centres; not metric calibration."""
from pathlib import Path
import numpy as np,json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Sprint4RearSection20261116'
r=json.loads((out/'receipt.json').read_text());world=[];pixels=[];ids=[]
observations={'A':[[258,470],[255,387],[252,314],[250,244],[249,178],[247,122],[244,67]],
              'B':[[360,441],[349,367],[341,297],[332,232],[325,170],[318,113],[311,64]]}
for c in ['A','B']:
    for i,p in enumerate(observations[c],1):
        cell=next(o for o in r['opening_cells'] if o['id']==f'{c}-visibleband{i:02}');world.append([cell['x'],.14,cell['z']]);pixels.append(p);ids.append(cell['id'])
world=np.array(world);pixels=np.array(pixels)
def proj(p,points=world):
    q=Rotation.from_rotvec(p[:3]).apply(points)+p[3:6]
    return q[:,:2]/np.maximum(q[:,2:],.01)*np.exp(p[6])+[255.5,540]
fits=[]
for dist in [10,25,50]:
    init=[np.pi/2,0,0,0,13,dist,np.log(dist*60/4)]
    fits.append(least_squares(lambda p:(proj(p)-pixels).ravel(),init,bounds=([-3.14]*3+[-100,-100,.5,np.log(100)],[3.14]*3+[100,100,200,np.log(12000)]),max_nfev=3500))
f=min(fits,key=lambda f:np.linalg.norm(f.fun));rot=Rotation.from_rotvec(f.x[:3]).as_matrix();err=np.linalg.norm(proj(f.x)-pixels,axis=1)
result=dict(source='REF-023 original06 entrance5',manual_centre_uncertainty_px=4,controls=[dict(id=i,source_px=p.tolist(),projected_px=q.tolist(),error_px=float(e)) for i,p,q,e in zip(ids,pixels,proj(f.x),err)],
    rmse_coordinate_px=float(np.sqrt(np.mean(f.fun**2))),max_centre_error_px=float(max(err)),camera_position=(-rot.T@f.x[3:6]).tolist(),camera_rotation=(rot.T@np.diag([1,-1,-1])).tolist(),focal_pixels=float(np.exp(f.x[6])),
    status='candidate_not_independent_validation',limits=['All14centres used for fit, no holdout or metric validation','No geometry changed to reduce residual','Approximate manually picked centres and perspective/distortion may contribute residual'])
(out/'source06-camera.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps({k:result[k] for k in ['rmse_coordinate_px','max_centre_error_px','camera_position','focal_pixels']}))
