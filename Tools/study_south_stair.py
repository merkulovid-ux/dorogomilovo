"""Reversible south lower massing study; no production writes."""
from pathlib import Path
import bpy,json,hashlib,bmesh,sys
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
production=ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend'
source=ROOT/'ArtSource/Blender/Studies/SouthLowerDetailsCandidate.blend'
target=ROOT/'ArtSource/Blender/Studies/SouthLowerMassingCandidate.blend'
if '--lower-profile-v2' in sys.argv:target=ROOT/'ArtSource/Blender/Studies/SouthLowerMassingCandidateV2.blend'
assert not target.exists()
before=hashlib.sha256(production.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(source))
old={o.name:tuple(v for row in o.matrix_world for v in row) for o in bpy.context.scene.objects}
d=json.loads((ROOT/'References/OSM/district-normalized.json').read_text(encoding='utf-8'))
f=next(f for f in d['features'] if f['id']=='way/35815252')
r=[Vector((x,y,0)) for x,y in f['rectangle'][:4]]
edges=[(r[(i+1)%4]-r[i]).length for i in range(4)];i=max(range(4),key=lambda j:edges[j])
u=(r[(i+1)%4]-r[i]).normalized()
if u.y<0:u=-u
n=Vector((u.y,-u.x,0));out=-u;up=Vector((0,0,1));depth=min(edges);c=sum(r,Vector())/4;edge=c-u*(edges[i]/2+.08)
col=bpy.data.collections.new('House4 south massing study');bpy.context.scene.collection.children.link(col)
mat=bpy.data.materials.new('Study south orange plaster — estimated')
mat.diffuse_color=(.56,.23,.085,1);mat.use_nodes=True;mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.56,.23,.085,1)
created=[]
def prism(name,profile,a,b,material):
 verts=[tuple(edge+n*x+out*y+up*z) for y in [a,b] for x,z in profile];k=len(profile)
 faces=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)]
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);volume=bm.calc_volume(signed=True);bm.free();assert volume>0
 mesh.materials.append(material);obj=bpy.data.objects.new('House4 facade south study — '+name,mesh);col.objects.link(obj)
 obj['source_ids']='PANO-P001-B;PANO-P003-N0';obj['dimension_status']='candidate_model_prior_not_measurement';created.append({'name':obj.name,'volume':volume})
# Thin lower finish layer leaves existing ground windows unobscured.
prism('lower painted band',[(-depth/2,0),(depth/2,0),(depth/2,1.0),(-depth/2,1.0)],.015,.04,mat)
# Outer masonry cheek of descending basement stair. Open well and actual stairs remain unresolved.
stair_top=.95 if '--lower-profile-v2' in sys.argv else 2.25
prism('sloping stair cheek',[(-depth*.46,0),(depth*.10,0),(depth*.10,.25),(-depth*.34,stair_top),(-depth*.46,stair_top)],1.10,1.32,mat)
assert all(tuple(v for row in bpy.context.scene.objects[k].matrix_world for v in row)==v for k,v in old.items())
bpy.ops.wm.save_as_mainfile(filepath=str(target))
assert hashlib.sha256(production.read_bytes()).hexdigest()==before
receipt={'task':'H4-006','status':'study_not_promoted','source':str(source.relative_to(ROOT)),'target':str(target.relative_to(ROOT)),'production_unchanged':True,'production_sha256':before,'preserved_objects':len(old),'added':created,'priors_m':{'paint_height':1.0,'stair_cheek_projection':1.32,'stair_top':stair_top},'limits':['All new dimensions estimated; source presence verified, dimensions not measured','Stair well, gate, door and retail entrance not completed','Separate material is a study color, not calibrated production basecolor']}
out=ROOT/'Evidence/SouthLowerCandidate20261111/Massing';out=out/'V2' if '--lower-profile-v2' in sys.argv else out;out.mkdir(parents=True,exist_ok=True);(out/'receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print('SOUTH_MASSING_STUDY_READY',flush=True)
