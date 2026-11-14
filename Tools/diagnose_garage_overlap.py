import bpy
import json
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / 'Evidence/GarageLatestFix20261114'
out.mkdir(parents=True, exist_ok=True)
reports = {}
for label, relative in [('study','ArtSource/Blender/CourtyardStudy/GarageCandidates.blend'),
                        ('master','ArtSource/Blender/District/Berezhkovskaya800.blend'),
                        ('latest','ArtSource/Blender/District/Berezhkovskaya800SouthServicesCandidate.blend')]:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / relative))
    records = []
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH': continue
        points = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        records.append(dict(name=ob.name, min=[min(p[i] for p in points) for i in range(3)],
                            max=[max(p[i] for p in points) for i in range(3)],
                            osm_id=ob.get('osm_id'), source=ob.get('source'),
                            parent=ob.parent.name if ob.parent else None,
                            materials=[m.name for m in ob.data.materials if m]))
    reports[label] = records
    print(label, len(records), flush=True)
(out/'source-bounds.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf-8')
