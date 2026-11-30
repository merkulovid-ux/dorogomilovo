"""Cross-photo wall registration; preserve raw observations and model bytes."""
from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'Tools/.venv-reconstruction/Lib/site-packages'))
import numpy as np,cv2
from PIL import Image,ImageDraw
from projective_controls import fit,project,local_jacobian
OUT=R/'Evidence/Sprint4TwoView20261117';OUT.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=R/'References/Facade/SourceReview20261112/rear-gallery-06.webp';b=R/'References/Sprint4SourceIntake20261116/gallery12.webp';model=R/'ArtSource/Blender/Studies/House4Entry5RearSprint4CandidateV8.blend';modelsha=sha(model)
old=json.loads((R/'Evidence/Sprint4WallPlane20261117/diagnostic.json').read_text(encoding='utf-8'));new=json.loads((R/'References/Facade/SourceReview20261112/source12-wall-observations.json').read_text(encoding='utf-8'));byid={r['id']:r for r in old['observations']};rows=[]
for row in new['observations']:
 r=dict(row);r['source06_px']=byid[r['id']]['source_px'];r['model_xz_prior']=byid[r['id']]['model_xz_prior'];rows.append(r)
pa=np.array([r['source06_px'] for r in rows],float);pb=np.array([r['source12_px'] for r in rows],float);world=np.array([r['model_xz_prior'] for r in rows]);mask=np.array([r['role']=='control' for r in rows]);assert not any(r['occluded'] and r['role']=='control' for r in rows)
H=fit(pa[mask],pb[mask]);q=project(H,pa);e=np.linalg.norm(q-pb,axis=1);Hm=fit(world[mask],pb[mask]);qm=project(Hm,world);em=np.linalg.norm(qm-pb,axis=1)
for i,row in enumerate(rows):
 manual=float(np.linalg.norm(local_jacobian(H,pa[i]),2)*4+row['manual_radius_px'])
 row.update(projected06_to12_px=q[i].tolist(),residual_px=float(e[i]),assumed_point_radius_only_px=manual,model_plane_prediction_px=qm[i].tolist(),model_plane_residual_px=float(em[i]))
# Automated feature diagnostic is separately reported, never substituted for control evidence.
ia=cv2.imread(str(a));ib=cv2.imread(str(b));sift=cv2.SIFT_create(nfeatures=5000);maska=np.zeros(ia.shape[:2],np.uint8);cv2.fillPoly(maska,[np.array([[212,0],[455,28],[458,480],[218,520]])],255)
ka,da=sift.detectAndCompute(ia,maska);kb,db=sift.detectAndCompute(ib,None);matches=cv2.BFMatcher().knnMatch(da,db,k=2);good=[m for m,n in matches if m.distance<.68*n.distance];auto=dict(method='SIFT_Lowe_ratio',ratio=.68,minimum_matches_required=8,keypoints06=len(ka),keypoints12=len(kb),matches=len(good),status='insufficient_matches' if len(good)<8 else 'requires_independent_review')
image=Image.open(b).convert('RGB');w,h=image.size;canvas=Image.new('RGB',(w,h+190),'white');canvas.paste(image);d=ImageDraw.Draw(canvas)
for row in rows:
 x,y=row['source12_px'];u,v=row['projected06_to12_px'];color='orange' if row['role']=='control' else '#00bbff';radius=row['manual_radius_px'];d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=color,width=1);d.line((x,y,u,v),fill='#ff0055',width=1);d.line((u-3,v,u+3,v),fill='#ff0055',width=2);d.line((u,v-3,u,v+3),fill='#ff0055',width=2)
legend=['Photo12 wall registration ONLY: not a calibrated 3D camera','Orange:6 controls / Blue:8 checks / Red:photo06 projected to12',f'Raw check max:{max(e[~mask]):.2f}px / Control max:{max(e[mask]):.2f}px','B1 foliage-occluded: NOT fitted; bottom residuals retained','Photo06 manual radius4px + Photo12 radius3px (B1:5px)',f'SIFT: {len(good)} candidate matches; min8, automatic fit NOT accepted','Manual radii are assumptions, not statistical confidence','Model V8, deferred windows, Unity unchanged']
for i,text in enumerate(legend):d.text((8,h+8+22*i),text,fill='black')
canvas.save(OUT/'source12-wall-registration.png')
warped=cv2.warpPerspective(ia,H,(ib.shape[1],ib.shape[0]));wm=cv2.warpPerspective(maska,H,(ib.shape[1],ib.shape[0]));blend=ib.copy();valid=wm>250;blend[valid]=(.5*ib[valid]+.5*warped[valid]).astype(np.uint8);cv2.imwrite(str(OUT/'wall-only-blend.png'),blend)
report=dict(task='H4-003A',sources=[dict(path=str(p.relative_to(R)),sha256=sha(p)) for p in [a,b]],source_identity=new['same_section_status'],identity_markers=new['identity_markers'],H_photo06_wall_to_photo12=H.tolist(),H_model_prior_wall_to_photo12=Hm.tolist(),observations=rows,control_count=int(mask.sum()),check_count=int((~mask).sum()),controls_max_error_px=float(max(e[mask])),checks_max_error_px=float(max(e[~mask])),checks_coordinate_rmse_px=float(np.sqrt(np.mean((q[~mask]-pb[~mask])**2))),checks_nonbottom_max_error_px=float(max(r['residual_px'] for r in rows if r['role']!='control' and not r['id'].endswith('01'))),model_plane_check_max_error_px=float(max(em[~mask])),automatic_feature_matching=auto,model=str(model.relative_to(R)),model_sha256=modelsha,geometry_unchanged=sha(model)==modelsha,full_camera_DoD='not_passed',human_acceptance='pending',limits=['Wall plane only: protruding balcony/ladder planes excluded','Independent manual source12 reading; samephoto06points existed in earlier experiments, not fully blind validation','B1 partly foliage-occluded and bottom A1/B1 errors retained','Radius propagation holds Hfixed and excludes fit-control uncertainty; not a physical confidence bound','Homography does not establish focal length, baseline, camera pose, surveyed dimensions or global placement','Source12 entrance number not read; correspondence supported by combined fixed landmarks'])
assert report['geometry_unchanged'];(OUT/'registration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:report[k] for k in ['control_count','check_count','controls_max_error_px','checks_max_error_px','checks_nonbottom_max_error_px','model_plane_check_max_error_px','geometry_unchanged','full_camera_DoD']}));print(auto)
