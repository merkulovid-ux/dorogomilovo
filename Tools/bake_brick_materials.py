"""VIS-001: bake the three loaded master brick shaders, without saving the master.

Usage: blender --background <Berezhkovskaya800.blend> --python this_file -- --resolution 512
CPU Cycles bakes are performed on a metre-calibrated UV tile. A separate small
three-panel scene records procedural-versus-baked views with an identical camera.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import re
import sys
import traceback

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / 'ArtSource/Blender/District/Berezhkovskaya800.blend'
OUT = ROOT / 'Assets/Game/Art/Reconstruction/BrickMaps'
EVIDENCE = ROOT / 'Evidence/UnityMaterials'
NAMES = ['Ochre brick', 'Light brick', 'Warm brick']
CHANNELS = ['base_color_texture', 'normal_texture', 'roughness_texture']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def value(socket):
    v = socket.default_value
    return list(v) if hasattr(v, '__len__') and not isinstance(v, str) else v


def source_parameters(material):
    nodes = material.node_tree.nodes
    bricks = [n for n in nodes if n.type == 'TEX_BRICK']
    bumps = [n for n in nodes if n.type == 'BUMP']
    principled = [n for n in nodes if n.type == 'BSDF_PRINCIPLED']
    assert len(bricks) == len(bumps) == len(principled) == 1, (material.name, 'Unexpected source graph')
    brick, bump, bsdf = bricks[0], bumps[0], principled[0]
    assert brick.inputs['Vector'].is_linked, 'Source needs explicit metre UVs'
    vector_link = brick.inputs['Vector'].links[0]
    assert vector_link.from_node.type == 'TEX_COORD' and vector_link.from_socket.name == 'UV', 'Unsupported source coordinate graph; inspect before baking'
    assert bsdf.inputs['Base Color'].is_linked and bsdf.inputs['Base Color'].links[0].from_node == brick
    assert bsdf.inputs['Normal'].is_linked and bsdf.inputs['Normal'].links[0].from_node == bump
    assert bump.inputs['Height'].is_linked and bump.inputs['Height'].links[0].from_node == brick
    assert not bump.inputs['Normal'].is_linked, 'Nested normal graph needs separate review'
    for socket in brick.inputs:
        if socket.name != 'Vector':
            assert not socket.is_linked, f'Linked brick input needs separate review: {socket.name}'
    for name in ['Strength', 'Distance']:
        assert not bump.inputs[name].is_linked
    assert not bsdf.inputs['Metallic'].is_linked and bsdf.inputs['Metallic'].default_value == 0
    return {'brick_inputs': {s.name: value(s) for s in brick.inputs if s.name != 'Vector'},
            'brick_attributes': {key: getattr(brick, key) for key in ['offset', 'offset_frequency', 'squash', 'squash_frequency'] if hasattr(brick, key)},
            'bump': {'strength': float(bump.inputs['Strength'].default_value),
                     'distance': float(bump.inputs['Distance'].default_value), 'invert': bool(bump.invert),
                     'height_source': bump.inputs['Height'].links[0].from_socket.name},
            'roughness': {'linked': bool(bsdf.inputs['Roughness'].is_linked),
                          'constant': None if bsdf.inputs['Roughness'].is_linked else float(bsdf.inputs['Roughness'].default_value)},
            'metallic': 0.0, 'coordinates': 'Source UV values are metres; bake-copy multiplies normalized tile UV by tile metres.'}


def panel(name, x, width, height, material, uv_metres=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(-width/2, 0, 0), (width/2, 0, 0), (width/2, 0, height), (-width/2, 0, height)], [], [(0, 1, 2, 3)])
    mesh.update()
    uv = mesh.uv_layers.new(name='Metres' if uv_metres else 'BakeUV')
    coords = [(0, 0), (width if uv_metres else 1, 0), (width if uv_metres else 1, height if uv_metres else 1), (0, height if uv_metres else 1)]
    for loop, point in zip(uv.data, coords):
        loop.uv = point
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location.x = x
    mesh.materials.append(material)
    return obj


def active(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def new_image(name, resolution, color_space, path):
    image = bpy.data.images.new(name, width=resolution, height=resolution, alpha=False, float_buffer=False)
    image.colorspace_settings.name = color_space
    image.file_format = 'PNG'
    image.filepath_raw = str(path)
    return image


def bake_image(obj, material, image, bake_type):
    active(obj)
    tree = material.node_tree
    node = tree.nodes.new('ShaderNodeTexImage')
    node.name = 'VIS001 bake target ' + bake_type
    node.image = image
    for item in tree.nodes:
        item.select = False
    node.select = True
    tree.nodes.active = node
    options = {'type': bake_type, 'margin': 4, 'use_clear': True}
    if bake_type == 'DIFFUSE':
        options['pass_filter'] = {'COLOR'}
    bpy.ops.object.bake(**options)
    image.save()
    tree.nodes.remove(node)


def image_stats(image):
    data = list(image.pixels)
    pixels = len(data)//4
    means = [sum(data[c::4])/pixels for c in range(3)]
    ranges = [[min(data[c::4]), max(data[c::4])] for c in range(3)]
    return {'mean_rgb': means, 'range_rgb': ranges, 'pixel_count': pixels}


def baked_material(name, images, tile):
    material = bpy.data.materials.new('VIS001_Baked_' + name)
    material.use_nodes = True
    tree = material.node_tree
    bsdf = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    uv = tree.nodes.new('ShaderNodeTexCoord')
    scale = tree.nodes.new('ShaderNodeVectorMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = (1/tile[0], 1/tile[1], 1)
    tree.links.new(uv.outputs['UV'], scale.inputs[0])
    for field, image in images.items():
        texture = tree.nodes.new('ShaderNodeTexImage')
        texture.image = image
        texture.extension = 'REPEAT'
        tree.links.new(scale.outputs[0], texture.inputs['Vector'])
        if field == 'normal_texture':
            normal = tree.nodes.new('ShaderNodeNormalMap')
            normal.space = 'TANGENT'
            normal.inputs['Strength'].default_value = 1
            tree.links.new(texture.outputs['Color'], normal.inputs['Color'])
            tree.links.new(normal.outputs['Normal'], bsdf.inputs['Normal'])
        else:
            tree.links.new(texture.outputs['Color'], bsdf.inputs['Base Color' if field == 'base_color_texture' else 'Roughness'])
    return material


def main():
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--resolution', type=int, choices=[512, 1024], default=512)
    options = parser.parse_args(args)
    assert bpy.data.filepath and Path(bpy.data.filepath).resolve() == MASTER.resolve(), 'Load district master explicitly before running this script'
    master_hash = digest(MASTER)
    OUT.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    sources, parameters = {}, {}
    for name in NAMES:
        material = bpy.data.materials.get(name)
        assert material and material.use_nodes, 'Missing master material: ' + name
        parameters[name] = source_parameters(material)
        copy = material.copy()
        copy.name = 'VIS001_Source_' + name
        copy.use_fake_user = True
        sources[name] = copy
    # Delete the loaded district only in memory. Never save back to the master.
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    scene = bpy.context.scene
    for other in list(bpy.data.scenes):
        if other != scene:
            bpy.data.scenes.remove(other)
    for collection in list(bpy.data.collections):
        bpy.data.collections.remove(collection)
    for block in [bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.images]:
        for item in list(block):
            if item.users == 0:
                block.remove(item)
    scene.name = 'VIS001_BrickTransferTest'
    scene.unit_settings.system = 'METRIC'
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.bake.normal_space = 'TANGENT'
    scene.render.bake.normal_r = 'POS_X'
    scene.render.bake.normal_g = 'POS_Y'
    scene.render.bake.normal_b = 'POS_Z'
    scene.render.bake.use_selected_to_active = False
    scene.render.bake.target = 'IMAGE_TEXTURES'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    records, materials, stats = [], {}, {}
    for name in NAMES:
        params = parameters[name]
        b = params['brick_inputs']
        scale = float(b['Scale'])
        assert scale > 0
        tile = [4*float(b['Brick Width'])/scale, 12*float(b['Row Height'])/scale]
        assert all(x > 0 for x in tile)
        safe = re.sub(r'[^A-Za-z0-9_-]+', '_', name).strip('_')
        material = sources[name].copy()
        material.name = 'VIS001_Bake_' + name
        brick = next(n for n in material.node_tree.nodes if n.type == 'TEX_BRICK')
        vector = brick.inputs['Vector'].links[0].from_socket
        remap = material.node_tree.nodes.new('ShaderNodeVectorMath')
        remap.operation = 'MULTIPLY'
        remap.inputs[1].default_value = (*tile, 1)
        material.node_tree.links.new(vector, remap.inputs[0])
        material.node_tree.links.new(remap.outputs[0], brick.inputs['Vector'])
        obj = panel('Bake target ' + name, 0, tile[0], tile[1], material)
        paths = {field: OUT/f'{safe}_{suffix}.png' for field, suffix in zip(CHANNELS, ['BaseColor', 'Normal', 'Roughness'])}
        images = {field: new_image(safe+' '+field, options.resolution, 'sRGB' if field == 'base_color_texture' else 'Non-Color', paths[field]) for field in CHANNELS}
        bake_image(obj, material, images['base_color_texture'], 'DIFFUSE')
        bake_image(obj, material, images['normal_texture'], 'NORMAL')
        if params['roughness']['linked']:
            bake_image(obj, material, images['roughness_texture'], 'ROUGHNESS')
        else:
            r = params['roughness']['constant']
            images['roughness_texture'].pixels.foreach_set([r, r, r, 1]*(options.resolution**2))
            images['roughness_texture'].save()
        stats[name] = {field: image_stats(image) for field, image in images.items()}
        normal_stats = stats[name]['normal_texture']
        normal_nonflat = max(hi-lo for lo, hi in normal_stats['range_rgb'][:2]) > .005
        assert normal_nonflat, (name, 'Normal bake is flat', normal_stats)
        materials[name] = baked_material(name, images, tile)
        records.append({'name': name, 'original_brick': True, 'color': [1, 1, 1, 1],
                        **{field: path.relative_to(ROOT).as_posix() for field, path in paths.items()},
                        'file_hashes': {field: digest(path) for field, path in paths.items()},
                        'texture_scale': [1/tile[0], 1/tile[1]], 'tile_metres': tile,
                        'roughness': params['roughness']['constant'], 'metallic': 0,
                        'source_parameters': params, 'normal_convention': 'Tangent +X/+Y/+Z (OpenGL); Unity import flipGreenChannel=false.',
                        'texture_color_spaces': {'base_color_texture': 'sRGB', 'normal_texture': 'linear', 'roughness_texture': 'linear'},
                        'normal_nonflat_check': normal_nonflat,
                        'metric_status': 'Existing model parameters, not physically measured brick dimensions.',
                        'color_status': 'Actual master procedural palette preserved; not photometrically calibrated against photos.',
                        'tile_limits': 'Finite procedural tile repeats; infinite procedural per-brick color randomness is not preserved beyond the sampled tile. Inspect wrap seams visually.'})
        bpy.data.objects.remove(obj, do_unlink=True)
        print('BRICK_BAKE_PASS', name, 'tile_m', tile, 'normal_nonflat', normal_nonflat, flush=True)
    means = [stats[name]['base_color_texture']['mean_rgb'] for name in NAMES]
    differences = [math.dist(means[a], means[b]) for a in range(3) for b in range(a+1, 3)]
    assert min(differences) > .005, ('Baked palettes unexpectedly collapsed', means)
    xs = [-2.2, 0, 2.2]
    panels = [panel(name, x, 2, 2, sources[name], uv_metres=True) for name, x in zip(NAMES, xs)]
    world = bpy.data.worlds.new('VIS001 neutral world')
    world.use_nodes = True
    background = world.node_tree.nodes.get('Background')
    background.inputs['Color'].default_value = (.18, .18, .18, 1)
    background.inputs['Strength'].default_value = .8
    scene.world = world
    bpy.ops.object.light_add(type='SUN', location=(0, -4, 5))
    sun = bpy.context.object
    sun.name = 'VIS001 neutral sun'
    sun.data.energy = 2
    sun.data.angle = .1
    direction = Vector((.3, .5, -1)).normalized()
    sun.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add(location=(0, -8, 2.6))
    camera = bpy.context.object
    camera.name = 'VIS001 fixed comparison'
    target = Vector((0, 0, 1))
    camera.rotation_euler = (target-camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.lens = 35
    camera.data.sensor_width = 36
    camera.data.sensor_fit = 'HORIZONTAL'
    camera.data.clip_start = .05
    camera.data.clip_end = 100
    scene.camera = camera
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.filepath = str(EVIDENCE/'blender-procedural.png')
    bpy.ops.render.render(write_still=True)
    for obj, name in zip(panels, NAMES):
        obj.data.materials[0] = materials[name]
    scene.render.filepath = str(EVIDENCE/'blender-baked.png')
    bpy.ops.render.render(write_still=True)
    # Save only the separate small scene; images are packed for reproducibility.
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(EVIDENCE/'blender-materials.blend'))
    assert digest(MASTER) == master_hash, 'Master changed during a bake-only job'
    rig = {'panel_order': NAMES, 'panels': [{'name': name, 'center_x': x, 'bottom_z': 0, 'y': 0, 'width_m': 2, 'height_m': 2, 'uv_range': [0, 0, 2, 2], 'normal_blender': [0, -1, 0]} for name, x in zip(NAMES, xs)],
           'camera': {'location_blender': [0, -8, 2.6], 'target_blender': [0, 0, 1], 'lens_mm': 35, 'sensor_width_mm': 36, 'sensor_fit': 'HORIZONTAL', 'resolution': [1280, 720]},
           'sun': {'ray_direction_blender': list(direction), 'energy': 2, 'angle_radians': .1},
           'world': {'color_linear': [.18, .18, .18], 'strength': .8},
           'color_management': {'view_transform': 'Standard', 'look': 'None', 'exposure': 0, 'gamma': 1},
           'limits': 'Camera/geometry/UV are fixed; Blender and Unity lighting models/units are not identical, so no pixel-identical rendering claim.'}
    manifest = {'schema_version': 1, 'task': 'VIS-001', 'status': 'baked_and_fragment_rendered_visual_review_pending',
                'source_master': MASTER.relative_to(ROOT).as_posix(), 'source_master_sha256': master_hash,
                'resolution': options.resolution, 'bake_engine': 'Cycles CPU',
                'base_color_pass': 'DIFFUSE COLOR only; no direct/indirect illumination',
                'materials': records, 'test_rig': rig,
                'validation': {'normal_nonflat_all': True, 'palette_mean_rgb': means, 'pairwise_palette_distance': differences,
                               'master_sha256_unchanged': True, 'image_stats': stats},
                'evidence': ['Evidence/UnityMaterials/blender-procedural.png', 'Evidence/UnityMaterials/blender-baked.png', 'Evidence/UnityMaterials/blender-materials.blend']}
    write(OUT/'brick-materials.json', manifest)
    write(EVIDENCE/'bake-result.json', manifest)
    print('BRICK_MATERIALS_READY', len(records), 'palettes', 'MASTER_UNCHANGED', flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception:
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        write(EVIDENCE/'bake-failure.json', {'task': 'VIS-001', 'status': 'failed', 'traceback': traceback.format_exc(), 'master_saved': False})
        raise
