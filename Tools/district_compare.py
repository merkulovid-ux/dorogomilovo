from pathlib import Path
import bpy
from mathutils import Vector
out = Path.cwd()/'Evidence/DistrictFast'
scene = bpy.context.scene
assert Path(bpy.data.filepath).name=='Gallery28.blend'
scene.camera = bpy.data.objects.new('Compare',bpy.data.cameras.new('Compare'))
scene.collection.objects.link(scene.camera)
scene.camera.data.type='ORTHO'
scene.camera.data.clip_end=3000
scene.render.use_border=False
scene.render.image_settings.file_format='PNG'
scene.render.use_compositing=False
scene.render.use_sequencer=False
scene.view_settings.view_transform='AgX'
scene.view_settings.exposure = 1.65
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage = 1400,1024,100
cam = scene.camera
cam.data.ortho_scale = 290
cam.location = (-400,270,420)
cam.rotation_euler = (Vector((-36,8,7))-cam.location).to_track_quat('-Z','Y').to_euler()
# Restore the mapped supporting mesh, never the retired proxy.
import json
shell, = [o for o in scene.objects if o.get('osm_id')=='way/35815253']
assert scene.objects['House 6 - mapped outline with estimated height'].hide_render
assert not scene.objects['ENV003 :: House 6 Economika Facade, Windows & Portico'].hide_render
shell.hide_render = shell.hide_viewport = False
shell.hide_set(False)
assert shell.visible_get()
existing = {o.get('osm_id') for o in scene.objects if not o.hide_render}
assert 'way/35815252' in existing and 'way/35815253' in existing
ledger = json.loads(Path('Evidence/district-report.json').read_bytes())
missing = {b['id'] for b in ledger['buildings']} - existing
# Custom boiler house and connected garage geometry take precedence.
excluded = {'way/1043502499'}
missing -= excluded
with bpy.data.libraries.load(str(out/'DistrictFast.blend'), link=False) as (src,dst):
    dst.objects = sorted(missing)
assert all(dst.objects)
group = bpy.data.collections.new('Fast context only')
scene.collection.children.link(group)
for obj in dst.objects:
    assert obj['osm'] in missing
    group.objects.link(obj)
(out/'context.json').write_text(json.dumps(dict(restored=shell.name, added=sorted(missing),excluded=sorted(excluded)),indent=2),encoding='utf8')
scene.render.filepath = str(out/'combined.png')
bpy.ops.render.render(write_still=True)
cam.data.ortho_scale=62
cam.location=(-54,-52,19)
cam.rotation_euler=(Vector((-86,-37,6))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=str(out/'economika.png')
bpy.ops.render.render(write_still=True)
