"""Correct enclosure-to-soffit connection; leave deferred access openings alone."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];OUT=R/'Evidence/Sprint4BalconyHeight20261116';OUT.mkdir(exist_ok=True)
src=R/'ArtSource/Blender/Studies/House4Entry5RearSurfaceStudyV4.blend';dst=R/'ArtSource/Blender/Studies/House4Entry5RearBalconyHeightV5.blend';assert not dst.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(src)
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
def bounds(o):
 pts=[o.matrix_world@Vector(p) for p in o.bound_box];return min(p.z for p in pts),max(p.z for p in pts)
def stretch(o,lo,hi):
 oldlo,oldhi=bounds(o);o.location.z+=(lo+hi-oldlo-oldhi)/2;o.scale.z*=(hi-lo)/(oldhi-oldlo)
records=[]
for i in [1,4,5,6]:
 prefix=f'BAL-{i:02} ';base=8.25+(i-1)*3.25;soffit=base+3.25-.08
 objs=[o for o in s.objects if o.name.startswith(prefix)]
 glass=next(o for o in objs if 'front glazing' in o.name);lo,oldtop=bounds(glass)
 for o in objs:
  if any(k in o.name for k in ['front glazing','side glass']):stretch(o,lo,soffit-.025)
  elif any(k in o.name for k in ['front frame','side stile']):stretch(o,lo-.035,soffit)
  elif 'front horizontal frame' in o.name and o.location.z>lo+.2:o.location.z=soffit-.025
 bpy.context.view_layer.update()
 records.append(dict(balcony=i,base_m=base,glass_bottom_m=lo,old_top_m=oldtop,new_top_m=bounds(glass)[1],soffit_m=soffit,remaining_frame_gap_m=soffit-bounds(glass)[1]))
# The uppermost source band is cropped: add roof coverage, not invented glazing.
col=bpy.data.collections['Uncertainty partial upper band']
bpy.ops.mesh.primitive_cube_add(size=1,location=(-3.35,-.59,30.35))
cap=bpy.context.object;cap.name='BAL roof canopy — user confirmed presence; dimensions prior';cap.dimensions=(2.95,1.34,.16)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
for c in list(cap.users_collection):c.objects.unlink(cap)
col.objects.link(cap);cap.data.materials.append(bpy.data.materials['Rear06 concrete slab']);cap['source_status']='User confirms canopy; source12 context. Shape/depth/thickness/height are model priors; upper cropped glazing still unresolved.'
cam=s.camera;cam.location=(-10,-13,16);cam.rotation_euler=(Vector((-3,0,15))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=32
s.render.filepath=str(OUT/'balconies.png');bpy.ops.wm.save_as_mainfile(filepath=str(dst));bpy.ops.render.render(write_still=True)
cam.location=(-12,-21,27);cam.rotation_euler=(Vector((-3,0,26))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(OUT/'upper-cover.png');bpy.ops.render.render(write_still=True)
assert sha(src)==before
report=dict(task='H4-003A',source=str(src.relative_to(R)),source_sha256=before,target=str(dst.relative_to(R)),target_sha256=sha(dst),records=records,roof_canopy=dict(width_m=2.95,depth_m=1.34,thickness_m=.16,center_height_m=30.35,status='user_confirmed_presence_dimensions_model_prior'),limits=['Uppermost cropped enclosure still partial; not completed from imagination','Floor pitch3.25m inherited prior, not survey','Deferred access/windows next to ladder unchanged'],human_acceptance='pending')
(OUT/'receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('BALCONY_HEIGHT_SAVED',flush=True)
