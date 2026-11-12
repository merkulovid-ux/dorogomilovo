"""Independent Blender massing study of source-located roof candidates, not accepted game geometry."""
import bpy
import json
import math
import sys
from mathutils import Vector, Matrix
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools/district_vendor'))
from shapely.geometry import shape, LineString, Polygon, box as geometry_box
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
OUT=ROOT/'ArtSource/Blender/CourtyardStudy'
EVIDENCE=ROOT/'Evidence/CourtyardStudy'
OUT.mkdir(parents=True,exist_ok=True);EVIDENCE.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
roofs=json.loads((ROOT/'References/Courtyard/garage-roof-candidates.geojson').read_text(encoding='utf-8'))['features']
data=json.loads((ROOT/'References/OSM/district-normalized.json').read_text(encoding='utf-8'))
lib=json.loads((ROOT/'References/Dimensions/library.json').read_text(encoding='utf-8'))['records']
dims={r['key']:r['value'] for r in lib}
HEIGHT=dims['yard.garage_study.wall_height'];ROOF=dims['yard.garage_study.roof_thickness'];GATE_WIDTH=dims['yard.garage_study.target_gate_pitch']
ledger=[]
photo_fit=json.loads((EVIDENCE/'photo-camera-candidate.json').read_text(encoding='utf-8')) if '--photo-candidate' in sys.argv else None
anchor=json.loads((ROOT/'References/Facade/user-window-anchors.json').read_text(encoding='utf-8'))['model_anchor_prior']
house=next(f for f in data['features'] if f['id']=='way/35815252')
rect=[Vector((*p,0)) for p in house['rectangle'][:4]]
edges=[rect[(i+1)%4]-rect[i] for i in range(4)]
longest=max(edges,key=lambda e:e.length);u_house=longest.normalized()
if u_house.y<0:u_house=-u_house
n_house=Vector((u_house.y,-u_house.x,0));centre_house=sum(rect,Vector())/4
window_prior=centre_house+u_house*(longest.length*anchor['block_fraction_along_house']+anchor['column_offset_m'])-n_house*(min(e.length for e in edges)/2+.6)+Vector((0,0,anchor['height_m']))
assert abs((window_prior-centre_house).dot(n_house))>min(e.length for e in edges)/2+.5

def material(name,color,roughness=.8,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=roughness;p.inputs['Metallic'].default_value=metal
    return m

grey=material('Photo-inspired faded grey metal',(.47,.49,.47),.75,.2)
roofmat=material('Roof with ribbed surface',(.50,.51,.46),.85,.15)
seam=material('Dark metal seam',(.18,.20,.19),.8,.3)
ochre=material('Observed yellow-brown end panel',(.48,.29,.095))
ground=material('Courtyard asphalt neutral',(.17,.18,.17))
roadmat=material('Mapped service drives / width estimated',(.235,.245,.24))
parkingmat=material('Mapped parking zones',(.29,.30,.285))
housemat=material('House4 orientation mass',(.56,.46,.32))
neighbour=material('Neighbour footprint masses',(.48,.51,.52))
green=material('Mapped playground location',(.21,.40,.24))
nodes=roofmat.node_tree.nodes;links=roofmat.node_tree.links
tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=35
bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.025
links.new(tex.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],nodes.get('Principled BSDF').inputs['Normal'])

