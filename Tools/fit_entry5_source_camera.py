"""Approximate multi-plane source-camera diagnostic; never survey geometry."""
from pathlib import Path
import numpy as np,json,hashlib
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
R=Path(__file__).resolve().parents[1];source=R/'References/Facade/SourceReview20261112/rear-gallery-06.webp';out=R/'Evidence/House4EntryScreen20261113/Camera';out.mkdir(exist_ok=True)
# Manual picks on the actual511x1080 original; corner ambiguity explicitly retained.
labels=['door top left','door top right','door bottom right','door bottom left','screen rear top','screen front top','screen front bottom','screen rear bottom']
pixels=np.array([[215,586],[262,586],[267,691],[215,694],[278,562],[322,566],[341,702],[279,692]],float)
world=np.array([[-.7,-.05,3.07],[.7,-.05,3.07],[.7,-.05,.1459176],[-.7,-.05,.1459176],[1.445,-.125,3.54],[1.445,-1.205,3.54],[1.445,-1.205,.1459176],[1.445,-.125,.1459176]],float)
excluded=[{'label':labels[i],'picked_pixel':pixels[i].tolist(),'reason':'Wall foot occluded by planter; picked corner belongs to planter, not wall'} for i in [6,7]]
labels=labels[:6];pixels=pixels[:6];world=world[:6]
# CV camera convention xright/ydown/zforward; principal point assumed imagecenter.
def project(x):
 q=Rotation.from_rotvec(x[:3]).apply(world)+x[3:6];f=np.exp(x[6]);return q[:,:2]/np.maximum(q[:,2:3],.001)*f+[255.5,540],q[:,2]
def residual(x):
 uv,z=project(x);return np.r_[(uv-pixels).ravel(),np.maximum(.1-z,0)*100]
# Start looking approximately along +Y with imageup world+Z, several distance hypotheses.
base=Rotation.from_matrix([[1,0,0],[0,0,-1],[0,1,0]]).as_rotvec();fits=[]
for distance in [6,10,16]:
 x=np.r_[base,[0,1.7,distance],np.log(700.)];f=least_squares(residual,x,max_nfev=800,bounds=(np.r_[[-np.inf]*6,np.log(150.)],np.r_[[np.inf]*6,np.log(2500.)]));uv,z=project(f.x);err=np.linalg.norm(uv-pixels,axis=1)
 if min(z)>0:fits.append((float(np.sqrt(np.mean(err**2))),f,uv,err))
assert fits;rmse,fit,uv,err=min(fits,key=lambda q:q[0]);record={'task':'H4-005','source':str(source.relative_to(R)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_pixels':[511,1080],'manual_corner_uncertainty_px':4,'excluded_controls':excluded,'labels':labels,'picked_pixels':pixels.tolist(),'world_candidate_points':world.tolist(),'projected_pixels':uv.tolist(),'errors_px':err.tolist(),'rmse_px':rmse,'focal_pixels_candidate':float(np.exp(fit.x[6])),'rotation_vector_cv':fit.x[:3].tolist(),'translation_cv':fit.x[3:6].tolist(),'status':'visible_controls_only_not_calibrated','limitations':['Manual corner picks, image principal point/crop uncalibrated','Candidate door/screen dimensions not measured; screen corner plane assumed','Low fit error does not prove identity, real dimensions, hole count or unique camera','No geometry update from this fit']};(out/'fit-visible-controls.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="511" height="1080" viewBox="0 0 511 1080"><rect width="511" height="1080" fill="#222"/><text x="15" y="35" fill="white">Diagnostic only: picks red, projected cyan</text>']
for i,(p,q) in enumerate(zip(pixels,uv)):
 svg.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="4" fill="red"/><circle cx="{q[0]}" cy="{q[1]}" r="3" fill="cyan"/><text x="{p[0]+6}" y="{p[1]}" fill="white" font-size="9">{i+1}</text>')
svg.append('</svg>');(out/'visible-control-points.svg').write_text(''.join(svg),encoding='utf-8');print('SOURCE_CAMERA_DIAGNOSTIC',round(rmse,2),'px RMSE; max',round(float(max(err)),2),'px; not calibration')
