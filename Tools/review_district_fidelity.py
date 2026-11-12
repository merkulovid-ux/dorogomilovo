"""Reopen master, validate geometry/UVs, create reproducible reference cameras."""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'Evidence/DistrictFidelity'
DATA=json.loads((ROOT/'References/OSM/district-normalized.json').read_text(encoding='utf-8'))
house=next(f for f in DATA['features'] if f['id']=='way/35815252')
rect=[Vector((*p,0)) for p in house['rectangle'][:4]];lengths=[(rect[(i+1)%4]-rect[i]).length for i in range(4)];i=max(range(4),key=lambda k:lengths[k])
u=(rect[(i+1)%4]-rect[i]).normalized()
if u.y<0:u=-u
n=Vector((u.y,-u.x,0));c=sum(rect,Vector())/4;up=Vector((0,0,1))
scene=bpy.context.scene
for obj in list(bpy.data.objects):
 if obj.type=='CAMERA' and obj.name.startswith('Review —'):bpy.data.objects.remove(obj,do_unlink=True)
meshes=[o for o in scene.objects if o.type=='MESH']
invalid=[];missing_uv=[]
for o in meshes:
 if any(not math.isfinite(q) for v in o.data.vertices for q in v.co):invalid.append(o.name)
 if not o.data.uv_layers:missing_uv.append(o.name)
assert not invalid,invalid
# Icosphere map trees from the old generator can lack UVs; every new batched
# facade/detail mesh must have metre UVs.
assert not [n for n in missing_uv if n.startswith('District ')],missing_uv
target=next(o for o in meshes if o.get('osm_id')=='way/35815252')
expected_height=next(r['value'] for r in json.loads((ROOT/'References/Dimensions/library.json').read_text(encoding='utf-8'))['records'] if r['key']=='house4.height')
assert abs(target.dimensions.z-expected_height)<.01,target.dimensions.z
import addon_utils
addon_utils.enable('TexTools',default_set=False)
from TexTools.op_texel_density_get import get_texel_density
bpy.ops.object.select_all(action='DESELECT');target.select_set(True);bpy.context.view_layer.objects.active=target
pair=get_texel_density(None,bpy.context,False,'SIZE');bpy.ops.object.mode_set(mode='OBJECT')
assert pair[0]>0 and pair[1]>0
report={'mesh_objects':len(meshes),'vertices':sum(len(o.data.vertices) for o in meshes),
 'triangles':sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in meshes),
 'nonfinite_objects':invalid,'missing_uv_objects':missing_uv,'house4_height_m':target.dimensions.z,
 'house4_length_m':max(lengths),'house4_depth_m':min(lengths),'textools_density_check':pair,
 'unlocated_assets_hidden':all(col.hide_render and col.hide_viewport for col in bpy.data.collections if col.get('location_status')=='unconfirmed')}
sys.path.insert(0,str(ROOT/'Tools'))
from dimension_library import DimensionLibrary
library=DimensionLibrary();comparison=[]
entrance_cols=[col for col in bpy.data.collections if col.name.startswith('House4 entrance ')]
assert len(entrance_cols)==library.value('house4.entrances','count')
for col in entrance_cols:
 door=next(o for o in col.objects if o.type=='MESH' and o.name.endswith('— Door'))
 coords=[v.co for v in door.data.vertices];width=max(v.dot(u) for v in coords)-min(v.dot(u) for v in coords);height=max(v.z for v in coords)-min(v.z for v in coords)
 comparison.append({'entrance':col.name,'width':library.compare('door.width',width),'leaf_height':library.compare('door.leaf_height',height)})
assert all(c['width']['model_matches_library'] and c['leaf_height']['model_matches_library'] for c in comparison)
report['entrance_count']=len(entrance_cols)
(OUT/'dimension-model-comparison.json').write_text(json.dumps({'library':library.report(),'entrances':comparison},indent=2),encoding='utf-8')
observed=[{'object':o.name,'dimensions_world_axes_m':list(o.dimensions),'status':'model_geometry_not_a_physical_measurement'} for o in meshes]
(ROOT/'References/Dimensions/model-observations.json').write_text(json.dumps(observed,indent=2),encoding='utf-8')
(OUT/'geometry-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('FIDELITY_GEOMETRY_VALID',report,flush=True)
world=scene.world;world.use_nodes=True;nodes=world.node_tree.nodes;nodes.clear()
bg=nodes.new('ShaderNodeBackground');bg.inputs['Color'].default_value=(.32,.44,.64,1);bg.inputs['Strength'].default_value=.8;out=nodes.new('ShaderNodeOutputWorld')
world.node_tree.links.new(bg.outputs[0],out.inputs[0])
for sun in (o for o in scene.objects if o.type=='LIGHT' and o.data.type=='SUN'):
 sun.rotation_euler=Vector((-120,160,-150)).to_track_quat('-Z','Y').to_euler();sun.data.energy=2.5;sun.data.angle=.10
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.10
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_percentage=100
camera_data=[]
def camera(name,pos,look,lens=32,ortho=None):
 data=bpy.data.cameras.new(name);obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj)
 obj.location=pos;obj.rotation_euler=(Vector(look)-obj.location).to_track_quat('-Z','Y').to_euler();data.lens=lens;data.clip_end=4000;data.clip_start=.05
 if ortho:data.type='ORTHO';data.ortho_scale=ortho
 obj['accuracy']='reference view; position/dimensions estimated unless explicitly GPS-derived'
 return obj
