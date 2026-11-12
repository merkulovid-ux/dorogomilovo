"""Read-only re-open, geometry clearance checks and two assembly views."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];source=ROOT/'ArtSource/Blender/Studies/Entry5AssemblyCandidateV3.blend';before=hashlib.sha256(source.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
out=ROOT/'Evidence/Entry5Assembly20261112'
def bounds(o):
 zs=[(o.matrix_world@Vector(c)).z for c in o.bound_box];return min(zs),max(zs)
light=next(o for o in scene.objects if o.name=='Sphere');canopy=next(o for o in scene.objects if o.name=='Concrete');frames=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('Frame white')];screen=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('Light brick')];door=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('Door')];paving=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('Paving')]
checks={'light_above_transom':bounds(light)[0]>max(bounds(o)[1] for o in frames),'light_below_canopy':bounds(light)[1]<=bounds(canopy)[0],'screen_contacts_canopy':max(bounds(o)[1] for o in screen)>=bounds(canopy)[0],'landing_does_not_bury_leaf':max(bounds(o)[1] for o in paving)<=min(bounds(o)[0] for o in door)+.001}
assert all(checks.values()),checks
cam=scene.camera;cam.data.ortho_scale=7.8;scene.render.filepath=str(out/'entry5-assembly-overview.png');bpy.ops.render.render(write_still=True)
cam.location=(0,-8,1.7);cam.rotation_euler=(Vector((0,-.3,1.7))-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(out/'entry5-assembly-front.png');bpy.ops.render.render(write_still=True)
assert hashlib.sha256(source.read_bytes()).hexdigest()==before
(out/'assembly-checks.json').write_text(json.dumps({'task':'H4-005','input_sha256':before,'source_unchanged':True,'checks':checks,'actual_model_bounds_z':{'light':bounds(light),'canopy':bounds(canopy),'transom_top':max(bounds(o)[1] for o in frames),'door_bottom':min(bounds(o)[0] for o in door),'landing_top':max(bounds(o)[1] for o in paving)},'limits':['Clearance checks prove model consistency only','Canopy/screen/stairs model priors, not surveyed geometry','Surrounding wall/aperture and production placement excluded']},indent=2),encoding='utf-8');print('ENTRY_ASSEMBLY_CHECKS_PASS',flush=True)
