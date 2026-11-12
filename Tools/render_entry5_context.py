"""Isolated entrance5 band comparison; relative photo candidate at existing model scale."""
from pathlib import Path
import bpy,sys,json,hashlib,math,ast
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Tools'))
from entry5_front import build_entry5_front
master=ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend';before=hashlib.sha256(master.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
out=ROOT/'Evidence/Entry5Context20261112';out.mkdir(exist_ok=True)
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
white=mat('White estimated',(.75,.75,.73));glass=mat('Glass diagnostic',(.08,.13,.16));wall=mat('Neutral backing',(.40,.39,.36))
def box(name,loc,scale,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(material)
def text(body,x,z):
 curve=bpy.data.curves.new(body,'FONT');curve.body=body;curve.size=.16;curve.align_x='CENTER';o=bpy.data.objects.new(body,curve);scene.collection.objects.link(o);o.location=(x,-.18,z);o.rotation_euler=(math.pi/2,0,0);o.data.materials.append(white)
brown=mat('Door red-brown estimate',(.23,.045,.025));trim=mat('Brown trim',(.14,.035,.022));metal=mat('Metal',(.15,.15,.14))
mats={'Frame white':white,'Glass dark':glass,'Glass pale':glass,'Door':brown,'Brown frame':trim,'Metal':metal}
def obox(material,p,u,n,w,d,h):
 import bmesh
 p=Vector(p);up=Vector((0,0,1));a=u*w/2;b=n*d/2;c=up*h/2
 verts=[p-a-b-c,p+a-b-c,p+a+b-c,p-a+b-c,p-a-b+c,p+a-b+c,p+a+b+c,p-a+b+c]
 mesh=bpy.data.meshes.new(material);mesh.from_pydata(verts,[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free();mesh.update()
 o=bpy.data.objects.new(material,mesh);scene.collection.objects.link(o);o.data.materials.append(mats[material])

def beam(material,a,b,r):
 delta=Vector(b)-Vector(a);bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,depth=delta.length,location=(Vector(a)+Vector(b))/2);o=bpy.context.object;o.rotation_euler=delta.to_track_quat('Z','Y').to_euler();o.data.materials.append(mats[material])
fractions=json.loads((ROOT/'References/Facade/entry5-proportions-candidate.json').read_text(encoding='utf-8'))['relative_height_fractions']
for name,color in {'Recess':(.04,.035,.03),'Door':(.23,.045,.025),'Brown frame':(.14,.035,.022),'Frame':(.35,.35,.33),'Frame white':(.75,.75,.73),'Glass dark':(.06,.10,.12),'Glass pale':(.32,.40,.44),'Concrete':(.50,.48,.44),'Light brick':(.62,.51,.33),'Signboard':(.08,.09,.09),'Curtain':(.75,.75,.7),'White stone':(.8,.8,.75),'Paving':(.35,.34,.32),'Bark':(.19,.10,.045),'Metal':(.12,.12,.12)}.items():mats[name]=mat(name,color)
lib={r['key']:r['value'] for r in json.loads((ROOT/'References/Dimensions/library.json').read_text(encoding='utf-8'))['records']}
def dim(key):return lib[key]
records=[]
def dimension_instance(kind,p,u,n,dimensions):records.append({'kind':kind,'dimensions':dimensions})
def sphere(material,p,r):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=p);bpy.context.object.data.materials.append(mats[material])
# Load only trusted local function definitions, not generator module side effects.
tree=ast.parse((ROOT/'Tools/district_fidelity.py').read_text(encoding='utf-8'))
subset=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['residential_entry','bench']],type_ignores=[])
exec(compile(subset,'district_fidelity_entry_functions','exec'),globals())
residential_entry(Vector((0,0,.12)),Vector((1,0,0)),Vector((0,-1,0)),door_spec={'width':dim('door.width'),'height':dim('door.opening_height'),'fractions':fractions})
# Four explicit wall pieces provide a genuine opening, not a backing plane.
mats['Wall study']=mat('Painted courtyard wall study',(.62,.51,.36))
w=dim('door.width');opening_bottom=.12;opening_top=.12+dim('door.opening_height');wall_top=.12+dim('door.opening_height')+.55-.08
wall_objects=[]
for name,x,z,width,height in [('left',-(w/2+(3.8-w)/4),wall_top/2,(3.8-w)/2,wall_top),('right',w/2+(3.8-w)/4,wall_top/2,(3.8-w)/2,wall_top),('lintel',0,(opening_top+wall_top)/2,w,wall_top-opening_top),('threshold',0,opening_bottom/2,w,opening_bottom)]:
 box('Entry wall '+name,(x,.15,z),(width,.30,height),mats['Wall study']);wall_objects.append(bpy.context.object)
# Diagnostic ground surface at the model approach elevation, not a terrain survey.
threshold=dim('door.opening_height')*(1-sum(fractions.values()));ground_top=.12+threshold-.12
box('Ground proxy',(-.7,-1.5,ground_top-.05),(7,5,.10),wall)
# Test the actual wall-only BVH: rays pass through the opening and hit surrounding wall.
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update();verts=[];faces=[]
for obj in wall_objects:
 start=len(verts);verts.extend([obj.matrix_world@v.co for v in obj.data.vertices]);faces.extend([tuple(start+i for i in poly.vertices) for poly in obj.data.polygons])
bvh=BVHTree.FromPolygons(verts,faces)
def wall_hit(x,z):return bvh.ray_cast(Vector((x,-2,z)),Vector((0,1,0)),5)[0] is not None
checks={'door_opening_clear':not wall_hit(.3,1.0),'transom_opening_clear':not wall_hit(.3,2.8),'left_wall_present':wall_hit(-1.2,1.0),'right_wall_present':wall_hit(1.2,1.0),'lintel_present':wall_hit(.3,3.4)}
assert all(checks.values()),checks
(out/'wall-opening-checks.json').write_text(json.dumps({'task':'H4-005','checks':checks,'wall_thickness_m':.30,'opening_width_prior_m':w,'opening_bottom_prior_m':opening_bottom,'opening_top_prior_m':opening_top,'limits':'Isolated wall proxy, not full house wall or a surveyed footprint'},indent=2),encoding='utf-8')
cam=bpy.data.cameras.new('Ortho fixture');o=bpy.data.objects.new('Ortho fixture',cam);scene.collection.objects.link(o);o.location=(-5,-8,4.3);o.rotation_euler=(Vector((0,-.3,1.55))-o.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=8.0;scene.camera=o
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1536;scene.render.resolution_y=1100;scene.render.resolution_percentage=100;scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.background_type='WORLD';scene.world=bpy.data.worlds.new('Diagnostic world');scene.world.color=(.05,.05,.05);scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/'entry5-context-v3.png');bpy.ops.render.render(write_still=True)
target=ROOT/'ArtSource/Blender/Studies/Entry5ContextCandidateV3.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(master.read_bytes()).hexdigest()==before
(out/'receipt.json').write_text(json.dumps({'task':'H4-005','production_unchanged':True,'master_sha256':before,'records':records,'sources':['REF-024'],'limits':['Band proportions from manual homography candidate; not calibrated metrics','Overall1.4x2.95 reused model prior','Details/hardware are provisional; not a complete source reproduction','Generic canopy/screen/steps dimensions remain model priors; no surveyed envelope or production placement','Wall opening BVH passes, but entire house wall not altered; no production placement or export']},indent=2),encoding='utf-8');print('WINDOW_FIXTURE_READY',flush=True)
