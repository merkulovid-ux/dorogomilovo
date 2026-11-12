"""Independent Trimesh check of the actual Blender glTF geometry export."""
import json
from pathlib import Path
import numpy as np,trimesh
from dimension_library import DimensionLibrary
ROOT=Path(__file__).resolve().parents[1]
scene=trimesh.load_scene(ROOT/'Evidence/DistrictFidelity/House4Courtyard-geometry.glb',process=False)
node=next(n for n in scene.graph.nodes_geometry if n=='Бережковская набережная 4')
transform,geometry=scene.graph[node];mesh=scene.geometry[geometry].copy();mesh.apply_transform(transform)
# Blender Z-up -> glTF Y-up is (x,z,-y). Convert back before using map axes.
v=np.column_stack((mesh.vertices[:,0],-mesh.vertices[:,2],mesh.vertices[:,1]))
data=json.loads((ROOT/'References/OSM/district-normalized.json').read_text(encoding='utf-8'))
house=next(f for f in data['features'] if f['id']=='way/35815252');rect=np.asarray(house['rectangle'][:4]);edges=np.roll(rect,-1,axis=0)-rect
u=edges[np.argmax(np.linalg.norm(edges,axis=1))];u/=np.linalg.norm(u);n=np.array([u[1],-u[0]])
lib=DimensionLibrary();checks=[lib.compare('house4.length',float(np.ptp(v[:,:2]@u))),lib.compare('house4.depth',float(np.ptp(v[:,:2]@n))),lib.compare('house4.height',float(np.ptp(v[:,2])))]
assert all(c['model_matches_library'] for c in checks),checks
assert all(np.isfinite(m.vertices).all() for m in scene.geometry.values())
result={'reader':'trimesh '+trimesh.__version__,'meshes':len(scene.geometry),'geometry_nodes':len(scene.graph.nodes_geometry),'checks':checks,'nonfinite_vertices':False,'limits':'Geometry-only GLB; does not validate procedural-material transfer or real-world metric accuracy.'}
(ROOT/'Evidence/DistrictFidelity/export-geometry-check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('EXPORTED_GEOMETRY_PASS',[(c['key'],c['actual']) for c in checks])
