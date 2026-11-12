"""800m georeferenced district. OSM geometry, original procedural materials/details.
Blender --background --factory-startup --python Tools/create_district.py
"""
import bpy, math, json, random, sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from blender_export import export_fbx
sys.path.append(str(ROOT/'Tools/district_vendor'))
from shapely.geometry import Polygon as SurfacePolygon
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
DATA=json.loads((ROOT/'References/OSM/district-normalized.json').read_text(encoding='utf-8'))
OUT=ROOT/'ArtSource/Blender/District'; OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene; scene.unit_settings.system='METRIC'
groups={}; mats={}; ledger=[]; counts={}; surface_ribbons={};random.seed(42)
def mat(name,col,rough=.8,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*col,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 mats[name]=m;return m
mat('Ochre brick',(.52,.34,.15));mat('Pale stone',(.64,.60,.49));mat('Plaster',(.52,.49,.41));mat('Modern facade',(.25,.28,.30));mat('Roof',(.12,.14,.15))
mat('Asphalt',(.07,.075,.08));mat('Paving',(.32,.31,.28));mat('Grass',(.15,.22,.08));mat('Ground',(.26,.25,.20));mat('Water',(.08,.19,.22),.2,.35)
mat('Frame',(.60,.58,.51));mat('Metal',(.21,.19,.13),.45,.55);mat('Bark',(.14,.09,.05));mat('Leaves',(.12,.20,.055));mat('Markings',(.72,.71,.62));mat('Glass',(.10,.18,.22),.22,.4);mat('Balcony',(.25,.24,.21));mat('Rail',(.22,.23,.22),.3,.7)
# Brick shader is original and uses world-metre coordinates; no map imagery.
m=mats['Ochre brick'];n=m.node_tree.nodes;l=m.node_tree.links
coord=n.new('ShaderNodeTexCoord');brick=n.new('ShaderNodeTexBrick');brick.inputs['Scale'].default_value=1;brick.inputs['Brick Width'].default_value=.25;brick.inputs['Row Height'].default_value=.08;brick.inputs['Mortar Size'].default_value=.004
brick.inputs['Color1'].default_value=(.55,.36,.17,1);brick.inputs['Color2'].default_value=(.39,.28,.14,1);brick.inputs['Mortar'].default_value=(.29,.28,.23,1)
mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(1,1,1)
# Box projection blends facade planes according to surface normal.
sep=n.new('ShaderNodeSeparateXYZ');combine=n.new('ShaderNodeCombineXYZ');l.new(coord.outputs['Object'],sep.inputs[0]);l.new(sep.outputs['X'],combine.inputs['X']);l.new(sep.outputs['Z'],combine.inputs['Y']);l.new(combine.outputs[0],brick.inputs['Vector'])
l.new(brick.outputs['Color'],n.get('Principled BSDF').inputs['Base Color'])
bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.25;bump.inputs['Distance'].default_value=.015;l.new(brick.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],n.get('Principled BSDF').inputs['Normal'])

def mesh(name,verts,faces,material,collection=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);(collection or bpy.context.collection).objects.link(o);me.materials.append(mats[material])
 uv=me.uv_layers.new(name='Metres')
 for poly in me.polygons:
  normal=poly.normal;horizontal=Vector((normal.y,-normal.x,0))
  if horizontal.length>.01:
   horizontal.normalize()
   if horizontal.y<0:horizontal=-horizontal
   for idx in poly.loop_indices:
    v=me.vertices[me.loops[idx].vertex_index].co;uv.data[idx].uv=(v.dot(horizontal),v.z)
  else:
   for idx in poly.loop_indices:
    v=me.vertices[me.loops[idx].vertex_index].co;uv.data[idx].uv=(v.x,v.y)
 return o
def quad(material,vertices):
 # Mapped flat triangular roof caps must face up. Leave sloped roofs and
 # four-sided box faces (including legitimate undersides) unchanged.
 if material=='Roof' and len(vertices)==3 and max(p[2] for p in vertices)-min(p[2] for p in vertices)<1e-6:
  a,b,c=vertices
  if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])<0:vertices=[a,c,b]
 v,f=groups.setdefault(material,[[],[]]);i=len(v);v.extend(vertices);f.append(tuple(range(i,i+len(vertices))))
def box(material,centre,size):
 x,y,z=centre;a,b,c=[s/2 for s in size]
 p=[(x-a,y-b,z-c),(x+a,y-b,z-c),(x+a,y+b,z-c),(x-a,y+b,z-c),(x-a,y-b,z+c),(x+a,y-b,z+c),(x+a,y+b,z+c),(x-a,y+b,z+c)]
 for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:quad(material,[p[i] for i in f])
