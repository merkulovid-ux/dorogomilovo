"""Independent fresh-process QA verification and matched two-camera renders for V41 unified mount.

Checks:
1. Reopens saved unified blend from disk and verifies SHA-256, all 8 scenes (01..08),
   untouched review scene '02 Facade 5 V41' (894 meshes), hidden archive collection,
   Entrance 1 side boxes only at Entrance 1, and 1.85 m curb passage gap.
2. Casts 342 rays (3x3 grid across all 38 registered apertures) both against the V41 wall
   mesh (including historic 6-ray negative control on B-upper-slot) AND via full scene.ray_cast
   across all visible district geometry to prove 0 blocked rays by House 4 or old facade parts.
3. Runs a 2D Sutherland-Hodgman polygon overlap detector on quantized oriented 3D planes
   across all visible meshes in the Entrance 5 / V41 neighborhood to detect coplanar Z-fighting.
4. Renders matched before/after pairs from two courtyard cameras (overview + oblique photo-06/12
   angle) with camera line-of-sight verification.
"""
from pathlib import Path
import hashlib
import itertools
import json
import math
import os
import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_ROOT = ROOT / "Evidence"
OUT_DIR = EVIDENCE_ROOT / "Sprint4UnifiedV41Mount20261130"
BACKUP_BLEND = OUT_DIR / "before" / "DorogomilovoUnified.before-v41-mount.blend"

SCENE_DISTRICT = "01 District unified"
EXPECTED_SCENES = (
    "01 District unified",
    "02 Facade 5 V41",
    "03 Courtyard entry V5",
    "04 Courtyard map candidate",
    "05 Trio storefront proportions",
    "06 Dog area fence and wicket",
    "07 Entrance daylight",
    "08 Entrance dusk",
)


def sha256_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_evidence_json(rel_path: str):
    return json.loads((EVIDENCE_ROOT / rel_path).read_text(encoding="utf-8"))


def bbox_center_world(obj) -> Vector:
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return sum(pts, Vector((0.0, 0.0, 0.0))) / 8.0


def get_mount_frame(scene):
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
    return Matrix.Translation(origin) @ rot, doors


def load_38_apertures():
    cells = read_evidence_json("Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    moved_b = [
        c for c in read_evidence_json("Sprint4StaggerCandidate20261118/receipt.json")["moves"]
        if c["id"].startswith("B-visibleband")
    ]
    moved_c = read_evidence_json("Sprint4AlignedWindows20261118/receipt.json")["relocated_ordinary_windows"]
    ordinary_d = read_evidence_json("Sprint4ApartmentTriads20261118/receipt.json")["new_openings"]
    d1 = read_evidence_json("Sprint4CombinedStudy/receipt.json")["opening"]
    assert len(moved_b) == 7 and len(moved_c) == 7
    current = {c["id"]: dict(c) for c in cells + moved_b + moved_c + ordinary_d + [d1]}
    assert len(current) == 38

    historic_slot = dict(current["B-upper-slot"])
    widths = read_evidence_json("Sprint4WindowTerminations20261118/receipt.json")["model_width_m"]
    assert historic_slot["w"] == widths["previous"]
    current["B-upper-slot"]["w"] = widths["candidate"]
    return current, historic_slot


