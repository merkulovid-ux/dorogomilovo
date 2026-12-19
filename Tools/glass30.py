import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P
sc=bpy.context.scene
out=Path(bpy.data.filepath).parent
assert Path(bpy.data.filepath).name=='District30Hardware.blend'
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.max_bounces=3
sc.cycles.use_denoising=True;sc.render.resolution_percentage=60
sc.render.threads_mode='FIXED';sc.render.threads=4;sc.render.use_persistent_data=True
for o in sc.objects:
 if o.type=='LIGHT':o.hide_render=True
sc.world=bpy.data.worlds.new('Glass neutral')
views=json.loads(Path('Evidence/Sprint30/Gallery2/views.json').read_text())['views']
cam=sc.camera
for period,sky,energy in [('day',(1.1,1.22,1.51),2.1),('dusk',(.14,.16,.29),.14)]:
 sc.world.use_nodes=True
 bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
 bg.inputs['Color'].default_value=(*sky,1)
 bg.inputs['Strength'].default_value=1.1 if period=='day' else .7
 print('WORLD',period,tuple(bg.inputs['Color'].default_value),bg.inputs['Strength'].default_value)
 sun=bpy.data.lights.new('Contrast','SUN');sun.energy=energy;sun.angle=.18
 o=bpy.data.objects.new('Contrast',sun);sc.collection.objects.link(o)
 o.rotation_euler=Vector((.45,.55,-.8)).to_track_quat('-Z','Y').to_euler()
 for k in ('G','F_face','H'):
  v=next(v for v in views if v['name']==k)
  cam.location=v['eye'];cam.data.angle_y=math.radians(v['fov'])
  cam.rotation_euler=(Vector(v['aim'])-cam.location).to_track_quat('-Z','Y').to_euler()
  sc.render.filepath=str(out/('lit_'+period+'_'+k+'.png'));bpy.ops.render.render(write_still=True)
 o.hide_render=True
