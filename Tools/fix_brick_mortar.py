import bpy,json,shutil,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'ArtSource/Blender/District/Berezhkovskaya800.blend';O=R/'Evidence/UnityMaterials/before'
assert Path(bpy.data.filepath).resolve()==p.resolve()
O.mkdir(parents=True,exist_ok=True);backup=O/'Berezhkovskaya800-before-mortar.blend'
if not backup.exists():shutil.copy2(p,backup)
changes=[]
for name in ['Ochre brick','Light brick','Warm brick']:
    m=bpy.data.materials[name];b=next(n for n in m.node_tree.nodes if n.type=='BUMP')
    changes.append({'material':name,'old_invert':b.invert,'new_invert':True,'reason':'Brick Factor1atmortarmustdepressratherthanraisejoint; source palette unchanged'})
    b.invert=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p))
(R/'Evidence/UnityMaterials/mortar-fix.json').write_text(json.dumps({'changes':changes,'backup':str(backup.relative_to(R)),'master_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'physical_relief_depth_status':'existing model parameter, notmeasured; correctingheightdirectiononly'},indent=2),encoding='utf-8')
print('MORTAR_DIRECTION_FIXED3',flush=True)
