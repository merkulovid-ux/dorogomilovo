"""Fresh-file technical gates and preservation; NEVER accepts photo likeness."""
from pathlib import Path
import bpy,bmesh,json,hashlib,math,sys
from mathutils import Vector
R=Path(r'C:/Users/U_M16X2/Documents/Game/DorogomilovoUnity');OUT=R/'Evidence/Sprint4Final20261116'
r=json.loads((OUT/'receipt.json').read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def objects_digest():
 d={}
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  h=hashlib.sha256();h.update(str(tuple(o.matrix_world)).encode())
  for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
  for p in o.data.polygons:h.update(str(tuple(p.vertices)).encode())
  d[o.name]=h.hexdigest()
 return d
bpy.ops.wm.open_mainfile(filepath=str(R/r['source']));old=objects_digest()
bpy.ops.wm.open_mainfile(filepath=str(R/r['target']));s=bpy.context.scene;new=objects_digest()
expected_deleted=set(r['deleted'])|{'Upper cropped balcony slab — partial source'}
assert set(old)-set(new)==expected_deleted
assert new['BAL-06 canopy above highest real bay — source12']==old['Upper cropped balcony slab — partial source']
assert all(old[n]==new[n] for n in old.keys() & new.keys())
added=set(new)-set(old);assert added and all(n.startswith(('BAL-06 light horizontal siding lap','BAL-06 canopy')) for n in added)
root=bpy.data.collections['H4-003A rear field — source06 user-confirmed entrance5']
problems=[];baseline=[];count=0;zero_area=0
for o in s.objects:
 if o.type!='MESH':continue
 count+=1
 assert all(math.isfinite(c) for v in o.data.vertices for c in v.co),o.name
 assert all(math.isfinite(c) for p in o.bound_box for c in o.matrix_world@Vector(p)),o.name
 bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);degenerate=sum(f.calc_area()<1e-12 for f in bm.faces)
 invalid_normals=sum(not all(math.isfinite(c) for c in f.normal) or f.normal.length<.99 for f in bm.faces)
 if bad or degenerate or invalid_normals:
  row=dict(name=o.name,nonmanifold_edges=bad,zero_area_faces=degenerate,invalid_normals=invalid_normals)
  (problems if o.name in root.all_objects else baseline).append(row)
 bm.free();zero_area+=degenerate
assert not problems,problems
def zrange(o):
 pts=[o.matrix_world@Vector(p) for p in o.bound_box];return min(p.z for p in pts),max(p.z for p in pts)
contacts=[]
for i in [1,4,5,6]:
 prefix=f'BAL-{i:02} ';gl=next(o for o in s.objects if o.name.startswith(prefix) and 'front glazing' in o.name)
 slab=next(o for o in s.objects if (o.name.startswith(f'BAL-{i+1:02} ') and o.name.endswith(' slab'))) if i<6 else s.objects['BAL-06 canopy above highest real bay — source12']
 gap=zrange(slab)[0]-zrange(gl)[1];assert abs(gap-.025)<1e-4,(i,gap)
 contacts.append(dict(bay=i,glass_to_soffit_frame_allowance_m=gap))
for i in [2,3]:assert not any(o.name.startswith(f'BAL-{i:02} ') and 'front glazing' in o.name for o in s.objects)
assert not any(o.name.startswith('BAL-07') for o in s.objects)
assert len([o for o in s.objects if o.name.startswith('BAL-06 light horizontal siding lap')])==6
wall=s.objects['Rear06 wall with actual openings'];canopy=s.objects['BAL-06 canopy above highest real bay — source12']
brick_band=zrange(wall)[1]-zrange(canopy)[1];assert brick_band>0
opening_report=json.loads((R/'Evidence/Sprint4RearSection20261116/access-correction-receipt.json').read_text(encoding='utf-8'));blocked=[]
for c in opening_report['opening_cells']:
 hit=wall.ray_cast(Vector((c['x'],-2,c['z'])),Vector((0,1,0)),distance=4)[0]
 if hit:blocked.append(c['id'])
assert not blocked,blocked
for p,h in r['protected'].items():assert sha(R/p)==h,p
assert sha(R/r['target'])==r['target_sha256']
sys.path.insert(0,str(R/'Tools'));import render_provenance as prov
manifests=[]
for v in r['views']:
 p=OUT/(v['name']+'.png');m=dict(version=r['version'],camera_mode=v['name'],camera=v,source=r['target'],source_sha256=r['target_sha256'],render=str(p.relative_to(R)),render_sha256=sha(p));assert prov.verify(m)['status']=='current';manifests.append(m)
(OUT/'render-manifests.json').write_text(json.dumps(manifests,ensure_ascii=False,indent=2),encoding='utf-8')
result=dict(technical_status='pass',source_likeness='not_passed_full_DoD',human_acceptance='pending',mesh_count=count,reconstruction_mesh_problems=problems,preexisting_entry_mesh_findings=baseline,finite_geometry=True,unchanged_surviving_meshes=True,expected_deletions=sorted(expected_deleted),added_objects=sorted(added),protected_hashes_pass=True,contact_checks=contacts,two_open_bays_preserved=True,source_count_six_not_seven=True,brick_above_canopy_model_m=brick_band,brick_band_accuracy='model_prior_not_measurement',aperture_centres_checked=len(opening_report['opening_cells']),blocked_apertures=blocked,render_pairs_current=len(manifests),limits=r['limits'])
(OUT/'qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False),flush=True)
