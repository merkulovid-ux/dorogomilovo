import bpy, addon_utils, ssl, struct, json, io, math
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'Evidence/ToolSmoke';out.mkdir(exist_ok=True)
for name in ['fspy_blender','BlenderGIS']:
 assert addon_utils.check(name)[1],name+' not enabled after restart'
assert ssl._create_default_https_context is ssl.create_default_context
# A benign known camera verifies the importer, including its background image.
image=io.BytesIO();Image.new('RGB',(32,24),(120,160,180)).save(image,format='PNG')
state={'cameraParameters':{'principalPoint':{'x':0,'y':0},'horizontalFieldOfView':1.2,'cameraTransform':{'rows':[[1,0,0,1],[0,1,0,2],[0,0,1,3],[0,0,0,1]]},'imageWidth':32,'imageHeight':24},'calibrationSettingsBase':{'referenceDistanceUnit':'Meters'}}
payload=json.dumps(state).encode();img=image.getvalue();fixture=out/'known-camera.fspy'
fixture.write_bytes(struct.pack('<IIII',2037412710,1,len(payload),len(img))+payload+img)
result=bpy.ops.fspy_blender.import_project(filepath=str(fixture),import_background_image=True)
assert result=={'FINISHED'},result
camera=bpy.data.objects['known-camera.fspy'];assert camera.type=='CAMERA'
assert (camera.location.x,camera.location.y,camera.location.z)==(1,2,3)
assert abs(camera.data.angle-1.2)<.001
assert bpy.context.scene.render.resolution_x==32
assert camera.data.background_images and camera.data.background_images[0].image.packed_file
# Offline vector import needs no API account or remote map service.
osm=out/'known-building.osm'
osm.write_text('''<osm version="0.6"><bounds minlat="55.7400" minlon="37.5670" maxlat="55.7402" maxlon="37.5672"/><node id="1" lat="55.7400" lon="37.5670"/><node id="2" lat="55.7400" lon="37.5672"/><node id="3" lat="55.7402" lon="37.5672"/><node id="4" lat="55.7402" lon="37.5670"/><way id="10"><nd ref="1"/><nd ref="2"/><nd ref="3"/><nd ref="4"/><nd ref="1"/><tag k="building" v="yes"/><tag k="height" v="9"/></way></osm>''',encoding='utf-8')
before=set(o.name for o in bpy.data.objects)
from BlenderGIS.operators import io_import_osm
io_import_osm.OSMTAGS=io_import_osm.getTags()
result=bpy.ops.importgis.osm_file(filepath=str(osm),featureType={'way'},filterTags={'building'})
assert result=={'FINISHED'},result
new=[o for o in bpy.data.objects if o.name not in before and o.type=='MESH'];assert new
report={'Blender':bpy.app.version_string,'fSpy_import':'passed camera transform/FOV/background','BlenderGIS':'passed offline building import','TLS_verification':'preserved','GIS_objects':[o.name for o in new]}
(ROOT/'Evidence/blender-addon-smoke.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('TOOL_SMOKE_PASSED',report)
