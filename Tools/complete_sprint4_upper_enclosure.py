"""User-confirmed floor-to-floor enclosure, with source12 upper-stack context."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];OUT=R/'Evidence/Sprint4BalconyHeight20261116';src=R/'ArtSource/Blender/Studies/House4Entry5RearBalconyHeightV5.blend';dst=R/'ArtSource/Blender/Studies/House4Entry5RearBalconyHeightV6.blend';assert not dst.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(src)
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene;col=bpy.data.collections['Uncertainty partial upper band']
def box(name,pos,size,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(bpy.data.materials[mat]);o['source_status']='Source12 context + user floor-to-floor correction; exact frame divisions and dimensions provisional';return o
lo=28.77;hi=30.245;cz=(lo+hi)/2;h=hi-lo;x=-3.35;w=2.75;depth=1.18
white='Rear06 aged white frame';glass='Rear06 exterior glass';blue='Rear06 blue-grey parapet'
box('BAL-07 source12 upper front glazing',(x,-depth+.04,cz),(w-.09,.015,h),glass)
for j in range(5):box('BAL-07 upper front frame',(x-w/2+j*w/4,-depth,cz),(.05,.07,h+.05),white)
for z in [lo,hi]:box('BAL-07 upper horizontal frame',(x,-depth,z),(w,.07,.05),white)
for side in [-1,1]:
 box('BAL-07 upper side glass',(x+side*(w/2-.04),-depth/2,cz),(.015,depth-.1,h),glass)
 box('BAL-07 upper side parapet',(x+side*(w/2-.035),-depth/2,28.3),(.07,depth,.94),blue)
 for y in [-depth+.05,-.05]:box('BAL-07 upper side stile',(x+side*w/2,y,cz),(.05,.06,h+.05),white)
 for z in [lo,hi]:box('BAL-07 upper side header',(x+side*w/2,-depth/2,z),(.05,depth,.05),white)
cam=s.camera;cam.location=(-12,-21,27);cam.rotation_euler=(Vector((-3,0,26))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(OUT/'upper-cover-v6.png');bpy.ops.wm.save_as_mainfile(filepath=str(dst));bpy.ops.render.render(write_still=True);assert sha(src)==before
(OUT/'v6-receipt.json').write_text(json.dumps(dict(task='H4-003A',source=str(src.relative_to(R)),source_sha256=before,target=str(dst.relative_to(R)),target_sha256=sha(dst),upper_glazing_bottom_m=lo,upper_glazing_top_m=hi,canopy_soffit_m=30.27,status='user_confirmed_connection_dimensions_and_divisions_prior',source_reference='References/Sprint4SourceIntake20261116/gallery12.webp',deferred_ladder_access='unchanged',human_acceptance='pending'),indent=2),encoding='utf-8');print('UPPER_ENCLOSURE_SAVED')
