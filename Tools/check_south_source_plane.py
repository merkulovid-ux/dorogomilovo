"""Manual control diagnostic, not calibrated panorama camera or a survey."""
from pathlib import Path
import numpy as np,json,hashlib
R=Path(__file__).resolve().parents[1];out=R/'Evidence/SouthSourcePlane20261114';out.mkdir(parents=True,exist_ok=True)
# GP09 visible outer opening picks, approximate +/-6px. Independent upper-window
# controls share wall plane; projecting balcony is deliberately excluded.
source=R/'References/GooglePanoramas20261113/GP-09.png'
w=1.15;h=1.40;z=1.76
model=np.array([[-w/2,z+h/2],[w/2,z+h/2],[w/2,z-h/2],[-w/2,z-h/2]])
pixels=np.array([[710,478],[847,470],[842,629],[700,636]],dtype=float)
def fit(a,b):
 rows=[];targets=[]
 for (x,y),(u,v) in zip(a,b):
  rows += [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];targets += [u,v]
 q=np.linalg.solve(np.array(rows),np.array(targets));return np.r_[q,1].reshape(3,3)
def project(H,p):
 q=np.c_[p,np.ones(len(p))]@H.T;return q[:,:2]/q[:,2:]
H=fit(model,pixels)
upper_z=3.8+(30.35-3.8-.55)/8/2;upper_h=1.48
upper_model=np.array([[-w/2,upper_z+upper_h/2],[w/2,upper_z+upper_h/2],[w/2,upper_z-upper_h/2],[-w/2,upper_z-upper_h/2]])
upper_pixels=np.array([[720,195],[844,185],[840,334],[715,344]],float)
prediction=project(H,upper_model);errors=np.linalg.norm(prediction-upper_pixels,axis=1)
r={'task':'H4-006','source':str(source.relative_to(R)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'method':'single-opening planar homography diagnostic with independent upper opening; panorama viewport is not a calibrated perspective photo','manual_pick_uncertainty_px':6,'fit_model_xz_m':model.tolist(),'fit_source_pixels':pixels.tolist(),'independent_model_xz_m':upper_model.tolist(),'independent_source_pixels':upper_pixels.tolist(),'independent_prediction_pixels':prediction.tolist(),'independent_errors_px':errors.tolist(),'model_upper_centre_prior_m':upper_z,'ground_centre_prior_m':z,'result':'candidate_correspondence_not_validated' if errors.max()>12 else 'candidate_correspondence_only','limits':['Four points exactly fit by construction; not evidence of camera correctness','Small control baseline makes extrapolation unstable','Panorama warp, frame/reveal pick ambiguity and unknown window sizes remain confounds','Do not infer which metric parameter is wrong or change balcony height from this alone','Balcony corners excluded because they project from wall plane'],'next':'Obtain wider coplanar controls including identifiable right window and use correct panorama projection before production promotion'}
(out/'diagnostic.json').write_text(json.dumps(r,indent=2),encoding='utf-8');print(r['result'],'independent errors px',errors.tolist())
