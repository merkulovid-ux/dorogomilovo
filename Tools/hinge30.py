"""VIS-011: isolated fixture from actual S30 hinge. Run with factory-startup."""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector
import numpy as np
root=Path('Evidence/Sprint30').resolve()
out=root/'Hinge2';out.mkdir(exist_ok=True)
src=root/'Garage/District30Court.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest()==json.loads((root/'Garage/court.json').read_text())['District30Court.blend']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.max_bounces=2
sc.render.threads_mode='FIXED';sc.render.threads=4
with bpy.data.libraries.load(str(src)) as (lib,dst):
 dst.objects=['S30 Garage end and hinges']
part=dst.objects[0];m=part.data
assert len(m.vertices)==32*32+16,len(m.vertices)
import bmesh
bm=bmesh.new();bm.from_mesh(m)
groups=[];seen=set()
for v in bm.verts:
 if v in seen:continue
 g={v};st=[v]
 while st:
  a=st.pop()
  for e in a.link_edges:
   q=e.other_vert(a)
   if q not in g:g.add(q);st.append(q)
 seen.update(g)
 if all(f.material_index==2 for x in g for f in x.link_faces):groups.append(sorted(x.index for x in g))
def long_axis(plate,center):
 a=max((m.vertices[e.vertices[0]].co-m.vertices[e.vertices[1]].co for e in m.edges if all(i in plate for i in e.vertices)),key=lambda v:v.length)
 assert abs(a.length-.17)<.0001
 a.normalize()
 return a if a.dot(mid(plate)-center)>0 else -a
def mid(g):return sum((m.vertices[i].co for i in g),Vector())/len(g)
pin=next(g for g in groups if len(g)==24)
plate=min((g for g in groups if len(g)==8),key=lambda g:(mid(g)-mid(pin)).length)
center=mid(pin)
assert len(groups)==64 and .07<(mid(plate)-center).length<.074
ids=plate+pin
faces=[[ids.index(i) for i in f.vertices] for f in m.polygons if all(i in ids for i in f.vertices)]
assert len(faces)==20,len(faces)
bm.free()
geo=bpy.data.meshes.new('Original hinge')
geo.from_pydata([m.vertices[i].co-center for i in ids],[],faces);geo.update()
low=bpy.data.objects.new('VIS011 baked hinge',geo);sc.collection.objects.link(low)
mat=m.materials[2].copy();geo.materials.append(mat)
def select(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
# Trim only the end inside the pin. Retain the outer end, material and orientation.
orig=geo.copy()
axis=long_axis(plate,center)
for v in geo.vertices[:8]:
 if v.co.dot(axis)<0:v.co-=axis*v.co.dot(axis)
geo.update()
select(low)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(42),island_margin=.025,scale_to_bounds=True)
bpy.ops.object.mode_set(mode='OBJECT')
hi=low.copy();hi.data=geo.copy();hi.name='VIS011 high bevel';sc.collection.objects.link(hi)
hi.data.materials.clear()
mod=hi.modifiers.new('Rolled edge','BEVEL');mod.width=.003;mod.segments=6;mod.harden_normals=True
select(low);hi.select_set(True)
nodes=mat.node_tree.nodes;links=mat.node_tree.links
imgs={}
for mode in ['NORMAL','AO']:
 img=bpy.data.images.new('Hinge '+mode,256,256,alpha=False)
 img.colorspace_settings.name='Non-Color'
 t=nodes.new('ShaderNodeTexImage');t.image=img;t.location=(-900,200 if mode=='NORMAL' else -140)
 nodes.active=t
 bpy.ops.object.bake(type=mode,use_selected_to_active=True,cage_extrusion=.001,max_ray_distance=.006,margin=4,normal_space='TANGENT')
 img.file_format='PNG';img.filepath_raw=str(out/(mode+'.png'));img.save();img.pack()
 imgs[mode]=t
 print(mode,np.std(np.array(img.pixels[:])[::4]),flush=True)
hi.hide_render=True;hi.hide_set(True)
sc.world=bpy.data.worlds.new('Studio');sc.world.color=(.24,.26,.29)
sc.render.resolution_x=540;sc.render.resolution_y=320;sc.render.resolution_percentage=100
sc.cycles.use_denoising=True
up=Vector((0,0,1))
along=(sum((geo.vertices[i].co for i in range(8)),Vector())/8)
along=axis.copy()
front=Vector((-along.y,along.x,0))
if front.dot(mid(plate)-center)>0:front.negate()
aim=along*.066
def pose(o,v):
 o.location=aim+v;o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Hinge review',bpy.data.cameras.new('Hinge review'));sc.collection.objects.link(cam)
cam.data.clip_start=.005;cam.data.lens=48;sc.camera=cam
pose(cam,front*.49+along*.097+up*.085)
for i,v in enumerate([front*.12-along*.16+up*.2,front*.03+along*.17+up*.06]):
 l=bpy.data.lights.new('Softbox','AREA');l.energy=1.6 if not i else .6;l.size=.14
 ob=bpy.data.objects.new(l.name,l);sc.collection.objects.link(ob);pose(ob,v)
def render(tag):
 sc.render.filepath=str(out/(tag+'.png'));bpy.ops.render.render(write_still=True)
bev=low.modifiers.new('As built','BEVEL');bev.width=.003;bev.segments=2
low.data=orig;render('original');low.data=geo;render('fixed')
pose(cam,-front*.49+along*.097+up*.085)
low.data=orig;render('back_old');low.data=geo;render('back_fixed')
pose(cam,front*.49+along*.097+up*.085)
low.modifiers.remove(bev)
bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
def add(name,x,y):
 n=nodes.new('ShaderNode'+name);n.location=(x,y);return n
normal=add('NormalMap',-560,180);links.new(imgs['NORMAL'].outputs[0],normal.inputs['Color'])
links.new(normal.outputs[0],bs.inputs['Normal'])
mix=add('MixRGB',-480,-110);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.35;mix.inputs[1].default_value=bs.inputs['Base Color'].default_value
links.new(imgs['AO'].outputs[0],mix.inputs[2]);links.new(mix.outputs[0],bs.inputs['Base Color'])
render('baked')
noise=add('TexNoise',-550,-440);noise.inputs['Scale'].default_value=550;noise.inputs['Detail'].default_value=2
tex=add('TexCoord',-840,-470);links.new(tex.outputs['Object'],noise.inputs['Vector'])
bump=add('Bump',-260,-400);bump.inputs['Distance'].default_value=.00012;bump.inputs['Strength'].default_value=.32
links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(normal.outputs[0],bump.inputs['Normal']);links.new(bump.outputs[0],bs.inputs['Normal'])
render('micro')
render('repeat')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'HingeTest.blend'),compress=True)
print('SUCCESS',len(geo.vertices),len(geo.loop_triangles))
