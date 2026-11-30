"""Isolated surface study; disputed openings and every mesh remain unchanged."""
from pathlib import Path
import bpy, json, hashlib
from mathutils import Vector

R = Path(__file__).resolve().parents[1]
OUT = R / 'Evidence/Sprint4SurfaceMaterials20261116'
OUT.mkdir(exist_ok=True)
SRC = R / 'ArtSource/Blender/Studies/House4Entry5RearDetailedCandidateV3.blend'
DST = R / 'ArtSource/Blender/Studies/House4Entry5RearSurfaceStudyV4.blend'
assert not DST.exists(), 'Preserve existing study'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
protected = {str(p.relative_to(R)): sha(p) for p in [SRC, R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV14.blend', R/'ArtSource/Blender/District/Berezhkovskaya800.blend']}
bpy.ops.wm.open_mainfile(filepath=str(SRC))
s = bpy.context.scene

def signature():
    h = hashlib.sha256()
    for o in sorted((o for o in s.objects if o.type == 'MESH'), key=lambda o:o.name):
        h.update(o.name.encode()); h.update(str(tuple(o.matrix_world)).encode())
        for v in o.data.vertices: h.update(str(tuple(v.co)).encode())
        for p in o.data.polygons: h.update(str(tuple(p.vertices)).encode())
    return h.hexdigest()

before_geometry = signature()
cam = s.camera
cam.location = (-10,-13,16)
cam.rotation_euler = (Vector((-3,0,15))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x = 1000; s.render.resolution_y = 1200
s.cycles.samples = 32
s.render.filepath = str(OUT/'before.png')
bpy.ops.render.render(write_still=True)

changes = []
for material_name, colors, roughness, scale, bump_depth, bump_strength in [
    ('Rear06 blue-grey parapet', ((.185,.24,.265,1),(.215,.275,.295,1)), (.64,.78), 7.0, .00035, .13),
    ('Rear06 concrete slab', ((.30,.285,.24,1),(.35,.33,.28,1)), (.82,.94), 18.0, .0008, .18),
]:
    m = bpy.data.materials[material_name]
    n = m.node_tree.nodes; l = m.node_tree.links
    bsdf = n.get('Principled BSDF')
    pos = n.new('ShaderNodeNewGeometry')
    noise = n.new('ShaderNodeTexNoise'); noise.name = 'Editable subtle surface variation'
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = 3.0
    l.new(pos.outputs['Position'],noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB'); ramp.name = 'Restrained source-inspired color variation'
    ramp.color_ramp.elements[0].color = colors[0]; ramp.color_ramp.elements[1].color = colors[1]
    l.new(noise.outputs['Fac'],ramp.inputs['Fac']); l.new(ramp.outputs['Color'],bsdf.inputs['Base Color'])
    remap = n.new('ShaderNodeMapRange'); remap.inputs['To Min'].default_value = roughness[0]; remap.inputs['To Max'].default_value = roughness[1]
    l.new(noise.outputs['Fac'],remap.inputs['Value']); l.new(remap.outputs['Result'],bsdf.inputs['Roughness'])
    bump = n.new('ShaderNodeBump'); bump.inputs['Distance'].default_value = bump_depth; bump.inputs['Strength'].default_value = bump_strength
    l.new(noise.outputs['Fac'],bump.inputs['Height']); l.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
    m['source'] = 'rear-gallery-06.webp; appearance interpretation, no calibrated material measurement'
    m['uncertainty'] = 'Procedural variation, not surveyed damage or source texture; editable'
    changes.append(dict(material=material_name,colors=colors,roughness=roughness,noise_scale=scale,bump_depth_m=bump_depth,bump_strength=bump_strength))

assert signature() == before_geometry
s.render.filepath = str(OUT/'after.png')
bpy.ops.wm.save_as_mainfile(filepath=str(DST))
bpy.ops.render.render(write_still=True)
bpy.ops.wm.open_mainfile(filepath=str(DST))
s = bpy.context.scene
assert signature() == before_geometry, 'Saved geometry changed'
for p,h in protected.items(): assert sha(R/p) == h
report = dict(task='H4-003A',scope='Balcony parapet and exposed concrete materials only',source_reference='References/Facade/SourceReview20261112/rear-gallery-06.webp',source_reference_sha256=sha(R/'References/Facade/SourceReview20261112/rear-gallery-06.webp'),target=str(DST.relative_to(R)),target_sha256=sha(DST),geometry_sha256=before_geometry,geometry_unchanged_after_reopen=True,protected=protected,changes=changes,windows='deferred_by_user; V3 placements preserved as rejected candidates, not accepted',lighting='identical for before/after; inherited candidate lighting',metric_status='shader distances and noise scales are artistic model priors',human_acceptance='pending',unity='not_changed')
(OUT/'receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('SURFACE_STUDY_SAVED',flush=True)