def mesh(name,vertices,faces,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(vertices,[],faces);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(mat);return ob

def prism(name,points,z0,z1,mat):
    points=points[:-1] if points[0]==points[-1] else points
    if sum(points[i][0]*points[(i+1)%len(points)][1]-points[(i+1)%len(points)][0]*points[i][1] for i in range(len(points)))<0:points=list(reversed(points))
    n=len(points);v=[(x,y,z) for z in [z0,z1] for x,y in points]
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    ob=mesh(name,v,f,mat);ob['status']='study_geometry_not_accepted'
    ob['outline_xy_json']=json.dumps(points);ob['z_min']=z0;ob['z_max']=z1
    return ob

def box(name,p,u,w,depth,height,mat):
    u=Vector(u).normalized();n=Vector((u.y,-u.x,0));p=Vector(p)
    v=[p+u*x+n*y+Vector((0,0,z)) for z in [-height/2,height/2] for x,y in [(-w/2,-depth/2),(w/2,-depth/2),(w/2,depth/2),(-w/2,depth/2)]]
    return mesh(name,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)

prism('Flat ground assumption',[[-140,-90],[40,-90],[40,140],[-140,140]],-.15,-.05,ground)
clip=geometry_box(-140,-90,40,140)
building_union=unary_union([shape(f['geometry']) for f in data['features'] if 'building' in f['tags']])
road_inputs=[];surface_ledger=[]
for feature in data['features']:
    tags=feature['tags'];g=feature['geometry']
    if g['type']=='LineString' and 'highway' in tags:
        path=LineString(g['coordinates'])
        if not path.intersects(clip):continue
        width=1.8 if tags['highway'] in ['footway','path','steps'] else 4.
        road_inputs.append(path.buffer(width/2,quad_segs=2,cap_style=2,join_style=2))
        surface_ledger.append({'id':feature['id'],'kind':'mapped_centerline_estimated_width','width_m':width,'width_status':'study_estimate_not_surveyed'})
def flat_surface(name,geometry,z,mat):
    vertices=[];faces=[]
    for tri in constrained_delaunay_triangles(geometry).geoms:
        points=list(tri.exterior.coords)[:3];i=len(vertices)
        vertices.extend((x,y,z) for x,y in points);faces.append((i,i+1,i+2))
    if vertices:return mesh(name,vertices,faces,mat)
if road_inputs:
    geometry=unary_union(road_inputs).intersection(clip).difference(building_union)
    flat_surface('Mapped service drives, widths provisional',geometry,.006,roadmat)
for feature in data['features']:
    if feature['tags'].get('amenity')!='parking' or feature['geometry']['type']!='Polygon':continue
    geometry=shape(feature['geometry']).intersection(clip).difference(building_union)
    if geometry.is_empty:continue
    flat_surface('Mapped parking '+feature['id'],geometry,.012,parkingmat)
    surface_ledger.append({'id':feature['id'],'kind':'mapped_parking_polygon','source':'OSM','individual_bays':'not_invented'})
for f in data['features']:
    if 'building' not in f['tags'] or f['geometry']['type']!='Polygon':continue
    pts=f['geometry']['coordinates'][0]
    if not any(-130<x<35 and -70<y<135 for x,y in pts):continue
    # The mapped4s2 solid would duplicate candidate G-E. Show this one only as a source outline.
    if f['id']=='way/1043502499':
        for i in range(len(pts)-1):
            a=Vector((*pts[i],.04));b=Vector((*pts[i+1],.04));box('OSM4s2 ground control',(a+b)/2,b-a,(b-a).length,.12,.05,ochre)
        continue
    main=f['id']=='way/35815252'
    h=dims['house4.height'] if main else float(f['tags'].get('building:levels',3))*3.2
    if f['id']=='way/35815253':h=dims['neighbor6.study_height']
    if photo_fit and f['id']=='way/35815253':h=photo_fit['best']['roof_height_m']
    ob=prism('House4 OSM source mass' if main else 'Neighbour '+f['id'],pts,0,h,housemat if main else neighbour)
    ob['source']=f['id'];ob['height_status']='library_estimate' if main else 'OSM_levels_times_estimated_pitch'
    if f['id']=='way/35815253':
        ob['floors_source']='References/Courtyard/neighbor6-building-parameters.json'
        ob['reported_floors']=dims['neighbor6.floors']
        ob['height_status']='five_reported_floors_times_estimated_pitch; photo20m_fit_rejected' if not photo_fit else 'rejected_photo_fit20m_diagnostic_only'

# Only the chosen, observed inner-facing edge gets gate modules; counts are derived placeholders.
inner_edges={'G-N':(3,4),'G-E':(3,0),'G-SW':(0,1)}
garage_union=unary_union([Polygon(f['properties']['local_xy_m']) for f in roofs if f['properties'].get('building_role') in ['garage','garage_connector']])
assert garage_union.geom_type=='Polygon' and garage_union.is_valid,'Garage rows must connect'
assert not garage_union.interiors,'No invented enclosed inner courtyard'
garage_points=list(garage_union.exterior.coords)
garage_walls=prism('Garage connected provisional wall envelope',garage_points,0,HEIGHT,grey)
garage_walls['topology_source']='User confirms connected rows2026-11-10; connector outline estimated under trees'
prism('Garage connected roof',garage_points,HEIGHT,HEIGHT+ROOF,roofmat)
for feature in roofs:
    id=feature['id'];points=feature['properties']['local_xy_m'][:-1]
    role=feature['properties'].get('building_role','garage')
    if role=='boilerhouse':
        walls=prism('Boilerhouse4s2 provisional wall envelope',points,0,HEIGHT,neighbour)
        walls['building_role']='boilerhouse';walls['classification_source']='User confirmed2026-11-10'
        walls['warning']='Height estimated; no chimney or garage gates invented'
        prism('Boilerhouse4s2 roof',points,HEIGHT,HEIGHT+ROOF,roofmat)
        ledger.append({'id':id,'display_id':'B-4S2','building_role':'boilerhouse','classification_source':'user_confirmed','height_m':HEIGHT,'height_status':'unverified_study_proxy','gate_modules':0})
        continue
    if role=='garage_connector':
        ledger.append({'id':id,'building_role':role,'topology_status':'user_confirmed_connection','contour_status':'estimated_under_trees','gate_modules':0})
        continue
    ia,ib=inner_edges[id];a=Vector((*points[ia],0));b=Vector((*points[ib],0));u=(b-a).normalized();normal=Vector((u.y,-u.x,0));length=(b-a).length
    # Determine outward normal against the polygon vertex mean.
    centre=sum((Vector((*q,0)) for q in points),Vector())/len(points)
    if normal.dot((a+b)/2-centre)<0:normal=-normal
    count=max(1,round(length/GATE_WIDTH));pitch=length/count
    for i in range(count):
        p=a+u*(i+.5)*pitch+normal*.055+Vector((0,0,1.09))
        box(id+f' gate {i+1:02d} placeholder',p,u,pitch-.10,.055,2.08,grey)
        for offset in [-pitch/2+.035,0,pitch/2-.035]:box(id+' vertical gate seam',p+u*offset+normal*.04,u,.035,.045,2.08,seam)
        for z in [-.99,.99]:box(id+' gate cross frame',p+Vector((0,0,z))+normal*.04,u,pitch-.08,.05,.035,grey)
        box(id+' handle',p+u*.10+normal*.09,u,.04,.06,.16,seam)
    ledger.append({'id':id,'building_role':'garage','roof_source':feature['properties']['source'],'height_m':HEIGHT,'height_status':'estimate','gate_modules':count,'gate_count_status':'derived_placeholder_NOT_observed_box_count','gate_pitch_m':pitch,'footprint_status':'roof_projection_candidate_not_accepted'})

yard=json.loads((ROOT/'References/OSM/house4-courtyard.json').read_text(encoding='utf-8'))
for f in yard['features']:
    if f['tags'].get('leisure')=='playground':prism('Mapped playground source zone',f['coordinates'],0,.025,green)
ballerinas_path=ROOT/'References/Courtyard/ballerinas-anchor.json'
if ballerinas_path.exists():
    ballerinas=json.loads(ballerinas_path.read_text(encoding='utf-8'));sx,sy=ballerinas['local_xy_m']
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.65,depth=.04,location=(sx,sy,.04))
    marker=bpy.context.object;marker.name='Ballerinas POI diagnostic marker NOT sculpture';marker.data.materials.append(ochre)
    marker['status']='map_POI_marker_only; sculpture_shape_and_dimensions_not_reconstructed'
    marker['source']='References/Courtyard/ballerinas-anchor.json'
    bpy.ops.object.text_add(location=(sx,sy,1.5));label=bpy.context.object;label.name='Ballerinas review label';label.data.body='BALLERINAS / POI';label.data.size=.85;label.data.materials.append(ochre)
    label['status']='diagnostic_label_not_world_geometry'

scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=True
scene.render.resolution_x=1280;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.55,.65,.8,1);scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.8
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.rotation_euler=(math.radians(25),math.radians(-20),math.radians(-20));sun.data.energy=2.5;sun.data.angle=.1
def camera(name,p,target,lens=35,ortho=None):
    bpy.ops.object.camera_add(location=p);o=bpy.context.object;o.name=name;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
    if ortho:o.data.type='ORTHO';o.data.ortho_scale=ortho
    o['status']='study_camera_not_fitted_to_user_photo';return o

cams={
    'overview':camera('Study overview',(-115,-60,90),(-50,15,0),ortho=110),
    'window_prior':camera('Floor8 rear window prior',window_prior,(-62,14,1.8),32),
    'inside':camera('Garage court eye level',(-55,14,1.7),(-43,23,1.6),27),
}
if photo_fit:
    fit=photo_fit['best'];cam=camera('Photo camera candidate NOT accepted',fit['position_m'],(-60,20,0))
    cam.rotation_euler=(Matrix(fit['rotation_cv']).transposed()@Matrix.Diagonal((1,-1,-1))).to_euler()
    cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36;cam.data.lens=fit['focal_px']*36/photo_fit['image_size'][0]
    cams['photo_candidate']=cam
    scene.render.resolution_x,scene.render.resolution_y=photo_fit['image_size']
