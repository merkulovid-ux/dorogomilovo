"""Door-plane camera diagnostic; does not calibrate screen depth or metric scale."""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5Sprint3';out.mkdir(exist_ok=True)
source=R/'References/Facade/SourceReview20261112/rear-gallery-07.webp'
world=np.array([[-.7,-.05,3.07],[.7,-.05,3.07],[.7,-.05,.145917594],[-.7,-.05,.145917594]])
pixels=np.array([[197,118],[440,132],[427,666],[171,668]],dtype=float)

def project(parameters,points):
    q=Rotation.from_rotvec(parameters[:3]).apply(points)+parameters[3:6]
    return q[:,:2]/np.maximum(q[:,2:],.001)*np.exp(parameters[6])+[320,426.5]

def residual(parameters):return (project(parameters,world)-pixels).ravel()

fits=[]
for distance in [4,8,15]:
    p=np.array([np.pi/2,0,0,0,1.6,distance,np.log(distance*250/1.4)])
    fit=least_squares(residual,p,bounds=([-3.14,-3.14,-3.14,-20,-20,.3,np.log(150)],[3.14,3.14,3.14,20,20,50,np.log(6000)]),max_nfev=4000)
    fits.append(fit)
fit=min(fits,key=lambda f:np.linalg.norm(f.fun));parameters=fit.x
rot=Rotation.from_rotvec(parameters[:3]).as_matrix();position=-rot.T@parameters[3:6]
camera_rotation=rot.T@np.diag([1,-1,-1])
# These divisions did not fit camera pose; old V7 geometry was source-derived,
# so this tests transfer/coherence, not an independent metric measurement.
hold_world=np.array([[-.7,-.05,2.32656288],[.7,-.05,2.32656288],[-.7,-.05,2.04894781],[.7,-.05,2.04894781]])
hold_pixels=np.array([[192,249],[434,264],[190,302],[432,311]],float)
hold_projection=project(parameters,hold_world)
report=dict(source=str(source.relative_to(R)),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),resolution=[640,853],
            fit_pixels=pixels.tolist(),fit_world=world.tolist(),fit_rmse_px=float(np.sqrt(np.mean(fit.fun**2))),
            holdout_error_px=np.linalg.norm(hold_projection-hold_pixels,axis=1).tolist(),
            holdout_projected=hold_projection.tolist(),focal_pixels=float(np.exp(parameters[6])),camera_position=position.tolist(),
            camera_rotation=camera_rotation.tolist(),manual_pixel_uncertainty=3,
            status='source_plane_diagnostic_not_metric_calibration',
            limits=['Existing opening1.4x2.924m is model prior, not survey','No screen/planter points enter this planar fit',
                    'Holdout geometry itself used source-derived V7 proportions; not independent metric validation'])
(out/'door-plane-camera.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({k:report[k] for k in ['fit_rmse_px','holdout_error_px','focal_pixels','camera_position','status']}))
