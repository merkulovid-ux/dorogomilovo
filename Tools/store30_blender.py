"""Blender native pass on the unified district. No export."""
import bpy,bmesh,sys,math,hashlib,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
import courtyard_frame as cf
P=cf.sd_to_world
src=Path(bpy.data.filepath)
sc=bpy.context.scene
assert src.name=='Gallery28.blend' and sc.name=='01 District unified'
out=Path('Evidence/Sprint30/Native')
out.mkdir(exist_ok=True)
base=sc.objects['REF066H']
assert len(base.data.vertices)==148
# Re-seat existing service box fully on the reveal.
moved=0
for v in base.data.vertices:
 x,y,z=cf.world_to_sdz(base.matrix_world@v.co)
 if abs(x-85.15)<.08 and abs(z-1.72)<.13:
  v.co=base.matrix_world.inverted()@P(x-.58,y-.06,z)
  moved+=1
assert moved==8,moved
base.data.update()
col=bpy.data.collections.new("S30 · 182941 · Storefront")
sc.collection.children.link(col)
# Match viewport swatches to the underlying shader, keep textures intact.
shop=sc.objects['H4010E :: River Storefront Gallery, Frieze & Baxter']
for m in list(shop.data.materials)[:5]:
 node=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 m.diffuse_color=tuple(node.inputs['Base Color'].default_value)
 print('SWATCH',m.name,tuple(m.diffuse_color))
metal=base.data.materials[0]
bm=bmesh.new()
def box(x,y,z,w,d,h):
 for v in bmesh.ops.create_cube(bm,size=1)['verts']:
  a,b,c=v.co
  v.co=P(x+w*a,y+d*b,z+h*c)
for x in (52,83):
 for sign in (-1,1):
  box(x+sign*1.164,-14.87,1.51,.072,.095,2.44)
 box(x,-14.87,2.715,2.4,.095,.07)
for i in range(11,85):box(115.95-i*1.5,-15.41,3.274,.011,1.24,.013)
for h in (.48,2.52):
 box(85.26,-14.921,h,.044,.15,.035)
 box(85.26,-15.004,h,.105,.105,.026)
for z in (1.64,1.80):box(84.57,-15.172,z,.095,.009,.009)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert all(e.is_manifold for e in bm.edges)
mesh=bpy.data.meshes.new("S30 Door frame returns and panel joints")
bm.to_mesh(mesh);bm.free()
obj=bpy.data.objects.new(mesh.name,mesh);col.objects.link(obj)
mesh.materials.append(metal)
bev=obj.modifiers.new('Painted edge','BEVEL');bev.width=.002;bev.segments=2
curve=bpy.data.curves.new('S30 Portal bend','CURVE')
curve.dimensions='3D';curve.bevel_depth=.048;curve.bevel_resolution=4;curve.use_fill_caps=True
curve.resolution_u=16
spl=curve.splines.new('BEZIER')
spl.bezier_points.add(3)
for p,(x,y,z),h in zip(spl.bezier_points,[(85.26,-15.004,.005),(85.26,-15.004,2.86),(85.055,-15.11,3.22),(85.055,-15.11,3.29)],[.12,.15,.15,.02]):
 p.co=P(x,y,z)
 p.handle_left_type=p.handle_right_type='FREE'
 p.handle_left=P(x,y,z-h if z!=3.29 else z-.02)
 p.handle_right=P(x,y,z+(.02 if z==3.22 else h))
pipe=bpy.data.objects.new(curve.name,curve);col.objects.link(pipe);curve.materials.append(metal)
pipe['source']='20261203_182941 F0009 90.5s, trial portal and dimensions'
cams={}
for k,eye,aim,fov in [('portal',(86,-21,1.63),(83,-15,1.8),43),('pipe',(86.25,-17,1.63),(85.16,-15,2.77),35),('soffit',(93,-17.2,1.63),(87,-15,2.71),43),('corner',(119,-18,1.63),(116,-14.9,1.2),45)]:
 cam=bpy.data.objects.new('S30 '+k,bpy.data.cameras.new(k));col.objects.link(cam)
 cam.data.sensor_fit='VERTICAL';cam.data.angle_y=math.radians(fov)
 cam.location=P(*eye);cam.rotation_euler=(P(*aim)-cam.location).to_track_quat('-Z','Y').to_euler()
 cams[k]=cam
sc.camera=cams['portal']
sc.render.filepath='//renders/Store30_'
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.color_type='MATERIAL';sc.display.shading.show_cavity=True
sc.render.resolution_x=800;sc.render.resolution_y=600;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
dest=out/'District30.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),copy=True,compress=True)
for k,cam in cams.items():
 sc.camera=cam;sc.render.filepath=str((out/(k+'.png')).resolve())
 bpy.ops.render.render(write_still=True)
(out/'manifest.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [src,dest,*out.glob('*.png')]},indent=2))
