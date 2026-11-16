"""Remove first-entrance-only boxes from entrance 5; preserve V6 and removed parts."""
from pathlib import Path
import bpy, json, hashlib, struct
R = Path(__file__).resolve().parents[1]
out = R / 'Evidence/Entry5RearGrilles20261116'
source = R / 'ArtSource/Blender/Studies/House4EntryScreenCorrectedV6.blend'
target = R / 'ArtSource/Blender/Studies/House4EntryScreenCorrectedV7.blend'
assert not target.exists()
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before = sha(source)
bpy.ops.wm.open_mainfile(filepath=str(source))
names = ['Metal.002', 'Signboard', 'Curtain', 'Curtain.001']
def sig(o):
    h = hashlib.sha256()
    for row in o.matrix_world:
        for x in row: h.update(struct.pack('d', x))
    for v in o.data.vertices:
        for x in v.co: h.update(struct.pack('d', x))
    for p in o.data.polygons:
        for x in p.vertices: h.update(struct.pack('i', x))
    return h.hexdigest()
protected = {o.name: sig(o) for o in bpy.context.scene.objects if o.type == 'MESH' and o.name not in names}
parts = [bpy.data.objects[n] for n in names]
asset = R / 'ArtSource/Blender/Studies/Entry1OnlyBoxesUnregistered.blend'
assert not asset.exists()
bpy.data.libraries.write(str(asset), set(parts), fake_user=True)
for o in parts: bpy.data.objects.remove(o, do_unlink=True)
assert all(sig(bpy.data.objects[n]) == h for n, h in protected.items())
s = bpy.context.scene
s.render.filepath = str(out / 'v7-overview.png')
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target))
assert sha(source) == before
(out / 'v7-receipt.json').write_text(json.dumps(dict(
    task='H4-005A', user_source='2026-11-16: boxes left and right only at entrance1; absent at entrances2-6',
    removed_objects=names, source_sha256=before, target=str(target.relative_to(R)), target_sha256=sha(target),
    preserved_entry1_parts=str(asset.relative_to(R)), entry1_parts_sha256=sha(asset),
    protected_geometry=protected, limit='Entry1 parts preserved unregistered; no Unity/main scene update'
), ensure_ascii=False, indent=2), encoding='utf-8')
print('ENTRY5_UNIQUE_BOXES_REMOVAL_PASS', len(protected))
