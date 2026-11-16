"""Sprint4 detailed observed rear-field candidate. Source06, never source01.
All metric positions are editable priors in a local frame, not a house survey.
"""
from pathlib import Path
import bpy,bmesh,json,math,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Sprint4RearSection20261116';out.mkdir(exist_ok=True)
source=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV14.blend'
target=R/'ArtSource/Blender/Studies/House4Entry5RearDetailedCandidate.blend';assert not target.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
protected_paths=[source,R/'ArtSource/Blender/District/Berezhkovskaya800.blend'];hashes={str(p.relative_to(R)):sha(p) for p in protected_paths}
bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene
root=bpy.data.collections.new('H4-003A rear field — source06 user-confirmed entrance5');s.collection.children.link(root)
groups={}
for name in ['Facade and openings','Window cells','Balcony stack','Fire ladder','Upper walkways','Source observed equipment','Uncertainty partial upper band']:
    c=bpy.data.collections.new(name);root.children.link(c);groups[name]=c
dimensions={};records=[]
def prior(key,value,unit='m',note='Editable model prior, not surveyed'):
    dimensions[key]=dict(value=value,unit=unit,note=note);return value
def material(name,color,rough=.65,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
brick=material('Rear06 single buff brick palette — lighting uncalibrated',(.48,.385,.25),.83)
n=brick.node_tree.nodes;l=brick.node_tree.links;geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0]);combine=n.new('ShaderNodeCombineXYZ');l.new(sep.outputs['X'],combine.inputs['X']);l.new(sep.outputs['Z'],combine.inputs['Y']);tex=n.new('ShaderNodeTexBrick');tex.inputs['Scale'].default_value=1;tex.inputs['Brick Width'].default_value=prior('brick_length',.25);tex.inputs['Row Height'].default_value=prior('brick_course_height',.075);tex.inputs['Mortar Size'].default_value=prior('mortar_width',.008);tex.inputs['Color1'].default_value=(.48,.385,.25,1);tex.inputs['Color2'].default_value=(.45,.36,.235,1);tex.inputs['Mortar'].default_value=(.29,.275,.23,1);l.new(combine.outputs[0],tex.inputs['Vector']);l.new(tex.outputs['Color'],n.get('Principled BSDF').inputs['Base Color']);bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.002;bump.inputs['Strength'].default_value=.18;l.new(tex.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],n.get('Principled BSDF').inputs['Normal'])
white=material('Rear06 aged white frame',(.68,.70,.67),.48);brown=material('Rear06 brown replacement balcony frame',(.16,.10,.06),.7)
blue=material('Rear06 blue-grey parapet',(.20,.26,.29),.68,.25);steel=material('Rear06 dark painted fire steel',(.065,.075,.065),.63,.5)
slabmat=material('Rear06 concrete slab',(.33,.31,.25),.85);seal=material('Rear06 dark seals and reveal',(.025,.03,.025),.9)
glass=material('Rear06 exterior glass',(.22,.30,.34),.18);glass.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.78
shadow=material('Rear06 occlusion backing no interior',(.025,.032,.03),1);acmat=material('Rear06 equipment warm white',(.55,.56,.51),.8)
gasmat=material('Rear06 gas pipe muted yellow',(.43,.32,.08),.7,.15)
def own(o,group,mat):
    for c in list(o.users_collection):c.objects.unlink(o)
    groups[group].objects.link(o)
    if mat:o.data.materials.append(mat)
    o['source']='REF-023 original06; user16.11 confirms entrance5';o['metric_status']='local model prior, not global registration'
    return o
