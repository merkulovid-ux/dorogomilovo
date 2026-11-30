from pathlib import Path
import bpy
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(R/'ArtSource/Blender/Studies/House4Entry5RearBalconyHeightV6.blend'))
s=bpy.context.scene;cam=s.camera;cam.location=(-12,-21,27);cam.rotation_euler=(Vector((-3,0,26))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=str(R/'Evidence/Sprint4BalconyHeight20261116/upper-cover-v6.png');bpy.ops.render.render(write_still=True)
