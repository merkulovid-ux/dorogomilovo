import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'Tools'))
import courtyard_frame as cf
rows=set()
for o in bpy.context.scene.objects:
 if o.type!='MESH' or o.hide_render or any(c.hide_render for c in o.users_collection) or o.name.startswith(('Season','CC0')):continue
 for p in o.data.polygons:
  s,d,z=cf.world_to_sdz(o.matrix_world@p.center)
  if (17<s<36 and -.25<d<1.3 and 21<z<30) or (115.9<s<116.5 and -15<d<-12 and z<4):
   a=[round(k(v),3) for v in zip(*(cf.world_to_sdz(o.matrix_world@o.data.vertices[i].co) for i in p.vertices)) for k in (min,max)]
   if a[5]-a[4]>.58 or a[1]-a[0]>5:rows.add((o.name,o.material_slots[p.material_index].name if len(o.material_slots) else "-",*a))
path=Path('Evidence/Sprint27')/('after.json' if 'REF066F' in bpy.data.objects else 'axes.json')
path.write_text(json.dumps(sorted(rows),ensure_ascii=False),encoding='utf8')
