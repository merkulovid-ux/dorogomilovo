"""Refresh OSM context in a district copy. Keep the handmade foreground separate."""
from pathlib import Path
import bpy,json,hashlib,time,sys
from mathutils import Vector
root=Path.cwd()
src=Path(bpy.data.filepath)
sc=bpy.context.scene
out=root/'Evidence/Sprint30/Context'
out.mkdir(exist_ok=True)
cache=root/'Evidence/DistrictFast'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
source=root/'References/OSM/district-normalized.json'
ledger=root/'Evidence/district-report.json'
lib=cache/'DistrictFast.blend'
stamp=read(cache/'reuse.json')
for k,f in [('source',source),('report',ledger),('blend',lib),('script',root/'Tools/district_fast.py')]:
 valid={sha(f)}
 if k=='script':
  lf=f.read_bytes().replace(b'\r\n',b'\n')
  valid.update(hashlib.sha256(v).hexdigest() for v in [lf,lf.replace(b'\n',b'\r\n')])
 assert stamp[k] in valid,k
data=read(source)
items={b['id']:b for b in read(ledger)['buildings']}
features={f['id']:f for f in data['features']}
name='S30 | OSM context'
shell,=[o for o in sc.objects if o.get('osm_id')=='way/35815253']
assert sc.objects['House 6 - mapped outline with estimated height'].hide_render
assert not sc.objects['ENV003 :: House 6 Economika Facade, Windows & Portico'].hide_render
shell.hide_render=shell.hide_viewport=False
shell.hide_set(False)
assert shell.visible_get()
protected={o['osm_id'] for o in sc.objects if o.get('osm_id') and not o.hide_render}
assert protected=={'way/35815250','way/238320752','way/35815252','way/35815253'}
excluded={'way/1043502499':'garage and boiler custom meshes'}
for key in items:
 if 'building:part' in features[key]['tags'] and 'building' not in features[key]['tags']:excluded[key]='overlap with parent mass'
wanted=set(items)-protected-set(excluded)
assert len(wanted)==108
for o in sc.objects:
 if o.get('osm_id') and o.hide_render:o.hide_viewport=True
layer=bpy.data.collections.get(name)
if not layer:
 layer=bpy.data.collections.new(name)
 sc.collection.children.link(layer)
layer['source']=str(data['attribution'])
layer['origin']=str(data['origin'])
layer['mode']='Preview only. Generated. Preserve manual models outside this collection.'
def signature(k):
 b=items[k]
 return hashlib.sha256(json.dumps([stamp['script'],features[k],b['height'],b['height_source']],sort_keys=True).encode()).hexdigest()
def update():
 start=time.perf_counter()
 existing={o['osm']:o for o in layer.objects}
 assert len(existing)==len(layer.objects)
 changes=sorted(k for k in wanted if k not in existing or existing[k].get('sig')!=signature(k))
 if changes:
  with bpy.data.libraries.load(str(lib),link=False) as (a,b):b.objects=changes[:]
  assert all(o and o['osm']==k and o['sig']==signature(k) for k,o in zip(changes,b.objects))
  for k,o in zip(changes,b.objects):
   if k in existing:layer.objects.unlink(existing[k])
   layer.objects.link(o)
   o['context_role']='estimated facade'
   o['context_name']=items[k]['name']
   o.name='S30 | '+k+' | '+items[k]['name']
 for k in existing.keys()-wanted:layer.objects.unlink(existing[k])
 bpy.context.view_layer.update()
 return dict(changed=changes,seconds=round(time.perf_counter()-start,4))
# Workbench reads viewport swatches, not the shader. Keep existing authored swatches.
palette={}
visible={m for o in sc.objects if o.type=='MESH' and not o.hide_render for m in o.data.materials if m}
for m in visible:
 if max(abs(x-.8) for x in m.diffuse_color[:3])>.0001 or not m.node_tree:continue
 n=m.node_tree.nodes.get('Principled BSDF')
 if not n:continue
 base=n.inputs['Base Color']
 if base.is_linked:
  tex=base.links[0].from_node
  if tex.type!='TEX_IMAGE' or not tex.image or not tex.image.has_data and not tex.image.packed_file:continue
  image=tex.image
  w,h=image.size
  if not w or not h:continue
  pix=image.pixels
  samples=[pix[4*(int((j+.5)*h/6)*w+int((i+.5)*w/6)):4*(int((j+.5)*h/6)*w+int((i+.5)*w/6))+3] for j in range(6) for i in range(6)]
  rgb=[sum(v)/36 for v in zip(*samples)]
 else:rgb=base.default_value[:3]
 if len(rgb)!=3:continue
 m.diffuse_color=(*rgb,1)
 palette[m.name]=list(rgb)
if 'S30 District overview' not in sc.objects:
 cam=bpy.data.objects.new('S30 District overview',bpy.data.cameras.new('S30 District overview'))
 sc.collection.objects.link(cam)
 cam.data.type='ORTHO'
 cam.data.ortho_scale=410
 cam.data.clip_end=3200
 cam.location=(-400,270,420)
 cam.rotation_euler=(Vector((-36,8,7))-cam.location).to_track_quat('-Z','Y').to_euler()
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    space=area.spaces.active
    space.clip_end=3200
    space.shading.type='SOLID'
    space.shading.color_type='MATERIAL'
    space.shading.show_cavity=True
    space.shading.show_shadows=False
    space.overlay.show_overlays=False
    space.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
    space.region_3d.view_perspective='ORTHO'
    space.region_3d.view_location=(-36,8,7)
    space.region_3d.view_distance=215
parent=sha(src)
dest=out/'District30Context.blend'
assert parent=='db4a159648dad68ee45c92ffa2e6c366527f1d26fc49ccbd83fde72621e696da' or (src==dest and parent==read(out/'ledger.json')['sha'])
cold=update()
warm=update()
assert not warm['changed']
assert len(layer.objects)==108
assert all(o.visible_get() and not o.hide_render for o in layer.objects)
report=dict(palette=palette,parent=parent,cache=stamp['blend'],attribution=layer['source'],protected=sorted(protected),excluded=excluded,first=cold,repeat=warm,counts=len(layer.objects),faces=sum(len(o.data.polygons) for o in layer.objects))
if '--probe-one' in sys.argv:
 assert src==dest and cold['changed']==[]
 target='way/35815255'
 def ids():return {o['osm']:o.data.as_pointer() for o in layer.objects}
 before=ids()
 obj=next(o for o in layer.objects if o['osm']==target)
 obj['sig']='force-test'
 result=update()
 assert result['changed']==[target]
 after=ids()
 assert [k for k in before if before[k]!=after[k]]==[target]
 assert not update()['changed']
 assert parent==sha(src)
 write(out/'refresh.json',dict(cold=cold,warm=warm,refresh=result,untouched=107,sha=parent))
 print('SUCCESS',result)
elif src!=dest or cold['changed']:
 if dest.exists():
  out=out/('rev-'+stamp['blend'][:12])
  out.mkdir(exist_ok=True)
  dest=out/dest.name
  assert not dest.exists(),dest
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
 report['sha']=sha(dest)
 write(out/'ledger.json',report)
print('SUCCESS',len(cold['changed']),cold['seconds'],warm['seconds'],sha(dest))
