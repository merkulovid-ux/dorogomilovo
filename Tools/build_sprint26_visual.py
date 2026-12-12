"""Sprint 26. Run in Blender against the unified district. Never overwrite the source."""
from pathlib import Path
import bpy,bmesh,json,sys,math
from mathutils import Vector
from math import sin,cos,pi
root=Path.cwd()
sys.path.insert(0,str(root/'Tools'))
import courtyard_frame as cf
s27='--s27' in sys.argv
out=root/'Evidence/Sprint27/Visual' if s27 else root/'Evidence/Sprint26/Visual'
out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
assert scene.name=='01 District unified',scene.name
P=cf.sd_to_world
meshes=[]
views=[]
def view(name,eye,aim,fov=46):
    views.append(dict(name=name,eye=list(P(*eye)),aim=list(P(*aim)),fov=fov))
def start(k):
    global bm,tag,colors
    bm=bmesh.new()
    tag=k
    colors=[]
def color(c):
    if c not in colors:colors.append(c)
    return colors.index(c)
def solid(rows,c):
    verts=[[bm.verts.new(p) for p in row] for row in rows]
    n=len(verts[0])
    def face(v):bm.faces.new(v).material_index=color(c)
    face(verts[0][::-1]);face(verts[-1])
    for a,b in zip(verts,verts[1:]):
        for j in range(n):face([a[j-1],a[j],b[j],b[j-1]])
