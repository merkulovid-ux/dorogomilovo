"""Blender-only evening shopfront study. No Unity export or interior geometry."""
import bpy,sys,math,json,hashlib
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P,AXIS_ALONG_TUPLE as S,AXIS_OUT_TUPLE as D
src=Path(bpy.data.filepath)
assert hashlib.sha256(src.read_bytes()).hexdigest()==json.loads((src.parent/'sha.json').read_text())[src.name]
out=src.parents[1]/'EveningC';out.mkdir(exist_ok=True)
sc=bpy.context.scene
shop=sc.objects['H4010E :: River Storefront Gallery, Frieze & Baxter']
old=shop.data.materials[2]
assert old.name=='H4010E :: Storefront Glass'
mat=old.copy();mat.name='S30 north shop · dusk';shop.data.materials[2]=mat
nt=mat.node_tree
bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
assert not bs.inputs['Emission Strength'].is_linked and bs.inputs['Emission Strength'].default_value==0
def node(k,x,y):
 n=nt.nodes.new('ShaderNode'+k);n.location=(x,y);return n
def put(i,a):
 if isinstance(a,bpy.types.NodeSocket):nt.links.new(a,i)
 else:i.default_value=a
def calc(op,a,b,x,y):
 n=node('Math',x,y);n.operation=op;put(n.inputs[0],a);put(n.inputs[1],b);return n.outputs[0]
g=node('NewGeometry',-2950,0)
def dot(a,b,y):
 n=node('VectorMath',-2650,y);n.operation='DOT_PRODUCT';put(n.inputs[0],g.outputs[a]);put(n.inputs[1],b);return n.outputs['Value']
