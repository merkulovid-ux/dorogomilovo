"""Render two close-up Blender review frames from DorogomilovoUnified.blend for Sprint 4 Review.

Outputs:
- Evidence/Sprint4UnifiedV41Mount20261130/cam3-entry5-closeup.png (+ .provenance.json)
- Evidence/Sprint4UnifiedV41Mount20261130/cam4-balconies-ladder-closeup.png (+ .provenance.json)
"""
from pathlib import Path
import hashlib
import json
import math
import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
BLEND_PATH = ROOT / "ArtSource" / "Blender" / "District" / "DorogomilovoUnified.blend"
OUT_DIR = ROOT / "Evidence" / "Sprint4UnifiedV41Mount20261130"
SCENE_DISTRICT = "01 District unified"


def sha256_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def bbox_center_world(obj) -> Vector:
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return sum(pts, Vector((0.0, 0.0, 0.0))) / 8.0


def get_mount_frame(scene) -> Matrix:
    house = next(o for o in scene.objects if o.get("osm_id") == "way/35815252")
    doors = {
        i: bpy.data.objects["House4 entrance {0:02d} \u2014 Door".format(i)]
        for i in range(1, 7)
    }
    axis = bbox_center_world(doors[6]) - bbox_center_world(doors[1])
    axis.z = 0.0
    axis.normalize()
    rear = Vector((-axis.y, axis.x, 0.0))
    if rear.dot(bbox_center_world(doors[5]) - bbox_center_world(house)) < 0.0:
        rear = -rear
    right = Vector((-rear.y, rear.x, 0.0))

    rear_poly = next(
        p for p in house.data.polygons
        if (house.matrix_world.to_3x3() @ p.normal).normalized().dot(rear) > 0.999
    )
    d5_c = bbox_center_world(doors[5])
    f_pt = house.matrix_world @ house.data.vertices[rear_poly.vertices[0]].co
    wall_offset = (f_pt - d5_c).dot(rear)
    origin = Vector((d5_c.x, d5_c.y, 0.0)) + rear * wall_offset
    origin.z = 0.0
    rot = Matrix((right, -rear, Vector((0.0, 0.0, 1.0)))).transposed().to_4x4()
    return Matrix.Translation(origin) @ rot


def main():
    assert BLEND_PATH.is_file(), "Missing unified blend"
    source_sha = sha256_file(BLEND_PATH)

    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.data.scenes[SCENE_DISTRICT]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()

    mount_matrix = get_mount_frame(scene)

    has_light = any(o.type == "LIGHT" and not o.hide_render for o in scene.objects)
    if not has_light:
        sun_data = bpy.data.lights.new("Review Sun", type="SUN")
        sun_data.energy = 3.2
        sun_data.angle = math.radians(4.0)
        sun_obj = bpy.data.objects.new("Review Sun", sun_data)
        scene.collection.objects.link(sun_obj)
        sun_pos = mount_matrix @ Vector((-18.0, -28.0, 42.0))
        sun_tgt = mount_matrix @ Vector((3.0, 0.0, 14.0))
        sun_obj.location = sun_pos
        sun_obj.rotation_euler = (sun_tgt - sun_pos).to_track_quat("-Z", "Y").to_euler()

    if scene.world and scene.world.node_tree:
        bg = scene.world.node_tree.nodes.get("Background")
        if bg and bg.inputs["Strength"].default_value < 0.2:
            bg.inputs["Color"].default_value = (0.45, 0.50, 0.56, 1.0)
            bg.inputs["Strength"].default_value = 0.75

    scene.render.engine = "CYCLES"
    scene.cycles.samples = 28
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Review Closeup Camera")
    cam_obj = bpy.data.objects.new("Review Closeup Camera", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    specs = [
        {
            "id": "cam3-entry5-closeup",
            "camera_mode": "review_closeup_entry5_q07_passage_30mm",
            "pos_local": Vector((-1.4, -7.8, 2.0)),
            "look_local": Vector((-0.3, -0.3, 1.7)),
            "lens_mm": 30.0,
            "res": (1100, 900),
        },
        {
            "id": "cam4-balconies-ladder-closeup",
            "camera_mode": "review_closeup_upper_balconies_ladder_walkways_26mm",
            "pos_local": Vector((10.5, -16.5, 22.0)),
            "look_local": Vector((2.5, -0.3, 21.8)),
            "lens_mm": 26.0,
            "res": (1100, 950),
        },
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = []
    for spec in specs:
        pos_w = mount_matrix @ spec["pos_local"]
        look_w = mount_matrix @ spec["look_local"]
        cam_data.type = "PERSP"
        cam_data.lens = spec["lens_mm"]
        cam_obj.location = pos_w
        cam_obj.rotation_euler = (look_w - pos_w).to_track_quat("-Z", "Y").to_euler()
        scene.render.resolution_x, scene.render.resolution_y = spec["res"]

        png_path = OUT_DIR / (spec["id"] + ".png")
        scene.render.filepath = str(png_path)
        bpy.ops.render.render(write_still=True)

        render_sha = sha256_file(png_path)
        manifest = {
            "source": "ArtSource/Blender/District/DorogomilovoUnified.blend",
            "source_sha256": source_sha,
            "render": str(png_path.relative_to(ROOT)).replace("\\", "/"),
            "render_sha256": render_sha,
            "version": "Unified-V41-Mount",
            "camera_mode": spec["camera_mode"],
        }
        manifest_path = OUT_DIR / (spec["id"] + ".provenance.json")
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        summary.append({"id": spec["id"], "render_sha256": render_sha})

    print("CLOSEUPS_DONE", json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
