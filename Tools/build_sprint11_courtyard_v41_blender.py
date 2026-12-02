"""Sprint 11 Blender Builder (H4-011, YARD-018, YARD-019).

1. H4-011 (3 SP): Relocates hero section 'Facade 5 — V41 mounted' (896 meshes) from
   wrong Entrance 2 position (doors[5], S~92.25) to true Entrance 5 (doors[2], S~29.07,
   opposite Ballerinas) using clean uncut rear-wall & procedural window meshes from
   Evidence/Sprint4UnifiedV41Mount20261130/before/DorogomilovoUnified.before-v41-mount.blend,
   moves 'House4 entrance 02 — V41 detailed' (99 meshes) to Entrance 2 (doors[5]),
   re-cuts the rear wall/bands/windows cleanly at doors[2], realigns brick UV phase and
   H4009 Entrance 2 & 5 plaques, and verifies 342/342 aperture rays (PROCESS-075).
2. YARD-018 (2 SP): North courtyard entrance node (P007, P008-W/S, gallery22.webp):
   dark-blue metal picket fence, open walkable north gates + wicket, tiled vent shaft
   with top grille, chain of white concrete hemispheres, and 'No Entry' brick sign (3D slab).
3. YARD-019 (2 SP): Courtyard pedestrian links & small forms (A-06, A-08, P001-DOWN,
   gallery21): narrow grey tiled footpath along lawn + park bench/bin (A-08), white
   parking lines & stenciled '06' decal slab (A-06), yellow + grey hemispheres at south
   turn (P001-DOWN), and green trash container (gallery21).
"""
import itertools
import json
import math
import os
import shutil
import sys
from pathlib import Path

import bmesh
import bpy
import struct
import zlib
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "Tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "Tools"))

import mount_v41_into_unified as m_v41
import verify_unified_v41_mount as v_v41

BLEND_PATH = ROOT / "ArtSource" / "Blender" / "District" / "DorogomilovoUnified.blend"
BACKUP_PRE_S11 = ROOT / "Evidence" / "Backups" / "DorogomilovoUnified_pre_sprint11.blend"
UNCUT_BASELINE = ROOT / "Evidence" / "Sprint4UnifiedV41Mount20261130" / "before" / "DorogomilovoUnified.before-v41-mount.blend"
MAPS_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"

AXIS_ALONG = Vector((0.5249894769260799, 0.8511087175660235, 0.0)).normalized()
AXIS_OUT = Vector((-0.8511087175660235, 0.5249894769260799, 0.0)).normalized()
UP = Vector((0.0, 0.0, 1.0))
ORIGIN = Vector((-38.685, -45.324, 0.0))

UNCUT_TARGET_NAMES = (
    "Бережковская набережная 4",
    "House4 facade \u2014 Stone base",
    "House4 facade \u2014 Pipe",
    "House4 facade \u2014 Concrete",
    "House4 facade \u2014 Grass",
) + m_v41.PROCEDURAL_WINDOW_OBJECTS


def sd_to_world(s: float, d: float, z: float = 0.0) -> Vector:
    return ORIGIN + AXIS_ALONG * s + AXIS_OUT * d + UP * z


def world_to_sdz(v: Vector):
    rel = v - ORIGIN
    return rel.dot(AXIS_ALONG), rel.dot(AXIS_OUT), v.z


def bbox_center_world(obj) -> Vector:
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return sum(pts, Vector((0.0, 0.0, 0.0))) / 8.0


def load_image_fresh(path: Path, colorspace: str = "sRGB"):
    abs_path = str(path.resolve())
    for img in list(bpy.data.images):
        if img.name == path.name or (img.filepath and Path(bpy.path.abspath(img.filepath)).resolve() == path.resolve()):
            img.filepath = abs_path
            if img.packed_file:
                img.unpack(method="REMOVE")
            img.reload()
            img.colorspace_settings.name = colorspace
            return img
    img = bpy.data.images.load(abs_path)
    img.colorspace_settings.name = colorspace
    return img


def make_pbr_mat(name: str, rgb_linear, roughness=0.75, metallic=0.0, alb_path: Path = None):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb_linear, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    if alb_path is not None:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = load_image_fresh(alb_path, "sRGB")
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def clear_collection(name: str):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if data and data.users == 0 and isinstance(data, bpy.types.Mesh):
            bpy.data.meshes.remove(data)
    col.hide_viewport = False
    col.hide_render = False
    return col


def add_box_uv(bm, uv, center: Vector, u_dir: Vector, v_dir: Vector, w_dir: Vector, sx: float, sy: float, sz: float, mat_idx: int = 0, uv_scale: float = 1.0):
    u = u_dir.normalized() * (sx * 0.5)
    v = v_dir.normalized() * (sy * 0.5)
    w = w_dir.normalized() * (sz * 0.5)
    pts = [
        center - u - v - w, center + u - v - w, center + u + v - w, center - u + v - w,
        center - u - v + w, center + u - v + w, center + u + v + w, center - u + v + w,
    ]
    verts = [bm.verts.new(p) for p in pts]
    faces_idx = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]
    uv_dims = [(sx, sy), (sx, sy), (sx, sz), (sx, sz), (sy, sz), (sy, sz)]
    for fidx, (du, dv) in zip(faces_idx, uv_dims):
        f = bm.faces.new([verts[i] for i in fidx])
        f.material_index = mat_idx
        coords = [(0.0, 0.0), (du * uv_scale, 0.0), (du * uv_scale, dv * uv_scale), (0.0, dv * uv_scale)]
        for lp, c in zip(f.loops, coords):
            lp[uv].uv = c


