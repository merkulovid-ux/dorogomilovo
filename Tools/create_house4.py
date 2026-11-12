"""Original facade inspired by observed Yandex panorama; no photo pixels used.
Run with Blender --background --factory-startup --python Tools/create_house4.py.
"""
import bpy, math, random, json
from pathlib import Path
from array import array

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Assets/Game/Art/House4'
SOURCE = ROOT / 'ArtSource/Blender'
OUT.mkdir(parents=True, exist_ok=True)
SOURCE.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.scale_length = 1

# Seamless original 1 x .64 metre brick tile. Mortar and mild colour variation.
rng = random.Random(4)
colours = [[rng.uniform(.90,1.08) for _ in range(4)] for _ in range(8)]
pixels = array('f')
for y in range(512):
    row = y // 64
    for x in range(512):
        bx = (x + (64 if row % 2 else 0)) % 512
        mortar = y % 64 < 4 or bx % 128 < 4
        value = colours[row][bx // 128] + rng.uniform(-.025,.025)
        rgb = (.37,.34,.27) if mortar else (.64*value,.46*value,.24*value)
        pixels.extend((*rgb,1))
image = bpy.data.images.new('House4_OchreBrick',512,512)
image.pixels.foreach_set(pixels)
image.filepath_raw = str(OUT / 'House4_OchreBrick.png')
image.file_format = 'PNG'
image.save()

colours = {'Brick':(.64,.46,.24,1),'Concrete':(.34,.32,.28,1),
           'FrameWhite':(.73,.72,.65,1),'FrameBrown':(.19,.16,.12,1),
           'GlassBlue':(.12,.23,.27,1),'GlassGrey':(.23,.27,.27,1),
           'Fascia':(.12,.15,.17,1)}
groups = {}
for name,colour in colours.items():
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = colour
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = colour
    bsdf.inputs['Roughness'].default_value = .3 if name.startswith('Glass') else .85
    if name == 'Brick':
        tex = mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = image
        mat.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
    groups[name] = [[],[],mat]

def box(name,centre,size):
    verts,faces,_ = groups[name]
    base = len(verts)
    x,y,z = centre; a,b,c = (s/2 for s in size)
    verts.extend([(x-a,y-b,z-c),(x+a,y-b,z-c),(x+a,y+b,z-c),(x-a,y+b,z-c),
                  (x-a,y-b,z+c),(x+a,y-b,z+c),(x+a,y+b,z+c),(x-a,y+b,z+c)])
    faces.extend([tuple(base+i for i in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])

box('Brick',(0,0,13),(7,32,26))
box('Concrete',(0,0,26.2),(7.4,32.4,.4))
box('Fascia',(3.65,0,3.05),(.3,32,.6))
for bay in range(10):
    y = -14+bay*3.1
    box('GlassBlue',(3.56,y,1.5),(.12,2.8,2.55))
    for side in [-1,1]: box('FrameWhite',(3.64,y+side*1.4,1.5),(.18,.09,2.7))
    box('FrameBrown',(3.64,y,1.5),(.18,.07,2.7))
    for floor in range(8):
        z = 4.4+floor*2.7
        balcony = bay % 4 in (1,2)
        frame = 'FrameWhite' if (floor+bay)%3==0 else 'FrameBrown'
        glass = 'GlassBlue' if (floor+bay)%2 else 'GlassGrey'
        front = 4.3 if balcony else 3.63
        width = 2.7 if balcony else 1.2
        box(glass,(front,y,z),(.08,width,1.65))
        if balcony:
            box('Concrete',(3.96,y,z-.98),(.98,2.95,.18))
            box('Concrete',(4.32,y,z-.62),(.12,2.8,.65))
            for side in [-1,1]: box('Concrete',(3.98,y+side*1.42,z-.15),(.9,.09,2.15))
        for side in [-1,1]:
            box(frame,(front+.06,y+side*width/2,z),(.1,.07,1.8))
            box(frame,(front+.06,y,z+side*.86),(.12,width+.1,.08))
        for mullion in ([-.85,0,.85] if balcony else [0]):
            box(frame,(front+.07,y+mullion,z),(.11,.05,1.7))
        box('FrameWhite',(front+.13,y,z-.91),(.24,width+.2,.07))
        if (bay+floor)%5==0:
            box('FrameWhite',(3.83,y+1.07,z-.7),(.48,.52,.43))
            box('Concrete',(4.08,y+1.07,z-.7),(.025,.4,.31))

for name,(verts,faces,mat) in groups.items():
    mesh = bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.update()
    obj = bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(obj)
    mesh.materials.append(mat)
    uv = mesh.uv_layers.new(name='UVMap')
    for face in mesh.polygons:
        for loop in face.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = (co.y if abs(face.normal.x)>.5 else co.x, co.z/.64)
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'House4.blend'))
bpy.ops.export_scene.fbx(filepath=str(OUT / 'House4.fbx'),object_types={'MESH'},
    axis_forward='-Z',axis_up='Y',apply_unit_scale=True,bake_anim=False,
    use_mesh_modifiers=True,add_leaf_bones=False,path_mode='RELATIVE')
report = {'blender':bpy.app.version_string,'meshes':len(groups),
          'triangles':sum(len(g[1])*2 for g in groups.values()),
          'source':'Original procedural geometry and brick pixels; Yandex panorama visual reference only'}
(ROOT / 'Evidence/blender-house4.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('HOUSE4_EXPORTED',report)