def box(x,y,z,w,d,h,c,T=P,taper=1):
    assert min(w,d,h)>0
    solid([[T(x+a*w*r/2,y+b*d*r/2,z+i*h/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for i,r in ((-1,1),(1,taper))],c)
def line(a,b,r,c,T=P,n=8):
    a,b=T(*a),T(*b)
    u=(b-a).normalized()
    v=u.orthogonal().normalized()
    w=u.cross(v)
    solid([[p+r*(v*cos(2*pi*j/n)+w*sin(2*pi*j/n)) for j in range(n)] for p in (a,b)],c)
def chain(points,r,c,T=P):
    for a,b in zip(points,points[1:]):line(a,b,r,c,T)
def finish():
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    m=bpy.data.meshes.new('REF066'+tag)
    bm.to_mesh(m);bm.free()
    o=bpy.data.objects.new(m.name,m);scene.collection.objects.link(o)
    for c in colors:
        mat=bpy.data.materials.get('S26_'+c) or bpy.data.materials.new('S26_'+c)
        mat.diffuse_color=tuple((int(c[j:j+2],16)/255)**2.2 for j in (0,2,4))+(1,)
        mat.roughness=.63
        if mat.node_tree:
            node=next((v for v in mat.node_tree.nodes if v.type=='BSDF_PRINCIPLED'),None)
            if node:node.inputs['Base Color'].default_value=mat.diffuse_color
        m.materials.append(mat)
    meshes.append(o)
    print(tag,len(m.polygons),flush=True)
def prune(prefix,test):
    o=next(o for o in scene.objects if o.name.startswith(prefix) and not o.hide_render)
    b=bmesh.new();b.from_mesh(o.data)
    remaining=set(b.verts);dead=[]
    while remaining:
        group={remaining.pop()};q=list(group)
        while q:
            v=q.pop()
            for e in v.link_edges:
                w=e.other_vert(v)
                if w in remaining:remaining.remove(w);group.add(w);q.append(w)
        coords=list(zip(*[cf.world_to_sdz(o.matrix_world@v.co) for v in group]))
        mid=[(min(v)+max(v))/2 for v in coords]
        size=[max(v)-min(v) for v in coords]
        if test(*mid,*size):dead.extend(group)
    print(prefix,len(dead),'removed',flush=True)
    assert dead
    bmesh.ops.delete(b,geom=dead,context='VERTS')
    b.to_mesh(o.data);b.free();meshes.append(o)
dark='322f30';metal='47494a';white='deddd1';grey='939898';glass='3d5059';wood='593c2c'
# A. The existing booth has its own surveyed rotation. Fit the frames in its local axes.
start('A')
booth=scene.objects['Guard booth placement proxy']
def local(x,y,z):return booth.matrix_world@Vector((x,y,z-booth.location.z))
def road(x,y,z):return local(-y,x,z)
def front(x,y,z):return local(x,-y,z)
for transform,off,width,depth in [(road,-.04,1.02,.625),(front,0,.88,.775)]:
    for side in (-1,1):
        box(off+side*(width/2-.022),depth+.066,1.48,.044,.055,.87,white,transform)
        box(off,depth+.066,1.48+side*.41,width,.055,.05,white,transform)
    for j in range(19):box(off,depth+.055,1.1+j*.042,width-.089,.025,.038,'a1a39d',transform)
box(0,0,.28,1.44,1.74,.35,'53585b',local,.862)
box(-.68,-.46,2.24,.24,.39,.095,metal,local)
box(-.68,-.46,2.187,.205,.35,.018,'e9faff',local)
chain([(.40,.81,.65),(.49,.81,.72),(.49,.81,2.08),(.49,.88,2.19),(.49,.88,2.69)],.027,grey,road)
box(.30,.81,.68,.22,.11,.29,metal,road)
for j in range(2):
    a=road(.49,.88,2.60+.06*j);b=P(-8+j*.23,-.145,3.54+.08*j)
    chain([a.lerp(b,k/14)-Vector((0,0,(.19+.13*j)*sin(k*pi/14))) for k in range(15)],.009,dark,lambda x,y,z:Vector((x,y,z)))
view('A',(-11.0,4.2,1.63),(-8.8,2.76,1.35),65)
view('A_road',(-8.6,8.35,1.66),(-8.8,2.65,1.72),48)
finish()
# B. Keep one gate and existing benches. Move the two front half-wall wings onto the right.
start('B')
# Raised timber fascia joins existing eaves to the underside of the winter cap.
box(-2.93,30.60,2.319,3.317,3.317,.086,'382e29',taper=.986)
prune('YARD033 :: DogPark Sand',lambda x,y,z,w,d,h:28.89<y<28.96 and -4.4<x<-1.4 and w<.06 and h<.06)
for x in (-2.77,-1.77):
    for z in (.43,.88):line((x,29.223,z),(x,29.208,z),.015,metal)
# Protective wire around the young tree on the bench side.
for x in (-8.94,-8.07):
    for y in (31.46,32.36):line((x,y,.04),(x,y,.68),.018,metal)
for z in [.12+.09*i for i in range(7)]:
    chain([(x,y,z) for x,y in ((-8.94,31.46),(-8.07,31.46),(-8.07,32.36),(-8.94,32.36),(-8.94,31.46))],.006,metal)
for i in range(1,10):
    for x in (-8.94,-8.07):line((x,31.46+i*.09,.12),(x,31.46+i*.09,.66),.005,metal)
    for y in (31.46,32.36):line((-8.94+.087*i,y,.12),(-8.94+.087*i,y,.66),.005,metal)
line((-8.5,31.9,.05),(-8.52,31.86,1.48),.035,wood)
for i in (-1,1):line((-8.52,31.86,1.3),(-8.52+i*.23,31.86,1.92),.017,wood)
view('B_bench',(-6.48,26.8,1.6),(-7.09,31.6,.68),39)
prune('YARD031 :: DogPark Square Gazebo',lambda x,y,z,w,d,h:29.20<y<29.34 and w>.35 and h<1 and .18<z<1.1)
for j in range(13):box(-2.87+j*.099,29.266,.60,.096,.073,.79,'c29649')
for z in (.19,1.015):box(-2.28,29.26,z,1.32,.11,.056,wood)
box(-2.935,29.265,1.20,.083,.086,2.1,wood)
box(-2.93,31.80,.74,2.43,.064,.35,wood)
box(2.865,10.61,2.391,.08,1.24,.065,'653e34')
for y in (10.03,11.19):box(2.865,y,2.285,.074,.07,.19,'653e34')
for j in range(5):
    r=.09+.059*j
    chain([(3.445+r*cos(t*pi/20),10.62+r*sin(t*pi/20),.093) for t in range(41)],.006,metal)
for i in range(8):
    for j in range(11):
        x=3.0+.155*i;y=9.91+.14*j
        if math.hypot(x-3.445,y-10.62)>.488:box(x,y,.035,.152,.136,.04,'827e78')
view('B',(-3,24.7,1.64),(-2.93,29.45,1.46),43)
view('B_gate',(6.38,11.52,1.61),(2.86,10.6,1.13),48)
finish()
# C. E6 is the zero of the surveyed S axis. Distances of the two fan grilles are a photo prior.
start('C')
for side,x in enumerate((-5.645,-9.175)):
    sign=-1 if side else 1
    for j in range(1,11):
        t=j*pi/22
        scale=min(1.38/cos(t),1.60/sin(t))
        line((x-.69*sign,.154,1.23),(x+sign*(scale*cos(t)-.69),.154,1.23+scale*sin(t)),.012,grey)
for j in (-1,1):box(4.95+j*.233,.129,2.14,.043,.037,1.39,white)
box(5.41,.13,2.52,.47,.036,.042,white)
line((4.95,.064,1.04),(4.95,.144,1.013),.148,dark,n=32)
for j in range(-4,5):box(4.95,.155,1.013+j*.028,2*math.sqrt(.021-(j*.028)**2),.016,.013,grey)
for j in range(3):chain([(-1.06,.105,3.072),(-1.138,.118,3.028-j*.03),(-1.15-j*.022,.117,2.42),(-1.15-j*.022,.117,.45)],.009,dark)
for j,x in enumerate([-5.645,-9.175,-7.42]):
    for dx in (-.68,.68):box(x+dx,.51,.18,.115,.9,.36,'9b6643')
    for k in range(13 if j!=1 else 1):
        a=x+(.097*(k-6) if j!=1 else 0)
        if j==1:
            solid([[P(x+u,y,z+dz) for u,y,z in [(-.68,.07,.6),(.68,.07,.6),(.68,.96,.35),(-.68,.96,.35)]] for dz in (0,.036)],metal)
        else:line((a,.07,.6),(a,.96,.35),.017,dark)
    for y,z in ((.07,.6),(.96,.35)):box(x,y,z,1.43,.045,.054,dark)
for i in range(-2,3):
    for sign in (-1,1):
        a=max(-.68,-.68-i*.47);b=min(.68,.68-i*.47)
        line((4.95+a,.145,2.14+sign*(a+i*.47)),(4.95+b,.145,2.14+sign*(b+i*.47)),.009,grey)
view('C',(1.36,7.2,1.66),(1.6,.03,1.76),58)
view('C_right',(-7.36,2.38,1.67),(-7.36,.05,1.73),91)
finish()
# D. Retain the connected envelope. Strap the A07 corner without adding a wall.
start('D')
box(30.125,32.667,1.68,.089,.092,1.22,grey)
box(30.125,32.667,.076,.089,.092,.146,grey)
for j in range(16):
    t=j*.179+.12
    if j in (3,7,12):continue
    box(28.8+1.23*cos(t),28.1+1.22*sin(t),.077,.16+.026*(j%3),.14,.12+.022*(j%4),'827970',taper=.68)
view('D',(25.9,35,1.64),(30.25,31,1.35),51)
finish()
# E. Use the existing rotated wall of the boiler house.
start('E')
def wall(x,y,z):return P(x,29.273+(x-33.35)*.378/18.298-y,z)
for i in range(9):
    x=41.94+i*.19
    line((x,.134,.64),(x,.134,2.07),.016,white,wall,12)
    for k in range(19):line((x,.134,.67+.076*k),(x,.134,.678+.076*k),.019,'bfc4be',wall)
for j in range(5):box(42.70,.107,.84+.27*j,1.76,.018,.069,white,wall)
box(39.1,.33,.041,9.3,.52,.042,'403a36',wall)
box(50.775,.26,1.78,1.14,.68,.069,metal,wall)
box(50.775,.574,.89,.018,.025,1.66,dark,wall)
box(50.84,.59,.96,.027,.077,.14,grey,wall)
chain([(50.775+.075*cos(j*pi/12),.29,1.81+.083*sin(j*pi/12)) for j in range(13)],.013,metal,wall)
# Cut-out at the front of the upper bed, separate cushion and dipped lower sling.
for z in (.90,.95):
    chain([(33.78+.285*cos(t*pi/32),28.41+.228*sin(t*pi/32),z) for t in range(6,59)],.031,'556331')
line((33.78,28.41,.851),(33.78,28.41,.909),.217,'d6cdb9',n=24)
if not s27:
    for i in range(10):
        t=(i-4.5)/4.5
        box(33.78,28.41+t*.185,.536+.095*t*t,.46,.045,.02,'73513c')
    box(34.069,28.41,.195,.025,.225,.227,'201c17')
    for i in range(2):box(34.085,28.41+(-1)**i*.14,.192,.041,.046,.255,'48562e')
view('E',(42.43,26.26,1.6),(42.7,29.45,1.18),46)
view('E_cat',(35.66,27.78,1.05),(33.78,28.47,.65),47)
view('E_box',(49.52,25.9,1.61),(50.66,29.5,1.05),45)
finish()
# F. Reference bay terminating against the existing brown balcony at S=33.86.
start('F')
sa,sb=26.60,33.75
prune('H4010D :: Courtyard Upper Galleries',lambda x,y,z,w,d,h:sa<x<sb and w>7 and any(abs(z-deck)<.06 or abs(z-deck-.475)<.03 for deck in (24.50,27.75)))
for z in (24.50,27.75):
    for y in (.02,.61):box(30.175,y,z,7.15,.064,.105,dark)
    box(30.175,.647,z-.048,7.15,.012,.018,grey)
    for i in range(111):box(sa+.022+i*.0645,.31,z+.029,.024,.604,.04,metal)
    for i in range(59):box(sa+.064+i*.121,.623,z+.46,.015,.017,.89,dark)
    for x in (sa+.02,sb-.02):
        for j in range(5):box(x,.086+j*.116,z+.46,.017,.017,.89,dark)
    for i in range(8):box(sa+.04+1.01*i,.31,z-.061,.044,.66,.135,dark)
    for i in range(10):
        x=sa+.055+i*.053
        line((x,.04,z-.205),(x,.55,z-.035),.012,metal)
    for y,dz in ((.04,-.205),(.55,-.035)):box(sa+.29,y,z+dz,.55,.033,.036,dark)
view('F',(24.1,10.6,21.4),(30,.24,26.24),44)
view('F_close',(25.5,3.8,22.94),(27.5,.4,24.76),40)
finish()
# G. Wrap the upper mullion around a wood-framed bay. Preserve the existing glass.
start('G')
for j in range(2):
    for i in range(5):box(34.02+j*2.03+i*.059,0.953,15.18,.052,.009,1.38,'b3b0a7' if i%2 else '959694')
a,b,z=33.86,36.43,13.49
box((a+b)/2,1.059,z+2.42,b-a,.055,.047,wood)
for x in (a,b):
    box(x,.491,z+2.42,.056,1.11,.047,wood)
    for j in range(15):box(x,.048+j*.068,z+.592,.048,.062,.859,wood)
box((a+b)/2,1.086,z+.59,b-a,.025,.845,'555352')
box((a+b)/2,1.09,z+1.026,b-a,.086,.038,grey)
for i in range(9):
    for h in (.24,.95):line((a+.09+i*.298,1.095,z+h),(a+.09+i*.298,1.108,z+h),.013,grey)
box((a+b)/2,.516,z+2.91,2.7,1.22,.045,dark)
box((a+b)/2,1.113,z+2.873,2.7,.035,.063,metal)
# Radiused lip around the roof of the nearest open stack.
prune('H4010D :: Courtyard Balconies',lambda x,y,z,w,d,h:33<x<37 and z>29 and w>2 and d>1)
outline=[(a-.08,-.09),(b+.08,-.09)]
for x,offset in ((b-.06,0),(a+.06,pi/2)):
    for i in range(9):
        t=offset+i*pi/16
        outline.append((x+.14*cos(t),1+.14*sin(t)))
solid([[P(x,y,zv) for x,y in outline] for zv in (29.48,29.553)],dark)
view('G',(31.14,6,14.55),(35.2,.64,15.07),42)
view('G_top',(32.82,5.87,26.4),(35.15,.6,28.04),45)
finish()
# H. Retain the full glass band and existing transom. Bevel wraps around the northern corner.
start('H')
solid([[P(x,y,z) for x,y in ((105,-d),(101.0+15.25+d-14.88,-d),(116.25+d-14.88,-12.68),(116.21,-12.68),(116.21,-14.85),(105,-14.85))] for d,z in ((14.98,.025),(14.89,.23))],dark)
for i in range(11):box(115.95-i*1.5,-15.41,3.273,.014,1.24,.015,metal)
for z in (.25,2.7,3.22):box(116.27,-13.80,z,.069,2.16,.061,dark)
for y in (-13.72,-14.85):box(116.27,y,1.75,.063,.071,3.02,dark)
box(85.15,-15.04,1.72,.15,.13,.24,dark)
for j in range(0 if s27 else 5):
    box(114.9-2.2*j,-15.52,3.271,.86,.29,.012,'94958e')
view('H',(119.8,-19.73,1.61),(115.38,-14.73,1.72),48)
finish()
if s27:
    exec(compile((root/'Tools/sprint27_geometry.py').read_text('utf8'),'sprint27_geometry.py','exec'))
# Independent candidate, export world-space triangles only for preview.
def rgb(m):
    if 'Balcony Cold Glass' in m.name:return [.14,.205,.26]
    if m.node_tree and not m.name.startswith('S26_'):
        bs=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if bs:return list(bs.inputs['Base Color'].default_value[:3])
    return list(m.diffuse_color[:3])
data=[]
for o in meshes:
    m=o.data
    m.calc_loop_triangles()
    chunks={}
    for t in m.loop_triangles:
        chunks.setdefault(t.material_index,[]).extend(t.vertices)
    data.append(dict(name=o.name,xyz=[round(a,6) for v in m.vertices for a in o.matrix_world@v.co],
        parts=[dict(rgb=rgb(m.materials[i]),mat=m.materials[i].name,tri=ix) for i,ix in chunks.items()]))
(out/'preview.json').write_text(json.dumps(dict(meshes=data,views=views)),encoding='utf8')
bpy.ops.wm.save_as_mainfile(filepath=str(out/('District27.blend' if s27 else 'District26.blend')),copy=True,compress=True)
for o in meshes:
    for m in o.data.materials:
        if m:m.diffuse_color=rgb(m)+[1]
for o in scene.objects:
    if o.name.startswith("Season_Summer"):o.hide_render=True
    if o.name.startswith("Season_Winter"):o.hide_render=False
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_cavity=True
scene.render.resolution_x=900
scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new("S26",bpy.data.cameras.new("S26"))
scene.collection.objects.link(cam)
scene.camera=cam
cam.data.sensor_fit='VERTICAL'
for v in views:
    if s27 and '--only' in sys.argv and v['name'][0]!=sys.argv[-1]:continue
    cam.data.angle_y=math.radians(v['fov'])
    cam.location=v['eye']
    cam.rotation_euler=(Vector(v['aim'])-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/('b_'+v['name']+'.png'))
    bpy.ops.render.render(write_still=True)
