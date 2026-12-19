"""Neutral exterior lighting test. Does not export or overwrite the master."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P
sc=bpy.context.scene
out=Path('Evidence/Sprint30/Native').resolve()
shop=sc.objects['H4010E :: River Storefront Gallery, Frieze & Baxter']
for idx,rough,metal in [(0,.52,.45),(1,.245,.74),(2,.13,.55)]:
 node=next(n for n in shop.data.materials[idx].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 node.inputs['Roughness'].default_value=rough
 node.inputs['Metallic'].default_value=metal
assert Path(bpy.data.filepath).name=='District30.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'District30Store.blend'),compress=True,copy=True)
for o in sc.objects:
 if o.type=='LIGHT':o.hide_render=True
 if o.type=='MESH' and any(t in o.name.lower() for t in ('garage','a07','ref066d')):print("OBJECT",o.name,len(o.data.vertices))
sc.world=bpy.data.worlds.new("QA overcast")
sc.world.color=(1.05,1.23,1.55)
for x in (85,114):
 fill=bpy.data.lights.new('Diffuse yard','AREA')
 fill.energy=610;fill.shape='RECTANGLE';fill.size=14;fill.size_y=5
 ob=bpy.data.objects.new(fill.name,fill);sc.collection.objects.link(ob)
 ob.location=P(x,-20,3.8)
 ob.rotation_euler=(P(x,-15,1.8)-ob.location).to_track_quat('-Z','Y').to_euler()
 ob.visible_glossy=False
sc.render.engine='CYCLES'
sc.cycles.samples=6
sc.cycles.max_bounces=3
sc.cycles.use_denoising=True
sc.render.resolution_percentage=65
sc.render.threads_mode='FIXED'
sc.render.threads=4
sc.render.use_persistent_data=True
for i in range(4):
 l=bpy.data.lights.new('Softbox','AREA')
 l.energy=3;l.shape='RECTANGLE';l.size=.93;l.size_y=.18
 ob=bpy.data.objects.new(l.name,l);sc.collection.objects.link(ob)
 ob.location=P(85.9+1.6*i,-15.35,2.96)
 ob.rotation_euler=(P(86+1.6*i,-15.62,3.3)-ob.location).to_track_quat('-Z','Y').to_euler()
for k in ('soffit','pipe','portal','corner','sideB','sideC'):
 if k.startswith('side'):
  sc.camera=sc.objects['S30 soffit']
  sc.camera.location=P(92 if k=='sideB' else 91,-17.2,1.63)
 else:sc.camera=sc.objects['S30 '+k]
 sc.render.filepath=str(out/('final_'+k+'.png'))
 bpy.ops.render.render(write_still=True)
