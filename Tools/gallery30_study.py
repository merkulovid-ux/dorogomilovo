"""F0009 independent two-level study, local coordinates only. No district placement."""
import bpy,bmesh,math,hashlib,json
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
out=Path.cwd()/'Evidence/Sprint30/GalleryNative'
sc['source']='094208 F0009 18s. Approximate dimensions. Not registered.'
def material(n,c):
 m=bpy.data.materials.new(n)
 m.diffuse_color=(*c,1)
 return m
mats=[material(n,c) for n,c in [('Brick',(.58,.46,.32)),('Iron',(.04,.035,.032)),('Frame',(.8,.81,.76)),('Glass',(.115,.19,.24)),('Reveal',(.21,.17,.13)),('Mortar',(.36,.31,.25)),('Brown',(.18,.09,.055))]]
def start():
 global verts,faces,slots
 verts,faces,slots=[],[],[]
def finish(name):
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(verts,[],faces)
 for m in mats:mesh.materials.append(m)
 mesh.polygons.foreach_set("material_index",slots)
 obj=bpy.data.objects.new(name,mesh)
 sc.collection.objects.link(obj)
def box(x,y,z,w,d,h,m=1):
 assert min(w,d,h)>0
 k=len(verts)
 for c in (-.5,.5):
  for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]:
   verts.append((x+a*w,y+b*d,z+c*h))
 for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
  faces.append(tuple(k+i for i in face))
  slots.append(m)
start()
box(0,.41,3,20,.24,10,5)
holes=[]
for level in range(2):
 z=3.25*level
 for j,(x,w) in enumerate([(-8,1.08),(-4.8,1.08),(-1.6,1.68),(4.8,1.07),(8,1.07)]):
  holes.append((x,w,z+.045,z+2.25,3 if j==2 else 2,6 if j==0 and not level else 2))
 holes.append((1.6,1.68,z-1.42,z+.26,3,6))
holes.append((1.6,1.68,5.91,6.45,3,2))
holes.append((1.6,.65,7,7.88,1,6))
# Continuous brick courses cut around the reveals
for i in range(125):
 z=-2+i*.08
 for j in range(78):
  a=-10.26+.26*j+.13*(i%2)
  b=min(10,a+.26)
  a=max(-10,a)
  for x,w,l,h,_,_ in holes:
   if z+.08>l and z<h and a<x+w/2 and b>x-w/2:
    if a<x-w/2:b=x-w/2
    elif b>x+w/2:a=x+w/2
    else:b=a
  if b-a>.01:box((a+b)/2,.145,z+.04,b-a-.007,.295,.073,0)
finish('Envelope')
for idx,(x,w,l,h,n,m) in enumerate(holes):
 start()
 mid=(l+h)/2
 box(x,.227,mid,w+.01,.09,h-l+.02,4)
 box(x,.172,mid,w-.05,.024,h-l-.05,3)
 for j in range(n+1):box(x+(j/n-.5)*(w-.065),.124,mid,.065,.09,h-l,m)
 for t in (l+.032,h-.032):box(x,.124,t,w,.09,.064,m)
 if idx in [0,4,9,10]:box(x-w*.25,.117,h-.45,w*.5,.089,.045,m)
 if idx in [5,11,12]:
  for j in range(10):box(x-.765+j*.17,.023,mid,.018,.025,h-l)
  for j in range(4):box(x,.023,l+(j+.5)*(h-l)/4,w,.025,.018)
  box(x,0,l-.012,w+.08,.28,.04,2)
 finish(('Tall' if idx%6<5 and idx<12 else 'Stair')+' %02d'%idx)
for k,z in enumerate([0,3.25]):
 start()
 for i in range(13):
  x=-8.72+i*1.45
  box(x,-.45,z-.102,.075,.94,.13)
  box(x,-.03,z-.17,.13,.06,.36)
 for i in range(14):box(-.02,-.04-.061*i,z-.025,17.4,.032,.05)
 for h in (.04,1.02):box(-.02,-.88,z+h,17.46,.049,.048)
 for i in range(146):box(-8.72+.12*i,-.88,z+.53,.019,.023,.98)
 for x in [-8.72,8.68]:
  for h in (.04,1.02):box(x,-.44,z+h,.046,.88,.046)
  for i in range(7):box(x,-.06-.12*i,z+.53,.02,.02,.98)
 finish('Walkway '+str(k))
start()
for x in [-9.74,-9.17]:box(x,-.29,3,.042,.055,10)
for j in range(33):box(-9.455,-.29,-1.9+.3*j,.57,.033,.036)
for z in [0,3.25,6.5]:
 for x in [-9.74,-9.17]:box(x,-.145,z,.06,.3,.055)
finish('Ladder')
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'
sc.display.shading.color_type='MATERIAL'
sc.display.shading.show_cavity=True
sc.display.shading.show_shadows=False
sc.display.render_aa='8'
cam=bpy.data.objects.new('Study',bpy.data.cameras.new('Study'))
sc.collection.objects.link(cam)
sc.camera=cam
sc.render.resolution_x=1440
sc.render.resolution_y=740
sc.render.resolution_percentage=100
def aim(eye,lens):
 cam.location=eye
 cam.rotation_euler=(Vector((0,0,3))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens
aim((0,-26,3),44)
dest=out/'F0009Study.blend'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest))
sc=bpy.context.scene
cam=sc.camera
assert sum(o.name.startswith('Tall ') for o in sc.objects)==10
for name,pos,lens in [('front',(0,-26,3),44),('angle',(-11,-18,-5),34)]:
 aim(pos,lens)
 sc.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
print('SUCCESS',hashlib.sha256(dest.read_bytes()).hexdigest())
