"""Blender background preview only. Metres, east/north/up. No production exports."""
import hashlib, json, math, sys, time
from pathlib import Path
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
out = root / 'Evidence/DistrictFast'
out.mkdir(exist_ok=True)
blend = out / 'DistrictFast.blend'
source = root / 'References/OSM/district-normalized.json'
report = root / 'Evidence/district-report.json'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

start = time.perf_counter()
data = json.loads(source.read_bytes())
heights = {x['id']: x for x in json.loads(report.read_bytes())['buildings']}
features = {x['id']: x for x in data['features']}
assert len(features) == len(data['features'])
version = digest(Path(__file__))
reuse = '--reuse' in sys.argv and blend.exists()
if reuse:
    bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False)
    assert bpy.context.scene.get('preview_owner') == 'district_fast'
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene['preview_owner'] = 'district_fast'
scene['source'] = str(data['attribution'])
scene['origin'] = str(data['origin'])
palette = [(0.56,.60,.50),(.23,.26,.29),(.41,.44,.44),(.12,.32,.46),
           (.25,.44,.22),(.68,.53,.39),(.79,.74,.62),(.59,.62,.65),
           (.29,.32,.35),(.09,.17,.22),(.26,.32,.37),(.84,.72,.44)]
materials = []
for i, color in enumerate(palette):
    name = 'District_%02d' % i
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    materials.append(mat)

def generate(f, h):
    verts, faces, slots = [], [], []
    def face(points, slot):
        n = len(verts)
        verts.extend(points)
        faces.append(tuple(range(n,len(verts))))
        slots.append(slot)
    t, geo = f['tags'], f['geometry']
    c, kind = geo['coordinates'], geo['type']
    seed = int(hashlib.sha256(f['id'].encode()).hexdigest()[:8],16)
    if kind == 'Point':
        x,y = c
        top = 6 if t.get('highway') == 'street_lamp' else 1
        for dx,dy in ((.13,0),(0,.13)):
            face([(x-dx,y-dy,0),(x+dx,y+dy,0),(x+dx,y+dy,top),(x-dx,y-dy,top)],8)
    elif 'LineString' in kind:
        rail = 'railway' in t
        road = t.get('highway')
        width = {'primary':12,'secondary':9,'residential':6,'service':4,'footway':1.8}.get(road, 3 if road else 1.5)
        z = .08 + width*.01 + (4 if t.get('bridge')=='yes' else 0)
        for line in (c if kind.startswith('Multi') else [c]):
            for (x,y),(u,v) in zip(line,line[1:]):
                length = math.hypot(u-x,v-y)
                if length < .001:
                    continue
                a,b = (y-v)*width/(2*length),(u-x)*width/(2*length)
                face([(x-a,y-b,z),(u-a,v-b,z),(u+a,v+b,z),(x+a,y+b,z)],8 if rail else 1 if width>=4 else 2)
    else:
        surface = 0 if f["id"].endswith("land-base") else 3 if t.get('natural')=='water' else 2 if t.get('amenity')=='parking' else 4
        for tri in f['triangles']:
            face([(x,y,h if h else .01*surface+.002) for x,y in tri],8 if h else surface)
        if h:
            base = float(t.get('min_height',float(t.get('building:min_level',0))*3.05))
            floors = max(1, round((h-base)/3.05))
            for poly in (c if kind=='MultiPolygon' else [c]):
                for idx, ring in enumerate(poly):
                    edges = list(zip(ring,ring[1:]))
                    if (sum(x*v-y*u for (x,y),(u,v) in edges)<0) != bool(idx):
                        edges = [(b,a) for a,b in edges]
                    for (x,y),(u,v) in edges:
                        face([(x,y,base),(u,v,base),(u,v,h),(x,y,h)],5+seed%3)
                        n = int(math.hypot(u-x,v-y)/3.3)
                        if not n or h<5 or t.get('building') in ('roof','garages'):
                            continue
                        dx,dy = (u-x)/n,(v-y)/n
                        for j in range(n):
                            a,b = x+dx*(j+.22)+dy*.012,y+dy*(j+.22)-dx*.012
                            for level in range(floors):
                                lo,hi = base+(level+.29)*(h-base)/floors,base+(level+.8)*(h-base)/floors
                                face([(a,b,lo),(a+.56*dx,b+.56*dy,lo),(a+.56*dx,b+.56*dy,hi),(a,b,hi)],9+(seed+j+level*3)%2)
    mesh = bpy.data.meshes.new(f['id'])
    mesh.from_pydata(verts,[],faces)
    for m in materials:
        mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',slots)
    mesh.update()
    return mesh

