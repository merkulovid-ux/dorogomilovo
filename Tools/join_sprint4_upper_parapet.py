from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Sprint4BalconyHeight20261116'
src=R/'ArtSource/Blender/Studies/House4Entry5RearBalconyHeightV6.blend';dst=R/'ArtSource/Blender/Studies/House4Entry5RearBalconyHeightV7.blend';assert not dst.exists()
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
base=bpy.data.objects['Upper cropped balcony parapet — partial source']
for o in list(s.objects):
 if o.name.startswith('BAL-07 upper side parapet'):
  bpy.context.view_layer.objects.active=base;m=base.modifiers.new('Join upper parapet corner','BOOLEAN');m.operation='UNION';m.solver='EXACT';m.object=o;bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(o,do_unlink=True)
cam=s.camera;cam.location=(-12,-21,27);cam.rotation_euler=(Vector((-3,0,26))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(out/'upper-cover-v7.png');bpy.ops.wm.save_as_mainfile(filepath=str(dst));bpy.ops.render.render(write_still=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((out/'v6-receipt.json').read_text());r['source']=str(src.relative_to(R));r['source_sha256']=sha(src);r['target']=str(dst.relative_to(R));r['target_sha256']=sha(dst);r['upper_parapet']='front and side joined to remove coplanar corner shading';(out/'v7-receipt.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
