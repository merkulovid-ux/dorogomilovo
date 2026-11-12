from pathlib import Path
import bpy,json,hashlib,bmesh
from mathutils import Vector
R=Path(__file__).resolve().parents[1];src=R/'ArtSource/Blender/Studies/Entry5ConsolidatedV8.blend';sha=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(src));sc=bpy.context.scene;bpy.context.view_layer.update();out=R/'Evidence/House4EntryScreen20261113/V2';out.mkdir(parents=True,exist_ok=True)
def bb(o):
 p=[o.matrix_world@Vector(v) for v in o.bound_box];return [min(v[i] for v in p) for i in range(3)],[max(v[i] for v in p) for i in range(3)]
old=[o for o in sc.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.split('.')[0]=='Light brick'];assert len(old)>30
mat=old[0].data.materials[0];xlo=min(bb(o)[0][0] for o in old);xhi=max(bb(o)[1][0] for o in old);ylo=min(bb(o)[0][1] for o in old);yhi=max(bb(o)[1][1] for o in old);zlo=bb(bpy.data.objects['Ground proxy'])[1][2];canopy=next(o for o in sc.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.split('.')[0]=='Concrete');zhi=bb(canopy)[0][2]
for o in old:bpy.data.objects.remove(o,do_unlink=True)
width=yhi-ylo;height=zhi-zlo;holes=[]
solid_return_prior=.55;perforated_width=width-solid_return_prior
# Source07 supports a solid board mounting region; exact depth remains a candidate.
board_parts=[o for o in sc.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.split('.')[0] in ['Signboard','Curtain']]
assert len(board_parts)==3
for part in board_parts:part.location.y+=(yhi-solid_return_prior/2)-(-.65)
# Hole arrangement is source-shaped, exact count/measurements remain provisional.
for row in range(13):
 for center in ([.22,.78] if row%2==0 else [.5]):
  cy=ylo+perforated_width*center;cz=zlo+height*(.09+row*.066);holes.append((cy-.065,cy+.065,cz-.09,cz+.09))
y=sorted(set([ylo,yhi]+[v for h in holes for v in h[:2]]));z=sorted(set([zlo,zhi]+[v for h in holes for v in h[2:]]));filled=set()
for j in range(len(y)-1):
 for k in range(len(z)-1):
  cy=(y[j]+y[j+1])/2;cz=(z[k]+z[k+1])/2
  if not any(a<cy<b and c<cz<d for a,b,c,d in holes):filled.add((j,k))
verts=[];faces=[];lookup={}
def face(ps):
 ids=[]
 for p in ps:
  if p not in lookup:lookup[p]=len(verts);verts.append(p)
  ids.append(lookup[p])
 faces.append(ids)
for j,k in filled:
 a,b=y[j:j+2];c,d=z[k:k+2];face([(xlo,a,c),(xlo,a,d),(xlo,b,d),(xlo,b,c)]);face([(xhi,a,c),(xhi,b,c),(xhi,b,d),(xhi,a,d)])
 if (j-1,k) not in filled:face([(xlo,a,c),(xhi,a,c),(xhi,a,d),(xlo,a,d)])
 if (j+1,k) not in filled:face([(xlo,b,c),(xlo,b,d),(xhi,b,d),(xhi,b,c)])
 if (j,k-1) not in filled:face([(xlo,a,c),(xlo,b,c),(xhi,b,c),(xhi,a,c)])
 if (j,k+1) not in filled:face([(xlo,a,d),(xhi,a,d),(xhi,b,d),(xlo,b,d)])
mesh=bpy.data.meshes.new('Continuous masonry with isolated apertures');mesh.from_pydata(verts,[],faces);mesh.update();ob=bpy.data.objects.new('House4 continuous perforated entry wall CANDIDATE',mesh);sc.collection.objects.link(ob);mesh.materials.append(mat)
bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);nonmanifold=sum(not e.is_manifold for e in bm.edges);assert nonmanifold==0,nonmanifold;bm.to_mesh(mesh);bm.free()
# Camera toward broad perforated face and door.
cam=sc.camera;cam.location=(-5,-7,3.0);cam.rotation_euler=(Vector((.5,-.4,1.8))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP';cam.data.lens=45;sc.render.resolution_x=1200;sc.render.resolution_y=1000;sc.render.filepath=str(out/'corrected-wall.png');bpy.ops.render.render(write_still=True)
target=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV2.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
(out/'receipt.json').write_text(json.dumps({'task':'H4-005','source_ids':['REF-023','user-photo-20261113-screen'],'old_candidate_preserved_sha256':sha,'old_candidate_reuse':'House8 per user','removed_separate_blocks':len(old),'replacement_meshes':1,'nonmanifold_edges':nonmanifold,'solid_return_depth_prior':solid_return_prior,'board_parts_relocated':len(board_parts),'hole_count_candidate':len(holes),'shape':'continuous solid wall with discrete staggered rectangular through-openings; no open horizontal courses','limits':['Hole count/positions and dimensions provisional from existing envelope; not surveyed','House4 source identification and door details must be revalidated after user house8 attribution','Solid return depth and board registration remain provisional; source-facing camera match required','No production scene replacement']},indent=2),encoding='utf-8')
