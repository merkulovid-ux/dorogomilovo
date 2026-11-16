from pathlib import Path
import bpy,bmesh,json,math,hashlib
R=Path(__file__).resolve().parents[1];out=R/'Evidence/Entry5Sprint3'
source=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV4.blend'
bpy.ops.wm.open_mainfile(filepath=str(source))
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert all(math.isfinite(v) for o in meshes for p in o.data.vertices for v in p.co)
panel=bpy.data.objects['Entry5 perpendicular perforated front — CANDIDATE']
bm=bmesh.new();bm.from_mesh(panel.data)
nonmanifold=sum(not e.is_manifold for e in bm.edges);assert nonmanifold==0
euler=len(bm.verts)-len(bm.edges)+len(bm.faces);holes=(2-euler)//2;assert holes==20,(euler,holes)
bm.free()
v2=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV2.blend';house8=R/'ArtSource/Blender/Studies/Entry5ConsolidatedV8.blend'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
original=json.loads((out/'v3-receipt.json').read_text(encoding='utf-8'))['source_hashes']
assert all(sha(R/p)==h for p,h in original.items())
assert sha(house8)=='b20da5bced442760dd46088e105798736529ef58ba5bc6c5b256f903ed8d325e'
report=dict(status='reopen_geometry_pass',meshes=len(meshes),finite_vertices=True,screen_nonmanifold_edges=nonmanifold,
            screen_through_openings_topological_count=holes,source_v2_preserved=True,house8_preserved=True,
            target_sha256=sha(source),physical_dimensions='model_priors_not_measured',global_registration='not_performed')
(out/'v4-reopen-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
