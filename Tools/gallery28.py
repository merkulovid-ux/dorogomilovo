"""Run against the saved Sprint27 copy. Isolate the four gallery openings."""
from pathlib import Path
import bpy,bmesh,sys,json
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
import courtyard_frame as cf
out=Path.cwd()/'Evidence/Sprint28'
scene=bpy.context.scene
assert Path(bpy.data.filepath).name=='District27.blend'
removed={}
for label in ['Frame','Brown frame','Frame white','Curtain','Glass','Glass pale','Glass dark','Recess']:
    obj=scene.objects['House4 facade — '+label]
    b=bmesh.new()
    b.from_mesh(obj.data)
    dead=[]
    for f in b.faces:
        pts=[cf.world_to_sdz(obj.matrix_world@v.co) for v in f.verts]
        if all((28.08<s<29.49 or 31.10<s<32.82) and -.07<d<.27 and
               (24.07<z<25.78 or 27.32<z<29.03) for s,d,z in pts):
            dead.append(f)
    removed[obj.name]=len(dead)
    assert dead and len(dead)%6==0,(label,len(dead))
    bmesh.ops.delete(b,geom=dead,context='FACES')
    b.to_mesh(obj.data)
    b.free()
assert sum(removed.values())==198,removed
door=scene.objects['REF066FDoors']
# Extend lower glass to the head and eliminate the former sill bar.
b=bmesh.new()
b.from_mesh(door.data)
bars=[]
for v in b.verts:
    s,d,z=cf.world_to_sdz(door.matrix_world@v.co)
    floor=23.41 if z<26.5 else 26.66
    if .11<d<.161 and abs(z-floor-.845)<.001:
        v.co.z+=1.38
    elif .143<d<.20 and abs(abs(z-floor-.78)-.027)<.001:
        bars.append(v)
assert len(bars)==32,len(bars)
bmesh.ops.delete(b,geom=bars,context='VERTS')
b.to_mesh(door.data)
b.free()
(out/'cuts.json').write_text(json.dumps(removed,ensure_ascii=False),encoding='utf8')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Gallery28.blend'),copy=True,compress=True)
for o in scene.objects:
    if o.name.startswith("Season_Summer"):o.hide_render=True
    if o.name.startswith("Season_Winter"):o.hide_render=False
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_cavity=True
scene.render.resolution_x=900
scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('F28',bpy.data.cameras.new('F28'))
scene.collection.objects.link(cam)
scene.camera=cam
cam.data.sensor_fit='VERTICAL'
for v in json.loads(Path('Evidence/Sprint27/Visual/views.json').read_text())['views']:
    if v['name'] not in ['F_face','F_close']:continue
    cam.data.angle_y=v['fov']*3.14159265/180
    cam.location=v['eye']
    cam.rotation_euler=(Vector(v['aim'])-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/('b_'+v['name']+'.png'))
    bpy.ops.render.render(write_still=True)