def lines(g):
 if g['type']=='LineString':return [g['coordinates']]
 if g['type']=='MultiLineString':return g['coordinates']
 return []
def polys(g):
 if g['type']=='Polygon':return [g['coordinates']]
 if g['type']=='MultiPolygon':return g['coordinates']
 return []
def ribbon(material,p,width,z):
 for a,b in zip(p,p[1:]):
  dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy)
  if length<.01:continue
  nx=-dy/length*width/2;ny=dx/length*width/2
  vertices=[(a[0]+nx,a[1]+ny,z),(a[0]-nx,a[1]-ny,z),(b[0]-nx,b[1]-ny,z),(b[0]+nx,b[1]+ny,z)]
  if material in ['Asphalt','Paving'] and width>.5:
   surface_ribbons.setdefault((material,round(z,5)),[]).append(SurfacePolygon([(v[0],v[1]) for v in vertices]))
  else:quad(material,vertices)

def flush_surface_ribbons():
 merged={key:unary_union(polygons) for key,polygons in surface_ribbons.items()}
 for (material,z),geometry in merged.items():
  if material=='Paving' and ('Asphalt',z) in merged:geometry=geometry.difference(merged['Asphalt',z])
  for triangle in constrained_delaunay_triangles(geometry).geoms:quad(material,[(p[0],p[1],z) for p in list(triangle.exterior.coords)[:3]])
 counts['road_surface_unions']=len(merged)
def number(s,default):
 try:return float(str(s).split(';')[0].split()[0])
 except:return default