def box(name,pos,size,mat,group='Window cells'):
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return own(o,group,mat)
def beam(name,a,b,radius,mat,group='Fire ladder',vertices=10):
    a,b=Vector(a),Vector(b);delta=b-a
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=delta.length,location=(a+b)/2);o=bpy.context.object;o.name=name;o.rotation_euler=delta.to_track_quat('Z','Y').to_euler();bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return own(o,group,mat)
def ring(name,center,radius,tube,mat,group,rotation=(math.pi/2,0,0)):
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.mesh.primitive_torus_add(major_segments=20,minor_segments=6,location=center,major_radius=radius,minor_radius=tube,rotation=rotation);return own(bpy.context.object,group,mat)
pitch=prior('residential_pitch',3.25,note='Existing house estimate inherited, not calibrated from06');wall_depth=prior('wall_depth',.40)
z0=prior('upper_wall_start',3.72);top=prior('roof_height',30.35);left=prior('field_left',-5.25);right=prior('field_right',12.5)
frame=prior('frame_member_width',.055);recess=prior('glazing_setback',.14);sillproj=prior('sill_projection',.11)
# Manually selected column families, never j%3 or cyclic random width.
columns=[dict(id='A',x=prior('column_A_x',.65),w=prior('column_A_width',1.42),panes=3),dict(id='B',x=prior('column_B_x',4.63),w=prior('column_B_width',1.85),panes=3),dict(id='C',x=prior('column_C_x',8.38),w=prior('column_C_width',1.38),panes=2)]
openings=[]
for col in columns:
    for k in range(7):
        z=5.6+k*pitch;h=1.58
        if col['id']=='C' and k>=5:h=2.15;z-=.25
        openings.append(dict(id=f'{col["id"]}-visibleband{k+1:02}',x=col['x'],z=z,w=col['w'],h=h,parts=col['panes'],kind='access_door_candidate' if col['id']=='C' and k>=5 else 'window',source_status='partially occluded' if col['id']=='C' and k>=5 else 'observed type, approximate dimensions'))
openings.append(dict(id='A-low-transom',x=.65,z=4.12,w=1.42,h=.43,parts=3,kind='short_glazing',source_status='observed above canopy'))
balcx=prior('balcony_stack_x',-3.35);balw=prior('balcony_width',2.75);bald=prior('balcony_projection',1.18);parapet=prior('balcony_parapet_height',.94)
openings.append(dict(id='balcony-low-barred',x=balcx,z=5.6,w=1.75,h=1.65,parts=3,kind='barred_window',source_status='source06 lower rectangular grille visible'))
variants=['brown_enclosed','open','open','blue_enclosed','light_siding_enclosed','light_enclosed']
for k,variant in enumerate(variants):
    base=8.25+k*pitch
    openings.append(dict(id=f'BAL-{k+1:02}',x=balcx,z=base+1.35,w=2.22,h=2.45,parts=3,kind='balcony_door_window',source_status='lower leaf/handedness occluded; no exact door allocation'))
# Explicit short upper apertures observed near parapet, not another invented floor.
for col in columns[:2]:openings.append(dict(id=col['id']+'-upper-slot',x=col['x'],z=28.64,w=col['w']*.8,h=.34,parts=3,kind='upper_slot',source_status='small upper openings seen; use not numbered apartment floor'))
prior('regular_window_height',1.58);prior('balcony_back_block_height',2.45);prior('upper_slot_height',.34);prior('column_C_candidate_door_height',2.15)
# Wall as a watertight cell complex with actual apertures: no transparent wall overlays.
rects=[(o['x']-o['w']/2,o['x']+o['w']/2,o['z']-o['h']/2,o['z']+o['h']/2) for o in openings]
xs=sorted(set([left,right]+[v for a,b,c,d in rects for v in [max(left,a),min(right,b)]]));zs=sorted(set([z0,top]+[v for a,b,c,d in rects for v in [max(z0,c),min(top,d)]]))
filled={(i,j) for i in range(len(xs)-1) for j in range(len(zs)-1) if not any(a<(xs[i]+xs[i+1])/2<b and c<(zs[j]+zs[j+1])/2<d for a,b,c,d in rects)}
verts=[];faces=[];lookup={}
def face(ps):
    ix=[]
    for p in ps:
        if p not in lookup:lookup[p]=len(verts);verts.append(p)
        ix.append(lookup[p])
    faces.append(ix)
