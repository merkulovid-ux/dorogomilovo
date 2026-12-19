"""Reopen the saved district, check native seats and render all entrances."""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P,world_to_sdz as W
src=Path(bpy.data.filepath)
out=src.parent
r=json.loads((out/'report.json').read_text())
assert hashlib.sha256(src.read_bytes()).hexdigest()==r['sha']
sc=bpy.context.scene
assert 'ShopDusk' in sc
visible=[o for o in sc.objects if not o.hide_render]
arms=sc.objects['S30 Curved rails E1-E5']
assert len(arms.data.vertices)==2000
park=next(o for o in visible if o.name.startswith('YARD033 :: DogPark Sand'))
pts=[W(park.matrix_world@park.data.vertices[i].co) for i in r['indices']]
seat=[p for p in pts if p[1]>27.67]
a,b,h=[max(t)-min(t) for t in zip(*seat)]
print('seat dimensions',a,b,h,flush=True)
assert a<.6 and b>1.5 and min(p[1] for p in pts)<27.67
snow=next(o for o in visible if o.name.startswith('Season_Winter_Snow :: SEASON003 :: Roof, Canopy, Bench'))
cap=[W(snow.matrix_world@snow.data.vertices[i].co) for i in r['snow']]
assert all(-6.84<s<-6.42 and abs(d-28.67)<.88 for s,d,z in cap)
assert abs(min(z for s,d,z in cap)-.46)<.001
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'
sc.display.shading.color_type='MATERIAL'
sc.display.shading.show_cavity=True
sc.display.shading.cavity_type='BOTH'
sc.display.render_aa='8'
sc.render.resolution_x=800
sc.render.resolution_y=480
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
cam=sc.camera
def view(name,pos,aim,lens):
 cam.data.type='PERSP'
 cam.data.lens=lens
 cam.location=P(*pos)
 cam.rotation_euler=(P(*aim)-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
for real,key in enumerate(['E06','E02','E04','E03','V41','E01'],1):
 s,d,_=r['centers'][key]
 assert len(sc.objects['S30 Coping '+key].data.vertices)==80
 assert len([o for o in visible if o.name.startswith((key+' :: Cylinder.',key+' :: Bark.'))])==(0 if real==6 else 14)
 if real!=6:
  assert len(sc.objects['S30 Feet '+key].data.vertices)==432
  for i in (0,1):
   assert any(abs(W(arms.matrix_world@v.co)[0]-s-(-.65 if i==0 else .65))<.03 for v in arms.data.vertices)
 view('E'+str(real),(s-1.6,3.55,1.56),(s-.15,.66,.68),35)
view('park',(-10,22,4),(-6.66,29,.45),33)
view('top',(-6.7,27.9,14),(-6.66,28.67,0),38)
print('SUCCESS')
