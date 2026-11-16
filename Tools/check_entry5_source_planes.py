"""Check actual V7 door parts against source-plane controls, not an assumed camera."""
from pathlib import Path
import bpy,json,hashlib,math
from mathutils import Matrix,Vector
R=Path(__file__).resolve().parents[1]
out=R/'Evidence/Entry5SourcePlanes20261116';out.mkdir(exist_ok=True)
src=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV7.blend'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=sha(src)
bpy.ops.wm.open_mainfile(filepath=str(src));bpy.context.view_layer.update()
p=json.loads((R/'References/Facade/entry5-proportions-candidate.json').read_text())
detail=json.loads((R/'References/Facade/entry5-door-detail-proportions.json').read_text())
H=Matrix(p['image_to_normalized_opening_homography']);inv=H.inverted()
u=inv@Vector((1,0,0));v=inv@Vector((0,1,0));u=u/u.z;v=v/v.z
f2=-(u.x-320)*(v.x-320)-(u.y-426.5)*(v.y-426.5)
def bounds(o):
    points=[o.matrix_world@Vector(x) for x in o.bound_box]
    return [min(p[i] for p in points) for i in range(3)],[max(p[i] for p in points) for i in range(3)]
def project(x,z):
    # Original source-plane normalization, not the unsuccessful camera fit.
    q=inv@Vector(((x+.7)/1.4,(3.07-z)/2.95,1))
    return [q.x/q.z,q.y/q.z]
rows=[]
for key,material in [('left_glazing','Entry5 exterior glass'),('right_glazing','Entry5 exterior glass')]:
    panes=sorted([o for o in bpy.context.scene.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith(material)],key=lambda o:bounds(o)[0][0])
    o=panes[0 if key.startswith('left') else 1];lo,hi=bounds(o)
    actual=[project(lo[0],hi[2]),project(hi[0],hi[2]),project(hi[0],lo[2]),project(lo[0],lo[2])]
    observed=detail['features'][key]['corners_px']
    errors=[math.dist(a,b) for a,b in zip(actual,observed)]
    rows.append(dict(feature=key,object=o.name,bounds=[lo,hi],projected=actual,observed=observed,error_px=errors))
bands=[]
for o in bpy.context.scene.objects:
    if o.name.startswith('Entry5V7') and o.type=='MESH' and o.data.materials and o.data.materials[0].name in ['Frame white','Door']:
        lo,hi=bounds(o);bands.append(dict(name=o.name,low=lo,high=hi))
report=dict(task='H4-005A',model_sha256=before,source_sha256=p['sha256'],
    horizontal_vanishing_point_px=list(u),vertical_vanishing_point_px=list(v),
    implied_focal_squared_at_image_centre=f2,
    interpretation='Negative f_squared excludes exact pinhole camera with centred principal point, square pixels and these exact corner picks' if f2<0 else 'Positive focal_squared permits further camera decomposition; not calibration proof',
    normalization=dict(width_prior_m=1.4,height_prior_m=2.95,top_z=3.07,bottom_z=.12),
    glass_checks=rows,actual_bands=bands,
    limits=['Corner picks uncertain; crop/principal point/lens or inconsistent selected edges can explain infeasibility',
            'Homography reuses source and source-derived geometry; coherence check not independent validation',
            'Glazing projects through one nominal plane; actual depths differ',
            'No geometry changed; metric dimensions remain priors'])
assert sha(src)==before
(out/'source-plane-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({k:report[k] for k in ['implied_focal_squared_at_image_centre','interpretation','glass_checks']}))
