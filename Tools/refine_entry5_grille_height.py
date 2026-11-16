"""Source07: retain clear upper glazing above rear-mounted door grilles."""
from pathlib import Path
import bpy,bmesh,json,hashlib,struct
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5GrilleHeight20261116';out.mkdir(exist_ok=True)
source=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV7.blend';target=source.with_name('House4EntryScreenCorrectedV8.blend');assert not target.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(source)
bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene
p=json.loads((R/'References/Facade/entry5-proportions-candidate.json').read_text());H=Matrix(p['image_to_normalized_opening_homography'])
def signature(o):
    h=hashlib.sha256()
    for row in o.matrix_world:
        for x in row:h.update(struct.pack('d',x))
    for v in o.data.vertices:
        for x in v.co:h.update(struct.pack('d',x))
    return h.hexdigest()
def bounds(o):
    ps=[o.matrix_world@Vector(v) for v in o.bound_box]
    return [min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]
moving=[o for o in s.objects if o.name.startswith(('Entry5 straight vertical bar','Entry5 rear'))]
protected={o.name:signature(o) for o in s.objects if o.type=='MESH' and o not in moving}
panes=sorted([o for o in s.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('Entry5 exterior glass')],key=lambda o:bounds(o)[0][0])
checks=[]
# Manual visible top cross-rail centre picks; not metric or independent camera controls.
for index,(pane,pixel) in enumerate(zip(panes,[(254,379),(355,382)]),1):
    lo,hi=bounds(pane);q=H@Vector((*pixel,1));normalized_y=q.y/q.z
    rail_z=3.07-2.95*normalized_y
    old_rail=hi[2]+.020
    for o in moving:
        if o.name.startswith(f'Entry5 straight vertical bar leaf{index}-'):
            a,b=bounds(o);bottom=a[2];top=rail_z+.010
            o.dimensions.z=top-bottom;o.location.z=(top+bottom)/2
            bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.select_set(False)
        elif o.name.startswith('Entry5 rear') and lo[0]-.06<o.location.x<hi[0]+.06 and abs(o.location.z-old_rail)<.05:
            o.location.z=rail_z
    checks.append(dict(leaf=index,top_rail_source_px=pixel,normalized_top_rail_from_top=normalized_y,new_top_rail_z=rail_z,
                       glass_height_m=hi[2]-lo[2],clear_upper_glass_m=hi[2]-rail_z,source_pixel_uncertainty=4))
bpy.context.view_layer.update()
assert all(signature(bpy.data.objects[n])==h for n,h in protected.items())
for o in moving:
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
for c,pane in zip(checks,panes):
    bars=[o for o in moving if o.name.startswith(f'Entry5 straight vertical bar leaf{c["leaf"]}-')]
    assert len(bars)==4
    assert max(bounds(o)[1][2] for o in bars)<bounds(pane)[1][2]-.15
camera=s.camera;old_matrix=camera.matrix_world.copy();old_lens=camera.data.lens
s.render.filepath=str(out/'v8-overview.png');bpy.ops.render.render(write_still=True)
# Diagnostic near-frontal view, explicitly not the invalid source07 pose.
camera.location=(.3,-6,1.8);camera.rotation_euler=(Vector((0,0,1.7))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=70
s.render.resolution_x=700;s.render.resolution_y=1000;s.render.filepath=str(out/'v8-door-detail.png');bpy.ops.render.render(write_still=True)
camera.matrix_world=old_matrix;camera.data.lens=old_lens;s.render.resolution_x=1000;s.render.resolution_y=900
bpy.ops.wm.save_as_mainfile(filepath=str(target));assert sha(source)==before
report=dict(task='H4-005A',source=str(source.relative_to(R)),source_sha256=before,target=str(target.relative_to(R)),target_sha256=sha(target),
    photo_source='References/Facade/SourceReview20261112/rear-gallery-07.webp',photo_sha256=p['sha256'],checks=checks,
    protected_meshes=len(protected),changed_scope='Only grille rod height and upper rear mounting position',
    limits=['Rail pixels manual ±4px, source-plane derived estimate not surveyed','Metric scale and source3Dcamera remain uncertain',
            'User straight/rear-bolted grille overrides ornamental source detail','No Unity or main scene change'])
(out/'receipt.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('GRILLE_CLEAR_UPPER_PANE_PASS',checks)
