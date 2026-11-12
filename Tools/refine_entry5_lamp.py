from pathlib import Path
import bpy,json,hashlib,math
from mathutils import Vector
R=Path(__file__).resolve().parents[1];src=R/'ArtSource/Blender/Studies/Entry5ApproachCandidateV5.blend';master=R/'ArtSource/Blender/District/Berezhkovskaya800.blend';before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [src,master]};out=R/'Evidence/Entry5Lamp20261113';out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(src));bpy.context.view_layer.update();lamps=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='White stone'];assert len(lamps)==1
old=lamps[0];center=old.location.copy();radius=.13;bpy.data.objects.remove(old,do_unlink=True)
def cylinder(name,r,d,y,mat):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=(center.x,y,center.z),rotation=(math.pi/2,0,0));o=bpy.context.object;o.name=name;o.data.materials.append(next(m for m in bpy.data.materials if m.name.split('.')[0]==mat));return o
# Existing diameter retained as prior. Only depth/profile changed from sphere to wall fitting.
back=cylinder('Entry5 lamp metal housing',radius,.04,-.17,'Metal');diff=cylinder('Entry5 lamp frosted face',radius*.86,.012,-.195,'White stone')
# A shallow ring uses geometry, not a photo texture.
bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=8,location=(center.x,-.202,center.z),rotation=(math.pi/2,0,0),major_radius=radius*.93,minor_radius=radius*.07);ring=bpy.context.object;ring.name='Entry5 lamp retaining rim';ring.data.materials.append(next(m for m in bpy.data.materials if m.name.split('.')[0]=='Metal'))
bpy.context.view_layer.update();depth=max((o.matrix_world@Vector(v)).y for o in [back,diff,ring] for v in o.bound_box)-min((o.matrix_world@Vector(v)).y for o in [back,diff,ring] for v in o.bound_box);assert depth<.07,depth
scene=bpy.context.scene;scene.render.filepath=str(out/'lamp-context.png');bpy.ops.render.render(write_still=True)
target=R/'ArtSource/Blender/Studies/Entry5DetailCandidateV6.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target));assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in before.items())
(out/'receipt.json').write_text(json.dumps({'task':'H4-005','source_ids':['REF-024'],'source_original':'rear-gallery-07.webp','feature':'round shallow wall-mounted fitting above transom','former_shape':'sphere','new_parts':3,'diameter_prior_m':radius*2,'depth_model_m':depth,'placement':'existing center retained; source-relative overall registration unverified','electrical':'not an emission/light-intensity calibration','preserved_hashes':before,'candidate':str(target.relative_to(R)),'production_export':False},indent=2),encoding='utf-8')
