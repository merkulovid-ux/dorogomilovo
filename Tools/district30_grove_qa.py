"""Refresh OSM context in a district copy. Keep the handmade foreground separate."""
from pathlib import Path
import bpy,json,hashlib,time,sys
from mathutils import Vector
root=Path.cwd()
src=Path(bpy.data.filepath)
sc=bpy.context.scene
out=root/'Evidence/Sprint30/PathsV2'
out.mkdir(exist_ok=True)
cache=root/'Evidence/DistrictFast'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
r=read(out/'ledger.json')
out=out.parent/'Grove'
t=read(out/'trees.json')
assert sha(src)==t['sha'] and t['parent']==r['sha']
col=bpy.data.collections['S30 | OSM trees summer']
assert len(col.objects)==44 and len({o.data for o in col.objects})==3
assert all(o.visible_get() and not o.hide_render and (o.location-Vector(t['accepted'][o['tree_id']])).length<.001 for o in col.objects)
layer=bpy.data.collections['S30 | OSM context']
objs=list(layer.objects)
assert len({o['osm'] for o in objs})==len(objs)==108
assert all(o.visible_get() and not o.hide_render for o in objs)
assert not set(json.loads((out.parent/'Context/ledger.json').read_bytes())['excluded']).intersection(o['osm'] for o in objs)
assert sc.objects['District Paving'].hide_viewport
walk=sc.objects['S30 | Mapped walks']
assert abs(sum(p.area for p in walk.data.polygons)-r['area'])<.1
r=read(out.parent/'Context/ledger.json')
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
def street(k,eye,look):
 cam.data.type='PERSP'
 cam.data.lens=25
 cam.location=eye
 cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(out/(k+'.png'))
 bpy.ops.render.render(write_still=True)
for x,y,target in [(61,42,'ENV003E'),(109,138,'S30 | Mapped walks'),(-20,-95,'S30 | Mapped walks')]:
 hit=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,2)),Vector((0,0,-1)))
 assert hit[0] and hit[4].name.startswith(target)
street('trees',(-331,208,1.65),(-370,190,4))
view('grove',(-355,60,159),(-303,227,0),240)
street('house',(-20,-95,1.7),(18,-30,3))
print('SUCCESS')