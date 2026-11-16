from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5Dusk20261116';out.mkdir(exist_ok=True)
src=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV12.blend';before=hashlib.sha256(src.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
for o in list(s.objects):
 if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
s.render.engine='CYCLES';s.cycles.samples=96;s.cycles.use_denoising=True;s.cycles.max_bounces=10;s.cycles.diffuse_bounces=5;s.cycles.transmission_bounces=6
s.world.use_nodes=True;n=s.world.node_tree.nodes;n.clear();sky=n.new('ShaderNodeTexSky');sky.sky_type='HOSEK_WILKIE';sky.sun_direction=(.2,.4,-.08)
bg=n.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.025;bg.inputs['Color'].default_value=(.12,.22,.5,1);o=n.new('ShaderNodeOutputWorld');s.world.node_tree.links.new(sky.outputs[0],bg.inputs[0]);s.world.node_tree.links.new(bg.outputs[0],o.inputs[0])
data=bpy.data.lights.new('Broad overcast courtyard daylight','AREA');data.energy=25;data.color=(.32,.48,1);data.shape='DISK';data.size=7
light=bpy.data.objects.new(data.name,data);s.collection.objects.link(light);light.location=(-3,-4,6);light.rotation_euler=(Vector((.5,0,1.4))-light.location).to_track_quat('-Z','Y').to_euler()
lamp=bpy.data.lights.new('Warm entrance lamp','POINT');lamp.energy=65;lamp.color=(1,.61,.29);lamp.shadow_soft_size=.13
lo=bpy.data.objects.new(lamp.name,lamp);s.collection.objects.link(lo);lo.location=(0,-.35,3.34)
face=bpy.data.objects.get('Entry5 lamp frosted face')
if face:
 mat=bpy.data.materials.new('Warm lit frosted lamp');mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(1,.8,.5,1);bs.inputs['Emission Color'].default_value=(1,.65,.28,1);bs.inputs['Emission Strength'].default_value=4;face.data.materials.clear();face.data.materials.append(mat)
s.view_settings.view_transform='AgX';s.view_settings.exposure=0;s.render.resolution_x=1200;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.camera.data.lens=43;s.render.image_settings.file_format='PNG';s.render.filepath=str(out/'entry5-dusk.png');bpy.ops.render.render(write_still=True)
target=R/'ArtSource/Blender/Studies/House4Entry5DuskStudy.blend';bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(src.read_bytes()).hexdigest()==before
(out/'receipt.json').write_text(json.dumps(dict(source_sha256=before,engine='Cycles',samples=96,lighting='Post-sunset sky, blue soft fill and warm entrance point/emissive lamp; AgX; diffuse GI',limits='Presentation lighting approximation; no full courtyard occluders, calibrated exposure or Unity transfer; geometry unchanged'),indent=2),encoding='utf-8')
