import bpy, math
from pathlib import Path
from mathutils import Vector
root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'ArtSource/Blender/House4.blend'))
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.render.resolution_x = 1200
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.world.color = (.24,.28,.32)
bpy.ops.object.light_add(type='AREA', location=(20,-10,32))
light = bpy.context.object; light.data.energy = 14000; light.data.shape = 'DISK'; light.data.size = 24
light.rotation_euler = (Vector((0,0,12))-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(41,-37,19))
camera = bpy.context.object
camera.rotation_euler = (Vector((0,0,12))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type = 'ORTHO'; camera.data.ortho_scale = 43
scene.camera = camera
scene.view_settings.view_transform = 'AgX'
scene.render.filepath = str(root/'Evidence/house4-blender.png')
bpy.ops.render.render(write_still=True)