exec(compile((ROOT/'Tools/district_details.py').read_text(encoding='utf-8'),'district_details.py','exec'),globals())
exec(compile((ROOT/'Tools/district_fidelity.py').read_text(encoding='utf-8'),'district_fidelity.py','exec'),globals())
exec(compile((ROOT/'Tools/house4_courtyard.py').read_text(encoding='utf-8'),'house4_courtyard.py','exec'),globals())
def building(f):
 t=f['tags'];kind=t.get('building','yes');levels=number(t.get('building:levels'),2 if kind in ['industrial','warehouse','garages','roof'] else 5)
 height=number(t.get('height'),levels*3.05);base=number(t.get('min_height'),0)
 source='height tag' if 'height'in t else 'levels x 3.05m' if 'building:levels'in t else 'estimated type default'
 if height<=base:height=base+3
 if kind=='roof':
  # A station trainshed or bridge covering is a roof, never a solid block to ground.
  rect=[Vector((x,y,0)) for x,y in f.get('rectangle',[])[:4]]
  if len(rect)==4:
   edges=[(rect[(i+1)%4]-rect[i]).length for i in range(4)];i=max(range(4),key=lambda j:edges[j]);a=rect[i];b=rect[(i+1)%4];c=rect[(i+2)%4];u=(b-a).normalized();cross=c-b;span=cross.length
   eave=max(4,height-min(10,span*.45));rise=height-eave
   def roofpt(d,j):return a+u*d+cross*(j/20)+Vector((0,0,eave+rise*math.sin(j*math.pi/20)))
   for j in range(20):quad('Red roof' if f['id']=='relation/2261817' else 'Glass',[tuple(roofpt(0,j)),tuple(roofpt(edges[i],j)),tuple(roofpt(edges[i],j+1)),tuple(roofpt(0,j+1))])
   if f['id']=='relation/2261817':
    for side in [0,20]:
     a0=roofpt(0,side);a1=roofpt(edges[i],side)
     quad('Glass',[tuple(a0),tuple(a1),tuple(a1-Vector((0,0,2.0))),tuple(a0-Vector((0,0,2.0)))])
    counts['station_red_roof']=True
   for d in range(0,int(edges[i])+1,6):
    for j in range(20):quad('Metal',[tuple(roofpt(d,j)-u*.09),tuple(roofpt(d,j)+u*.09),tuple(roofpt(d,j+1)+u*.09),tuple(roofpt(d,j+1)-u*.09)])
   ledger.append({'id':f['id'],'name':'Mapped roof canopy','height':height,'height_source':source,'facade':'roof cross-section approximated'})
  return
 is4=t.get('addr:housenumber')=='4' and t.get('addr:street')=='Бережковская набережная'
 if is4:height=dim('house4.height');source='dimension library estimate (not surveyed)'
 is2a=t.get('addr:street')=='Бережковская набережная' and t.get('addr:housenumber')=='2А'
 material='Warm brick' if is2a else 'Ochre brick' if is4 or t.get('building:material')=='brick' else 'Modern facade' if kind in ['commercial','retail','roof'] else 'Pale stone' if kind=='train_station' else 'Plaster'
 if t.get('addr:street')=='Бережковская набережная' and t.get('addr:housenumber') in ['8','10']:material='Light brick'
 verts=[];faces=[]
 for poly in polys(f['geometry']):
  for ring_index,ring in enumerate(poly):
   area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]))/2
   # Exterior CCW / holes CW: side quads must face away from occupied volume.
   if (area<0 and ring_index==0) or (area>0 and ring_index>0):ring=list(reversed(ring))
   for a,b in zip(ring,ring[1:]):
    i=len(verts);verts.extend([(a[0],a[1],base),(b[0],b[1],base),(b[0],b[1],height),(a[0],a[1],height)]);faces.append((i,i+1,i+2,i+3))
 for tri in f.get('triangles',[]):
  # Constrained-Delaunay output may use clockwise order independently of
  # the normalized outer wall ring. Top faces need their own winding check.
  a,b,c=tri
  if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])<0:tri=[a,c,b]
  i=len(verts);verts.extend([(p[0],p[1],height) for p in tri]);faces.append((i,i+1,i+2))
 name=t.get('name') or (t.get('addr:street','Building')+' '+t.get('addr:housenumber',f['id']))
 o=mesh(name,verts,faces,material);o['osm_id']=f['id'];o['height_source']=source;o['height_m']=height;o['geometry_source']='OSM footprint'
 ledger.append({'id':f['id'],'name':name,'height':height,'height_source':source,'facade':'reference-inspired' if is4 else 'procedural approximation'})
 # Roof cap follows the actual outline, including courtyards.
 if not is4:
  for tri in f.get('triangles',[]):quad('Roof',[(p[0],p[1],height+.02) for p in tri])
 if is4:house4(f,height);return
 if kind=='train_station':station_details(f,height);return
 if is2a:substation(f,height);return
 if t.get('addr:street')=='Бережковская набережная' and t.get('addr:housenumber') in ['8','10']:residential_neighbours(f,height);return
 # Facade windows: object geometry at metre spacing, combined by material.
 for poly in polys(f['geometry']):
  for ring in poly:
   area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]));sign=1 if area>0 else -1
   for a,b in zip(ring,ring[1:]):
    dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy)
    if length<3 or kind in ['roof','garages','warehouse','industrial']:continue
    u=Vector((dx/length,dy/length,0));normal=Vector((sign*dy/length,-sign*dx/length,0))
    bays=max(1,int(length/3.1)); floors=max(1,min(30,int((height-base)/3.05)))
    for row in range(floors):
     z=base+1.75+row*(height-base)/floors
     if z+.8>height:continue
     for bay in range(bays):
      p=Vector((a[0],a[1],z))+u*((bay+.5)*length/bays)+normal*.04
      width=1.25;half=.82;front=p
      balcony=is4 and length>70 and bay%5 in [1,2] and row>0
      if is4 and row==0:
       width=length/bays-.18;half=1.15
       fascia=p+normal*.05+Vector((0,0,1.35));quad('Metal',[tuple(fascia-u*length/bays/2-Vector((0,0,.25))),tuple(fascia+u*length/bays/2-Vector((0,0,.25))),tuple(fascia+u*length/bays/2+Vector((0,0,.25))),tuple(fascia-u*length/bays/2+Vector((0,0,.25)))])
      if balcony:
       front=p+normal*.9;width=2.55
       # Balcony floor and parapet are oriented with the facade.
       for dz in [-1.0,-.65]:
        q=front+Vector((0,0,dz));quad('Balcony',[tuple(q-u*1.4-normal*.9),tuple(q+u*1.4-normal*.9),tuple(q+u*1.4),tuple(q-u*1.4)])
       q=front-Vector((0,0,.65));quad('Balcony',[tuple(q-u*1.35),tuple(q+u*1.35),tuple(q+u*1.35+Vector((0,0,.55))),tuple(q-u*1.35+Vector((0,0,.55)))])
      quad('Glass',[tuple(front-u*width/2-Vector((0,0,half))),tuple(front+u*width/2-Vector((0,0,half))),tuple(front+u*width/2+Vector((0,0,half))),tuple(front-u*width/2+Vector((0,0,half)))])
      for offset in [-width/2,0,width/2]:
       q=front+u*offset+normal*.02;quad('Frame',[tuple(q-u*.035-Vector((0,0,half))),tuple(q+u*.035-Vector((0,0,half))),tuple(q+u*.035+Vector((0,0,half))),tuple(q-u*.035+Vector((0,0,half)))])
      for dz in [-half,half]:
       q=front+Vector((0,0,dz))+normal*.025;quad('Frame',[tuple(q-u*(width/2+.05)-Vector((0,0,.035))),tuple(q+u*(width/2+.05)-Vector((0,0,.035))),tuple(q+u*(width/2+.05)+Vector((0,0,.035))),tuple(q-u*(width/2+.05)+Vector((0,0,.035)))])

