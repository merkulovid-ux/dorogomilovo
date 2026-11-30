"""Source-count correction: SIX real bays, with a canopy above bay06."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(r'C:/Users/U_M16X2/Documents/Game/DorogomilovoUnity')
OUT=R/'Evidence/Sprint4Final20261116';OUT.mkdir(exist_ok=True)
SRC=R/'ArtSource/Blender/Studies/House4Entry5RearBalconyHeightV7.blend'
DST=R/'ArtSource/Blender/Studies/House4Entry5RearSprint4CandidateV8.blend'
assert not DST.exists(), 'Preserve existing version; inspect before rerun'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
protected_paths=[SRC,R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV14.blend',R/'ArtSource/Blender/District/Berezhkovskaya800.blend']
protected={str(p.relative_to(R)):sha(p) for p in protected_paths}
bpy.ops.wm.open_mainfile(filepath=str(SRC));s=bpy.context.scene
deleted=[]
for o in list(s.objects):
 if o.name.startswith(('BAL-07 ', 'BAL roof canopy', 'Upper cropped balcony parapet')):
  deleted.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
cap=bpy.data.objects['Upper cropped balcony slab — partial source']
cap.name='BAL-06 canopy above highest real bay — source12'
cap['source_status']='Source06/12 six-bay count; thin canopy above06 below roof. Flat plane/thickness/projection are editable priors; exact pitch unresolved.'
base=bpy.data.objects.get('BAL-06 light_enclosed blue parapet')
assert base is not None
base.data.materials[0]=bpy.data.materials['Rear06 aged white frame']
col=base.users_collection[0]
for j in range(6):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-3.35,-1.189,24.5+.22+j*.13))
 o=bpy.context.object;o.name='BAL-06 light horizontal siding lap';o.dimensions=(2.75,.018,.10)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(bpy.data.materials['Rear06 aged white frame'])
 o['source_status']='Light horizontal siding observed in source06/12; lap spacing/depth priors'
cam=s.camera
views=[('overview',(21,-35,18),(2,0,15),1000,1400),('balconies',(-10,-13,16),(-3,0,15),1000,1200),('upper',(-12,-21,27),(-3,0,26),1000,1200)]
s.cycles.samples=32
def setcam(v):
 name,pos,look,w,h=v;cam.location=pos;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(OUT/(name+'.png'))
setcam(views[0]);bpy.ops.wm.save_as_mainfile(filepath=str(DST))
for v in views:
 setcam(v);bpy.ops.render.render(write_still=True);print('VIEW_DONE',v[0],flush=True)
for p,h in protected.items():assert sha(R/p)==h
report=dict(task='H4-003A',version='Sprint4-V8-six-bay-source-correction',source=str(SRC.relative_to(R)),source_sha256=protected[str(SRC.relative_to(R))],target=str(DST.relative_to(R)),target_sha256=sha(DST),protected=protected,
 sources=[dict(path=f,sha256=sha(R/f)) for f in ['References/Facade/SourceReview20261112/rear-gallery-06.webp','References/Sprint4SourceIntake20261116/gallery12.webp']],
 source_count=['B1 brown enclosed','B2 open','B3 open','B4 blue enclosed','B5 light siding enclosed','B6 light siding enclosed'],deleted=deleted,canopy=dict(center_height_m=27.75,thickness_m=.16,width_m=2.88,depth_m=1.28,roof_wall_top_m=30.35,presence='observed_source12_above_bay06',dimensions='inherited_model_priors',pitch='not_established_from_perspective'),
 changes=['Removed fabricated seventh and roof-level extra canopy','Kept original bay06 covering slab as canopy, preserving brick above','Corrected bay06 parapet to observed light horizontal siding'],
 unchanged=['Wall height','Six real balcony floor levels and widths','Two open balconies','Deferred ladder-side access/window geometry','Master/V14/Unity'],views=[dict(name=v[0],location=v[1],look_at=v[2],resolution=v[3:]) for v in views],
 limits=['Source12 same-stack visual correspondence; no independent calibrated camera','Canopy pitch/thickness/projection and frame divisions still priors','Deferred ladder-side windows remain unaccepted','Source-count correction does not prove full likeness or metric accuracy'],human_acceptance='pending')
(OUT/'receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('SPRINT4_V8_SAVED',flush=True)
