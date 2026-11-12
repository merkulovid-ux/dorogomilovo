"""Numeric planar proportion candidate from manually identified door-frame controls.
No image resampling and no metric survey claim.
"""
from pathlib import Path
import numpy as np,json,hashlib
ROOT=Path(__file__).resolve().parents[1];source=ROOT/'References/Facade/SourceReview20261112/rear-gallery-07.webp'
# Outer opening corners, approximate manual pixel picks; native640x853.
controls=np.array([[197,118],[440,132],[427,666],[171,668]],dtype=float)
target=np.array([[0,0],[1,0],[1,1],[0,1]],dtype=float)
def fit(c):
 a=[];b=[]
 for (x,y),(u,v) in zip(c,target):a += [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];b += [u,v]
 return np.append(np.linalg.solve(a,b),1).reshape(3,3)
def transform(h,p):
 q=h@np.array([*p,1]);return (q[:2]/q[2]).tolist()
h=fit(controls)
# Independent visible division endpoints, excluded from fitting the four-corner homography.
divisions={'white_transom_bottom':[[192,249],[434,264]],'fixed_header_bottom':[[190,302],[432,311]],'door_leaf_bottom':[[174,662],[420,662]]}
rows={k:[transform(h,p) for p in points] for k,points in divisions.items()}
fractions={k:float(np.mean([p[1] for p in points])) for k,points in rows.items()}
# Sensitivity to approximate corner picking. Not a statistical confidence interval.
rng=np.random.default_rng(5);samples=[]
for i in range(500):
 hc=fit(controls+rng.uniform(-3,3,controls.shape));ys={k:np.mean([transform(hc,p)[1] for p in ps]) for k,ps in divisions.items()};samples.append([ys['white_transom_bottom'],ys['fixed_header_bottom']-ys['white_transom_bottom'],ys['door_leaf_bottom']-ys['fixed_header_bottom']])
s=np.array(samples)
record={'task':'H4-005','source':source.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'native_pixels':[640,853],'entrance_identity':'5, visible plaque and user-supported context','corner_controls_px':controls.tolist(),'corner_picking_uncertainty_px':3,'image_to_normalized_opening_homography':h.tolist(),'division_controls_px':divisions,'normalized_divisions':rows,'relative_height_fractions':{'white_transom':fractions['white_transom_bottom'],'fixed_header':fractions['fixed_header_bottom']-fractions['white_transom_bottom'],'leaf':fractions['door_leaf_bottom']-fractions['fixed_header_bottom']},'corner_sensitivity_ranges':np.stack([s.min(axis=0),s.max(axis=0)]).tolist(),'metric_dimensions':'not_derived','status':'manual_control_candidate_not_independently_validated','limits':['Assumes rectangular coplanar opening; lens distortion uncorrected','No physical height/width or camera pose inferred','Endpoints partly obscured by frames; pixel picks approximate','Holdout divisions assess coplanar alignment, not independent metric ground truth']}
out=ROOT/'References/Facade/entry5-proportions-candidate.json';out.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');print(record['relative_height_fractions']);print(record['corner_sensitivity_ranges'])