def sync(overrides):
    existing = {o['osm']:o for o in scene.objects if 'osm' in o}
    changed = []
    for key,f in features.items():
        rec = heights.get(key,{})
        h = overrides.get(key,rec.get('height',0))
        assert bool(h) == ('building' in f['tags'] or 'building:part' in f['tags']), key
        sig = hashlib.sha256(json.dumps([version,f,h,rec.get('height_source')],sort_keys=True).encode()).hexdigest()
        obj = existing.pop(key,None)
        if obj and obj.get('sig')==sig:
            continue
        mesh = generate(f,h)
        if obj:
            old = obj.data
            obj.data = mesh
            if not old.users:
                bpy.data.meshes.remove(old)
        else:
            obj = bpy.data.objects.new(key,mesh)
            scene.collection.objects.link(obj)
        obj['osm'],obj['sig'],obj['height_m'] = key,sig,h
        obj['basis'] = 'test' if key in overrides else rec.get('height_source','schematic')
        changed.append(key)
    for key,obj in existing.items():
        bpy.data.objects.remove(obj,do_unlink=True)
        changed.append(key)
    bpy.context.view_layer.update()
    return changed

if not reuse:
    mesh = bpy.data.meshes.new('Ground')
    r = data['extent_m']/2
    mesh.from_pydata([(-r,-r,0),(r,-r,0),(r,r,0),(-r,r,0)],[],[(0,1,2,3)])
    mesh.materials.append(materials[0])
    scene.collection.objects.link(bpy.data.objects.new('Ground',mesh))
    cam = bpy.data.objects.new('Overview',bpy.data.cameras.new('Overview'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = (480,-850,980)
    cam.rotation_euler = (Vector((0,0,10))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type,cam.data.ortho_scale,cam.data.clip_end = 'ORTHO',1190,3000

stats = dict(reuse=reuse,source=digest(source),report=digest(report),script=version,features=len(features),buildings=len(heights))
def measure(name,changes):
    t = time.perf_counter()
    changed = sync(changes)
    stats[name] = dict(seconds=round(time.perf_counter()-t,4),changed=len(changed))
    return changed

measure('update',{})
assert not measure('unchanged',{})
target = 'way/35815255'
def untouched():
    return {o['osm']:o.data.as_pointer() for o in scene.objects if 'osm' in o and o['osm']!=target}
before = untouched()
assert measure('one',{target:heights[target]['height']+1})==[target]
assert measure('restore',{})==[target] and before==untouched()
assert len(before)==len(features)-1
stats['faces'] = sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH')
scene.view_settings.exposure = 1.65
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage = 1400,1024,100
scene.render.filepath = str(out/'overview.png')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
bpy.ops.render.render(write_still=True)
cam = scene.camera
cam.data.ortho_scale = 290
cam.location = (-400,270,420)
cam.rotation_euler = (Vector((-36,8,7))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath = str(out/'house4.png')
bpy.ops.render.render(write_still=True)
stats['total_seconds'] = round(time.perf_counter()-start,3)
stats['blend'] = digest(blend)
(out/('reuse.json' if reuse else 'cold.json')).write_text(json.dumps(stats,indent=2))
print(stats)
