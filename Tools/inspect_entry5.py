from pathlib import Path
import bpy
import json
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
source=R/'ArtSource/Blender/Studies/House4EntryScreenCorrectedV2.blend'
bpy.ops.wm.open_mainfile(filepath=str(source)); bpy.context.view_layer.update()
rows=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    points=[o.matrix_world@Vector(p) for p in o.bound_box]
    rows.append(dict(name=o.name,low=[min(p[i] for p in points) for i in range(3)],
                     high=[max(p[i] for p in points) for i in range(3)],
                     materials=[m.name for m in o.data.materials if m]))
out=R/'Evidence/Entry5Sprint3';out.mkdir(exist_ok=True)
(out/'before-objects.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([r for r in rows if any(s in r['name'].lower() for s in ['wall','door','transom','ground','screen','front','canopy','board'])],ensure_ascii=False,indent=2))
