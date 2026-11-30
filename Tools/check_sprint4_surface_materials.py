from pathlib import Path
import bpy,hashlib,json
R=Path(__file__).resolve().parents[1];OUT=R/'Evidence/Sprint4SurfaceMaterials20261116'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=R/'ArtSource/Blender/Studies/House4Entry5RearDetailedCandidateV3.blend'
dst=R/'ArtSource/Blender/Studies/House4Entry5RearSurfaceStudyV4.blend'
def geometry():
 h=hashlib.sha256()
 for o in sorted((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:o.name):
  h.update(o.name.encode());h.update(str(tuple(o.matrix_world)).encode())
  for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
  for p in o.data.polygons:h.update(str(tuple(p.vertices)).encode())
 return h.hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(src));before=geometry()
bpy.ops.wm.open_mainfile(filepath=str(dst));assert geometry()==before
changes=[]
for name,depth in [('Rear06 blue-grey parapet',.00035),('Rear06 concrete slab',.0008)]:
 m=bpy.data.materials[name];bump=next(n for n in m.node_tree.nodes if n.type=='BUMP')
 assert abs(bump.inputs['Distance'].default_value-depth)<1e-8
 assert m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].is_linked
 changes.append({'material':name,'bump_depth_m':depth,'status':'artistic_model_prior_not_measured'})
protected={'ArtSource/Blender/Studies/House4Entry5RearDetailedCandidateV3.blend':'ab59dd7ce9e0c6cc462b2ddb6c34b0acf0ab8d5ff6738107cdb96466c2696132','ArtSource/Blender/Studies/House4EntryScreenCorrectedV14.blend':'f68fd8c26daad518771ed8167d12da3fdf1592670562b841f8445e56fb288003','ArtSource/Blender/District/Berezhkovskaya800.blend':'29413d4539773c3dd38997b74affc959e65f4f755ca700c74f951ac332d395a4'}
for p,h in protected.items():assert sha(R/p)==h,p
report=dict(task='H4-003A',target=str(dst.relative_to(R)),target_sha256=sha(dst),geometry_sha256=before,geometry_unchanged_after_reopen=True,changes=changes,protected=protected,visual_review='Actual before/after viewed; restrained, small visible variation; not source-calibrated material acceptance',windows='deferred_open_by_user; geometry unchanged and not accepted',initial_qa_error='Stale Scene reference after reopen; corrected; separate fresh-process check passed',human_acceptance='pending',unity='not_changed')
import sys
sys.path.insert(0,str(R/'Tools'));import render_provenance as prov
manifests=[]
for name,source in [('before',src),('after',dst)]:
 render=OUT/(name+'.png');m=dict(version='Sprint4-surface-study-V4-'+name,camera_mode='fixed-comparison',source=str(source.relative_to(R)),source_sha256=sha(source),render=str(render.relative_to(R)),render_sha256=sha(render));assert prov.verify(m)['status']=='current';manifests.append(m)
(OUT/'render-manifests.json').write_text(json.dumps(manifests,indent=2),encoding='utf-8')
(OUT/'receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('SURFACE_FRESH_REOPEN_PASS')
