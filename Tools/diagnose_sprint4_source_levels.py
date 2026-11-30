"""Source-only level and protruding-parapet diagnostics; no model editing."""
from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'Tools/.venv-reconstruction/Lib/site-packages'))
import numpy as np
from PIL import Image,ImageDraw
from projective_controls import fit,project,local_jacobian

def read(path):return json.loads((R/path).read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256((R/path).read_bytes()).hexdigest()
def save(path,data):(R/path).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
frames=read('Evidence/Sprint4FrameDirections20261117/direction-check.json')
wall=read('Evidence/Sprint4WallPlane20261117/diagnostic.json')
assert frames['source_sha256']==wall['source_sha256']==sha(wall['source'])
byid={x['id']:x for x in wall['observations']}
vp=np.array(frames['image_horizontal_vp_from_heads']);im=Image.open(R/wall['source']).convert('RGB')
canvas=Image.new('RGB',(im.width,im.height+135),'white');canvas.paste(im);draw=ImageDraw.Draw(canvas);levels=[]
for i in [1,2,3]:
 a=np.array(byid[f'A-visibleband{i:02}']['source_px'],float);b=np.array(byid[f'B-visibleband{i:02}']['source_px'],float)
 line=np.cross([*a,1],vp);assert abs(line[1])>1e-9
 y=-(line[0]*b[0]+line[2])/line[1];q=np.array([b[0],y]);gap=float(b[1]-y)
 draw.line([tuple(a),tuple(q)],fill='#00ee55',width=2);draw.line([tuple(q),tuple(b)],fill='#ff0055',width=2)
 for point in [a,b]:
  x0,y0=point;draw.ellipse((x0-3,y0-3,x0+3,y0+3),outline='yellow',width=2)
 draw.text((b[0]+5,(b[1]+y)/2),f'{gap:.0f}px',fill='#ff0055')
 levels.append({'A':f'A-visibleband{i:02}','B':f'B-visibleband{i:02}','A_px':a.tolist(),'B_px':b.tolist(),'horizontal_candidate_at_B_x_px':q.tolist(),'image_vertical_gap_B_minus_candidate_px':gap,'B1_occluded':i==1})
for i,line in enumerate(['Image-only level guide from observed frame directions','Green:horizontal candidate through A centre; yellow:A/B centres','Red:image vertical gap; NOT metres or physical height offset','B1 partly foliage-occluded; centre and VP uncertainty retained','Only lower measured area shown; no roof extrapolation','This is a diagnostic proposal, not corrected model geometry']):draw.text((7,im.height+7+20*i),line,fill='black')
canvas.save(R/'Evidence/Sprint4FrameDirections20261117/source06-level-guide.png')
save('Evidence/Sprint4FrameDirections20261117/level-guide.json',{'task':'H4-003A','status':'diagnostic_not_metric','source':wall['source'],'source_sha256':sha(wall['source']),'direction_source':'Evidence/Sprint4FrameDirections20261117/direction-check.json','levels':levels,'limits':['Direction estimated from same-window heads, not a calibrated camera','Pixel vertical gaps are not distances parallel to the physical wall vertical','VP and centre uncertainty not propagated; no acceptance threshold applied','No exact half-floor offset or stairwell function inferred'],'geometry_changed':False})

rawpath='References/Facade/SourceReview20261112/source-balcony-front-observations.json';raw=read(rawpath)
reg=read('Evidence/Sprint4TwoView20261117/registration.json');Hwall=np.array(reg['H_photo06_wall_to_photo12'])
for src in raw['sources']:assert raw['source_hashes'][src]==sha(src)
assert [x['sha256'] for x in reg['sources']]==[sha(p) for p in raw['sources']]
rows=[]
for panel in raw['panels']:
 for idx,corner in enumerate(raw['corner_order']):
  rows.append({'id':panel['id']+'-'+corner,'panel':panel['id'],'corner':corner,'source06_px':panel['source06_corners_px'][idx],'source12_px':panel['source12_corners_px'][idx],'radius06_px':panel['source06_assumed_radius_px'],'radius12_px':panel['source12_assumed_radius_px'],'role':'control' if corner in panel['fit_corners'] else 'check','weak':corner in panel['weak_corners']})
a=np.array([p['source06_px'] for p in rows]);b=np.array([p['source12_px'] for p in rows]);mask=np.array([p['role']=='control' for p in rows]);H=fit(a[mask],b[mask]);pred=project(H,a);wallpred=project(Hwall,a)
for i,row in enumerate(rows):
 row.update(front_plane_prediction_px=pred[i].tolist(),front_plane_error_px=float(np.linalg.norm(pred[i]-b[i])),wall_plane_prediction_px=wallpred[i].tolist(),wall_plane_error_px=float(np.linalg.norm(wallpred[i]-b[i])),assumed_point_radius_only_px=float(np.linalg.norm(local_jacobian(H,a[i]),2)*row['radius06_px']+row['radius12_px']))
checks=[p for p in rows if p['role']=='check' and not p['weak']]
out=R/'Evidence/Sprint4BalconyPlane20261117';out.mkdir(exist_ok=True)
photo=Image.open(R/raw['sources'][1]).convert('RGB');board=Image.new('RGB',(photo.width,photo.height+150),'white');board.paste(photo);draw=ImageDraw.Draw(board)
for row in rows:
 x,y=row['source12_px'];u,v=row['front_plane_prediction_px'];wx,wy=row['wall_plane_prediction_px'];color='orange' if row['role']=='control' else '#00aaff'
 draw.ellipse((x-3,y-3,x+3,y+3),outline=color,width=1);draw.line((u-2,v,u+2,v),fill='#00ff66',width=2);draw.line((u,v-2,u,v+2),fill='#00ff66',width=2);draw.line((wx-2,wy-2,wx+2,wy+2),fill='#ff0055',width=1)
for i,line in enumerate(['Balcony front candidate: image correspondence ONLY','Orange:6 head corners fitted / Blue:6 lower corners checked','Green:front-plane candidate / Red:existing wall-plane transfer','Brown lower-left weak/occluded; excluded from clear checks','Short upper panels:~6-7px in photo12; assumed radii3-4px','Front faces may differ in depth; common plane NOT established','No camera calibration, measured protrusion or geometry edit']):draw.text((7,photo.height+6+20*i),line,fill='black')
board.save(out/'source12-balcony-front-candidate.png')
report={'task':'H4-003A','status':'coarse_correspondence_not_camera_calibration','raw_observations':rawpath,'raw_sha256':sha(rawpath),'sources':raw['source_hashes'],'H_front_candidate_photo06_to12':H.tolist(),'control_count':int(mask.sum()),'check_count':int((~mask).sum()),'clear_check_count':len(checks),'control_max_px':max(p['front_plane_error_px'] for p in rows if p['role']=='control'),'clear_check_max_px':max(p['front_plane_error_px'] for p in checks),'same_clear_checks_wall_max_px':max(p['wall_plane_error_px'] for p in checks),'observations':rows,'model':wall['model'],'model_sha256':sha(wall['model']),'geometry_unchanged':sha(wall['model'])==wall['model_sha256'],'limits':['Matching corners across heads and sills are correlated same-panel observations','Upper faces only6-7px high in photo12, similar to assumed endpoint error','Common plane and front-versus-side boundary not established independently','Point-radius propagation holds fitted H fixed; not a full uncertainty bound','A lower residual alone does not prove correct depth/parallax or a calibrated 3D pose'],'full_camera_DoD':'not_passed'}
save('Evidence/Sprint4BalconyPlane20261117/registration.json',report)
print(json.dumps({k:report[k] for k in ['control_count','check_count','clear_check_count','control_max_px','clear_check_max_px','same_clear_checks_wall_max_px','geometry_unchanged','full_camera_DoD']}))
print('Level guide pixel gaps:',[round(p['image_vertical_gap_B_minus_candidate_px'],2) for p in levels])
