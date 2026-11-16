from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5Daylight20261116';out.mkdir(exist_ok=True)
src=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV12.blend';before=hashlib.sha256(src.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
for o in list(s.objects):
 if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
s.render.engine='CYCLES';s.cycles.samples=96;s.cycles.use_denoising=True;s.cycles.max_bounces=10;s.cycles.diffuse_bounces=5;s.cycles.transmission_bounces=6
s.world.use_nodes=True;n=s.world.node_tree.nodes;n.clear();sky=n.new('ShaderNodeTexSky');sky.sky_type='HOSEK_WILKIE';sky.sun_direction=(-.4,-.6,.7)
bg=n.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.18;bg.inputs['Color'].default_value=(.12,.22,.5,1);o=n.new('ShaderNodeOutputWorld');s.world.node_tree.links.new(sky.outputs[0],bg.inputs[0]);s.world.node_tree.links.new(bg.outputs[0],o.inputs[0])
data=bpy.data.lights.new('Broad overcast courtyard daylight','AREA');data.energy=450;data.color=(.85,.92,1);data.shape='DISK';data.size=7
light=bpy.data.objects.new(data.name,data);s.collection.objects.link(light);light.location=(-3,-4,6);light.rotation_euler=(Vector((.5,0,1.4))-light.location).to_track_quat('-Z','Y').to_euler()
s.view_settings.view_transform='AgX';s.view_settings.exposure=0;s.render.resolution_x=1200;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.camera.data.lens=43;s.render.image_settings.file_format='PNG';s.render.filepath=str(out/'entry5-daylight.png');bpy.ops.render.render(write_still=True)
target=R/'ArtSource/Blender/Studies/House4Entry5DaylightStudy.blend';bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(src.read_bytes()).hexdigest()==before
(out/'receipt.json').write_text(json.dumps(dict(source_sha256=before,engine='Cycles',samples=96,lighting='Daylight sky and broad cool-neutral area; AgX; diffuse GI; lamp unlit',limits='Presentation lighting approximation; no full courtyard occluders, calibrated exposure or Unity transfer; geometry unchanged'),indent=2),encoding='utf-8')