s=calc('SUBTRACT',dot('Position',S,760),Vector(S).dot(P(0,0,0)),-2390,760)
z=dot('Position',(0,0,1),-520)
facing=calc('LESS_THAN',dot('Normal',D,-900),-.96,-2350,-900)
mask=calc('MULTIPLY',facing,calc('GREATER_THAN',s,85.10,-2110,840),-1850,820)
# Offset light pools behind the plane in projected coordinates. Cap grazing angles.
angle=calc('DIVIDE',dot('Incoming',S,290),calc('MAXIMUM',dot('Incoming',tuple(-v for v in D),0),.32,-2380,0),-2120,270)
offset=calc('MULTIPLY',angle,.48,-1910,300)
u=calc('SUBTRACT',s,offset,-1700,350)
phase=calc('MULTIPLY',u,math.tau/4.5,-1500,350)
stripe=calc('COSINE',phase,0,-1310,350)
pool=calc('POWER',calc('ADD',calc('MULTIPLY',stripe,.5,-1130,350),.5,-950,350),3,-770,350)
strength=calc('ADD',calc('MULTIPLY',pool,.36,-580,350),.12,-400,350)
height=calc('MINIMUM',calc('MULTIPLY',z,.44,-1750,-450),1,-1550,-450)
grad=calc('ADD',calc('MULTIPLY',height,.66,-1340,-450),.34,-1130,-450)
lower=calc('LESS_THAN',z,2.7,-1130,-680)
transom=calc('ADD',calc('MULTIPLY',lower,.89,-900,-680),.11,-700,-680)
scale=calc('MULTIPLY',grad,transom,-510,-540)
level=calc('MULTIPLY',strength,scale,-200,-90)
switch=node('Value',-400,-780);switch.name='Dusk';switch.label='Dusk 1 / Day 0';switch.outputs[0].default_value=1
value=calc('MULTIPLY',calc('MULTIPLY',level,mask,20,-90),switch.outputs[0],230,-100)
bs.location=(500,200)
next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location=(880,200)
put(bs.inputs['Emission Color'],(1,.91,.77,1));put(bs.inputs['Emission Strength'],value)
# Grazing views retain more of the actual street reflection.
facing_view=calc('ABSOLUTE',dot('Incoming',D,-1170),0,-2220,-1190)
weight=calc('ADD',calc('MULTIPLY',facing_view,.78,-1960,-1160),.22,-1690,-1160)
band=calc('SINE',calc('MULTIPLY',u,1.05,-1440,-1080),0,-1220,-1080)
division=calc('GREATER_THAN',band,.965,-1030,-1080)
layer=calc('ADD',calc('MULTIPLY',division,.72,-840,-1080),.64,-620,-1080)
base=calc('ADD',calc('MULTIPLY',calc('GREATER_THAN',z,.55,-1270,-1310),.65,-1000,-1310),.35,-790,-1310)
q=calc('MULTIPLY',layer,base,-340,-1170)
put(bs.inputs['Emission Strength'],calc('MULTIPLY',value,calc('MULTIPLY',q,weight,-120,-1060),250,-460))
ret=sc.objects['REF066HReturn']
side=ret.data.materials[0].copy();ret.data.materials[0]=side
sn=next(n for n in side.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
sn.inputs['Emission Color'].default_value=(1,.91,.77,1)
sn.inputs['Emission Strength'].default_value=.074
sn.inputs['Roughness'].default_value=.13
sn.inputs['Metallic'].default_value=.38
sc['ShopDusk']=1.0
sc.id_properties_ui('ShopDusk').update(min=0.0,max=1.0,description='North storefront, 0 day / 1 dusk')
def drive(target,attr,factor):
 d=target.driver_add(attr).driver;d.type='SCRIPTED'
 v=d.variables.new();v.name='level';v.type='SINGLE_PROP'
 t=v.targets[0];t.id_type='SCENE';t.id=sc;t.data_path='["ShopDusk"]'
 d.expression='level*'+str(factor)
drive(switch.outputs[0],'default_value',1.0)
drive(sn.inputs['Emission Strength'],'default_value',.074)
def enable(v):
 sc['ShopDusk']=float(v);sc.update_tag();bpy.context.view_layer.update()
 assert abs(switch.outputs[0].default_value-v)<.0001
 assert abs(sn.inputs['Emission Strength'].default_value-.074*v)<.0001
 assert all(abs(l.energy-1.7*v)<.001 for l in lamps)
lamps=[]
for i in range(6):
 l=bpy.data.lights.new('Window bounce','AREA');l.shape='RECTANGLE';l.size=1.1;l.size_y=.2;l.energy=1.7
 l.color=(1,.91,.79)
 ob=bpy.data.objects.new(l.name,l);sc.collection.objects.link(ob)
 ob.location=P(106.5+1.5*i,-15.35,2.96)
 ob.rotation_euler=(P(106.6+1.5*i,-15.62,3.3)-ob.location).to_track_quat('-Z','Y').to_euler()
 drive(l,'energy',1.7);lamps.append(l)
enable(0);enable(1)
dest=out/'District30Evening.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
# QA rig is temporary.
sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
sc.render.resolution_percentage=65;sc.render.threads_mode='FIXED';sc.render.threads=4;sc.render.use_persistent_data=True
for o in sc.objects:
 if o.type=='LIGHT' and o.data not in lamps:o.hide_render=True
sc.world=bpy.data.worlds.new('Dusk QA');sc.world.use_nodes=True
bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs['Color'].default_value=(.14,.16,.29,1);bg.inputs['Strength'].default_value=.7
sun=bpy.data.lights.new('Contrast','SUN');sun.energy=.14;sun.angle=.18
o=bpy.data.objects.new('Contrast',sun);sc.collection.objects.link(o)
o.rotation_euler=Vector((.45,.55,-.8)).to_track_quat('-Z','Y').to_euler()
cam=sc.camera
def view(k,eye,aim,fov,enabled):
 cam.location=P(*eye);cam.data.angle_y=math.radians(fov)
 cam.rotation_euler=(P(*aim)-cam.location).to_track_quat('-Z','Y').to_euler()
 enable(enabled)
 sc.render.filepath=str(out/(k+'.png'));bpy.ops.render.render(write_still=True)
for k,val in [('before',0),('after',1),('control',0)]:
 view(k,(119.8,-19.73,1.61),(115.38,-14.73,1.72),48,val)
for i in range(3):view('walk'+str(i),(115-i,-17.35,1.63),(110-i,-14.78,2.1),54,1)
view('ref13',(117.3,-17.25,1.58),(112.7,-14.78,2.4),56,1)
view('side',(120.41,-12.86,1.65),(116.21,-13.78,1.7),54,1)
view('portal',(87,-20,1.63),(83.5,-15,1.7),44,1)
print('SUCCESS',hashlib.sha256(dest.read_bytes()).hexdigest())