def verify_apertures(scene, depsgraph, mount_matrix: Matrix) -> dict:
    current, historic_slot = load_38_apertures()
    wall = scene.objects["V41 :: Rear06 wall with actual openings"]
    wall_inv = wall.matrix_world.inverted()
    wall_ray_dir = (wall_inv.to_3x3() @ (mount_matrix.to_3x3() @ Vector((0.0, 1.0, 0.0)))).normalized()

    def count_wall_hits(cell):
        hits = 0
        for dx, dz in itertools.product((-0.45, 0.0, 0.45), repeat=2):
            p_world = mount_matrix @ Vector((cell["x"] + dx * cell["w"], -2.0, cell["z"] + dz * cell["h"]))
            p_wall = wall_inv @ p_world
            if wall.ray_cast(p_wall, wall_ray_dir, distance=4.0)[0]:
                hits += 1
        return hits

    neg_control = count_wall_hits(historic_slot)
    wall_failures = {cid: h for cid, c in current.items() if (h := count_wall_hits(c))}

    # Full scene-level iterative ray_cast across [-0.02, +0.60] through the wall thickness
    world_dir = (mount_matrix.to_3x3() @ Vector((0.0, 1.0, 0.0))).normalized()
    scene_wall_blockers = {}
    center_glazing_hits = 0

    for cid, cell in current.items():
        bad_hits = []
        for dx, dz in itertools.product((-0.45, 0.0, 0.45), repeat=2):
            start_pt = mount_matrix @ Vector((cell["x"] + dx * cell["w"], -0.02, cell["z"] + dz * cell["h"]))
            remaining = 0.62
            cur_pt = start_pt.copy()
            saw_glazing_or_reveal = False
            for _ in range(12):
                hit, loc, _, _, hit_obj, _ = scene.ray_cast(depsgraph, cur_pt, world_dir, distance=remaining)
                if not hit or hit_obj is None:
                    break
                nm = hit_obj.name
                if (
                    nm == "Бережковская набережная 4"
                    or nm.startswith("House4 facade")
                    or nm == "V41 :: Rear06 wall with actual openings"
                    or nm.startswith("V41 :: Rear lower wall")
                    or nm.startswith("V41 :: Entry wall")
                ):
                    bad_hits.append({"offset": [dx, dz], "blocker": nm})
                if "glazing" in nm or "reveal" in nm:
                    saw_glazing_or_reveal = True
                step = (loc - cur_pt).length + 0.002
                cur_pt = cur_pt + world_dir * step
                remaining -= step
                if remaining <= 0.001:
                    break
            if dx == 0.0 and dz == 0.0 and saw_glazing_or_reveal:
                center_glazing_hits += 1
        if bad_hits:
            scene_wall_blockers[cid] = bad_hits

    assert not wall_failures, "Wall ray_cast failures: {0}".format(wall_failures)
    assert neg_control == 6, "Historic negative control expected 6, got {0}".format(neg_control)
    assert not scene_wall_blockers, "Scene-level aperture blockers: {0}".format(scene_wall_blockers)

    return {
        "aperture_count": len(current),
        "total_rays": len(current) * 9,
        "wall_blocked_apertures": wall_failures,
        "historic_b_upper_slot_negative_control": neg_control,
        "scene_wall_blockers": scene_wall_blockers,
        "center_rays_hitting_glazing_or_reveal": center_glazing_hits,
    }


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    acc = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        acc += x1 * y2 - x2 * y1
    return 0.5 * abs(acc)


def ensure_ccw_2d(pts):
    acc = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        acc += x1 * y2 - x2 * y1
    return pts if acc >= 0.0 else list(reversed(pts))


def clip_convex_2d(subject, clipper):
    subject = ensure_ccw_2d(subject)
    clipper = ensure_ccw_2d(clipper)

    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12:
            return p2
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    output = list(subject)
    for i in range(len(clipper)):
        a = clipper[i]
        b = clipper[(i + 1) % len(clipper)]
        inp = output
        output = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output


