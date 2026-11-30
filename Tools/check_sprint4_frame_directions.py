from pathlib import Path
import sys,json,hashlib,math
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'Tools/.venv-reconstruction/Lib/site-packages'))
import numpy as np
from PIL import Image,ImageDraw
from frame_directions import angle,endpoint_interval,vp_direction,fit_vp
OUT=R/'Evidence/Sprint4FrameDirections20261117';OUT.mkdir(exist_ok=True);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=R/'References/Facade/SourceReview20261112/source06-frame-edge-observations.json';d=json.loads(p.read_text(encoding='utf-8'));rows=d['observations'];source=R/d['source'];im=Image.open(source).convert('RGB');w,h=im.size
old=json.loads((R/'Evidence/Sprint4WallPlane20261117/diagnostic.json').read_text(encoding='utf-8'));assert (R/old['source']).resolve()==source.resolve() and old['source_sha256']==sha(source),'Stale or different wall source';H=np.array(old['H_model_prior_xz_to_source_px']);modelvp=H[:,0]/np.linalg.norm(H[:,0]);heads=[r for r in rows if r['edge']=='head' and not r['partly_occluded']];observedvp,sv=fit_vp([(r['a_px'],r['b_px']) for r in heads],[w/2,h/2],w)
canvas=Image.new('RGB',(w,h+160),'white');canvas.paste(im);draw=ImageDraw.Draw(canvas)
for r in rows:
 a=np.array(r['a_px'],float);b=np.array(r['b_px'],float);mid=(a+b)/2;lo,hi=endpoint_interval(a,b,r['endpoint_coordinate_radius_px']);pred=vp_direction(modelvp,mid);fitpred=vp_direction(observedvp,mid)
 r.update(observed_angle_deg=angle(a,b),assumed_endpoint_interval_deg=[lo,hi],equal_height_model_direction_deg=pred,equal_height_direction_within_assumed_endpoint_interval=bool(lo<=pred<=hi),head_fit_direction_deg=fitpred,head_fit_direction_within_assumed_endpoint_interval=bool(lo<=fitpred<=hi))
 draw.line([tuple(a),tuple(b)],fill='#00ddff' if r['edge']=='sill' else '#00ee44',width=2)
 # Red segment is the horizontal direction implied by the unverified equal-height model.
 theta=math.radians(pred);v=np.array([math.cos(theta),math.sin(theta)])*15
 draw.line([tuple(mid-v),tuple(mid+v)],fill='#ff0055',width=2)
clear=[r for r in rows if not r['partly_occluded']];checks=[r for r in clear if r['edge']=='sill'];rejected=sum(not r['equal_height_direction_within_assumed_endpoint_interval'] for r in clear);checkpass=sum(r['head_fit_direction_within_assumed_endpoint_interval'] for r in checks)
legend=['Independent local frame directions: diagnostic, not metric','Green:5 heads used for image VP / Blue:sills not fitted','Red:direction implied by equal-height A/B model grid',f'Equal-height direction outside assumed endpoint bounds:{rejected}/{len(clear)}',f'Head-VP check sills within assumed bounds:{checkpass}/{len(checks)}','Endpoint radius2px; B3sill3px and partly occluded, excluded','No exact height offset/stairwell identity inferred']
for i,t in enumerate(legend):draw.text((8,h+8+21*i),t,fill='black')
canvas.save(OUT/'source06-frame-directions.png')
# Native crops with endpoints: actual source pixels enlarged only for inspection.
board=Image.new('RGB',(600,5*230),'white');bd=ImageDraw.Draw(board)
for j,win in enumerate(['A1','A2','A3','B2','B3']):
 rr=[r for r in rows if r['window_ordinal']==win];pts=np.array([r[k] for r in rr for k in ['a_px','b_px']]);x0,y0=np.floor(pts.min(axis=0)-7).astype(int);x1,y1=np.ceil(pts.max(axis=0)+7).astype(int);crop=im.crop((x0,y0,x1,y1));factor=min(270/crop.width,200/crop.height);crop=crop.resize((round(crop.width*factor),round(crop.height*factor)));board.paste(crop,((270-crop.width)//2,j*230+20));bd.text((5,j*230+3),win+' source06 enlarged, not new detail',fill='black')
 for k,r in enumerate(rr):bd.text((280,j*230+35+k*65),r['id']+f" angle:{r['observed_angle_deg']:.1f}deg",fill='black');bd.text((280,j*230+53+k*65),f"prior grid:{r['equal_height_model_direction_deg']:.1f}deg",fill='black')
board.save(OUT/'frame-crop-contact.png')
model=R/old['model'];assert sha(model)==old['model_sha256']
report=dict(task='H4-003A',source=d['source'],source_sha256=sha(source),raw_observations=str(p.relative_to(R)),raw_observations_sha256=sha(p),model_sha256=sha(model),model_unchanged=True,observations=rows,equal_height_model_horizontal_vp=modelvp.tolist(),image_horizontal_vp_from_heads=observedvp.tolist(),head_line_singular_values=sv,clear_edges=len(clear),equal_height_directions_outside_endpoint_bounds=rejected,nonfit_clear_sills_checked=len(checks),nonfit_sills_within_endpoint_bounds=checkpass,full_camera_DoD='not_passed',conclusion='Current equal-height-grid image direction is inconsistent with independently read local frame edges under stated endpoint assumptions. No exact physical offset inferred.',limits=['Short blurred edges and shadow/frame boundary ambiguity; endpoint radii are assumed sensitivity bounds, not confidence intervals','Head/sill checks share the same windows and are correlated, not independent scenes','Frame installation and wall horizontality remain assumptions','Observed VP is an image-direction candidate, not a calibrated camera or measured focal length','B3sill occluded/blurred and not included in clear-edge comparisons'])
(OUT/'direction-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:report[k] for k in ['clear_edges','equal_height_directions_outside_endpoint_bounds','nonfit_clear_sills_checked','nonfit_sills_within_endpoint_bounds','model_unchanged','full_camera_DoD']}))