for i,j in filled:
    a,b=xs[i:i+2];c,d=zs[j:j+2]
    face([(a,0,c),(b,0,c),(b,0,d),(a,0,d)]);face([(a,wall_depth,c),(a,wall_depth,d),(b,wall_depth,d),(b,wall_depth,c)])
    if (i-1,j) not in filled:face([(a,0,c),(a,0,d),(a,wall_depth,d),(a,wall_depth,c)])
    if (i+1,j) not in filled:face([(b,0,c),(b,wall_depth,c),(b,wall_depth,d),(b,0,d)])
    if (i,j-1) not in filled:face([(a,0,c),(a,wall_depth,c),(b,wall_depth,c),(b,0,c)])
    if (i,j+1) not in filled:face([(a,0,d),(b,0,d),(b,wall_depth,d),(a,wall_depth,d)])
mesh=bpy.data.meshes.new('Rear06 apertured masonry');mesh.from_pydata(verts,[],faces);mesh.update();wall=bpy.data.objects.new('Rear06 wall with actual openings',mesh);groups['Facade and openings'].objects.link(wall);mesh.materials.append(brick)
box('Rear06 parapet cap',((left+right)/2,.15,top+.035),(right-left,.65,.07),slabmat,'Facade and openings')
def frame_block(o):
    x,z,w,h=o['x'],o['z'],o['w'],o['h'];name=o['id'];y=.055
    box(name+' dark reveal',(x,.21,z),(w-.015,.02,h-.015),shadow)
    box(name+' glazing',(x,recess,z),(w-.08,.018,h-.08),glass)
    for dx in [-w/2+frame/2,w/2-frame/2]:box(name+' jamb',(x+dx,y,z),(frame,.12,h),white)
    for dz in [-h/2+frame/2,h/2-frame/2]:box(name+' head sill',(x,y,z+dz),(w,.12,frame),white)
    for j in range(1,o['parts']):box(name+' mullion',(x-w/2+w*j/o['parts'],y-.008,z),(frame*.7,.10,h-frame),white)
    # Source06 left column has small top-light on one sash; no uniform house-wide pattern.
    if name.startswith('A-') and o['kind']=='window':box(name+' upper sash division',(x-w/3,y-.012,z+h*.21),(w/3,.08,.033),white)
    box(name+' projecting sill',(x,-.04,z-h/2-.025),(w+.10,sillproj*2,.045),slabmat)
    records.append(o)
for o in openings:frame_block(o)
# Fine rectangular bars at the low window, not copied to every window.
for i in range(7):beam('BAL-low vertical grille',(balcx-.8+i*.266,-.10,4.83),(balcx-.8+i*.266,-.10,6.37),.008,steel,'Balcony stack')
for zz in [4.85,6.35]:beam('BAL-low grille rail',(balcx-.83,-.10,zz),(balcx+.83,-.10,zz),.012,steel,'Balcony stack')
for k,variant in enumerate(variants):
    base=8.25+k*pitch;name=f'BAL-{k+1:02} {variant}';group='Balcony stack'
    box(name+' slab',(balcx,-bald/2,base),(balw+.13,bald+.1,.16),slabmat,group)
    box(name+' blue parapet',(balcx,-bald+.045,base+.16+parapet/2),(balw,.09,parapet),blue,group)
    for side in [-1,1]:box(name+' side parapet',(balcx+side*(balw/2-.035),-bald/2,base+.16+parapet/2),(.07,bald,parapet),blue,group)
    beam(name+' top front rail',(balcx-balw/2,-bald-.015,base+parapet+.18),(balcx+balw/2,-bald-.015,base+parapet+.18),.018,steel,group)
    if variant!='open':
        fm=brown if k==0 else white
        glazing_h=1.42;cz=base+parapet+.18+glazing_h/2
        box(name+' front glazing',(balcx,-bald+.04,cz),(balw-.09,.015,glazing_h),glass,group)
        for j in range(5):box(name+' front frame',(balcx-balw/2+j*balw/4,-bald,cz),(.05,.07,glazing_h+.07),fm,group)
        for zz in [cz-glazing_h/2,cz+glazing_h/2]:box(name+' front horizontal frame',(balcx,-bald,zz),(balw,.07,.05),fm,group)
        for side in [-1,1]:
            box(name+' side glass',(balcx+side*(balw/2-.04),-bald/2,cz),(.015,bald-.1,glazing_h),glass,group)
            for yy in [-bald+.05,-.05]:box(name+' side stile',(balcx+side*balw/2,yy,cz),(.05,.06,glazing_h),fm,group)
        if variant=='light_siding_enclosed':
            for j in range(6):box(name+' siding lap',(balcx,-bald-.009,base+.22+j*.13),(balw,.018,.1),white,group)
    else:
        # No invented lower-leaf hardware behind opaque parapet.
        box(name+' back upper transom',(balcx,.0,base+2.12),(2.22,.04,.035),white,group)
