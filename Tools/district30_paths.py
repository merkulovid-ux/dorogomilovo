"""Blender -b Context/District30Context.blend --python-exit-code 1 -P Tools/district30_paths.py"""
import bpy,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
root=Path.cwd()
sys.path.append(str(root/'Tools/district_vendor'))
from shapely import union_all,constrained_delaunay_triangles,set_precision
from shapely.geometry import shape,Polygon,box
sc=bpy.context.scene
out=root/'Evidence/Sprint30/PathsV2'
out.mkdir(exist_ok=True)
src=Path(bpy.data.filepath)
dest=out/'District30Paths.blend'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert not dest.exists() and sha(src)==json.loads((out.parent/'Context/ledger.json').read_bytes())['sha']
data=root/'References/OSM/district-normalized.json'
features=json.loads(data.read_bytes())['features']
def merge(gs):
 return union_all([set_precision(g,0.001) for g in gs])
def surface(o,z):
 pts=[o.matrix_world@v.co for v in o.data.vertices]
 return merge(Polygon([(pts[i].x,pts[i].y) for i in p.vertices]) for p in o.data.polygons if all(abs(pts[i].z-z)<.0001 for i in p.vertices))
old=sc.objects['District Paving']
assert old.hide_render
roads=surface(sc.objects['District Asphalt'],.05)
prior=surface(old,.05)
paths={}
mask=[]
for f in features:
 t=f['tags']
 g=shape(f['geometry'])
 if 'Polygon' in g.geom_type and ('building' in t or t.get('natural')=='water'):
  mask.append(g.buffer(.025))
 if t.get('highway')!='footway' or 'LineString' not in g.geom_type:continue
 if any(t.get(k) for k in ('layer','bridge','tunnel','indoor','covered')) or t.get('location')=='underground':continue
 try:w=float(t['width'].split()[0])
 except (KeyError,ValueError):w=2.3
 paths[f['id']]=g.buffer(w/2,quad_segs=4,cap_style='flat')
# Keep custom roadway and promenade, preserve their edge.
for o in sc.objects:
 if o.hide_render:continue
 if o.name.startswith('ENV003E :: Roadway'):mask.extend(surface(o,z) for z in (.068,.07,.088))
 if o.name.startswith('ENV003C :: Berezhkovskaya Promenade'):mask.append(surface(o,.06))
blocked=merge(mask+[roads])
mapped=merge(paths.values()).intersection(box(-400,-400,400,400)).difference(blocked)
# Retain original ground-level footprint and fill only small wedges at bends.
geo=mapped.intersection(prior.buffer(.12,quad_segs=2))
geo=merge(p for p in geo.geoms if p.area>.15)
assert geo.is_valid and geo.intersection(blocked).area<.01
verts={}
faces=[]
for tri in constrained_delaunay_triangles(geo).geoms:
 coords=list(tri.exterior.coords)[:3]
 if not tri.exterior.is_ccw:coords.reverse()
 faces.append([verts.setdefault((x,y,.05),len(verts)) for x,y in coords])
name='S30 | Mapped walks'
mesh=bpy.data.meshes.new(name)
mesh.from_pydata(list(verts),[],faces)
mesh.update()
assert not mesh.validate() and all(p.normal.z>.99 for p in mesh.polygons)
mat=bpy.data.materials.new(name)
mat.diffuse_color=(.38,.355,.32,1)
mesh.materials.append(mat)
obj=bpy.data.objects.new(name,mesh)
sc.collection.objects.link(obj)
obj['source']='© OpenStreetMap contributors ODbL 1.0 | https://www.openstreetmap.org/copyright'
old.hide_viewport=True
active=[k for k,p in paths.items() if p.intersection(geo).area>.15]
assert 'way/1043652654' in active and len(active)>90
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
r=dict(parent=sha(src),sha=sha(dest),source=sha(data),osm=active,area=geo.area,triangles=len(faces),added_at_bends=geo.difference(prior).area)
(out/'ledger.json').write_text(json.dumps(r,indent=2))
print('SUCCESS',len(active),geo.area,len(faces))