def detect_coplanar_overlaps(scene, depsgraph, mount_matrix: Matrix) -> dict:
    """Find any cross-object coplanar faces with same-direction normals (Z-fighting)
    in the Entrance 5 + V41 neighborhood x in [-8, 15], y in [-4, 1], z in [-0.2, 31].
    """
    m_inv = mount_matrix.inverted()
    arch_coll = bpy.data.collections.get("Archive \u2014 replaced district geometry")
    arch_objs = set(arch_coll.all_objects) if arch_coll else set()

    plane_buckets = {}
    scanned_faces = 0

    for obj in scene.objects:
        if obj.type != "MESH" or obj in arch_objs or obj.hide_render:
            continue
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        if not me or len(me.polygons) == 0:
            ev.to_mesh_clear()
            continue
        mw = ev.matrix_world
        pts_local = [m_inv @ (mw @ v.co) for v in me.vertices]
        xs = [p.x for p in pts_local]
        ys = [p.y for p in pts_local]
        zs = [p.z for p in pts_local]
        if max(xs) < -8.0 or min(xs) > 15.0 or max(ys) < -4.0 or min(ys) > 1.0 or max(zs) < -0.2 or min(zs) > 31.0:
            ev.to_mesh_clear()
            continue

        rot_m = (m_inv.to_3x3() @ mw.to_3x3())
        for poly in me.polygons:
            if poly.area < 1e-5:
                continue
            f_pts = [pts_local[vi] for vi in poly.vertices]
            fx0, fx1 = min(p.x for p in f_pts), max(p.x for p in f_pts)
            fy0, fy1 = min(p.y for p in f_pts), max(p.y for p in f_pts)
            fz0, fz1 = min(p.z for p in f_pts), max(p.z for p in f_pts)
            if fx1 < -8.0 or fx0 > 15.0 or fy1 < -4.0 or fy0 > 1.0:
                continue
            n = (rot_m @ poly.normal).normalized()
            d = n.dot(f_pts[0])
            key = (round(n.x, 2), round(n.y, 2), round(n.z, 2), round(d * 500.0))
            plane_buckets.setdefault(key, []).append(
                (obj.name, n, d, f_pts, (fx0, fx1, fy0, fy1, fz0, fz1))
            )
            scanned_faces += 1
        ev.to_mesh_clear()

    overlaps = []
    for entries in plane_buckets.values():
        if len(entries) < 2:
            continue
        for i in range(len(entries)):
            nm1, n1, d1, pts1, bb1 = entries[i]
            # Build 2D basis on plane n1
            ref = Vector((0.0, 0.0, 1.0)) if abs(n1.z) < 0.9 else Vector((1.0, 0.0, 0.0))
            u_axis = n1.cross(ref).normalized()
            v_axis = n1.cross(u_axis).normalized()
            p1_2d = [(p.dot(u_axis), p.dot(v_axis)) for p in pts1]
            if poly_area_2d(p1_2d) < 1e-4:
                continue

            for j in range(i + 1, len(entries)):
                nm2, n2, d2, pts2, bb2 = entries[j]
                if nm1 == nm2:
                    continue
                if n1.dot(n2) < 0.999 or abs(d1 - d2) > 5e-4:
                    continue
                if (
                    bb1[1] <= bb2[0] + 1e-4
                    or bb1[0] >= bb2[1] - 1e-4
                    or bb1[3] <= bb2[2] + 1e-4
                    or bb1[2] >= bb2[3] - 1e-4
                    or bb1[5] <= bb2[4] + 1e-4
                    or bb1[4] >= bb2[5] - 1e-4
                ):
                    continue
                p2_2d = [(p.dot(u_axis), p.dot(v_axis)) for p in pts2]
                clipped = clip_convex_2d(p1_2d, p2_2d)
                area = poly_area_2d(clipped)
                if area > 1e-4:
                    overlaps.append({
                        "obj_a": nm1,
                        "obj_b": nm2,
                        "normal_local": [round(n1.x, 4), round(n1.y, 4), round(n1.z, 4)],
                        "plane_d_m": round(d1, 4),
                        "overlap_area_m2": round(area, 5),
                    })

    return {
        "scanned_faces_near_v41": scanned_faces,
        "coplanar_same_normal_overlap_count": len(overlaps),
        "overlaps": overlaps[:25],
    }


