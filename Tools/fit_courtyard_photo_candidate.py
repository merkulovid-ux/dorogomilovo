"""Explore a three-point pose hypothesis. Never declare three controls independent validation."""
import json
from pathlib import Path
import cv2
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Evidence/CourtyardStudy'
data=json.loads((ROOT/'References/OSM/district-normalized.json').read_text(encoding='utf-8'))
building=next(f for f in data['features'] if f['id']=='way/35815253')
rect=building['rectangle']
# Manual photo interpretations of the three visible roof silhouette corners.
# The source roof/parapet is not guaranteed to equal the OSM wall footprint.
controls=[
    {'id':'building6_SE','xy':rect[1],'pixel':[52,495]},
    {'id':'building6_NE','xy':rect[0],'pixel':[467,505]},
    {'id':'building6_NW','xy':rect[3],'pixel':[524,492]},
]
pixels=np.asarray([c['pixel'] for c in controls],dtype=np.float64)
prior=np.asarray(json.loads((OUT/'report.json').read_text(encoding='utf-8'))['window_prior_position'])
solutions=[]
for height in np.arange(8.,20.01,.5):
    points=np.asarray([[*c['xy'],height] for c in controls],dtype=np.float64)
    for focal in np.arange(450.,1500.01,25.):
        K=np.array([[focal,0,612.],[0,focal,459.],[0,0,1.]])
        try:
            result=cv2.solvePnPGeneric(points,pixels,K,None,flags=cv2.SOLVEPNP_SQPNP)
        except cv2.error:
            continue
        for rvec,tvec in zip(result[1],result[2]):
            R=cv2.Rodrigues(rvec)[0];C=(-R.T@tvec).ravel()
            if C[2]<height+2 or -R[1,2]<.4:continue
            projection=cv2.projectPoints(points,rvec,tvec,K,None)[0].reshape(-1,2)
            residual=float(np.sqrt(np.mean(np.sum((projection-pixels)**2,axis=1))))
            xy_delta=float(np.linalg.norm(C[:2]-prior[:2]));z_delta=abs(C[2]-prior[2])
            vertical_tilt=abs(float(R[0,2]))
            score=xy_delta+2*z_delta+12*vertical_tilt+residual
            solutions.append({'score':score,'roof_height_m':float(height),'roof_height_status':'fitted_hypothesis_not_measurement','focal_px':float(focal),'K':K.tolist(),'rotation_cv':R.tolist(),'rvec':rvec.ravel().tolist(),'tvec':tvec.ravel().tolist(),'position_m':C.tolist(),'control_rmse_px':residual,'prior_xy_distance_m':xy_delta,'prior_height_difference_m':float(z_delta),'vertical_tilt_metric':vertical_tilt})
assert solutions,'No candidate solutions'
solutions.sort(key=lambda r:r['score'])
best=solutions[0]
report={'source':'References/UserPhotos/Berezhki/20230722_205014.jpg','image_size':[1224,918],'controls':controls,'manual_pixel_uncertainty_px':4,'method':'OpenCV SQPnP; focal/neighbor-height grid; choose only by provisional rear-window position/height and vertical prior','cv2_version':cv2.__version__,'prior_position_m':prior.tolist(),'best':best,'nearby_candidates':solutions[:12],'solutions_evaluated':len(solutions),'accepted':False,'independent_holdout_count':0,'limits':['Three roof controls are fit points, not validation','Neighbor roof height and exact silhouette-to-OSM corner identity are uncertain','Rear window exact location, principal point and lens distortion are not known','Candidate must be checked against independent geometry before use in master','No garage geometry was fitted to these controls']}
(OUT/'photo-camera-candidate.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'accepted':False,'best':{k:best[k] for k in ['position_m','roof_height_m','focal_px','control_rmse_px','prior_xy_distance_m','prior_height_difference_m']},'solutions':len(solutions)},indent=2))
