"""H4-006: source-identified south gable services in a reversible whole-district candidate.
Topology/side are corroborated; anchor fractions and dimensions remain explicit model priors.
"""
import bpy,bmesh,json,math,hashlib,array
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];source=R/'ArtSource/Blender/District/Berezhkovskaya800.blend';out=R/'Evidence/SouthServicesPlacement20261113';out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before_sha=sha(source);bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene
originals={o.name:len(o.data.vertices) for o in s.objects if o.type=='MESH'}
f=next(f for f in json.loads((R/'References/OSM/district-normalized.json').read_text(encoding='utf-8'))['features'] if f['id']=='way/35815252')
rect=[Vector((x,y,0)) for x,y in f['rectangle'][:4]];edges=[(rect[(i+1)%4]-rect[i]).length for i in range(4)];i=max(range(4),key=lambda j:edges[j]);u=(rect[(i+1)%4]-rect[i]).normalized()
if u.y<0:u=-u
n=Vector((u.y,-u.x,0));c=sum(rect,Vector())/4;length=edges[i];depth=min(edges);normal=-u;origin=c-u*(length/2+.08);up=Vector((0,0,1))
col=bpy.data.collections.new('House4 south services — source identified, placement CANDIDATE');s.collection.children.link(col);col['source_ids']='GP09;PANO-P001-B';col['placement_status']='gable identity verified; positions and dimensions are unmeasured model priors';col['cover_slope_direction']='+n toward river; corrected from old study localY slope'
def point(t,q,z):return origin+n*t+normal*q+up*z
def material(name,color,rough=.8,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
yellow=material('South services yellow paint',(.62,.40,.04),.65);black=material('South services black riser',(.035,.035,.03));brick=material('South basement painted masonry',(.57,.30,.12));metal=material('South basement metal cover',(.32,.34,.34),.75)
window_frame=material('South ground window pale frame',(.68,.68,.62));window_glass=material('South ground window dark glass',(.075,.11,.12),.3);grille=material('South ground window grille',(.42,.43,.39))
def tag(o):o['task']='H4-006';o['source']='GP09+PANO-P001-B';o['metric_status']='unverified_model_prior';o['human_acceptance']='pending'
def tube(name,path,r,mat):
 data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=r;data.bevel_resolution=3;data.use_fill_caps=True;sp=data.splines.new('POLY');sp.points.add(len(path)-1)
 for p,xyz in zip(sp.points,path):p.co=(*point(*xyz),1)
 o=bpy.data.objects.new(name,data);col.objects.link(o);data.materials.append(mat);tag(o);return o
main_z=2.88;radius=.03;elbow=.14;rear_t=-depth/2-.10;river_t=depth/2-.35
# GP09 branch lies BETWEEN the two ground windows, not on the right window axis.
# Fraction is an explicit qualitative placement prior, not a metric photo measurement.
branch_t=depth*(-.22+.60*.46);q=.16
# Rebuild the route on gable-relative anchors: never scale the6m study or its pipe diameter.
path=[(rear_t,q,main_z+.05),(rear_t+.8,q,main_z+.05),(rear_t+.98,q,main_z),(river_t-.5,q,main_z)]
path += [(river_t-.5+elbow*math.cos(a),q,main_z+elbow+elbow*math.sin(a)) for a in [-math.pi/2+j*math.pi/32 for j in range(1,17)]]
top=3.8;path += [(river_t-.5+elbow,q,top-elbow)]
path += [(river_t-.5+2*elbow+elbow*math.cos(a),q,top-elbow+elbow*math.sin(a)) for a in [math.pi-j*math.pi/32 for j in range(1,17)]]
path += [(river_t,q,top)];tube('SouthGable gas main — placement prior',path,radius,yellow)
branch=[(branch_t,q,main_z),(branch_t,q,1.0)]
branch += [(branch_t+.2+.2*math.cos(a),q,1+.2*math.sin(a)) for a in [math.pi+j*math.pi/32 for j in range(1,17)]]
branch += [(branch_t+.30,q,.80)]
branch += [(branch_t+.30+.2*math.cos(a),q,.60+.2*math.sin(a)) for a in [math.pi/2-j*math.pi/32 for j in range(1,17)]]
tube('SouthGable gas service branch — prior',branch,radius,yellow);tube('SouthGable ground riser — prior',[(branch_t+.5,q,.60),(branch_t+.5,q,0)],radius,black)
tube('SouthGable dark service band — prior',[(branch_t,q,1.4),(branch_t,q,1.53)],.031,black)
# Compact lathed valve body along vertical branch, preserving section dimensions.
profile=[(1.18,.03),(1.20,.043),(1.23,.052),(1.34,.052),(1.38,.043),(1.40,.03)];verts=[];faces=[];segments=24
for z,r in profile:
 for k in range(segments):
  a=2*math.pi*k/segments;verts.append(tuple(point(branch_t+r*math.cos(a),q+r*math.sin(a),z)))
for j in range(len(profile)-1):
 for k in range(segments):a=j*segments+k;b=j*segments+(k+1)%segments;faces.append((a,b,b+segments,a+segments))
faces += [tuple(reversed(range(segments))),tuple((len(profile)-1)*segments+i for i in range(segments))]
def mesh(name,verts,faces,mat):
 d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(name,d);col.objects.link(o);d.materials.append(mat);tag(o);return o
mesh('SouthGable rounded valve — prior',verts,faces,yellow);tube('SouthGable valve left stub — prior',[(branch_t-.11,q,1.29),(branch_t,q,1.29)],.018,yellow)
# The enclosure falls ALONG gable width (+n), not away from wall. Numbers remain priors.
a=-depth*.36;b=branch_t-.65;qh=.06;qf=1.10;high=1.6;low=.24
v=[tuple(point(t,q,z)) for t,q,z in [(a,qh,0),(b,qh,0),(b,qf,0),(a,qf,0),(a,qh,high),(b,qh,low),(b,qf,low),(a,qf,high)]]
mesh('SouthGable basement enclosure — corrected slope candidate',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],brick)
def cover_z(t):return high+(low-high)*(t-a)/(b-a)+.04
v=[tuple(point(t,q,cover_z(t)+dz)) for dz in [0,.025] for t,q in [(a-.07,qh),(b+.07,qh),(b+.07,qf+.07),(a-.07,qf+.07)]]
mesh('SouthGable basement thin cover — corrected slope candidate',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],metal)
def local_box(name,t,q,z,w,d,h,mat):
 corners=[tuple(point(t+dx,q+dy,z+dz)) for dx,dy,dz in [(-w/2,-d/2,-h/2),(w/2,-d/2,-h/2),(w/2,d/2,-h/2),(-w/2,d/2,-h/2),(-w/2,-d/2,h/2),(w/2,-d/2,h/2),(w/2,d/2,h/2),(-w/2,d/2,h/2)]]
 return mesh(name,corners,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
# Ground windows absent from old gable loop, independently visible GP09/P001.
# Axes inherit the existing upper gable columns; this is still a placement prior.
window_height=1.40;window_width=1.15;window_centre=1.76
for index,t in enumerate([-depth*.22,depth*.24],1):
 prefix=f'SouthGable lower window{index} — '
 local_box(prefix+'recess candidate',t,.035,window_centre,window_width+.10,.04,window_height+.10,black)
 local_box(prefix+'glass candidate',t,.068,window_centre,window_width,.025,window_height,window_glass)
 for dt in [-window_width/2,0,window_width/2]:local_box(prefix+'vertical frame',t+dt,.095,window_centre,.045,.055,window_height+.04,window_frame)
 for dz in [-window_height/2,window_height/2]:local_box(prefix+'horizontal frame',t,.095,window_centre+dz,window_width+.04,.055,.045,window_frame)
 # Diagonal rods clipped to the rectangular opening in the same source plane.
 low_t=t-window_width/2;high_t=t+window_width/2;low_z=window_centre-window_height/2;high_z=window_centre+window_height/2
 for k in range(-5,7):
  intercept=low_z+k*.25;ends=[]
  for xx in [low_t,high_t]:
   zz=intercept+(xx-low_t)*1.4
   if low_z<=zz<=high_z:ends.append((xx,.145,zz))
  for zz in [low_z,high_z]:
   xx=low_t+(zz-intercept)/1.4
   if low_t<=xx<=high_t:ends.append((xx,.145,zz))
  unique=list(dict.fromkeys(ends))
  if len(unique)>=2:tube(prefix+f'grille rod{k}',[unique[0],unique[-1]],.009,grille)
manifold_checks={}
for obj in col.objects:
 if obj.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));manifold_checks[obj.name]=sum(not edge.is_manifold for edge in bm.edges);bm.to_mesh(obj.data);bm.free()
