"""H4-006: source-supported pipe silhouette correction in an isolated study."""
import bpy,math,json,hashlib,struct
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];src=R/'ArtSource/Blender/Studies/HiggsfieldGP09DetailCandidate.blend';out=R/'Evidence/GP09PipeRefinement20261113';out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
original_sha=sha(src);bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
find=lambda prefix:next(o for o in s.objects if o.name.startswith(prefix))
old=[find('STUDY_GP09_gas_main_'),find('STUDY_GP09_valve_body_'),find('STUDY_GP09_valve_handle_')];excluded={o.name for o in old};yellow=old[0].data.materials[0];black=find('STUDY_GP09_gas_lower_riser_').data.materials[0]
def signature(o):
 return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],list(o.matrix_world))).encode()).hexdigest()
protected={o.name:signature(o) for o in s.objects if o.type=='MESH' and o.name not in excluded}
collection=old[0].users_collection[0]
for o in old:bpy.data.objects.remove(o,do_unlink=True)
def meta(o):
 o['source']='References/GooglePanoramas20261113/GP-09.png';o['status']='qualitative_source_candidate_NOT_MEASURED';o['registered_on_house4']=False
def tube(name,points,radius,material):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=radius;c.bevel_resolution=3;c.use_fill_caps=True;sp=c.splines.new('POLY');sp.points.add(len(points)-1)
 for p,xyz in zip(sp.points,points):p.co=(*xyz,1)
 o=bpy.data.objects.new(name,c);collection.objects.link(o);c.materials.append(material);meta(o);return o
pts=[(.3,99.86,2.5),(.78,99.86,2.5),(.85,99.86,2.49),(.96,99.86,2.455),(1.04,99.86,2.45),(5.4,99.86,2.45)]
pts += [(5.4+.14*math.cos(a),99.86,2.59+.14*math.sin(a)) for a in [-math.pi/2+i*math.pi/32 for i in range(1,17)]]
pts += [(5.54,99.86,3.12)]
pts += [(5.68+.14*math.cos(a),99.86,3.12+.14*math.sin(a)) for a in [math.pi-i*math.pi/32 for i in range(1,17)]]
pts += [(5.9,99.86,3.26)]
main=tube('STUDY_GP09_gas_main_right_upturn_PRIOR',pts,.03,yellow)
# Rounded vertical body and left-facing small stem are qualitative source features.
profile=[(1.18,.03),(1.20,.043),(1.23,.052),(1.34,.052),(1.38,.043),(1.40,.03)];verts=[];faces=[];n=32
for z,r in profile:verts += [(3.6+r*math.cos(2*math.pi*i/n),99.86+r*math.sin(2*math.pi*i/n),z) for i in range(n)]
for j in range(len(profile)-1):
 for i in range(n):a=j*n+i;b=j*n+(i+1)%n;faces.append((a,b,b+n,a+n))
faces += [tuple(reversed(range(n))),tuple((len(profile)-1)*n+i for i in range(n))]
mesh=bpy.data.meshes.new('GP09_rounded_valve_body');mesh.from_pydata(verts,[],faces);mesh.update();body=bpy.data.objects.new('STUDY_GP09_valve_rounded_body_PRIOR',mesh);collection.objects.link(body);mesh.materials.append(yellow);meta(body)
for f in mesh.polygons:f.use_smooth=len(f.vertices)==4
tube('STUDY_GP09_valve_left_stub_PRIOR',[(3.49,99.86,1.29),(3.6,99.86,1.29)],.018,yellow)
tube('STUDY_GP09_branch_dark_band_PRIOR',[(3.6,99.86,1.40),(3.6,99.86,1.53)],.031,black)
bpy.context.view_layer.update();assert all(signature(bpy.data.objects[name])==sig for name,sig in protected.items())
assert all(math.isfinite(c) for p in pts for c in p)
assert min(p[1] for p in pts)+.03<100 # reference wall front plane
assert abs(pts[0][2]-2.5)<1e-8 and abs(pts[-1][2]-3.26)<1e-8
# Existing identical camera frames both candidate versions; no source-camera calibration implied.
s.render.filepath=str(out/'refined.png');s.render.resolution_percentage=100
target=R/'ArtSource/Blender/Studies/GP09PipeRefinedCandidate.blend';bpy.ops.wm.save_as_mainfile(filepath=str(target));bpy.ops.render.render(write_still=True)
record={'task':'H4-006','source_sha256':original_sha,'source_preserved':sha(src)==original_sha,'output':str(target.relative_to(R)),'protected_meshes_unchanged':len(protected),'source':'References/GooglePanoramas20261113/GP-09.png','changes':['right upturn with two elbows','rounded narrower valve body and left-facing stub','short dark band above valve'],'new_model_priors_m':{'right_upturn_top':3.26,'elbow_radius':.14,'valve_max_diameter':.104,'valve_body_height':.22,'stub_length':.11,'stub_diameter':.036,'dark_band_length':.13},'limits':['No metric size measured from source','Proxy positions/heights remain illustrative','Basement cover orientation/proportions unresolved','Not registered or installed on production house4','Camera identical to prior local review, not source matched'],'human_acceptance':'pending'}
(out/'receipt.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print('GP09_REFINEMENT',json.dumps(record))
