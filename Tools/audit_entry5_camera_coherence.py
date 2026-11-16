"""Separate fixed-aspect camera error from source-plane division coherence.
This diagnostic deliberately does not change geometry or infer surveyed dimensions.
"""
from pathlib import Path
import json, hashlib
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
R=Path(__file__).resolve().parents[1]
out=R/'Evidence/Entry5CameraCoherence20261116';out.mkdir(exist_ok=True)
old=json.loads((R/'Evidence/Entry5Sprint3/door-plane-camera.json').read_text())
proportions=json.loads((R/'References/Facade/entry5-proportions-candidate.json').read_text())
controls=np.array(old['fit_pixels']); world=np.array(old['fit_world'])
H=np.array(proportions['image_to_normalized_opening_homography']); inv=np.linalg.inv(H)
source=R/old['source']; assert hashlib.sha256(source.read_bytes()).hexdigest()==old['source_sha256']
def homoproj(points):
    q=np.c_[points,np.ones(len(points))]@inv.T
    return q[:,:2]/q[:,2:]
# Division endpoints were excluded from the corner fit. Check straight horizontal
# bands against them in the normalized plane, preserving endpoint x coordinates.
rows=[]
for name,points in proportions['division_controls_px'].items():
    p=np.array(points);q=np.c_[p,np.ones(len(p))]@H.T;q=q[:,:2]/q[:,2:]
    predicted=homoproj(np.c_[q[:,0],np.full(len(q),q[:,1].mean())])
    rows.append(dict(division=name,source_px=p.tolist(),predicted_px=predicted.tolist(),error_px=np.linalg.norm(predicted-p,axis=1).tolist(),normalized_y=q[:,1].mean()))
rot=np.array(old['camera_rotation'])@np.diag([1,-1,-1]); rv=Rotation.from_matrix(rot.T).as_rotvec()
rotation=Rotation.from_rotvec(rv);translation=-rotation.apply(old['camera_position'])
start=np.r_[rv,translation,np.log(old['focal_pixels']),0.]
def project(p,pts):
    pts=pts.copy();pts[:,0]*=np.exp(p[7])
    q=Rotation.from_rotvec(p[:3]).apply(pts)+p[3:6]
    return q[:,:2]/q[:,2:]*np.exp(p[6])+[320,426.5]
fit=least_squares(lambda p:(project(p,world)-controls).ravel(),start,max_nfev=4000,
    bounds=([-np.pi]*3+[-50,-50,.3,np.log(150),np.log(.7)], [np.pi]*3+[50,50,80,np.log(10000),np.log(1.3)]))
hold_world=np.array([[-.7,-.05,2.32656288],[.7,-.05,2.32656288],[-.7,-.05,2.04894781],[.7,-.05,2.04894781]])
hold_px=np.array([[192,249],[434,264],[190,302],[432,311]])
result=dict(task='H4-005A',source_sha256=old['source_sha256'],
    original_fixed_aspect_corner_rmse_px=old['fit_rmse_px'],original_holdout_errors_px=old['holdout_error_px'],
    homography_horizontal_band_checks=rows,
    free_aspect_camera=dict(corner_rmse_px=float(np.sqrt(np.mean(fit.fun**2))),width_multiplier_candidate=float(np.exp(fit.x[7])),focal_px=float(np.exp(fit.x[6])),holdout_errors_px=np.linalg.norm(project(fit.x,hold_world)-hold_px,axis=1).tolist()),
    limits=['Free aspect adds a degree of freedom; improved fit is not independent validation or permission to change physical width',
            'Homography endpoint y averages reuse division observations: tests internal horizontal-band coherence only',
            'Original metric aspect, principal point, lens distortion and pixel picks remain uncertain',
            'No geometry, Unity or metric library changes'])
(out/'audit.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
