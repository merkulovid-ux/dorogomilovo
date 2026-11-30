from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];OUT=R/'Evidence/Sprint4BalconyHeight20261116';r=json.loads((OUT/'receipt.json').read_text(encoding='utf-8'));v6=json.loads((OUT/'v7-receipt.json').read_text(encoding='utf-8'));r['target']=v6['target'];r['target_sha256']=v6['target_sha256'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def unchanged():
 h=hashlib.sha256()
 for o in sorted((o for o in bpy.context.scene.objects if o.type=='MESH' and not o.name.startswith(('BAL','Upper cropped balcony parapet'))),key=lambda o:o.name):
  h.update(o.name.encode());h.update(str(tuple(o.matrix_world)).encode())
  for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
  for p in o.data.polygons:h.update(str(tuple(p.vertices)).encode())
 return h.hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(R/r['source']));before=unchanged()
bpy.ops.wm.open_mainfile(filepath=str(R/r['target']));assert unchanged()==before
for item in r['records']:
 o=next(o for o in bpy.context.scene.objects if o.name.startswith(f"BAL-{item['balcony']:02} ") and 'front glazing' in o.name)
 top=max((o.matrix_world@Vector(p)).z for p in o.bound_box);assert abs(top-(item['soffit_m']-.025))<1e-4
for i in [2,3]:assert not any(o.name.startswith(f'BAL-{i:02} ') and 'front glazing' in o.name for o in bpy.context.scene.objects)
topglass=bpy.data.objects['BAL-07 source12 upper front glazing'];assert abs(max((topglass.matrix_world@Vector(p)).z for p in topglass.bound_box)-30.245)<1e-4
cap=bpy.data.objects['BAL roof canopy — user confirmed presence; dimensions prior'];assert abs(cap.dimensions.z-.16)<1e-5
assert sha(R/r['source'])==r['source_sha256'];assert sha(R/r['target'])==r['target_sha256']
import sys;sys.path.insert(0,str(R/'Tools'));import render_provenance as prov
man=[]
for name in ['upper-cover-v7']:
 p=OUT/(name+'.png');m=dict(version='Sprint4-balcony-height-V7',camera_mode=name,source=r['target'],source_sha256=r['target_sha256'],render=str(p.relative_to(R)),render_sha256=sha(p));assert prov.verify(m)['status']=='current';man.append(m)
(OUT/'v7-render-manifests.json').write_text(json.dumps(man,indent=2),encoding='utf-8');(OUT/'v7-qa.json').write_text(json.dumps(dict(status='pass',fresh_reopen=True,non_balcony_meshes_unchanged=True,enclosed_balconies_reach_soffit_frame_allowance=True,open_balconies_preserved=True,upper_canopy_present=True,source_likeness='pending_actual_view_and_user',metric_accuracy='not_proven'),indent=2),encoding='utf-8');print('BALCONY_FRESH_QA_PASS')
