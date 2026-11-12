"""Run using Blender; reviewed local copies only, no runtime downloads."""
import bpy, shutil, json, hashlib, ssl, addon_utils
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
scripts=Path(bpy.utils.user_resource('SCRIPTS',create=True))
addons=scripts/'addons';addons.mkdir(exist_ok=True)
report={'blender':bpy.app.version_string,'addons':[],'changes':[]}
for name,source in [('fspy_blender','fspy/fspy_blender'),('BlenderGIS','BlenderGIS')]:
 target=addons/name
 if target.exists():
  raise RuntimeError('Existing addon requires comparison before replacement: '+str(target))
 shutil.copytree(ROOT/'Tools/ThirdParty'/source,target)
 if name=='BlenderGIS':
  p=target/'__init__.py';s=p.read_text(encoding='utf-8')
  start=s.index('import ssl\n');end=s.index('#from .core.checkdeps',start)
  s=s[:start]+'# Local patch: preserve the verified default TLS context.\n'+s[end:]
  p.write_text(s,encoding='utf-8')
  p=target/'core/checkdeps.py';s=p.read_text(encoding='utf-8');start=s.index('#Imageio freeimage plugin')
  p.write_text(s[:start]+'# Local patch: use Pillow; do not auto-download FreeImage binaries.\nHAS_IMGIO = False\n',encoding='utf-8')
  report['changes']+=['BlenderGIS: removed global TLS verification bypass','BlenderGIS: disabled implicit FreeImage binary download; use Pillow']
 bpy.utils.refresh_script_paths()
 addon_utils.modules_refresh()
 module=addon_utils.enable(name,default_set=True,persistent=True)
 if module is None:raise RuntimeError('Could not enable '+name)
 report['addons'].append({'module':name,'path':str(target),'version':module.bl_info.get('version'),'enabled':True})
assert ssl._create_default_https_context is ssl.create_default_context
bpy.ops.wm.save_userpref()
(ROOT/'Evidence/blender-addon-install.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('ADDONS_INSTALLED',report)
