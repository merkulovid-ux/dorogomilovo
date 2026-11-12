"""Read-only actual master recess-island audit; not physical measurement."""
from pathlib import Path
import bpy,bmesh,json,hashlib,collections
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];master=ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend';before=hashlib.sha256(master.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(master))
d=json.loads((ROOT/'References/OSM/district-normalized.json').read_text(encoding='utf-8'));f=next(f for f in d['features'] if f['id']=='way/35815252');r=[Vector((x,y,0)) for x,y in f['rectangle'][:4]];i=max(range(4),key=lambda j:(r[(j+1)%4]-r[j]).length);u=(r[(i+1)%4]-r[i]).normalized()
if u.y<0:u=-u
rear=Vector((-u.y,u.x,0));c=sum(r,Vector())/4;depth=min((r[(j+1)%4]-r[j]).length for j in range(4));records=[];meshes=[]
for obj in bpy.context.scene.objects:
 if obj.type!='MESH' or not obj.name.startswith('House4 facade'):continue
 if not any(m and m.name=='Recess' for m in obj.data.materials):continue
 meshes.append(obj.name);bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=0.00001);unseen=set(bm.verts)
 while unseen:
  seed=unseen.pop();component={seed};stack=[seed]
  while stack:
   v=stack.pop()
   for edge in v.link_edges:
    w=edge.other_vert(v)
    if w in unseen:unseen.remove(w);component.add(w);stack.append(w)
  coords=[obj.matrix_world@v.co for v in component];xs=[(v-c).dot(u) for v in coords];ys=[(v-c).dot(rear) for v in coords];zs=[v.z for v in coords];w=max(xs)-min(xs);h=max(zs)-min(zs)
  if min(ys)>depth/2-.15 and max(ys)-min(ys)<.4 and .5<w<2.3 and .5<h<2.5:
   records.append({'object':obj.name,'axis_center_m':(min(xs)+max(xs))/2,'z_center_m':(min(zs)+max(zs))/2,'recess_outer_width_m':w,'recess_outer_height_m':h,'vertices':len(coords)})
 bm.free()
assert hashlib.sha256(master.read_bytes()).hexdigest()==before
records.sort(key=lambda r:(round(r['z_center_m'],2),r['axis_center_m']))
out={'task':'H4-003','master_sha256':before,'source_unchanged':True,'method':'In-memory weld1e-5 and connected recess islands; actual master mesh projected on OSM-derived house axes','limits':['Recess outer dimensions include trim allowance; not clear glazing width','Window candidate filter may include other openings; no photo correspondence yet','Mesh measurements are model dimensions, not surveyed building data'],'objects':meshes,'candidate_count':len(records),'width_histogram':dict(collections.Counter(str(round(r['recess_outer_width_m'],3)) for r in records)),'candidates':records}
path=ROOT/'References/Facade/courtyard-window-actual-mesh-audit.json';path.write_text(json.dumps(out,indent=2),encoding='utf-8');print('REAR_WINDOW_MESH_AUDIT',len(records),out['width_histogram'],flush=True)
