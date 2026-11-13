"""Independent geometry checks of a Higgsfield GLB against the sent public-data packet."""
from pathlib import Path
import sys,argparse,json,hashlib,bpy,bmesh
from mathutils import Vector
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'Tools/district_vendor'))
from shapely.geometry import Polygon
from shapely.ops import unary_union
ap=argparse.ArgumentParser();ap.add_argument('--glb',required=True);ap.add_argument('--out',required=True);a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);source=(R/a.glb).resolve();out=(R/a.out).resolve();assert source.is_relative_to(R) and out.is_relative_to(R);out.mkdir(parents=True,exist_ok=True)
packet=json.loads((R/'References/ExternalAI/dorogomilovo-layout-packet.json').read_text(encoding='utf-8'));bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(source));bpy.context.view_layer.update();rows=[];meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
for item in packet['objects']:
 ident=item['id']
 if ident in ['G-N','G-SW']:continue # originals may be hidden/excluded; validate union separately
 selected=[o for o in meshes if ident.lower() in o.name.lower() and o.name.startswith(('BLDG_','MAP_'))];expected=Polygon(item['xy_polygon_m']);polys=[];zs=[]
 for o in selected:
  verts=[o.matrix_world@v.co for v in o.data.vertices];zs += [v.z for v in verts]
  for face in o.data.polygons:
   xy=[(verts[i].x,verts[i].y) for i in face.vertices];poly=Polygon(xy)
   if poly.is_valid and poly.area>1e-8:polys.append(poly)
 row={'id':ident,'matched_meshes':[o.name for o in selected],'expected_area_m2':expected.area,'status':'missing'}
 if polys:
  actual=unary_union(polys);sym=actual.symmetric_difference(expected).area;distance=actual.hausdorff_distance(expected);row.update(status='pass_footprint' if distance<.01 and sym<.02 else 'footprint_mismatch',actual_area_m2=actual.area,symmetric_difference_m2=sym,hausdorff_m=distance,zmin=min(zs),zmax=max(zs))
  if 'height_prior_m' in item:row.update(requested_prior_m=item['height_prior_m'],height_error_m=abs(max(zs)-min(zs)-item['height_prior_m']))
 rows.append(row)
garage=[]
for o in meshes:
 if 'garages_connected' not in o.name.lower():continue
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-5)
 pending=set(bm.verts);components=0
 while pending:
  components+=1;stack=[pending.pop()]
  while stack:
   for edge in stack.pop().link_edges:
    for v in edge.verts:
     if v in pending:pending.remove(v);stack.append(v)
 verts=[o.matrix_world@v.co for v in bm.verts]
 garage.append(dict(name=o.name,components_after_seam_weld=components,nonmanifold_edges=sum(not e.is_manifold for e in bm.edges),volume_m3=abs(bm.calc_volume(signed=True))*abs(o.matrix_world.determinant()),bbox_min=[min(v[i] for v in verts) for i in range(3)],bbox_max=[max(v[i] for v in verts) for i in range(3)]));bm.free()
record={'task':'TOOLS-063','source':str(source.relative_to(R)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'mesh_objects':len(meshes),'objects':rows,'all_building_and_playground_footprints_pass':all(x['status']=='pass_footprint' for x in rows),'garage_union':garage,'limits':['This checks reproduction of supplied map/candidate polygons, not geodetic accuracy','Name matching must be inspected; missing names are not a geometry diagnosis','Height priors remain unverified real-world values','Garage topology checked after welding GLB normal/UV seams at1e-5m; shape fidelity separate']};(out/'geometry-validation.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print('LAYOUT_CHECK',[(x['id'],x['status']) for x in rows]);print('GARAGE_CHECK',garage);bpy.ops.wm.save_as_mainfile(filepath=str(out/'imported-scene.blend'))