cams={
 'front':camera('Review — house4 river facade',(95,-95,4),(0,0,13)),
 'front_detail':camera('Review — central glazing detail',c+n*30+up*10,c+up*10,48),
 'left_pair_detail':camera('Review — left isolated pair detail',c-u*(max(lengths)*.18)+n*33+up*12,c-u*(max(lengths)*.18)+up*12,48),
 'north':camera('Review — north gable',c+u*85+n*32+up*7,c+u*35+up*9),
 'rear':camera('Review — residential entrances',c-u*30-n*27+up*5,c-u*8+up*8),
 'overview':camera('Review — district 800m',(680,-680,650),(0,0,0),ortho=1120),
}
bridge=next(f for f in DATA['features'] if f['id']=='way/465792149')['geometry']['coordinates']
q=Vector((*bridge[0][:2],0));r=Vector((*bridge[-1][:2],0));mid=(q+r)/2
cams['bridge']=camera('Review — covered bridge',(107.1,106.1,2.2),r+up*8,24)
yard=json.loads((ROOT/'References/OSM/house4-courtyard.json').read_text());pf=next(f for f in yard['features'] if f['tags'].get('leisure')=='playground');pc=Vector((*pf['centroid'],0))
cams['courtyard']=camera('Review — house4 courtyard',pc-u*6-n*8+up*1.7,pc+u*4+n*2+up*2.4,25)
cams['house4_overview']=camera('Review — house4 and courtyard',c+u*80+n*90+up*85,c-n*20+up*6,ortho=175)
# Local camera pose reconstructed from the entrance aperture. It is attached
# to a representative rear entrance; its absolute position is unconfirmed.
fit=json.loads((OUT/'entrance-camera-fit.json').read_text())
R=Matrix(fit['rotation_cv']);t=Vector([v[0] for v in fit['tvec']]);pos=-(R.transposed()@t)
tangent=-u;normal=-n;basis=Matrix((tangent,-normal,up)).transposed();entry=c-u*(max(lengths)/12)-n*(min(lengths)/2+.08)
data=bpy.data.cameras.new('Review — entrance local fit');obj=bpy.data.objects.new(data.name,data);scene.collection.objects.link(obj)
obj.location=entry+basis@pos;obj.rotation_euler=(basis@R.transposed()@Matrix.Diagonal((1,-1,-1))).to_euler();data.lens=600*36/494;data.sensor_width=36;data.sensor_fit='HORIZONTAL';data.clip_start=.05
obj['accuracy']=fit['limits'];obj['holdout_mean_px']=fit['holdout_mean_px'];cams['entrance']=obj
scene['fidelity_pass']='2026-11-09 v2 — reference topology/materials; approximate facade repetitions and heights'
scene['limitations']='OSM footprints retained. Facade group totals, heights, vegetation and entrance positions estimated. Entrance camera is local to an estimated module, not georeferenced. Flat general land retained; no survey/photogrammetry.'
scene.camera=cams['front'];scene.render.resolution_x=1280;scene.render.resolution_y=960
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend'))
views=sys.argv[sys.argv.index('--views')+1].split(',') if '--views' in sys.argv else ['front','north','rear','bridge','overview','entrance']
for name in views:
 scene.camera=cams[name]
 scene.view_settings.exposure=.65 if name in ['rear','courtyard','entrance'] else .10
 scene.render.resolution_x,scene.render.resolution_y=(494,660) if name=='entrance' else (1280,960) if name!='overview' else (1280,960)
 scene.render.filepath=str(OUT/(name+'.png'))
 camera_data.append({'view':name,'location':list(scene.camera.location),'rotation_euler':list(scene.camera.rotation_euler),'lens':scene.camera.data.lens,'exposure':scene.view_settings.exposure})
 print('RENDERING',name,flush=True);bpy.ops.render.render(write_still=True)
(OUT/'review-cameras.json').write_text(json.dumps(camera_data,indent=2))
# A self-contained house-and-yard file: no need to manipulate the full district.
focus=bpy.data.scenes.new('House4 — six entrances and courtyard')
focus.world=scene.world;focus.unit_settings.system='METRIC';focus.render.engine='CYCLES';focus.cycles.samples=24
focus.view_settings.view_transform=scene.view_settings.view_transform;focus.view_settings.exposure=scene.view_settings.exposure
for col in bpy.data.collections:
 if col.name.startswith(('House4 architecture','House4 entrance ','House4 courtyard','House4 vegetation')):focus.collection.children.link(col)
for obj in scene.objects:
 if obj.type=='LIGHT' or obj in cams.values():focus.collection.objects.link(obj)
focus.camera=cams['house4_overview'];focus.render.resolution_x=1280;focus.render.resolution_y=960
focus['dimensions_library']='References/Dimensions/library.json';focus['accuracy_limits']=scene['limitations']
focus_path=ROOT/'ArtSource/Blender/House4Courtyard';focus_path.mkdir(exist_ok=True)
# Blender 5.2.3 crashes in partial scene library writes (BKE_view_layer_copy_data).
# Master has already been saved. Isolate the focus in memory and use normal Save As.
bpy.context.window.scene=focus
keep=set(focus.objects)
for other_scene in list(bpy.data.scenes):
 if other_scene!=focus:bpy.data.scenes.remove(other_scene)
for obj in list(bpy.data.objects):
 if obj not in keep:bpy.data.objects.remove(obj,do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(focus_path/'House4Courtyard.blend'))
bpy.ops.object.select_all(action='DESELECT')
for obj in focus.objects:
 if obj.type=='MESH':obj.select_set(True)
from blender_export import export_fbx
export_fbx(focus_path/'House4Courtyard.fbx')
bpy.ops.export_scene.gltf(filepath=str(OUT/'House4Courtyard-geometry.glb'),export_format='GLB',use_selection=True,export_materials='NONE')
print('HOUSE4_FOCUS_SAVED',focus_path,flush=True)