# Partial upper balcony edge only; crop does not establish full glazing variant.
box('Upper cropped balcony slab — partial source',(balcx,-bald/2,27.75),(balw+.13,bald+.1,.16),slabmat,'Uncertainty partial upper band')
box('Upper cropped balcony parapet — partial source',(balcx,-bald+.045,28.3),(balw,.09,.94),blue,'Uncertainty partial upper band')
ladx=prior('ladder_x',6.83);lady=prior('ladder_standoff',.42);ladw=prior('ladder_width',.54);rungpitch=prior('ladder_rung_pitch',.29);bottom=prior('ladder_bottom',4.5);ladtop=prior('ladder_top',30.55)
for side in [-1,1]:
    x=ladx+side*ladw/2;beam('Fire ladder continuous rail',(x,-lady,bottom),(x,-lady,ladtop),.018,steel)
    # Two curved handles over the parapet, visible silhouette; dimensions prior.
    points=[]
    for i in range(13):
        t=math.pi*i/12;points.append((x,-lady+.3*(1-math.cos(t)),ladtop+.35*math.sin(t)))
    for a,b in zip(points,points[1:]):beam('Fire ladder roof handhold',a,b,.018,steel)
for i in range(int((ladtop-bottom)/rungpitch)+1):
    z=bottom+i*rungpitch;beam('Fire ladder rung',(ladx-ladw/2,-lady,z),(ladx+ladw/2,-lady,z),.012,steel)
for z in [5.1,8.3,11.6,14.8,18.1,21.3,24.6,27.8,29.9]:
    for side in [-1,1]:
        x=ladx+side*ladw/2;box('Ladder wall anchor plate',(x,-.012,z),(.12,.025,.18),steel,'Fire ladder');beam('Ladder wall standoff bracket',(x,-.04,z+.12),(x,-lady,z),.014,steel)
        for dz in [-.05,.05]:beam('Ladder visible bolt candidate',(x,-.035,z+dz),(x,-.07,z+dz),.014,steel,vertices=6)
walkway_start=ladx-.15;walkway_end=prior('walkway_end_x',12.0);walkdepth=prior('walkway_depth',.73);walkrail=prior('walkway_guard_height',.94)
for z in [24.48,27.73]:
    group='Upper walkways';length=walkway_end-walkway_start;cx=(walkway_end+walkway_start)/2
    for yy in [-.09,-walkdepth]:box('Upper walkway edge beam',(cx,yy,z),(length,.06,.09),steel,group)
    for i in range(int(length/.15)+1):
        x=walkway_start+i*length/int(length/.15);box('Upper walkway open tread',(x,-walkdepth/2,z+.035),(.035,walkdepth,.022),steel,group)
    for i in range(7):
        x=walkway_start+i*length/6;beam('Upper walkway guard post',(x,-walkdepth,z+.06),(x,-walkdepth,z+walkrail),.013,steel,group)
        if i<6:beam('Upper walkway support brace',(x,0,z-.48),(x,-walkdepth,z),.016,steel,group)
    for zz in [z+.5,z+walkrail]:beam('Upper walkway continuous rail',(walkway_start,-walkdepth,zz),(walkway_end,-walkdepth,zz),.015,steel,group)
    box('Access door lower leaf behind landing — uncertain',(8.38,.025,z+.68),(1.1,.06,1.28),blue,'Uncertainty partial upper band')