def contains_xy(points, p):
    inside=False
    for a,b in zip(points,points[1:]+points[:1]):
        if (a[1]>p.y)!=(b[1]>p.y) and p.x<(b[0]-a[0])*(p.y-a[1])/(b[1]-a[1])+a[0]:inside=not inside
    return inside
for cam in cams.values():
    hits=[ob.name for ob in scene.objects if 'outline_xy_json' in ob and ob['z_min']<cam.location.z<ob['z_max'] and contains_xy(json.loads(ob['outline_xy_json']),cam.location)]
    assert not hits,(cam.name,hits)
scene['scope']='Independent candidate garage study; not merged into game master'
scene['limits']='Manual roof tracing; occlusion, metric height, ground footprint, roof pitch and gate counts unresolved. No trees added as invented evidence.'
scene.camera=cams['photo_candidate'] if photo_fit else cams['overview']
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/('GarageCameraCandidate.blend' if photo_fit else 'GarageCandidates.blend')))
views=sys.argv[sys.argv.index('--views')+1].split(',') if '--views' in sys.argv else list(cams)
for name in views:
    cam=cams[name]
    scene.camera=cam;scene.render.filepath=str(EVIDENCE/(name+'.png'));bpy.ops.render.render(write_still=True);print('STUDY_RENDER',name,flush=True)
report={'scope':scene['scope'],'limitations':scene['limits'],'parts':ledger,'source':'References/Courtyard/garage-roof-candidates.geojson','master_changed':False,'camera_height_prior_m':anchor['height_m'],'window_prior_position':list(window_prior),'camera_outside_house_rectangle':True,'camera_pose_fitted':False,'finite_vertices':all(math.isfinite(x) for ob in scene.objects if ob.type=='MESH' for v in ob.data.vertices for x in v.co)}
report['photo_candidate_enabled']=bool(photo_fit)
report['mapped_surfaces']=surface_ledger
report['garage_connected_components']=1
report['boilerhouse4s2_separate']=True
assert report['finite_vertices'];(EVIDENCE/('photo-candidate-report.json' if photo_fit else 'report.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('GARAGE_STUDY_COMPLETE',flush=True)