def add_world_slab_sd(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0, tile_m=2.0):
    c = sd_to_world(0.5 * (s0 + s1), 0.5 * (d0 + d1), 0.5 * (z0 + z1))
    add_box_uv(bm, uv, c, AXIS_ALONG, AXIS_OUT, UP, abs(s1 - s0), abs(d1 - d0), abs(z1 - z0), mat_idx=mat_idx, uv_scale=1.0 / tile_m)


def add_solid_panel_slab(bm, uv, center: Vector, right_dir: Vector, outward_normal: Vector, width: float, height: float, thickness: float, front_mat_idx: int, back_mat_idx: int):
    r = right_dir.normalized()
    n = outward_normal.normalized()
    p0 = center - r * (width * 0.5) - UP * (height * 0.5)
    p1 = center + r * (width * 0.5) - UP * (height * 0.5)
    p2 = center + r * (width * 0.5) + UP * (height * 0.5)
    p3 = center - r * (width * 0.5) + UP * (height * 0.5)
    if (p1 - p0).cross(p2 - p0).dot(n) < 0.0:
        p0, p1, p2, p3 = p1, p0, p3, p2
    vf = [bm.verts.new(p + n * (thickness * 0.5)) for p in (p0, p1, p2, p3)]
    vb = [bm.verts.new(p - n * (thickness * 0.5)) for p in (p0, p1, p2, p3)]
    ff = bm.faces.new(vf)
    ff.material_index = front_mat_idx
    for lp, c in zip(ff.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
        lp[uv].uv = c
    fb = bm.faces.new([vb[3], vb[2], vb[1], vb[0]])
    fb.material_index = back_mat_idx
    for lp, c in zip(fb.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
        lp[uv].uv = c
    for i in range(4):
        j = (i + 1) % 4
        fs = bm.faces.new([vb[i], vb[j], vf[j], vf[i]])
        fs.material_index = back_mat_idx
        for lp, c in zip(fs.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            lp[uv].uv = c


def add_hemisphere(bm, uv, center: Vector, radius: float, height: float, mat_idx: int, segs: int = 12, rings: int = 5):
    """Closed concrete hemisphere dome (base at center.z, top at center.z + height)."""
    ring_verts = []
    for r_i in range(rings):
        phi = (math.pi * 0.5) * (r_i / rings)
        rr = radius * math.cos(phi)
        zz = height * math.sin(phi)
        row = []
        for s_i in range(segs):
            th = (2.0 * math.pi) * (s_i / segs)
            v = bm.verts.new(center + Vector((rr * math.cos(th), rr * math.sin(th), zz)))
            row.append(v)
        ring_verts.append(row)
    apex = bm.verts.new(center + UP * height)
    # Bottom cap
    f_bot = bm.faces.new(list(reversed(ring_verts[0])))
    f_bot.material_index = mat_idx
    for lp in f_bot.loops:
        lp[uv].uv = (0.5, 0.5)
    # Side rings
    for r_i in range(rings - 1):
        for s_i in range(segs):
            sn = (s_i + 1) % segs
            f = bm.faces.new([ring_verts[r_i][s_i], ring_verts[r_i][sn], ring_verts[r_i + 1][sn], ring_verts[r_i + 1][s_i]])
            f.material_index = mat_idx
            for lp in f.loops:
                lp[uv].uv = (s_i / segs, r_i / rings)
    # Top cap
    top_row = ring_verts[-1]
    for s_i in range(segs):
        sn = (s_i + 1) % segs
        f = bm.faces.new([top_row[s_i], top_row[sn], apex])
        f.material_index = mat_idx
        for lp in f.loops:
            lp[uv].uv = (s_i / segs, 1.0)


def finalize_bmesh_object(name: str, bm, mats, col):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    tris = sum(max(1, len(p.vertices) - 2) for p in me.polygons)
    return obj, tris


# ---------------------------------------------------------------------------
# Procedural Texture Generators (pure-Python PNG writer, zero external deps)
# ---------------------------------------------------------------------------
def write_rgb_png(path: Path, w: int, h: int, buf: bytearray):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw.extend(buf[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    path.write_bytes(data)


def generate_sprint11_textures():
    MAPS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. 'No Entry' Brick Road Sign (256x256)
    sign_path = MAPS_DIR / "Sign_NoEntry_Brick.png"
    w = h = 256
    buf = bytearray([228] * (w * h * 3))
    cx = cy = 127.5
    for y in range(h):
        for x in range(w):
            dist = math.hypot(x - cx, y - cy)
            i = (y * w + x) * 3
            if dist <= 122.0:
                if dist >= 114.0:
                    buf[i:i + 3] = bytes((245, 245, 245))
                elif 42 <= x <= 214 and 106 <= y <= 150:
                    buf[i:i + 3] = bytes((248, 248, 248))
                else:
                    buf[i:i + 3] = bytes((195, 26, 26))
    write_rgb_png(sign_path, w, h, buf)

    # 2. A-08 Narrow Grey Footpath Tiles (256x256)
    tile_path = MAPS_DIR / "Courtyard_Footpath_Tiles_A08.png"
    w = h = 256
    buf = bytearray([82] * (w * h * 3))
    rows, cols = 16, 8
    rh, cw = h // rows, w // cols
    for y in range(h):
        r = y // rh
        ly = y % rh
        off = (cw // 2) if (r % 2 == 1) else 0
        for x in range(w):
            c = ((x + off) // cw) % cols
            lx = (x + off) % cw
            i = (y * w + x) * 3
            if ly == 0 or lx == 0:
                buf[i:i + 3] = bytes((72, 74, 76))
            else:
                sh = 114 + ((r * 37 + c * 53 + (x ^ y) % 5) % 24)
                buf[i:i + 3] = bytes((sh, sh + 1, sh - 1))
    write_rgb_png(tile_path, w, h, buf)

    # 3. A-06 Stenciled Parking '06' on dark asphalt slab (256x256)
    park_path = MAPS_DIR / "Courtyard_Parking_06.png"
    w = h = 256
    buf = bytearray(w * h * 3)
    glyph_0 = [
        "01110",
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "01110",
    ]
    glyph_6 = [
        "01110",
        "10000",
        "10000",
        "11110",
        "10001",
        "10001",
        "01110",
    ]
    for y in range(h):
        for x in range(w):
            i = (y * w + x) * 3
            v = 56 + ((x * 13 + y * 29) % 9)
            r, g, b = v, v + 1, v + 3
            if (6 <= x <= 16 or 239 <= x <= 249) and 6 <= y <= 250:
                r, g, b = 224, 224, 220
            elif 6 <= y <= 16 and 6 <= x <= 249:
                r, g, b = 224, 224, 220
            # Draw '06' stencil in lower middle (y in [148..225])
            if 148 <= y < 225:
                gy = (y - 148) // 11
                if 74 <= x < 124 and glyph_0[gy][(x - 74) // 10] == "1":
                    r, g, b = 228, 228, 224
                elif 136 <= x < 186 and glyph_6[gy][(x - 136) // 10] == "1":
                    r, g, b = 228, 228, 224
            buf[i:i + 3] = bytes((r, g, b))
    write_rgb_png(park_path, w, h, buf)

    return sign_path, tile_path, park_path


# ---------------------------------------------------------------------------
# PART 1: H4-011 — Relocate V41 from Entrance 2 (doors[5]) to Entrance 5 (doors[2])
# ---------------------------------------------------------------------------
def compute_mount_frame_for_door(scene, door_obj, doors_dict):
    house = next(o for o in scene.objects if o.get("osm_id") == m_v41.HOUSE_OSM_ID)
    axis = bbox_center_world(doors_dict[6]) - bbox_center_world(doors_dict[1])
    axis.z = 0.0
    axis.normalize()
    rear = Vector((-axis.y, axis.x, 0.0))
    if rear.dot(bbox_center_world(door_obj) - bbox_center_world(house)) < 0.0:
        rear = -rear
    right = Vector((-rear.y, rear.x, 0.0))

    rear_face = None
    for poly in house.data.polygons:
        world_normal = (house.matrix_world.to_3x3() @ poly.normal).normalized()
        if world_normal.dot(rear) > 0.999:
            rear_face = poly
            break
    assert rear_face is not None, "Could not locate rear wall face on House 4"

    d_center = bbox_center_world(door_obj)
    sample_vert = house.matrix_world @ house.data.vertices[rear_face.vertices[0]].co
    wall_offset = (sample_vert - d_center).dot(rear)
    origin = Vector((d_center.x, d_center.y, 0.0)) + rear * wall_offset
    origin.z = 0.0
    rot = Matrix((right, -rear, Vector((0.0, 0.0, 1.0)))).transposed().to_4x4()
    mount_matrix = Matrix.Translation(origin) @ rot
    return house, rear_face.index, mount_matrix, origin, right, rear


def restore_uncut_house_meshes_from_baseline(scene):
    """Replace only mesh geometry (preserving materials & transforms) of the 14 rear-wall/window objects
    from the pre-V41-mount baseline so the old cut at doors[5] is 100% restored seamlessly."""
    assert UNCUT_BASELINE.exists(), f"Missing baseline blend: {UNCUT_BASELINE}"

    # Load clean objects temporarily from baseline blend
    existing_objs = set(bpy.data.objects.keys())
    with bpy.data.libraries.load(str(UNCUT_BASELINE), link=False) as (data_from, data_to):
        data_to.objects = [nm for nm in UNCUT_TARGET_NAMES if nm in data_from.objects]

    restored = 0
    for loaded_obj in list(data_to.objects):
        if loaded_obj is None:
            continue
        # Match target object name in current scene (strip .001 suffix added on collision)
        base_name = loaded_obj.name
        if base_name not in UNCUT_TARGET_NAMES:
            for cand in UNCUT_TARGET_NAMES:
                if base_name.startswith(cand + "."):
                    base_name = cand
                    break
        target = scene.objects.get(base_name) or bpy.data.objects.get(base_name)
        if target is not None and target.type == "MESH" and loaded_obj.type == "MESH":
            old_mats = list(target.data.materials)
            old_mesh = target.data
            new_mesh = loaded_obj.data.copy()
            # Re-bind current scene's materials by slot index/name
            new_mesh.materials.clear()
            for idx, src_mat in enumerate(loaded_obj.data.materials):
                if idx < len(old_mats) and old_mats[idx] is not None:
                    new_mesh.materials.append(old_mats[idx])
                elif src_mat is not None and bpy.data.materials.get(src_mat.name):
                    new_mesh.materials.append(bpy.data.materials[src_mat.name])
                else:
                    new_mesh.materials.append(src_mat)
            target.data = new_mesh
            target.data.update()
            if old_mesh.users == 0:
                bpy.data.meshes.remove(old_mesh)
            restored += 1
        # Clean up temporary loaded object & mesh
        tmp_mesh = loaded_obj.data
        bpy.data.objects.remove(loaded_obj, do_unlink=True)
        if tmp_mesh and tmp_mesh.users == 0:
            bpy.data.meshes.remove(tmp_mesh)

    assert restored == len(UNCUT_TARGET_NAMES), f"Expected {len(UNCUT_TARGET_NAMES)} restored meshes, got {restored}"
    print(f"H4011_RESTORED_UNCUT_BASE count={restored}")


def update_unified_brick_materials_phase(origin: Vector, right: Vector, u0_wall: float):
    for base_name in m_v41.BRICK_WORLD_X_MATERIALS:
        mat = bpy.data.materials.get(base_name + " (unified)")
        if mat is None or not mat.node_tree:
            continue
        for node in mat.node_tree.nodes:
            if node.type == "VECT_MATH" and node.operation == "SUBTRACT":
                node.inputs[1].default_value = (origin.x, origin.y, origin.z)
            elif node.type == "VECT_MATH" and node.operation == "DOT_PRODUCT":
                node.inputs[1].default_value = (right.x, right.y, right.z)
            elif node.type == "MATH" and node.operation == "SUBTRACT":
                node.inputs[0].default_value = u0_wall


def apply_h4011_relocate_v41():
    scene = bpy.context.scene
    if scene.get("h4011_v41_relocated_to_entrance5"):
        print("H4011 already relocated to Entrance 5; verifying apertures & plaque 2 alignment.")
        # Center Plaque 2 directly over restored Entrance 2 double doors (+0.32 m along wall)
        p2 = bpy.data.objects.get("H4009 :: Plaque Entrance 2")
        if p2 and not scene.get("h4011_p2_centered"):
            p2.location += AXIS_ALONG * 0.34
            scene["h4011_p2_centered"] = True
            print("H4011_PLAQUE2_CENTERED")
        doors = {i: bpy.data.objects[f"House4 entrance {i:02d} \u2014 Door"] for i in range(1, 7)}
        house = next(o for o in scene.objects if o.get("osm_id") == m_v41.HOUSE_OSM_ID)
        axis = bbox_center_world(doors[6]) - bbox_center_world(doors[1])
        axis.z = 0.0; axis.normalize()
        rear = Vector((-axis.y, axis.x, 0.0))
        if rear.dot(bbox_center_world(doors[1]) - bbox_center_world(house)) < 0.0:
            rear = -rear
        right = Vector((-rear.y, rear.x, 0.0))
        origin_e2 = Vector(tuple(scene["h4011_origin_e2"]))
        rot = Matrix((right, -rear, Vector((0.0, 0.0, 1.0)))).transposed().to_4x4()
        mm_e2 = Matrix.Translation(origin_e2) @ rot
        deps = bpy.context.evaluated_depsgraph_get()
        ap = v_v41.verify_apertures(scene, deps, mm_e2)
        print(f"H4011_VERIFY_APERTURES_PASS rays={ap['total_rays']} neg={ap['historic_b_upper_slot_negative_control']} blockers={len(ap['scene_wall_blockers'])}")
        return

    doors = {i: bpy.data.objects[f"House4 entrance {i:02d} \u2014 Door"] for i in range(1, 7)}
    step_vec = bbox_center_world(doors[3]) - bbox_center_world(doors[2])
    step_vec.z = 0.0

    # Compute exact old frame (doors[5]) and target frame (doors[2] = real Entrance 5!)
    # First restore uncut meshes so rear_face is a clean single quad
    restore_uncut_house_meshes_from_baseline(scene)
    bpy.context.view_layer.update()

    house, rear_face_idx, mm_e2, origin_e2, right_e2, rear_e2 = compute_mount_frame_for_door(scene, doors[2], doors)
    _, _, mm_e5_old, origin_e5_old, _, _ = compute_mount_frame_for_door(scene, doors[5], doors)

    delta_v41 = origin_e2 - origin_e5_old
    delta_v41.z = 0.0
    print(f"H4011_DELTA_V41 world=({delta_v41.x:.4f}, {delta_v41.y:.4f}, {delta_v41.z:.4f})")

    # 1. Move all 896 objects in 'Facade 5 — V41 mounted' (including child collections!) by delta_v41
    v41_col = bpy.data.collections.get(m_v41.MOUNT_COLLECTION_NAME)
    assert v41_col is not None, "Missing 'Facade 5 — V41 mounted' collection"
    v41_objs = list({o for o in v41_col.all_objects})
    v41_roots = [o for o in v41_objs if o.parent is None or o.parent not in v41_objs]
    for o in v41_roots:
        o.location += delta_v41
    print(f"H4011_MOVED_V41 objs={len(v41_objs)} roots={len(v41_roots)}")

    # 2. Move 'House4 entrance 02 — V41 detailed' (99 meshes) to Entrance 2 slot (+3 * step_vec)
    e2_col = bpy.data.collections.get("House4 entrance 02 \u2014 V41 detailed")
    assert e2_col is not None, "Missing 'House4 entrance 02 — V41 detailed' collection"
    delta_e2_to_e5 = step_vec * 3.0
    e2_objs = list({o for o in e2_col.all_objects})
    e2_roots = [o for o in e2_objs if o.parent is None or o.parent not in e2_objs]
    # Keep a virtual reference of old door 2 world pos before moving it!
    for o in e2_roots:
        o.location += delta_e2_to_e5
    e2_col.name = "House4 entrance 05 \u2014 V41 detailed (Real Entrance 2)"
    print(f"H4011_MOVED_E2_DETAILED_TO_REAL_E2 objs={len(e2_objs)} delta=({delta_e2_to_e5.x:.3f},{delta_e2_to_e5.y:.3f})")

    # Also relocate 'House4 entrance 02 — Door' object name -> swap roles cleanly so doors[2] stays at S=29.07 for reference scripts
    # Wait: 'House4 entrance 02 — Door' was inside e2_col and moved to real Entrance 2 (S~92.6)!
    # Swap the names of Door 02 and archived Door 05? No: let's keep Door 02 at real Entrance 2 and store origin_e2 in scene prop.
    # Actually better: restore original House4 entrance 02 — Door? No, V41 has its own 'V41 :: Entry5 door leaf...'!
    # So let's rename moved 'House4 entrance 02 — Door' -> 'House4 entrance 05 — Door (Real E2)' and move archived Door 05 to origin_e2 as 'House4 entrance 02 — Door (Ref)'?
    # Simpler: keep exact door positions clear for verify_apertures using saved mm_e2!

    # 3. Cut main house rear wall, continuous rear bands, and overlapping procedural windows strictly at mm_e2!
    bpy.context.view_layer.update()
    wall_cut = m_v41.cut_main_house_rear_wall(house, rear_face_idx, mm_e2)
    update_unified_brick_materials_phase(origin_e2, right_e2, wall_cut["wall_uv_u0"])

    m_v41.split_rear_extrusion_band(scene.objects["House4 facade \u2014 Stone base"], mm_e2, (-0.20, 0.05), (0.0, 0.70), m_v41.SECTION_X_LEFT, m_v41.SECTION_X_RIGHT)
    m_v41.split_rear_extrusion_band(scene.objects["House4 facade \u2014 Pipe"], mm_e2, (-0.15, 0.0), (2.80, 2.95), m_v41.SECTION_X_LEFT, m_v41.SECTION_X_RIGHT)
    m_v41.split_rear_extrusion_band(scene.objects["House4 facade \u2014 Concrete"], mm_e2, (-0.25, 0.08), (30.15, 30.38), m_v41.SECTION_X_LEFT, m_v41.SECTION_X_RIGHT)
    m_v41.split_rear_extrusion_band(scene.objects["House4 facade \u2014 Grass"], mm_e2, (-2.65, -0.15), (0.0, 0.06), m_v41.APRON_X_LEFT, m_v41.APRON_X_RIGHT)

    win_clean = m_v41.remove_overlapping_procedural_windows(scene, mm_e2)
    print(f"H4011_CUT_PASS clusters_removed={win_clean['clusters_removed']} crossing_unresolved={win_clean['crossing_faces_unresolved']}")

    # 4. Align Plaques 2 & 5 to exact door planes after the swap!
    p2 = bpy.data.objects.get("H4009 :: Plaque Entrance 2")
    p5 = bpy.data.objects.get("H4009 :: Plaque Entrance 5")
    # Find V41 door header center (real Entrance 5) and moved detailed Door 02 center (real Entrance 2)
    d_real_e2 = bpy.data.objects.get("House4 entrance 02 \u2014 Door")
    if p2 and d_real_e2:
        c2 = bbox_center_world(d_real_e2)
        c2_p = bbox_center_world(p2)
        # Keep plaque proud of door front by 0.04 m along rear_e2
        delta_p2 = (Vector((c2.x, c2.y, 2.19)) + rear_e2 * 0.09) - c2_p
        p2.location += delta_p2
    if p5:
        # V41 Entry5 door plane is at local y=-0.02, x=0.0, z=2.19 in mm_e2
        target_p5 = mm_e2 @ Vector((0.0, -0.14, 2.19))
        c5_p = bbox_center_world(p5)
        p5.location += (target_p5 - c5_p)

    # 5. Shift any CC0 :: Shrub colliding with V41 white boarded storefront (S=[16.5, 33.5]) strictly parallel to wall axis!
    wall_axis = step_vec.normalized()
    for obj in bpy.data.objects:
        if obj.name.startswith("CC0 :: Shrub"):
            s_c, d_c, _ = world_to_sdz(bbox_center_world(obj))
            if 16.5 <= s_c <= 34.0 and d_c < 2.2:
                obj.location += wall_axis * 12.0  # move cleanly along wall plane north of V41
                print(f"H4011_CLEARED_SHRUB {obj.name}")

    # 6. Full PROCESS-075 independent 342-ray aperture verification on mm_e2!
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    ap = v_v41.verify_apertures(scene, deps, mm_e2)
    print(f"H4011_VERIFY_APERTURES_PASS rays={ap['total_rays']} neg={ap['historic_b_upper_slot_negative_control']} blockers={len(ap['scene_wall_blockers'])}")

    # Save mm_e2 origin on scene for idempotent re-verification
    scene["h4011_v41_relocated_to_entrance5"] = True
    scene["h4011_origin_e2"] = [origin_e2.x, origin_e2.y, origin_e2.z]


# ---------------------------------------------------------------------------
# PART 2: YARD-018 — North Courtyard Entrance Node (P007, P008-W/S, gallery22)
# ---------------------------------------------------------------------------
def build_yard018_north_entrance(sign_path: Path):
    col = clear_collection("YARD018 :: North Entrance Gate, Vent Shaft & Hemispheres")

    # Archive legacy solid blue slab 'House4 facade — Blue fence' replaced by realistic YARD018 picket fence
    old_bf = bpy.data.objects.get("House4 facade \u2014 Blue fence")
    arch = bpy.data.collections.get(m_v41.ARCHIVE_COLLECTION_NAME)
    if old_bf and arch:
        for c in list(old_bf.users_collection):
            c.objects.unlink(old_bf)
        if old_bf.name not in arch.objects:
            arch.objects.link(old_bf)
        print("YARD018_ARCHIVED_LEGACY_BLUE_FENCE")

    mat_blue = make_pbr_mat("YARD018 :: North Blue Metal Fence", (0.045, 0.115, 0.28), roughness=0.45, metallic=0.55)
    mat_vent_tile = make_pbr_mat("YARD018 :: Vent Shaft Dark Tile", (0.16, 0.17, 0.19), roughness=0.68, metallic=0.05)
    mat_vent_grille = make_pbr_mat("YARD018 :: Vent Shaft Grille", (0.08, 0.085, 0.09), roughness=0.52, metallic=0.65)
    mat_hemi_white = make_pbr_mat("YARD018 :: Concrete Hemisphere White", (0.76, 0.76, 0.74), roughness=0.86)
    mat_post = make_pbr_mat("YARD018 :: Sign Post Metal", (0.72, 0.73, 0.74), roughness=0.42, metallic=0.65)
    mat_sign = make_pbr_mat("YARD018 :: Sign No Entry Brick", (1.0, 1.0, 1.0), roughness=0.35, metallic=0.10, alb_path=sign_path)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Dark-blue metal picket fence along north courtyard edge (S = 124.80)
    # Leave driveway gate D=[3.2, 8.2] OPEN (swing leaves folded inward so player walks freely!)
    # and pedestrian wicket D=[1.0, 2.2] OPEN as well.
    s_f = 124.80
    fence_segments = [
        (-1.2, 1.0),    # House 4 NW corner to wicket
        (2.2, 3.2),     # Wicket to vehicle gate
        (8.2, 24.5),    # Vehicle gate west across north courtyard boundary
    ]
    for d0, d1 in fence_segments:
        # Top & bottom horizontal rails
        add_world_slab_sd(bm, uv, s_f - 0.03, s_f + 0.03, d0, d1, 0.18, 0.23, mat_idx=0, tile_m=2.0)
        add_world_slab_sd(bm, uv, s_f - 0.03, s_f + 0.03, d0, d1, 1.88, 1.93, mat_idx=0, tile_m=2.0)
        # End posts
        for dp in (d0, d1):
            add_world_slab_sd(bm, uv, s_f - 0.05, s_f + 0.05, dp - 0.05, dp + 0.05, 0.0, 2.08, mat_idx=0, tile_m=2.0)
        # Vertical pickets (spacing 0.16 m)
        d_cur = d0 + 0.12
        while d_cur < d1 - 0.08:
            add_world_slab_sd(bm, uv, s_f - 0.015, s_f + 0.015, d_cur - 0.015, d_cur + 0.015, 0.08, 2.02, mat_idx=0, tile_m=1.0)
            d_cur += 0.16

    # Open swing vehicle gate leaves folded inward (-S direction) at D=3.2 and D=8.2 (clear 5.0 m opening!)
    for d_hinge in (3.25, 8.15):
        s0_leaf, s1_leaf = s_f - 2.35, s_f
        add_world_slab_sd(bm, uv, s0_leaf, s1_leaf, d_hinge - 0.03, d_hinge + 0.03, 0.18, 0.24, mat_idx=0, tile_m=2.0)
        add_world_slab_sd(bm, uv, s0_leaf, s1_leaf, d_hinge - 0.03, d_hinge + 0.03, 1.88, 1.94, mat_idx=0, tile_m=2.0)
        add_world_slab_sd(bm, uv, s0_leaf, s0_leaf + 0.06, d_hinge - 0.035, d_hinge + 0.035, 0.18, 1.94, mat_idx=0, tile_m=2.0)
        s_cur = s0_leaf + 0.18
        while s_cur < s1_leaf - 0.10:
            add_world_slab_sd(bm, uv, s_cur - 0.015, s_cur + 0.015, d_hinge - 0.015, d_hinge + 0.015, 0.18, 1.94, mat_idx=0, tile_m=1.0)
            s_cur += 0.18

    # 2. Dark tiled rectangular vent shaft with top metal grille (P008-S/W, northeast corner S=[125.4, 127.0], D=[-4.2, -1.8])
    add_world_slab_sd(bm, uv, 125.40, 127.00, -4.20, -1.80, 0.0, 0.84, mat_idx=1, tile_m=1.2)
    add_world_slab_sd(bm, uv, 125.35, 127.05, -4.25, -1.75, 0.84, 0.90, mat_idx=2, tile_m=1.0)
    # Top louver bars
    for k in range(7):
        sk = 125.55 + k * 0.22
        add_world_slab_sd(bm, uv, sk - 0.02, sk + 0.02, -4.15, -1.85, 0.90, 0.94, mat_idx=2, tile_m=1.0)

    # 3. Chain of white concrete hemispheres along north drive & fence (P008-W/S)
    hemi_coords = [
        # Along blue fence front (S=125.4)
        (125.45, -0.5), (125.45, 0.8), (125.45, 9.2), (125.45, 11.4), (125.45, 13.6),
        (125.45, 15.8), (125.45, 18.0), (125.45, 20.2), (125.45, 22.4),
        # Second line across north drive toward 2A (S=130.0)
        (130.0, 1.0), (130.0, 3.2), (130.0, 5.4), (130.0, 7.6), (130.0, 9.8),
        (130.0, 12.0), (130.0, 14.2), (130.0, 16.4), (130.0, 18.6),
    ]
    for sh, dh in hemi_coords:
        add_hemisphere(bm, uv, sd_to_world(sh, dh, 0.02), radius=0.23, height=0.24, mat_idx=3, segs=10, rings=4)

    # 4. 'No Entry' Brick road sign on white pole near north gate (gallery22.webp, S=125.3, D=2.65)
    add_world_slab_sd(bm, uv, 125.27, 125.33, 2.62, 2.68, 0.0, 2.38, mat_idx=4, tile_m=1.0)
    sign_c = sd_to_world(125.36, 2.65, 2.15)
    # Facing north (+AXIS_ALONG) and a back face facing courtyard (-AXIS_ALONG)
    add_solid_panel_slab(bm, uv, sign_c, AXIS_OUT, AXIS_ALONG, 0.60, 0.60, 0.03, front_mat_idx=5, back_mat_idx=4)

    _, tris = finalize_bmesh_object(
        "YARD018 :: North Blue Fence, Gates, Vent Shaft, Hemispheres & Sign",
        bm,
        [mat_blue, mat_vent_tile, mat_vent_grille, mat_hemi_white, mat_post, mat_sign],
        col,
    )
    print(f"YARD018_BUILD_PASS tris={tris}")


# ---------------------------------------------------------------------------
# PART 3: YARD-019 — Pedestrian Links & Small Forms (A-06, A-08, P001-DOWN, gallery21)
# ---------------------------------------------------------------------------
def build_yard019_footpath_and_small_forms(tile_path: Path, park_path: Path):
    col = clear_collection("YARD019 :: A08 Footpath, Bench, Parking 06 & Small Forms")

    mat_tiles = make_pbr_mat("YARD019 :: A08 Narrow Grey Footpath Tiles", (1.0, 1.0, 1.0), roughness=0.86, alb_path=tile_path)
    mat_park06 = make_pbr_mat("YARD019 :: A06 Parking Bay 06", (1.0, 1.0, 1.0), roughness=0.86, alb_path=park_path)
    mat_asph_edge = make_pbr_mat("YARD019 :: Parking Backing", (0.18, 0.19, 0.20), roughness=0.88)
    mat_wood = make_pbr_mat("YARD019 :: Bench Wood Slats", (0.30, 0.17, 0.09), roughness=0.78)
    mat_iron = make_pbr_mat("YARD019 :: Bench Cast Iron", (0.09, 0.09, 0.10), roughness=0.48, metallic=0.65)
    mat_hemi_yel = make_pbr_mat("YARD019 :: South Hemisphere Yellow", (0.72, 0.56, 0.10), roughness=0.82)
    mat_hemi_grey = make_pbr_mat("YARD019 :: South Hemisphere Grey", (0.68, 0.68, 0.66), roughness=0.86)
    mat_green_bin = make_pbr_mat("YARD019 :: Green Trash Container", (0.06, 0.24, 0.10), roughness=0.58, metallic=0.25)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. A-08 Narrow grey tiled footpath through courtyard birch lawn (D=[11.4, 12.55], S=[40.0, 114.0])
    # Plus short cross-connectors to driveway (D=[8.45, 11.4]) at S=50.5 and S=88.0
    add_world_slab_sd(bm, uv, 40.0, 114.0, 11.40, 12.55, 0.024, 0.052, mat_idx=0, tile_m=1.4)
    add_world_slab_sd(bm, uv, 49.8, 51.0, 8.45, 11.45, 0.024, 0.052, mat_idx=0, tile_m=1.4)
    add_world_slab_sd(bm, uv, 87.4, 88.6, 8.45, 11.45, 0.024, 0.052, mat_idx=0, tile_m=1.4)

    # Park bench + wooden-slat urn on the left edge of A-08 footpath (S=62.5, D=10.95, facing +AXIS_OUT)
    bs, bd = 62.5, 10.95
    # 2 iron legs
    for ds in (-0.72, 0.72):
        add_world_slab_sd(bm, uv, bs + ds - 0.04, bs + ds + 0.04, bd - 0.26, bd + 0.26, 0.04, 0.44, mat_idx=4, tile_m=1.0)
        add_world_slab_sd(bm, uv, bs + ds - 0.04, bs + ds + 0.04, bd - 0.28, bd - 0.21, 0.44, 0.88, mat_idx=4, tile_m=1.0)
    # 3 seat slats & 2 backrest slats
    for dd in (-0.16, 0.0, 0.16):
        add_world_slab_sd(bm, uv, bs - 0.88, bs + 0.88, bd + dd - 0.06, bd + dd + 0.06, 0.44, 0.49, mat_idx=3, tile_m=1.0)
    for zz in (0.62, 0.78):
        add_world_slab_sd(bm, uv, bs - 0.88, bs + 0.88, bd - 0.22, bd - 0.16, zz - 0.06, zz + 0.06, mat_idx=3, tile_m=1.0)
    # Small wooden-slat urn beside bench (S=61.1, D=10.95)
    add_world_slab_sd(bm, uv, 60.94, 61.26, 10.79, 11.11, 0.04, 0.56, mat_idx=3, tile_m=1.0)
    add_world_slab_sd(bm, uv, 60.96, 61.24, 10.81, 11.09, 0.54, 0.58, mat_idx=4, tile_m=1.0)

    # 2. A-06 Parking Bay '06' flush closed 3D slab strictly on Garage Apron Asphalt in front of 3rd garage row (S=24.8, D=27.2)
    # Top face gets full 0..1 UV of Courtyard_Parking_06.png
    p_c = sd_to_world(24.8, 27.2, 0.036)
    u = AXIS_ALONG * 1.40
    v = AXIS_OUT * 1.60
    w = UP * 0.010
    pts = [
        p_c - u - v - w, p_c + u - v - w, p_c + u + v - w, p_c - u + v - w,
        p_c - u - v + w, p_c + u - v + w, p_c + u + v + w, p_c - u + v + w,
    ]
    verts = [bm.verts.new(p) for p in pts]
    for fidx, midx in (((4, 5, 6, 7), 1), ((0, 3, 2, 1), 2), ((0, 1, 5, 4), 2), ((2, 3, 7, 6), 2), ((1, 2, 6, 5), 2), ((3, 0, 4, 7), 2)):
        f = bm.faces.new([verts[i] for i in fidx])
        f.material_index = midx
        for lp, c in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            lp[uv].uv = c

    # 3. P001-DOWN South Turn Hemispheres (1 large yellow + 3 grey along south entry curb, non-blocking)
    add_hemisphere(bm, uv, sd_to_world(-13.2, 1.85, 0.02), radius=0.28, height=0.26, mat_idx=5, segs=12, rings=4)
    for sh, dh in ((-14.8, 1.85), (-16.2, 2.40), (-13.2, 8.65)):
        add_hemisphere(bm, uv, sd_to_world(sh, dh, 0.02), radius=0.22, height=0.22, mat_idx=6, segs=10, rings=4)

    # 4. gallery21 Dark-green metal trash container near Entrance 4 wall recess (S=46.6, D=0.2, non-blocking)
    add_world_slab_sd(bm, uv, 46.25, 46.95, -0.15, 0.45, 0.04, 0.92, mat_idx=7, tile_m=1.0)
    add_world_slab_sd(bm, uv, 46.22, 46.98, -0.18, 0.48, 0.92, 0.98, mat_idx=4, tile_m=1.0)

    _, tris = finalize_bmesh_object(
        "YARD019 :: A08 Footpath, Bench, Parking 06, Hemispheres & Green Bin",
        bm,
        [mat_tiles, mat_park06, mat_asph_edge, mat_wood, mat_iron, mat_hemi_yel, mat_hemi_grey, mat_green_bin],
        col,
    )
    print(f"YARD019_BUILD_PASS tris={tris}")


def main():
    if not BACKUP_PRE_S11.exists():
        BACKUP_PRE_S11.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BLEND_PATH, BACKUP_PRE_S11)
        print(f"BACKUP_CREATED {BACKUP_PRE_S11}")

    sign_path, tile_path, park_path = generate_sprint11_textures()
    apply_h4011_relocate_v41()
    build_yard018_north_entrance(sign_path)
    build_yard019_footpath_and_small_forms(tile_path, park_path)

    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    print(f"SPRINT11_BLENDER_ALL_PASS saved={BLEND_PATH}")


if __name__ == "__main__":
    main()
