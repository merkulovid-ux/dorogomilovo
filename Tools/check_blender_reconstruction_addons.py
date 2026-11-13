"""Offline installed-add-on checks in factory Blender; no network/startup services."""
from pathlib import Path
import bpy,sys,json,math,hashlib,importlib
R=Path(__file__).resolve().parents[1];out=R/'Evidence/ToolIntegration20261114';out.mkdir(parents=True,exist_ok=True)
addons=Path.home()/'AppData/Roaming/Blender Foundation/Blender/5.2/scripts/addons';sys.path.insert(0,str(addons));r={}
try:
 import fspy_blender
 fspy_blender.register();fixture=R/'Tools/ThirdParty/fspy/test_data/canon5d_16mm.fspy'
 status=bpy.ops.fspy_blender.import_project(filepath=str(fixture),import_background_image=False)
 cameras=[o for o in bpy.context.scene.objects if o.type=='CAMERA'];assert status=={'FINISHED'} and cameras
 cam=cameras[-1];assert cam.data.lens>0 and all(math.isfinite(x) for row in cam.matrix_world for x in row)
 count=len(cameras);bpy.ops.fspy_blender.import_project(filepath=str(fixture),import_background_image=False);assert len([o for o in bpy.context.scene.objects if o.type=='CAMERA'])==count
 r['fspy']={'status':'pass_import_and_update','version':list(fspy_blender.bl_info['version']),'camera_lens_mm':cam.data.lens,'fixture':str(fixture.relative_to(R)),'limit':'Official fixture only; no actual house panorama calibrated'}
except Exception as e:r['fspy']={'status':'failed','error':repr(e)}
try:
 import BlenderGIS
 from BlenderGIS.geoscene import GeoScene
 # GeoScene numerical state works without starting web-map/UI operators.
 gs=GeoScene(bpy.context.scene);gs.crs='EPSG:3857';gs.setOriginPrj(4181900,7499600,synch=False)
 assert abs(gs.crsx-4181900)<1e-6 and abs(gs.crsy-7499600)<1e-6
 r['blendergis']={'status':'pass_local_geoscene','origin_projected_m':[gs.crsx,gs.crsy],'crs':str(gs.crs),'limit':'Offline coordinate state only; no online imagery/elevation download, no Blender5.2GUI operator acceptance'}
except Exception as e:r['blendergis']={'status':'failed','error':repr(e)}
bpy.ops.wm.save_as_mainfile(filepath=str(R/'ArtSource/Blender/Studies/ReconstructionAddonsCheck.blend'))
(out/'blender-addons.json').write_text(json.dumps(r,indent=2),encoding='utf-8');print('ADDON_CHECK',r)