def setup_cameras_and_render(blend_path: Path, tag: str, out_dir: Path) -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    scene = bpy.data.scenes[SCENE_DISTRICT]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()

    mount_matrix, _ = get_mount_frame(scene)

    # Ensure deterministic daylight lighting for comparison renders if scene lacks sun/area
    has_light = any(o.type == "LIGHT" and not o.hide_render for o in scene.objects)
    if not has_light:
        sun_data = bpy.data.lights.new("QA Courtyard Sun", type="SUN")
        sun_data.energy = 3.2
        sun_data.angle = math.radians(4.0)
        sun_obj = bpy.data.objects.new("QA Courtyard Sun", sun_data)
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
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("QA Verification Camera")
    cam_obj = bpy.data.objects.new("QA Verification Camera", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Two matched courtyard cameras checked for clear line-of-sight:
    # 1. Overview camera framing full V41 section [-5.25, 12.5] + left/right neighbor windows + roof + ground
    # 2. Oblique detail camera matching photo 06/12 angle (Entrance 5, screen/planter, Q07, 6 balconies, ladder, walkways)
    camera_specs = [
        {
            "id": "cam1-overview",
            "camera_mode": "matched_courtyard_overview_persp_26mm",
            "pos_local": Vector((3.6, -24.5, 15.2)),
            "look_local": Vector((3.6, 0.0, 15.0)),
            "lens_mm": 26.0,
            "res": (1000, 1150),
        },
        {
            "id": "cam2-oblique",
            "camera_mode": "matched_courtyard_oblique_photo06_angle_20mm",
            "pos_local": Vector((8.2, -20.5, 5.8)),
            "look_local": Vector((1.8, 0.0, 12.6)),
            "lens_mm": 20.0,
            "res": (1000, 1250),
        },
    ]

    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()

    rendered = {}
    for spec in camera_specs:
        pos_w = mount_matrix @ spec["pos_local"]
        look_w = mount_matrix @ spec["look_local"]
        ray_vec = look_w - pos_w
        hit, hit_loc, _, _, hit_obj, _ = scene.ray_cast(
            depsgraph, pos_w, ray_vec.normalized(), distance=ray_vec.length * 0.85
        )
        los_blocker = hit_obj.name if hit and hit_obj else None

        cam_data.type = "PERSP"
        cam_data.lens = spec["lens_mm"]
        cam_obj.location = pos_w
        cam_obj.rotation_euler = (look_w - pos_w).to_track_quat("-Z", "Y").to_euler()
        scene.render.resolution_x, scene.render.resolution_y = spec["res"]

        png_name = "{0}-{1}.png".format(spec["id"], tag)
        png_path = out_dir / png_name
        scene.render.filepath = str(png_path)
        bpy.ops.render.render(write_still=True)

        rendered[spec["id"]] = {
            "file": str(png_path.relative_to(ROOT)),
            "sha256": sha256_file(png_path),
            "camera_mode": spec["camera_mode"],
            "pos_world": [round(pos_w.x, 4), round(pos_w.y, 4), round(pos_w.z, 4)],
            "look_world": [round(look_w.x, 4), round(look_w.y, 4), round(look_w.z, 4)],
            "los_mid_blocker": los_blocker,
        }
    return rendered


def main():
    target_blend = Path(
        os.environ.get(
            "DOROGO_VERIFY_TARGET",
            str(ROOT / "ArtSource" / "Blender" / "District" / "DorogomilovoUnified.blend"),
        )
    )
    mount_receipt = json.loads((OUT_DIR / "mount-receipt.json").read_text(encoding="utf-8"))
    actual_sha = sha256_file(target_blend)
    assert actual_sha == mount_receipt["output_sha256"], "Target SHA mismatch vs mount-receipt.json"

    bpy.ops.wm.open_mainfile(filepath=str(target_blend))
    assert bpy.context.scene.name == SCENE_DISTRICT
    for sc_name in EXPECTED_SCENES:
        assert sc_name in bpy.data.scenes, "Missing scene: {0}".format(sc_name)
    assert all(not o.library for o in bpy.data.scenes[SCENE_DISTRICT].objects), "Unexpected external library link"
    unpacked_images = [
        img.name for img in bpy.data.images
        if img.source == "FILE" and img.packed_file is None
    ]
    assert not unpacked_images, "Unpacked external images: {0}".format(unpacked_images)

    s2_mesh_count = sum(o.type == "MESH" for o in bpy.data.scenes["02 Facade 5 V41"].objects)
    assert s2_mesh_count == 894, "Review scene 02 mesh count changed: {0}".format(s2_mesh_count)

    scene = bpy.data.scenes[SCENE_DISTRICT]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()

    archive_coll = bpy.data.collections["Archive \u2014 replaced district geometry"]
    assert archive_coll.hide_viewport and archive_coll.hide_render, "Archive collection must remain hidden"

    mount_matrix, doors = get_mount_frame(scene)
    m_inv = mount_matrix.inverted()

    # Check Entrance 1 boxes exist ONLY at Entrance 1
    e1_coll = bpy.data.collections["Entrance 1 \u2014 left and right boxes"]
    e1_meshes = [o for o in e1_coll.all_objects if o.type == "MESH"]
    assert len(e1_meshes) == 4
    d1_c = bbox_center_world(doors[1])
    for o in e1_meshes:
        dist = (bbox_center_world(o) - d1_c).to_2d().length
        assert dist < 2.5, "Entrance 1 box drifted: {0} dist={1}".format(o.name, dist)

    # Check 1.85 m curb gap at Entrance 5
    c_right = scene.objects["Courtyard curb beside entrance 5"]
    c_left = scene.objects["Courtyard curb beside entrance 5.001"]
    r_xs = [(m_inv @ (c_right.matrix_world @ v.co)).x for v in c_right.data.vertices]
    l_xs = [(m_inv @ (c_left.matrix_world @ v.co)).x for v in c_left.data.vertices]
    curb_gap_m = round(min(r_xs) - max(l_xs), 4)
    assert abs(curb_gap_m - 1.85) < 0.005, "Curb gap changed: {0}".format(curb_gap_m)

    aperture_qa = verify_apertures(scene, depsgraph, mount_matrix)
    coplanar_qa = detect_coplanar_overlaps(scene, depsgraph, mount_matrix)

    qa_path = OUT_DIR / "qa-verification.json"
    if os.environ.get("DOROGO_SKIP_RENDERS") == "1" and qa_path.is_file():
        existing_qa = json.loads(qa_path.read_text(encoding="utf-8"))
        renders_before = existing_qa["matched_camera_renders"]["before"]
        renders_after = existing_qa["matched_camera_renders"]["after"]
    else:
        renders_before = setup_cameras_and_render(BACKUP_BLEND, "before", OUT_DIR)
        renders_after = setup_cameras_and_render(target_blend, "after", OUT_DIR)

    qa_report = {
        "task": "H4-003A",
        "verified_blend": str(target_blend.relative_to(ROOT)),
        "verified_sha256": actual_sha,
        "scenes_verified": list(EXPECTED_SCENES),
        "review_scene_02_meshes": s2_mesh_count,
        "archive_hidden": True,
        "entrance1_only_boxes_count": len(e1_meshes),
        "curb_passage_gap_m": curb_gap_m,
        "aperture_verification": aperture_qa,
        "coplanar_surface_verification": coplanar_qa,
        "matched_camera_renders": {
            "before": renders_before,
            "after": renders_after,
        },
        "technical_verification": "passed" if coplanar_qa["coplanar_same_normal_overlap_count"] == 0 else "coplanar_warnings_to_inspect",
        "human_acceptance": "pending",
    }
    qa_path = OUT_DIR / "qa-verification.json"
    qa_path.write_text(json.dumps(qa_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        "QA_VERIFY_DONE",
        json.dumps(
            {
                "rays": aperture_qa["total_rays"],
                "wall_blocked": len(aperture_qa["wall_blocked_apertures"]),
                "scene_blocked": len(aperture_qa["scene_wall_blockers"]),
                "coplanar_overlaps": coplanar_qa["coplanar_same_normal_overlap_count"],
                "curb_gap_m": curb_gap_m,
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