assert all(v==0 for v in manifold_checks.values()),manifold_checks
assert -depth*.22+.575+.03 < branch_t < depth*.24-.575-.03
assert b < branch_t-.03 # enclosure ends before service riser
assert all(name in s.objects and len(s.objects[name].data.vertices)==count for name,count in originals.items())
assert point(a,qh,high).z>point(b,qh,low).z and (point(b,qh,low)-point(a,qh,high)).dot(n)>0
assert all(math.isfinite(x) for o in col.objects for x in o.location)
# Diagnostic view hides unrelated buildings/vegetation only for readability, preserving geometry.
for o in s.objects:
 o.hide_render=not (any('House4 architecture' in k.name or 'House4 southern low enclosure' in k.name for k in o.users_collection) or o in col.objects[:])
if s.world is None:s.world=bpy.data.worlds.new('South diagnostic world')
s.world.color=(.14,.14,.14);s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH';s.display.shading.background_type='WORLD'
bpy.ops.object.camera_add(location=origin+normal*21+n*3+up*5.2);cam=bpy.context.object;cam.rotation_euler=(origin+n*.4+up*3.4-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP';cam.data.lens=42;s.camera=cam;s.render.resolution_x=1400;s.render.resolution_y=1000;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=str(out/'south-gable-context.png')
target=R/'ArtSource/Blender/District/Berezhkovskaya800SouthServicesCandidate.blend';bpy.ops.wm.save_as_mainfile(filepath=str(target));bpy.ops.render.render(write_still=True)
record={'task':'H4-006','input_sha256':before_sha,'input_preserved':sha(source)==before_sha,'output':str(target.relative_to(R)),'protected_original_meshes':len(originals),'new_objects':len(col.objects),'frame':{'origin':list(origin),'u_north':list(u),'n_river':list(n),'outward_south':list(normal),'gable_width_model_m':depth},'sources':['References/GooglePanoramas20261113/GP-09.png','References/PanoramaAudit20261110/P001-viewB.png'],'priors_m':{'main_height':main_z,'pipe_diameter':radius*2,'right_upturn_top':top,'elbow_radius':elbow,'wall_standoff':q,'branch_t':branch_t,'cover_t_high':a,'cover_t_low':b,'cover_high':high,'cover_low':low,'cover_projection':qf,'cover_thickness':.025},'topology_confirmed':['south gable identity','main horizontal route with lower service branch','cover descends from courtyard toward river along n'],'limits':['Whole-house placement candidate only; no production master replacement or Unity promotion','Metric anchors and proportions are priors; camera not source-calibrated','Right upturn clear in2021Google, partly occluded2025Yandex; current detailed path not proven','Existing house window/balcony placement remains earlier approximation','Unrelated scene objects hidden in diagnostic render only, not removed'],'human_acceptance':'pending'}
record['mesh_nonmanifold_edges']=manifold_checks;record['branch_between_lower_windows']=True;record['cover_ends_before_branch']=True
(out/'receipt.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print('SOUTH_SERVICES_CANDIDATE',json.dumps(record))
