"""Independent CPU geometry check on actual exported reconstruction; no network/data upload."""
from pathlib import Path
import json,copy
import numpy as np
import open3d as o3d
import trimesh
R=Path(__file__).resolve().parents[1];out=R/'Evidence/ToolIntegration20261114';out.mkdir(parents=True,exist_ok=True)
src=R/'ArtSource/ExternalStudies/Higgsfield/DorogomilovoGarageReviewR8.glb';scene=trimesh.load(src,force='scene');name=next(k for k in scene.graph.nodes_geometry if 'garages_connected' in k.lower());transform,geom=scene.graph[name];tm=scene.geometry[geom].copy();tm.apply_transform(transform)
m=o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(tm.vertices),o3d.utility.Vector3iVector(tm.faces));m.remove_duplicated_vertices();components,counts,areas=m.cluster_connected_triangles();component_count=len(counts)
assert component_count==1 and m.is_edge_manifold(allow_boundary_edges=False)
o3d.utility.random.seed(4);cloud=m.sample_points_uniformly(2000);shifted=copy.deepcopy(cloud);shifted.translate((.08,-.03,.02));reg=o3d.pipelines.registration.registration_icp(shifted,cloud,.25,np.eye(4),o3d.pipelines.registration.TransformationEstimationPointToPoint(),o3d.pipelines.registration.ICPConvergenceCriteria(max_iteration=60))
assert reg.fitness>.99 and reg.inlier_rmse<1e-4
o3d.io.write_point_cloud(str(out/'garage-reference-cloud.ply'),cloud)
r={'status':'actual_geometry_and_cpu_registration_pass','open3d':o3d.__version__,'source':str(src.relative_to(R)),'garage_components':component_count,'edge_manifold_closed':True,'synthetic_shift_recovery_fitness':reg.fitness,'synthetic_shift_recovery_rmse_m':reg.inlier_rmse,'limits':['Actual source mesh topology verified; shift recovery is a synthetic control, not alignment to real photos','No claim of survey geometry, actual courtyard registration or current GPU support']}
(out/'open3d-check.json').write_text(json.dumps(r,indent=2),encoding='utf-8');print(r)