# Visible equipment locations are selected observations, not a repeated pattern.
prior('ac_box_width',.62);prior('ac_box_height',.43);prior('ac_box_depth',.27)
for x,z in [(-1.9,5.7),(3.0,12.0),(2.9,21.7),(8.9,15.3),(8.9,11.9)]:
    group='Source observed equipment';box('Observed AC housing candidate',(x,-.2,z),(.62,.27,.43),acmat,group)
    ring('AC fan rim',(x-.08,-.345,z),.15,.008,steel,group)
    for a in range(0,180,30):
        t=math.radians(a);beam('AC fan grille',(x-.08-.14*math.cos(t),-.351,z-.14*math.sin(t)),(x-.08+.14*math.cos(t),-.351,z+.14*math.sin(t)),.0035,steel,group,6)
    for dx in [-.22,.22]:beam('AC support bracket',(x+dx,0,z-.29),(x+dx,-.32,z-.29),.014,steel,group)
beam('Confirmed gas line along rear lower band',(left,-.10,3.36),(right,-.10,3.36),prior('gas_pipe_radius',.0225),gasmat,'Source observed equipment')
# Ground-storey wall outside preserved entrance footprint. No indoor rooms.
box('Rear lower wall left',((left-1.9)/2,.22,1.86),(-1.9-left,.44,3.72),brick,'Facade and openings')
box('Rear lower wall right',((right+2.8)/2,.22,1.86),(right-2.8,.44,3.72),brick,'Facade and openings')
bpy.context.view_layer.update()
bad=[]
for o in root.all_objects:
    if o.type!='MESH':continue
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));count=sum(not e.is_manifold for e in bm.edges)
    if count:bad.append((o.name,count))
    bm.to_mesh(o.data);bm.free()
assert not bad,bad
s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background')
if bg:bg.inputs['Color'].default_value=(.38,.43,.48,1);bg.inputs['Strength'].default_value=.65
for o in list(s.objects):
    if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
for pos,power,size in [((-12,-18,30),2600,18),((12,-10,12),1100,12)]:
    data=bpy.data.lights.new('Neutral facade review area','AREA');data.energy=power;data.shape='DISK';data.size=size;o=bpy.data.objects.new(data.name,data);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector((2,0,15))-o.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.max_bounces=6;s.view_settings.view_transform='AgX'
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';cam=s.camera;cam.data.type='PERSP';cam.data.lens=48
views=[('section-overview',(21,-35,18),(2,0,15),1000,1400),('section-balconies',(-10,-13,16),(-3,0,15),1000,1200),('section-ladder',(13,-11,26),(8,-.3,25),1100,1100)]
for name,pos,look,w,h in views:
    cam.location=pos;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);print('VIEW_DONE',name,flush=True)
cam.location=views[0][1];cam.rotation_euler=(Vector(views[0][2])-cam.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=1000;s.render.resolution_y=1400
bpy.ops.wm.save_as_mainfile(filepath=str(target));assert all(sha(R/p)==v for p,v in hashes.items())
report=dict(task='H4-003A',target=str(target.relative_to(R)),target_sha256=sha(target),protected_files=hashes,
    primary_source='References/Facade/SourceReview20261112/rear-gallery-06.webp',primary_sha256=sha(R/'References/Facade/SourceReview20261112/rear-gallery-06.webp'),
    excluded_source01='entrance1 per direct user correction16.11',local_frame='X along field right, Y into wall, Z scene up; metres are priors; no CRS/world placement',
    dimensions=dimensions,opening_cells=records,mesh_count=sum(o.type=='MESH' for o in root.all_objects),views=[v[0] for v in views],
    observed_features=['Distinct columns instead of cyclic width generator','Brown enclosed then two open balconies then blue/white enclosure variants','Rear door/window blocks behind balcony parapets','Vertical ladder with roof handles and upper horizontal walkways','Selected AC locations and confirmed lower gas line'],
    unresolved=['Upper cropped band not fully visible; no actual floor numbers assigned','Two landing access lower leaves and handedness occluded: candidates only','Precise x/z/width/height and stand-off/bolt count are not surveyed','Second independent upper-facade view not registered; no validated photo camera','Roof-field width and extent of walkway beyond cropped right edge remain candidates'],
    limits=['Detailed candidate, NOT accepted faithful reconstruction','No main master or Unity changes','No interior room/apartment modeled','Source images reference only, not textures'])
(out/'receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('REAR_DETAIL_SAVED',report['mesh_count'],flush=True)
