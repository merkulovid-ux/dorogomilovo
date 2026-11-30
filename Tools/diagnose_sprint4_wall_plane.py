"""Plane-only diagnostic with controls/checkpoints; not a camera or survey."""
from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'Tools/.venv-reconstruction/Lib/site-packages'))
import numpy as np
from PIL import Image,ImageDraw
OUT=R/'Evidence/Sprint4WallPlane20261117';OUT.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
model=R/'ArtSource/Blender/Studies/House4Entry5RearSprint4CandidateV8.blend';before=sha(model)
def apply(H,points):
 points=np.asarray(points);p=np.c_[points,np.ones(len(points))]@H.T
 return p[:,:2]/p[:,2:]
def normalize(points):
 points=np.asarray(points);mean=points.mean(axis=0);scale=np.sqrt(2)/np.mean(np.linalg.norm(points-mean,axis=1))
 T=np.array([[scale,0,-scale*mean[0]],[0,scale,-scale*mean[1]],[0,0,1.]])
 return apply(T,points),T
def fit(world,pixels):
 w,Tw=normalize(world);p,Tp=normalize(pixels);a=[]
 for (x,z),(u,v) in zip(w,p):
  a.extend([[-x,-z,-1,0,0,0,u*x,u*z,u],[0,0,0,-x,-z,-1,v*x,v*z,v]])
 _,sv,V=np.linalg.svd(np.asarray(a));H=np.linalg.inv(Tp)@V[-1].reshape(3,3)@Tw
 return H/H[2,2]
# Independent synthetic regression, unrelated to the building.
synthetic=np.array([[x,z] for x in [0.,3.] for z in [0.,2.,4.,6.]])
truth=np.array([[20.,2.,100.],[1.,-12.,300.],[.01,.003,1.]])
control=[0,2,3,4,6,7];checks=[1,5]
Hs=fit(synthetic[control],apply(truth,synthetic)[control]);synthetic_error=float(np.max(np.abs(apply(Hs,synthetic[checks])-apply(truth,synthetic)[checks])));assert synthetic_error<1e-7
r=json.loads((R/'Evidence/Sprint4RearSection20261116/access-correction-receipt.json').read_text(encoding='utf-8'))
obs={'A':[[258,470],[255,387],[252,314],[250,244],[249,178],[247,122],[244,67]],'B':[[360,441],[349,367],[341,297],[332,232],[325,170],[318,113],[311,64]]};rows=[]
for col in ['A','B']:
 for i,p in enumerate(obs[col],1):
  c=next(c for c in r['opening_cells'] if c['id']==f'{col}-visibleband{i:02}');rows.append(dict(id=c['id'],model_xz_prior=[c['x'],c['z']],source_px=p,role='control' if i in [1,4,7] else 'check_not_used_in_this_fit'))
world=np.array([x['model_xz_prior'] for x in rows]);pixels=np.array([x['source_px'] for x in rows]);mask=np.array([x['role']=='control' for x in rows]);H=fit(world[mask],pixels[mask]);projected=apply(H,world);delta=projected-pixels;err=np.linalg.norm(delta,axis=1)
for row,q,e in zip(rows,projected,err):row.update(projected_px=q.tolist(),error_px=float(e))
source=R/'References/Facade/SourceReview20261112/rear-gallery-06.webp';im=Image.open(source).convert('RGB');w,h=im.size;canvas=Image.new('RGB',(w,h+125),'white');canvas.paste(im,(0,0));d=ImageDraw.Draw(canvas)
for row in rows:
 x,y=row['source_px'];u,v=row['projected_px'];color='orange' if row['role']=='control' else '#22bbff';d.ellipse((x-4,y-4,x+4,y+4),outline=color,width=2);d.line((x,y,u,v),fill='#ff0055',width=1);d.line((u-3,v,u+3,v),fill='#ff0055',width=2);d.line((u,v-3,u,v+3),fill='#ff0055',width=2)
legend=['Wall-plane diagnostic ONLY; no geometry changes','Orange:6 fit controls / Blue:8 checks / Red:model projection','Manual centre uncertainty:4px; same photo, not independent view',f'Check max:{max(err[~mask]):.2f}px / Control max:{max(err[mask]):.2f}px','Model metric scale and camera still NOT validated']
for i,line in enumerate(legend):d.text((8,h+8+i*21),line,fill='black')
canvas.save(OUT/'source06-wall-plane-overlay.png')
result=dict(task='H4-003A',method='normalized_DLT_wall_plane_only',source=str(source.relative_to(R)),source_sha256=sha(source),model=str(model.relative_to(R)),model_sha256=before,H_model_prior_xz_to_source_px=H.tolist(),observations=rows,control_count=int(mask.sum()),check_count=int((~mask).sum()),control_max_error_px=float(max(err[mask])),check_max_error_px=float(max(err[~mask])),check_coordinate_rmse_px=float(np.sqrt(np.mean(delta[~mask]**2))),manual_uncertainty_px=4,synthetic_regression_max_error_px=synthetic_error,gate='diagnostic_not_full_camera_DoD',all_points_within_manual_uncertainty=bool(max(err)<=4),geometry_unchanged=sha(model)==before,limits=['Two wall-plane columns only; no balcony-plane fitting','Checkpoints unused in THIS homography, but all points existed in prior camera experiment; not blind independent validation','Approximate manually located source centres; no metric scale or calibrated intrinsics','Second same-section photo registration and deferred access geometry remain open'])
assert result['geometry_unchanged'];(OUT/'diagnostic.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:result[k] for k in ['method','control_count','check_count','control_max_error_px','check_max_error_px','all_points_within_manual_uncertainty','synthetic_regression_max_error_px','geometry_unchanged']}))
