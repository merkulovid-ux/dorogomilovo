"""Refresh OSM context in a district copy. Keep the handmade foreground separate."""
from pathlib import Path
import bpy,json,hashlib,time,sys
from mathutils import Vector
root=Path.cwd()
src=Path(bpy.data.filepath)
sc=bpy.context.scene
out=root/'Evidence/Sprint30/Context'
out.mkdir(exist_ok=True)
cache=root/'Evidence/DistrictFast'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
r=read(out/'ledger.json')
assert sha(src)==r['sha']
layer=bpy.data.collections['S30 | OSM context']
objs=list(layer.objects)
assert len({o['osm'] for o in objs})==len(objs)==108
assert all(o.visible_get() and not o.hide_render for o in objs)
assert not set(r['excluded']).intersection(o['osm'] for o in objs)
assert {o.get('osm_id') for o in sc.objects if o.get('osm_id') and not o.hide_render}==set(r['protected'])
assert not any(o.visible_get() for o in sc.objects if o.get('osm_id') and o.hide_render)
assert 'Trial E6 Corner' in sc.objects and 'S30 Park lamp' in sc.objects
sc.camera=bpy.data.objects.new('Context review',bpy.data.cameras.new('Context review'))
sc.collection.objects.link(sc.camera)
cam=sc.camera
cam.data.clip_end=3200
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.color_type='MATERIAL'
sc.display.shading.show_cavity=True
sc.display.shading.show_shadows=False
sc.display.render_aa='8'
sc.render.resolution_x=1440
sc.render.resolution_y=900
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.view_settings.exposure=1.35
sc.render.use_border=sc.render.use_compositing=sc.render.use_sequencer=False
def view(k,eye,look,scale):
 cam.data.type='ORTHO'
 cam.data.ortho_scale=scale
 cam.location=eye
 cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(out/(k+'.png'))
 bpy.ops.render.render(write_still=True)
layer.hide_render=True
view('off',(-400,270,420),(-36,8,7),415)
layer.hide_render=False
view('on',(-400,270,420),(-36,8,7),415)
view('district',(480,-850,980),(0,0,10),1010)
view('court',(-395,250,460),(-36,8,7),210)
view('six',(-54,-52,19),(-86,-37,6),68)
print('SUCCESS')