for f in DATA['features']:
 t=f['tags'];g=f['geometry']
 if 'building'in t or 'building:part'in t:building(f);continue
 if g['type'] in ['Polygon','MultiPolygon']:
  water=t.get('natural')=='water';material='Water' if water else 'Paving' if t.get('public_transport')=='platform' or t.get('highway')=='platform' else 'Asphalt' if t.get('amenity')=='parking' else 'Ground' if 'land-base'in t else 'Grass';z=-1.8 if t.get('water')=='river' else .02 if water else -.15 if 'land-base'in t else .01
  for tri in f.get('triangles',[]):quad(material,[(p[0],p[1],z) for p in tri])
  # Measured shoreline; parapet on river ring segments, excluding extent cut edges.
  if t.get('water')=='river':
   for poly in polys(g):
    for ring in poly:
     for a,b in zip(ring,ring[1:]):
      if abs(a[0])>=399.9 and abs(b[0])>=399.9 or abs(a[1])>=399.9 and abs(b[1])>=399.9:continue
      signed_area=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(ring,ring[1:]))
      quay_water_sign=1 if signed_area>0 else -1
      quay(a,b)
 for p in lines(g):
  if t.get('railway'):
   ribbon('Ground',p,3.8,.035)
   for a,b in zip(p,p[1:]):
    delta=Vector((b[0]-a[0],b[1]-a[1],0));length=delta.length
    if length<.1:continue
    u=delta.normalized();n=Vector((-u.y,u.x,0))
    for index in range(int(length/1.2)):
     q=Vector((a[0],a[1],.07))+u*(index*1.2)
     quad('Bark',[tuple(q-n*1.25-u*.12),tuple(q+n*1.25-u*.12),tuple(q+n*1.25+u*.12),tuple(q-n*1.25+u*.12)])
   for offset in [-.76,.76]:
    for a,b in zip(p,p[1:]):
     dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy)
     if length<.1:continue
     n=Vector((-dy/length,dx/length));ribbon('Rail',[(a[0]+n.x*offset,a[1]+n.y*offset),(b[0]+n.x*offset,b[1]+n.y*offset)],.07,.11)
   continue
  h=t.get('highway');bridge=t.get('bridge')=='yes';z=7 if bridge else .05
  width=number(t.get('width'),{'primary':12,'secondary':10,'tertiary':8,'residential':6,'service':4,'footway':2.3,'pedestrian':5,'steps':2,'path':1.5}.get(h,5))
  if h in ['motorway','trunk']:width=14
  material='Paving' if h in ['footway','path','steps','pedestrian','cycleway'] else 'Asphalt'
  if material=='Asphalt':ribbon('Paving',p,width+2.4,z-.015)
  ribbon(material,p,width,z)
  if h in ['primary','secondary','tertiary','trunk']:
   for a,b in zip(p,p[1:]):
    delta=Vector((b[0]-a[0],b[1]-a[1],0));length=delta.length
    if length<1:continue
    u=delta.normalized()
    for index in range(int(length/6)):
     q=Vector((a[0],a[1],0))+u*(index*6);ribbon('Markings',[(q.x,q.y),(q.x+u.x*2.6,q.y+u.y*2.6)],.13,z+.012)
  if bridge and 'Богдана' in t.get('bridge:name',''):
   bridge_fidelity(p,width,z)
   if f['id']=='way/51550586':
    counts['bridge_reference_approaches']=True
    for endpoint,neighbour in [(p[0],p[1]),(p[-1],p[-2])]:
     delta=Vector((neighbour[0]-endpoint[0],neighbour[1]-endpoint[1],0)).normalized();n=Vector((-delta.y,delta.x,0));q=Vector((endpoint[0],endpoint[1],0))
     for side in [-1,1]:
      box('Pale stone',q+n*side*4+Vector((0,0,4)),(2.5,2.5,8));sphere('Gold',q+n*side*4+Vector((0,0,8.8)),.42)
     supporting_stairs(q-delta*12,delta,n)
     bridge_stone_arch(q,delta,n)
     beam('Rail',q-Vector((0,0,.7))+Vector((0,0,7)),Vector((neighbour[0],neighbour[1],6.3)),.16)
 if g['type']=='Point':
  x,y=g['coordinates']
  if t.get('natural')=='tree':
   box('Bark',(x,y,2),( .3,.3,4));
   # Low-poly trees at surveyed OSM points, not randomly placed over buildings.
   bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=2.4,location=(x,y,5));o=bpy.context.object;o.scale.z=1.3;o.data.materials.append(mats['Leaves'])
  else:box('Metal',(x,y,4),(.15,.15,8));box('Frame',(x,y,8),(1,.4,.15))

