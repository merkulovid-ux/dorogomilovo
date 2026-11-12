"""Read-only neutral geometry views at recorded panorama camera candidates."""
from pathlib import Path
import json, hashlib, math, sys
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
PRODUCTION=ROOT/'ArtSource/Blender/District/Berezhkovskaya800.blend'
MASTER=PRODUCTION
if '--lower-candidate' in sys.argv:MASTER=ROOT/'ArtSource/Blender/Studies/SouthLowerDetailsCandidate.blend'
if '--massing-candidate' in sys.argv:MASTER=ROOT/'ArtSource/Blender/Studies/SouthLowerMassingCandidate.blend'
if '--massing-v2' in sys.argv:MASTER=ROOT/'ArtSource/Blender/Studies/SouthLowerMassingCandidateV2.blend'
production_before=hashlib.sha256(PRODUCTION.read_bytes()).hexdigest()
OUT=ROOT/'Evidence/FacadeCorrespondence20261111'
if '--south-after' in sys.argv:OUT=ROOT/'Evidence/SouthGableIncrement20261111/After'
if '--lower-candidate' in sys.argv:OUT=ROOT/'Evidence/SouthLowerCandidate20261111/RenderReview'
if '--massing-candidate' in sys.argv:OUT=ROOT/'Evidence/SouthLowerCandidate20261111/Massing/RenderReview'
if '--massing-v2' in sys.argv:OUT=ROOT/'Evidence/SouthLowerCandidate20261111/Massing/V2/RenderReview'
if '--source-fov-control' in sys.argv:OUT=ROOT/'Evidence/SouthLowerCandidate20261111/Massing/V2/SourceCameraControl'
OUT.mkdir(parents=True,exist_ok=True)
before=hashlib.sha256(MASTER.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
scene=bpy.context.scene
# Isolate actual house meshes for an unobstructed structural review.
for obj in scene.objects:
    keep=(obj.get('osm_id')=='way/35815252' or obj.name.startswith(('House4 facade','House4 entrance','House4 address')))
    if obj.type!='CAMERA':obj.hide_render=not keep
scene.render.engine='BLENDER_WORKBENCH'
scene.render.resolution_x=1536;scene.render.resolution_y=471;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.display.shading.light='STUDIO';scene.display.shading.color_type='SINGLE'
scene.display.shading.single_color=(.62,.62,.62)
scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
scene.display.shading.cavity_type='BOTH'
scene.display.shading.background_type='WORLD';scene.world.color=(.15,.15,.15)
scene.render.film_transparent=False
camera_data=bpy.data.cameras.new('Read-only geometry review')
camera=bpy.data.objects.new('Read-only geometry review',camera_data);scene.collection.objects.link(camera);scene.camera=camera
camera_data.sensor_fit='HORIZONTAL';camera_data.sensor_width=36
camera_data.lens=36/(2*math.tan(math.radians(123.952185)/2));camera_data.clip_start=.05;camera_data.clip_end=1500
views=json.loads((ROOT/'References/PanoramaAudit20261110/view-index.json').read_text(encoding='utf-8'))['views']
records=[]
pairs=[('PANO-P001-B','south-gable-neutral'),('PANO-P008-W','north-gable-neutral')]
if '--source-fov-control' in sys.argv:pairs=[('PANO-P001-B','south-source-fov'),('PANO-P003-N0','south-second-point')]
for sid,name in pairs:
    source=next(r for r in views if r['id']==sid)
    lon,lat=source['camera_lonlat'];yaw,pitch=map(math.radians,source['direction_yaw_pitch_deg'])
    hfov=source['span_deg'][0] if '--source-fov-control' in sys.argv else 123.952185
    camera_data.lens=36/(2*math.tan(math.radians(hfov)/2))
    camera.location=((lon-37.567339)*111320*math.cos(math.radians(55.740482)),(lat-55.740482)*111320,2)
    forward=Vector((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
    camera.rotation_euler=forward.to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True)
    records.append({'source_id':sid,'source_path':source['path'],'source_camera_lonlat':source['camera_lonlat'],
                    'yaw_pitch_deg':source['direction_yaw_pitch_deg'],'model_camera_m':list(camera.location),
                    'camera_height_status':'2m arbitrary diagnostic prior; not measured panorama height',
                    'render':(OUT/(name+'.png')).relative_to(ROOT).as_posix(),'pixels':[1536,471],
                    'horizontal_fov_deg':hfov,'mode':'Workbench neutral single color; material appearance not evaluated'})
after=hashlib.sha256(MASTER.read_bytes()).hexdigest();assert before==after
assert production_before==hashlib.sha256(PRODUCTION.read_bytes()).hexdigest()
(OUT/'gable-geometry-review.json').write_text(json.dumps({'task':'H4-006' if any(x in sys.argv for x in ['--lower-candidate','--massing-candidate','--massing-v2']) else 'H4-002','production_unchanged':True,'input_blend':MASTER.relative_to(ROOT).as_posix(),'source_master_sha256':before,'source_unchanged':True,
 'views':records,'limits':['Unfitted camera candidates, panorama projection and ground height uncertain.',
 'Non-house objects hidden only in unsaved render session. No game/export/source changes.',
 'Neutral geometry views cannot assess brick color/PBR or establish exact dimensions.']},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('GABLE_GEOMETRY_RENDERS_READY',flush=True)
