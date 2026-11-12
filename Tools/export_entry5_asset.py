"""Export isolated entrance study with verified FBX axes and explicit PBR v2 contract."""
from pathlib import Path
import bpy,sys,json,hashlib,argparse
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Tools'))
from blender_export import export_fbx
parser=argparse.ArgumentParser();parser.add_argument('--source',default='ArtSource/Blender/Studies/Entry5ContextCandidateV3.blend');parser.add_argument('--output',default='Assets/Game/Art/Studies/Entry5');args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []);source=(ROOT/args.source).resolve();assert source.is_relative_to(ROOT);before=hashlib.sha256(source.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(source));out=(ROOT/args.output).resolve();assert out.is_relative_to(ROOT);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='DESELECT');objects=[o for o in bpy.context.scene.objects if o.type=='MESH'];materials={};points=[]
for obj in objects:
 obj.select_set(True);points.extend([obj.matrix_world@Vector(v) for v in obj.bound_box])
 for m in obj.data.materials:
  if m and m.name not in materials:materials[m.name]={'name':m.name,'color':list(m.diffuse_color),'roughness':.8,'metallic':0,'alpha':float(m.diffuse_color[3]),'alpha_mode':'OPAQUE','original_brick':False}
export_fbx(out/'Entry5Context.fbx')
manifest={'schema_version':2,'color_space':'linear','material_profile':'fbx_urp_explicit_pbr_v2','materials':list(materials.values()),'mesh_count':len(objects),'bounds_min':[min(v[i] for v in points) for i in range(3)],'bounds_max':[max(v[i] for v in points) for i in range(3)],'source':source.relative_to(ROOT).as_posix(),'source_sha256':before,'limits':'Isolated candidate geometry and flat study materials; no house placement or survey acceptance'}
(out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');assert hashlib.sha256(source.read_bytes()).hexdigest()==before;print('ENTRY5_FBX_READY',len(objects),len(materials),flush=True)
