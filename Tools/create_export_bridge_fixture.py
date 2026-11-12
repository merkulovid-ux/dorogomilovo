"""Isolated common FBX/GLB/.blend fixture; never opens or saves the district master."""
from pathlib import Path
import bpy
import json
import time
import hashlib
import argparse
import sys
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--variant", type=int, choices=(1, 2), default=1)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
OUT = ROOT / "Assets/ExportBridgeAudit/Fixtures"
EVIDENCE = ROOT / "Evidence/ExportBridgeAudit"
OUT.mkdir(parents=True, exist_ok=True)
EVIDENCE.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1
root = bpy.data.objects.new("AuditRoot", None)
scene.collection.objects.link(root)


def material(name, color, metallic=0, roughness=.55, alpha=1):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, alpha)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Alpha"].default_value = alpha
    mat.diffuse_color = (*color, alpha)
    return mat


brick = material("Ochre brick", (.4, .3, .16))
nodes = brick.node_tree.nodes
links = brick.node_tree.links
bsdf = nodes.get("Principled BSDF")
uv = nodes.new("ShaderNodeTexCoord")
mapping = nodes.new("ShaderNodeMapping")
mapping.inputs["Scale"].default_value = (1, 1 / .9000000358, 1)
links.new(uv.outputs["UV"], mapping.inputs["Vector"])
map_paths = {}
for suffix, socket, color_space in (("BaseColor", "Base Color", "sRGB"), ("Roughness", "Roughness", "Non-Color"), ("Normal", None, "Non-Color")):
    path = ROOT / "Assets/Game/Art/Reconstruction/BrickMaps" / ("Ochre_brick_" + suffix + ".png")
    image = bpy.data.images.load(str(path), check_existing=True)
    image.colorspace_settings.name = color_space
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    links.new(mapping.outputs["Vector"], texture.inputs["Vector"])
    if socket:
        links.new(texture.outputs["Color"], bsdf.inputs[socket])
    else:
        normal = nodes.new("ShaderNodeNormalMap")
        links.new(texture.outputs["Color"], normal.inputs["Color"])
        links.new(normal.outputs["Normal"], bsdf.inputs["Normal"])
    map_paths[suffix] = {"path": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
metal_roughness = .3 if args.variant == 1 else .6
metal = material("AuditMetal", (.22, .3, .34), metallic=1, roughness=metal_roughness)
glass = material("AuditGlass", (.1, .26, .38), roughness=.12, alpha=.28)
glass.surface_render_method = "DITHERED"
probe_mat = material("AxisProbe", (.8, .08, .02))


def box(name, center, size, mat, shared=None):
    if shared is None:
        x, y, z = [dimension / 2 for dimension in size]
        mesh = bpy.data.meshes.new(name + "Mesh")
        mesh.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)], [],
                         [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        mesh.update()
        mesh.materials.append(mat)
        layer = mesh.uv_layers.new(name="UVMap")
        for face in mesh.polygons:
            normal_axis = max(range(3), key=lambda axis: abs(face.normal[axis]))
            axes = [axis for axis in range(3) if axis != normal_axis]
            for loop_index in face.loop_indices:
                point = mesh.vertices[mesh.loops[loop_index].vertex_index].co
                layer.data[loop_index].uv = (point[axes[0]], point[axes[1]])
    else:
        mesh = shared.data
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.parent = root
    obj.location = center
    return obj


box("Brick_Left", (-.75, 0, 1.5), (.5, .24, 3), brick)
box("Brick_Right", (.75, 0, 1.5), (.5, .24 if args.variant == 1 else .30, 3), brick)
box("Brick_Top", (0, 0, 2.7), (1, .24, .6), brick)
box("Brick_Bottom", (0, 0, .5), (1, .24, 1), brick)
frame_a = box("Frame_A", (-.5, -.17, 1.7), (.06, .08, 1.4), metal)
box("Frame_B", (.5 if args.variant == 1 else .6, -.17, 1.7), (.06, .08, 1.4), metal, shared=frame_a)
box("Glass", (0, -.14, 1.7), (.94, .012, 1.34), glass)
box("Metal", (1.4, -.1, .4), (.3, .3, .8), metal)
box("AxisX", (3, 0, .06), (.12, .12, .12), probe_mat)
box("AxisY", (0, 4, .06), (.12, .12, .12), probe_mat)
box("AxisZ", (0, 0, 5), (.12, .12, .12), probe_mat)
meshes = [obj for obj in scene.objects if obj.type == "MESH"]
expected = {obj.name: {"center": list(obj.location), "dimensions": list(obj.dimensions), "vertices": len(obj.data.vertices), "faces": len(obj.data.polygons)} for obj in meshes}
for obj in scene.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = frame_a
scene.render.engine = "BLENDER_EEVEE"
scene.view_settings.view_transform = "Standard"
bpy.context.preferences.filepaths.save_version = 0
blend_path = OUT / "Audit.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
timings = {}
for kind in ("fbx", "glb"):
    start = time.perf_counter()
    if kind == "fbx":
        bpy.ops.export_scene.fbx(filepath=str(OUT / "Audit.fbx"), use_selection=True, object_types={"MESH", "EMPTY"},
                                 axis_forward="-Z", axis_up="Y", global_scale=1, apply_unit_scale=True,
                                 bake_space_transform=False, add_leaf_bones=False, bake_anim=False, path_mode="AUTO")
    else:
        bpy.ops.export_scene.gltf(filepath=str(OUT / "Audit.glb"), export_format="GLB", use_selection=True,
                                  export_yup=True, export_texcoords=True, export_normals=True, export_tangents=True,
                                  export_materials="EXPORT", export_cameras=False, export_lights=False)
    timings[kind] = time.perf_counter() - start

camera_data = bpy.data.cameras.new("EvidenceCamera")
camera = bpy.data.objects.new("EvidenceCamera", camera_data)
scene.collection.objects.link(camera)
camera.location = (4, -7, 3.8)
camera.rotation_euler = (Vector((.25, 0, 1.5)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera_data.lens = 44
scene.camera = camera
light_data = bpy.data.lights.new("EvidenceSun", "SUN")
light_data.energy = 3
light = bpy.data.objects.new("EvidenceSun", light_data)
scene.collection.objects.link(light)
light.rotation_euler = (.5, -.4, -.5)
scene.world = bpy.data.worlds.new("EvidenceWorld")
scene.world.color = (.2, .2, .2)
scene.render.resolution_x = 960
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.filepath = str(EVIDENCE / ("blender-fixture.png" if args.variant == 1 else "blender-fixture-v2.png"))
bpy.ops.render.render(write_still=True)
report = {"purpose": "synthetic common export fixture, not house survey or new model detail", "blender_version": bpy.app.version_string,
          "variant": args.variant, "metal_roughness": metal_roughness, "glass_alpha": .28,
          "source_maps": map_paths, "brick_uv_scale": [1, 1 / .9000000358], "objects": expected,
          "shared_mesh_pair": ["Frame_A", "Frame_B"], "export_seconds": timings,
          "variants": {kind: {"path": str((OUT / ("Audit." + kind)).relative_to(ROOT)), "bytes": (OUT / ("Audit." + kind)).stat().st_size,
                               "sha256": hashlib.sha256((OUT / ("Audit." + kind)).read_bytes()).hexdigest()} for kind in ("blend", "fbx", "glb")}}
(EVIDENCE / "fixture-source.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("EXPORT_BRIDGE_FIXTURE_PASS", json.dumps({"meshes": len(meshes), "shared_mesh": frame_a.data is bpy.data.objects["Frame_B"].data, "timings": timings}))