house4_courtyard()
flush_surface_ribbons()
unlocated_assets()
for name,(v,f) in groups.items():mesh('District '+name,v,f,name)
scene['origin_lon']=DATA['origin'][0];scene['origin_lat']=DATA['origin'][1];scene['extent_metres']=800;scene['attribution']=DATA['attribution'];scene['limitations']='Flat land elevation assumed; untagged heights and facade layouts estimated. Not a survey or photogrammetry.'
scene['dimensions_library']='References/Dimensions/library.json';scene['house4_entrance_count']=int(dim('house4.entrances'))
(ROOT/'References/Dimensions/model-instances.json').write_text(json.dumps({'units':'metres','source_status':'Generated model parameters, not physical measurements','instances':DIMENSION_INSTANCES},indent=2),encoding='utf-8')
scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=True
scene.render.resolution_x=1600;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.45,.55,.7,1);scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.65
bpy.ops.object.light_add(type='SUN',location=(200,-300,400));sun=bpy.context.object;sun.rotation_euler=(math.radians(28),math.radians(-25),math.radians(-30));sun.data.energy=3;sun.data.angle=.12
bpy.ops.object.camera_add(location=(680,-680,650));camera=bpy.context.object;camera.rotation_euler=(Vector((0,0,0))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=1120;scene.camera=camera;camera.data.clip_end=4000
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Berezhkovskaya800.blend'))
bpy.ops.object.select_all(action='DESELECT')
for obj in scene.objects:
 if obj.type=='MESH' and not any(c.get('location_status')=='unconfirmed' for c in obj.users_collection):obj.select_set(True)
export_fbx(OUT/'Berezhkovskaya800.fbx')
report={'buildings':ledger,'building_count':len(ledger),'estimated_heights':sum(v['height_source']=='estimated type default' for v in ledger),'features':len(DATA['features']),'source':DATA['attribution'],'extent_m':800,'limitations':scene['limitations']}
(ROOT/'Evidence/district-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'Evidence/district-reference-corrections.json').write_text(json.dumps({'features':counts,'placement':'House details, bridge and quay dimensions inferred from references; playground, workout and shelter assets held in hidden unlocated collection; flat land surface retained.','sources':['References/Yandex/PANORAMA_REVIEW_2026-11-09.md','References/Yandex/HOUSE4_SURROUNDINGS_2026-11-09.md','References/Photos/DOMCLICK_REVIEW_2026-11-09.md']},indent=2),encoding='utf-8')
print('DISTRICT_READY',len(ledger),'buildings')
import sys
if '--geometry-only' not in sys.argv:
 scene.render.filepath=str(ROOT/'Evidence/district800-overview.png');bpy.ops.render.render(write_still=True)
 # Ground-level look from the embankment towards the real house footprint.
 camera.location=(95,-95,4);camera.rotation_euler=(Vector((0,0,13))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='PERSP';camera.data.lens=32;camera.data.clip_start=.1
 scene.render.filepath=str(ROOT/'Evidence/district800-street.png');bpy.ops.render.render(write_still=True)
 house=next(f for f in DATA['features'] if f['id']=='way/35815252');centre,u,n,ln,dp=frame(house)
 camera.location=centre-u*30-n*27+Vector((0,0,5));camera.rotation_euler=(centre-u*8+Vector((0,0,8))-camera.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(ROOT/'Evidence/district800-house4-rear.png');bpy.ops.render.render(write_still=True)
 camera.location=centre+u*85+n*32+Vector((0,0,7));camera.rotation_euler=(centre+u*35+Vector((0,0,9))-camera.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(ROOT/'Evidence/district800-house4-north.png');bpy.ops.render.render(write_still=True)
