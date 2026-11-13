"""One neutral overview from actual imported external geometry, not a generated image."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];detail='--detail' in sys.argv;out=R/('Evidence/HiggsfieldDorogomilovo20261113/R9' if detail else 'Evidence/HiggsfieldDorogomilovo20261113/R8')
bpy.ops.wm.open_mainfile(filepath=str(out/'imported-scene.blend'))
s=bpy.context.scene
if s.world is None:s.world=bpy.data.worlds.new('ReviewWorld')
for o in s.objects:
 o.hide_render=o.type!='MESH' or not o.name.startswith(('STUDY_GP09_',) if detail else ('BLDG_','HYP_garages_connected','MAP_mapped_playground'))
 if o.type=='MESH':
  for m in o.data.materials:
   if m and not detail:m.diffuse_color=(.8,.28,.055,1) if o.name.startswith('HYP_') else (.56,.59,.62,1) if o.name.startswith('BLDG_') else (.3,.55,.34,1)
   if m and detail and m.use_nodes:
    bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if bs:m.diffuse_color=bs.inputs['Base Color'].default_value
bpy.ops.object.camera_add(location=(-190,-220,195));c=bpy.context.object;c.rotation_euler=(Vector((-35,0,8))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=205;s.camera=c
if detail:c.location=(8,88,6);c.rotation_euler=(Vector((3,99.6,1.7))-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=8.2
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH';s.display.shading.background_type='WORLD';s.world.color=(.12,.12,.12)
s.render.resolution_x=1200;s.render.resolution_y=900;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=str(out/'overview.png');bpy.ops.wm.save_as_mainfile(filepath=str(out/'review-scene.blend'));bpy.ops.render.render(write_still=True)
