"""Local reference measurements; imagery stays outside game Assets."""
from pathlib import Path
import cv2, numpy as np, json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Evidence/DistrictFidelity';OUT.mkdir(exist_ok=True)
im=cv2.imread(str(ROOT/'References/Photos/domclick-07-entrance.png'))
crop=im[60:720,393:887].copy()
# Manually selected inner aperture corners, clockwise from upper left.
pixels=np.array([[548,153],[727,160],[717,577],[530,577]],np.float64)-[393,60]
width,height=1.4,2.95 # dimensional priors, NOT surveyed measurements
obj=np.array([[-width/2,0,height],[width/2,0,height],[width/2,0,0],[-width/2,0,0]],np.float64)
K=np.array([[600,0,247],[0,600,330],[0,0,1]],np.float64)
ok,rvec,tvec=cv2.solvePnP(obj,pixels,K,None,flags=cv2.SOLVEPNP_ITERATIVE)
assert ok
proj,_=cv2.projectPoints(obj,rvec,tvec,K,None)
fit=np.linalg.norm(proj.reshape(-1,2)-pixels,axis=1)
# Divider endpoints were NOT used in fitting. The assumed transom/door ratio
# is checked against them, rather than reporting four fitted corners as accuracy.
holdout=np.array([[-width/2,0,2.15],[width/2,0,2.15]],np.float64)
observed=np.array([[540,258],[723,265]],np.float64)-[393,60]
predicted,_=cv2.projectPoints(holdout,rvec,tvec,K,None)
hold_error=np.linalg.norm(predicted.reshape(-1,2)-observed,axis=1)
H=cv2.getPerspectiveTransform(pixels.astype(np.float32),np.array([[0,0],[279,0],[279,589],[0,589]],np.float32))
rectified=cv2.warpPerspective(crop,H,(280,590))
cv2.imwrite(str(ROOT/'References/Photos/entrance-rectified-research.png'),rectified)
annotated=crop.copy();cv2.polylines(annotated,[pixels.astype(np.int32)],True,(0,220,0),2)
for xy in predicted.reshape(-1,2):cv2.circle(annotated,tuple(xy.astype(int)),5,(0,0,255),2)
cv2.imwrite(str(ROOT/'References/Photos/entrance-controls-research.png'),annotated)
report={'source':'References/Photos/domclick-07-entrance.png','crop_xywh':[393,60,494,660],
 'dimensional_priors_m':{'width':width,'height':height,'door_leaf_height':2.15},
 'intrinsics_prior':K.tolist(),'rvec':rvec.tolist(),'tvec':tvec.tolist(),
 'rotation_cv':cv2.Rodrigues(rvec)[0].tolist(),'fit_corners_px':pixels.tolist(),
 'fit_rms_px':float(np.sqrt(np.mean(fit**2))),'holdout_mean_px':float(hold_error.mean()),
 'holdout_max_px':float(hold_error.max()),'holdout_points':observed.tolist(),
 'limits':'Local entrance-plane pose only. Focal length and metric dimensions are priors; absolute entrance location is unknown. This is not a calibrated district survey. Four fit corners are not independent validation.'}
(OUT/'entrance-camera-fit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('REFERENCE_POSE',report['fit_rms_px'],report['holdout_mean_px'])
