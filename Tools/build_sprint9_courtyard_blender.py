"""Sprint 9 Blender builder:
1. All 5 metric courtyard geometry/proportion fixes (COURTYARD_GEOMETRY_PROPORTIONS_AUDIT_2026-12-02.md):
   - Fix 1: Shift Dog Park + Palisadnik +8.0 m along House 4 S-axis (+4.045, +6.902) + relocate DogPark bench/bin to east fence (A-07).
   - Fix 2: Raise Boilerhouse 4s2 walls/roof/roof-vents from 2.47 m to 3.40 m (+0.93 m).
   - Fix 3: Add corrugated pitched roof ribs across connected garages + yellow-orange diamond panel (A-01) on SE gable (YARD-013).
   - Fix 4: Shift Ballerinas +4.5 m outward (-3.883, +2.275) to D~14.5 m + add flowerbeds/shrubs around Ballerinas & 4s2 (YARD-013).
   - Fix 5: Shift Workout REF-022 +4.5 m along S (+2.275, +3.883) to clear 4s2 entrance PH-006.
2. S9-02 (H4-009): Courtyard entrances 1-6 by REAL N->S numbering:
   - Move unique Entrance 1 left/right boxes to real Entrance 1 (north end, House4 entrance 06).
   - Generate crisp numbered plaques (Plaque_Entrance_1..6.png) and mount above all 6 doors.
   - Add entry handrails, ramp channels, courtyard benches & trash bins for real entrances 1-4 & 6.
3. S9-03 (YARD-012):
   - Generate upgraded seamless 512x512 Albedo (Macro Variation anti-tiling) + Tangent-Space Normal Maps
     for District Asphalt & District Grass and wire Principled BSDF NormalMap nodes.
   - Build chamfered concrete curbs along courtyard drive and garage access road turn near Ballerinas.

Run via:
  blender --factory-startup --python-exit-code 1 --background DorogomilovoUnified.blend \
      --python Tools/build_sprint9_courtyard_blender.py
"""
import math
import os
import random
import struct
import zlib
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(bpy.data.filepath).resolve().parents[3]
MAPS_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"
MAPS_DIR.mkdir(parents=True, exist_ok=True)

# House 4 courtyard orthonormal frame
P_SOUTH = Vector((-31.85, -40.27, 0.0))  # Real Entrance 6 (House4 entrance 01)
P_NORTH = Vector((21.72, 51.10, 0.0))    # Real Entrance 1 (House4 entrance 06)
AXIS_ALONG = (P_NORTH - P_SOUTH).normalized()                 # (~ +0.5056, +0.8628, 0)
AXIS_OUT = Vector((-AXIS_ALONG.y, AXIS_ALONG.x, 0.0))         # (~ -0.8628, +0.5056, 0)


# ---------------------------------------------------------------------------
# Minimal dependency-free PNG writer + procedural PBR texture & plaque bakery
# ---------------------------------------------------------------------------
def write_png_rgba(path: Path, w: int, h: int, pixels_bytes: bytes):
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        raw.extend(pixels_bytes[y * stride : (y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    path.write_bytes(png)


def tileable_value_noise(size: int, grid: int, seed: int):
    rng = random.Random(seed)
    vals = [[rng.random() for _ in range(grid)] for _ in range(grid)]
    out = [0.0] * (size * size)
    for y in range(size):
        fy = (y / size) * grid
        iy = int(fy) % grid
        ty = fy - int(fy)
        sy = ty * ty * (3.0 - 2.0 * ty)
        iy1 = (iy + 1) % grid
        for x in range(size):
            fx = (x / size) * grid
            ix = int(fx) % grid
            tx = fx - int(fx)
            sx = tx * tx * (3.0 - 2.0 * tx)
            ix1 = (ix + 1) % grid
            v00 = vals[iy][ix]
            v10 = vals[iy][ix1]
            v01 = vals[iy1][ix]
            v11 = vals[iy1][ix1]
            v0 = v00 + (v10 - v00) * sx
            v1 = v01 + (v11 - v01) * sx
            out[y * size + x] = v0 + (v1 - v0) * sy
    return out


def height_to_normal_png(path: Path, size: int, height_buf, strength: float):
    buf = bytearray(size * size * 4)
    for y in range(size):
        ym = (y - 1) % size
        yp = (y + 1) % size
        for x in range(size):
            xm = (x - 1) % size
            xp = (x + 1) % size
            dx = (height_buf[y * size + xp] - height_buf[y * size + xm]) * strength
            dy = (height_buf[yp * size + x] - height_buf[ym * size + x]) * strength
            nx, ny, nz = -dx, -dy, 1.0
            inv = 1.0 / math.sqrt(nx * nx + ny * ny + nz * nz)
            nx, ny, nz = nx * inv, ny * inv, nz * inv
            idx = (y * size + x) * 4
            buf[idx] = max(0, min(255, int((nx * 0.5 + 0.5) * 255)))
            buf[idx + 1] = max(0, min(255, int((ny * 0.5 + 0.5) * 255)))
            buf[idx + 2] = max(0, min(255, int((nz * 0.5 + 0.5) * 255)))
            buf[idx + 3] = 255
    write_png_rgba(path, size, size, bytes(buf))


def generate_yard012_textures():
    size = 512
    # 1. Asphalt with Macro Variation (low-freq patches + medium wear + fine aggregate) + Normal Map
    macro = tileable_value_noise(size, 4, 101)
    med = tileable_value_noise(size, 16, 102)
    fine = tileable_value_noise(size, 64, 103)
    rng = random.Random(104)
    albedo = bytearray(size * size * 4)
    height = [0.0] * (size * size)
    for i in range(size * size):
        grain = rng.random()
        # Macro variation breaks repetition noticeably at courtyard distances
        m_val = (macro[i] - 0.5) * 0.24 + (med[i] - 0.5) * 0.14
        f_val = (fine[i] - 0.5) * 0.12 + (grain - 0.5) * 0.10
        base = 0.29 + m_val + f_val
        r = max(0, min(255, int((base + 0.006) * 255)))
        g = max(0, min(255, int((base + 0.004) * 255)))
        b = max(0, min(255, int((base + 0.012) * 255)))
        albedo[i * 4 : i * 4 + 4] = bytes((r, g, b, 255))
        height[i] = med[i] * 0.35 + fine[i] * 0.40 + grain * 0.25

    asph_alb = MAPS_DIR / "Courtyard_Asphalt_Tile.png"
    asph_nrm = MAPS_DIR / "Courtyard_Asphalt_Normal.png"
    write_png_rgba(asph_alb, size, size, bytes(albedo))
    height_to_normal_png(asph_nrm, size, height, strength=2.6)

    # 2. Grass with Macro Variation (lush vs dry/trampled soil patches) + Normal Map
    g_macro = tileable_value_noise(size, 4, 201)
    g_med = tileable_value_noise(size, 14, 202)
    g_fine = tileable_value_noise(size, 56, 203)
    rng2 = random.Random(204)
    g_albedo = bytearray(size * size * 4)
    g_height = [0.0] * (size * size)
    for i in range(size * size):
        blade = rng2.random()
        dry = max(0.0, (g_macro[i] - 0.58) * 1.9)  # soil/dry grass macro patch
        lush = (g_med[i] - 0.5) * 0.16 + (g_fine[i] - 0.5) * 0.14 + (blade - 0.5) * 0.09
        rf = 0.19 + dry * 0.14 + lush * 0.55
        gf = 0.34 - dry * 0.07 + lush * 0.85
        bf = 0.12 + dry * 0.04 + lush * 0.35
        g_albedo[i * 4 : i * 4 + 4] = bytes((
            max(0, min(255, int(rf * 255))),
            max(0, min(255, int(gf * 255))),
            max(0, min(255, int(bf * 255))),
            255,
        ))
        g_height[i] = g_med[i] * 0.30 + g_fine[i] * 0.45 + blade * 0.25

    grass_alb = MAPS_DIR / "Courtyard_Grass_Tile.png"
    grass_nrm = MAPS_DIR / "Courtyard_Grass_Normal.png"
    write_png_rgba(grass_alb, size, size, bytes(g_albedo))
    height_to_normal_png(grass_nrm, size, g_height, strength=3.0)

    # 3. Yellow-orange diamond-patterned garage panel (A-01)
    p_size = 512
    p_noise = tileable_value_noise(p_size, 12, 301)
    p_buf = bytearray(p_size * p_size * 4)
    p_h = [0.0] * (p_size * p_size)
    cells = 6
    for y in range(p_size):
        v = y / p_size
        for x in range(p_size):
            u = x / p_size
            # Border frame
            border = (u < 0.045 or u > 0.955 or v < 0.045 or v > 0.955)
            # Diamond relief coordinates
            du = (u * cells) % 1.0 - 0.5
            dv = (v * cells) % 1.0 - 0.5
            diamond = 1.0 - min(1.0, (abs(du) + abs(dv)) * 2.0)
            wear = (p_noise[y * p_size + x] - 0.5) * 0.16
            if border:
                rf, gf, bf = 0.56 + wear * 0.4, 0.34 + wear * 0.3, 0.10 + wear * 0.2
                hval = 0.15
            else:
                shade = 0.78 + diamond * 0.26 + wear
                rf = 0.88 * shade
                gf = 0.54 * shade
                bf = 0.11 * shade
                hval = 0.2 + diamond * 0.8
            idx = (y * p_size + x) * 4
            p_buf[idx] = max(0, min(255, int(rf * 255)))
            p_buf[idx + 1] = max(0, min(255, int(gf * 255)))
            p_buf[idx + 2] = max(0, min(255, int(bf * 255)))
            p_buf[idx + 3] = 255
            p_h[y * p_size + x] = hval

    yellow_alb = MAPS_DIR / "Courtyard_Garage_YellowDiamond.png"
    yellow_nrm = MAPS_DIR / "Courtyard_Garage_YellowDiamond_Normal.png"
    write_png_rgba(yellow_alb, p_size, p_size, bytes(p_buf))
    height_to_normal_png(yellow_nrm, p_size, p_h, strength=3.5)

    return {
        "asph_alb": asph_alb,
        "asph_nrm": asph_nrm,
        "grass_alb": grass_alb,
        "grass_nrm": grass_nrm,
        "yellow_alb": yellow_alb,
        "yellow_nrm": yellow_nrm,
    }


# 5x7 crisp bitmap font for Russian "ПОДЪЕЗД 1..6" plaques
FONT_5X7 = {
    "П": ["11111", "10001", "10001", "10001", "10001", "10001", "10001"],
    "О": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "Д": ["00110", "01010", "01010", "01010", "01010", "11111", "10001"],
    "Ъ": ["11000", "01000", "01110", "01001", "01001", "01001", "01110"],
    "Е": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "З": ["01110", "10001", "00001", "00110", "00001", "10001", "01110"],
    "№": ["10010", "11011", "10110", "10010", "00000", "00011", "00000"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["01110", "10001", "00001", "00110", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    " ": ["00000"] * 7,
}


def generate_entrance_plaques():
    w, h = 256, 128
    paths = {}
    for num in range(1, 7):
        buf = bytearray(w * h * 4)
        # Moscow courtyard dark blue enamel plaque with crisp white border
        for y in range(h):
            for x in range(w):
                border = (x < 6 or x >= w - 6 or y < 6 or y >= h - 6)
                inner_frame = (10 <= x < 13 or w - 13 <= x < w - 10 or 10 <= y < 13 or h - 13 <= y < h - 10)
                if border:
                    c = (28, 42, 74, 255)
                elif inner_frame:
                    c = (232, 238, 246, 255)
                else:
                    c = (24, 52, 108, 255)
                idx = (y * w + x) * 4
                buf[idx : idx + 4] = bytes(c)

        def draw_text(text: str, x0: int, y0: int, scale: int, color=(244, 247, 252, 255)):
            cx = x0
            for ch in text:
                glyph = FONT_5X7.get(ch, FONT_5X7[" "])
                for gy, row in enumerate(glyph):
                    for gx, bit in enumerate(row):
                        if bit == "1":
                            for sy in range(scale):
                                for sx in range(scale):
                                    px = cx + gx * scale + sx
                                    py = y0 + gy * scale + sy
                                    if 0 <= px < w and 0 <= py < h:
                                        idx = (py * w + px) * 4
                                        buf[idx : idx + 4] = bytes(color)
                cx += 6 * scale

        # Top row: "ПОДЪЕЗД" (scale 4 -> 7 chars * 24 = 168 px, centered)
        draw_text("ПОДЪЕЗД", (w - 7 * 24 + 4) // 2, 22, scale=4)
        # Bottom row: large entrance digit (scale 7 -> 35x49 px, centered)
        draw_text(str(num), (w - 5 * 7) // 2, 62, scale=7)

        out = MAPS_DIR / f"Plaque_Entrance_{num}.png"
        write_png_rgba(out, w, h, bytes(buf))
        paths[num] = out
    return paths


# ---------------------------------------------------------------------------
# Blender material & geometry helpers
# ---------------------------------------------------------------------------
def get_or_create_collection(name: str):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def clear_collection(name: str):
    col = bpy.data.collections.get(name)
    if col is None:
        return get_or_create_collection(name)
    for obj in list(col.objects):
        me = obj.data if obj.type == "MESH" else None
        bpy.data.objects.remove(obj, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
    return col


def load_image_fresh(path: Path, colorspace: str = "sRGB"):
    abs_path = str(path.resolve())
    for img in list(bpy.data.images):
        if Path(bpy.path.abspath(img.filepath)).resolve() == path.resolve() or img.name == path.name:
            img.filepath = abs_path
            if img.packed_file:
                img.unpack(method="REMOVE")
            img.reload()
            img.colorspace_settings.name = colorspace
            return img
    img = bpy.data.images.load(abs_path)
    img.colorspace_settings.name = colorspace
    return img


def make_pbr_mat(name: str, rgb_linear, roughness=0.75, metallic=0.0, alb_path: Path = None, nrm_path: Path = None, bump_scale=0.65):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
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
    if nrm_path is not None:
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = load_image_fresh(nrm_path, "Non-Color")
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = bump_scale
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_box_uv(bm, uv_layer, center: Vector, u_dir: Vector, v_dir: Vector, w_dir: Vector, sx: float, sy: float, sz: float, mat_idx: int = 0, uv_scale: float = 1.0):
    """Create an oriented box in bmesh with planar world-scale UVs and outward normals."""
    u = u_dir.normalized() * (sx * 0.5)
    v = v_dir.normalized() * (sy * 0.5)
    w = w_dir.normalized() * (sz * 0.5)
    pts = [
        center - u - v - w,
        center + u - v - w,
        center + u + v - w,
        center - u + v - w,
        center - u - v + w,
        center + u - v + w,
        center + u + v + w,
        center - u + v + w,
    ]
    verts = [bm.verts.new(p) for p in pts]
    faces_idx = [
        (0, 3, 2, 1),  # bottom (-w)
        (4, 5, 6, 7),  # top (+w)
        (0, 1, 5, 4),  # -v
        (2, 3, 7, 6),  # +v
        (1, 2, 6, 5),  # +u
        (3, 0, 4, 7),  # -u
    ]
    uv_dims = [
        (sx, sy),
        (sx, sy),
        (sx, sz),
        (sx, sz),
        (sy, sz),
        (sy, sz),
    ]
    for fidx, (du, dv) in zip(faces_idx, uv_dims):
        f = bm.faces.new([verts[i] for i in fidx])
        f.material_index = mat_idx
        coords = [(0.0, 0.0), (du * uv_scale, 0.0), (du * uv_scale, dv * uv_scale), (0.0, dv * uv_scale)]
        for loop, uv in zip(f.loops, coords):
            loop[uv_layer].uv = uv


def add_quad_uv01(bm, uv_layer, p0: Vector, p1: Vector, p2: Vector, p3: Vector, mat_idx: int = 0):
    verts = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
    f = bm.faces.new(verts)
    f.material_index = mat_idx
    # PNG origin is top-left, Blender UV V=1 is top
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv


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


def world_bbox(obj):
    pts = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
    minv = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    maxv = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return minv, maxv


# ---------------------------------------------------------------------------
# Step 1: 5 Metric Courtyard Geometry Fixes (idempotent via scene property)
# ---------------------------------------------------------------------------
def apply_five_metric_fixes():
    scene = bpy.context.scene
    if scene.get("sprint9_metric_fixes_applied"):
        print("SPRINT9_METRIC_FIXES already applied; skipping one-time translations.")
        return

    # FIX 1: Shift Dog Park + Palisadnik by +8.0 m along House 4 S-axis
    delta_dog = AXIS_ALONG * 8.0
    dog_cols = [
        "YARD010A :: Extended dog park fence candidate",
        "Dog park gazebo P005 - provisional",
        "YARD010A :: Dog park expanded layout hypothesis",
    ]
    moved_dog = 0
    for cname in dog_cols:
        col = bpy.data.collections.get(cname)
        if not col:
            continue
        for o in col.objects:
            if o.parent is None:
                o.location += delta_dog
                moved_dog += 1

    yard_col = bpy.data.collections.get("Courtyard — YARD-010A (Ballerinas, Dog Park, Palisadnik)")
    dog_keywords = (
        "DogPark",
        "Palisadnik Lawn",
        "Flagstone Arched Bridge",
        "Bridge Ornate Green Railings",
        "Expanded dog park",
        "Wicket to gazebo",
        "Approach from single entrance",
        "Palisadnik Foliage",
    )
    if yard_col:
        for o in yard_col.objects:
            if o.parent is None and any(k in o.name for k in dog_keywords):
                o.location += delta_dog
                moved_dog += 1
    bpy.context.view_layer.update()

    # Relocate DogPark Bench Wood & Iron to interior of east fence (opposite Real E6, A-07)
    bench_wood = bpy.data.objects.get("YARD010A :: DogPark Bench Wood")
    bench_iron = bpy.data.objects.get("YARD010A :: DogPark Bench Iron")
    if bench_wood and bench_iron:
        bmin, bmax = world_bbox(bench_wood)
        cur_center = (bmin + bmax) * 0.5
        # East wall of shifted dog park sits at D = 9.73 m, S in [-11.15, +2.89]
        # Place bench at S = -1.5 m, D = 11.1 m (1.35 m inside east fence, clear of NE gate)
        target_center = P_SOUTH + AXIS_ALONG * (-1.5) + AXIS_OUT * 11.1
        delta_bench = Vector((target_center.x - cur_center.x, target_center.y - cur_center.y, -bmin.z))
        bench_wood.location += delta_bench
        bench_iron.location += delta_bench
        print(f"FIX1_BENCH_RELOCATED to ({target_center.x:.2f}, {target_center.y:.2f}) delta={tuple(round(x,2) for x in delta_bench)}")

    # FIX 2: Raise Boilerhouse 4s2 from 2.47 m to 3.40 m (+0.93 m)
    dz_4s2 = 0.93
    bh_wall = bpy.data.objects.get("Boilerhouse4s2 provisional wall envelope")
    bh_roof = bpy.data.objects.get("Boilerhouse4s2 roof")
    if bh_wall and bh_roof:
        bh_min, bh_max = world_bbox(bh_wall)
        mw = bh_wall.matrix_world.copy()
        mw_inv = mw.inverted()
        bm = bmesh.new()
        bm.from_mesh(bh_wall.data)
        raised_verts = 0
        for v in bm.verts:
            wp = mw @ v.co
            if wp.z > 2.0:
                wp.z += dz_4s2
                v.co = mw_inv @ wp
                raised_verts += 1
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(bh_wall.data)
        bm.free()
        bh_wall.data.update()

        bh_roof.location.z += dz_4s2

        # Lift the 2 roof vents inside YARD011 mesh that sit on 4s2 roof
        y11 = bpy.data.objects.get("YARD011 :: Courtyard Markings & Roof Details")
        lifted_vents = 0
        if y11 and y11.type == "MESH":
            ymw = y11.matrix_world.copy()
            ymw_inv = ymw.inverted()
            bm11 = bmesh.new()
            bm11.from_mesh(y11.data)
            for v in bm11.verts:
                wp = ymw @ v.co
                if (bh_min.x - 0.8 <= wp.x <= bh_max.x + 0.8) and (bh_min.y - 0.8 <= wp.y <= bh_max.y + 0.8) and wp.z > 2.30:
                    wp.z += dz_4s2
                    v.co = ymw_inv @ wp
                    lifted_vents += 1
            bm11.to_mesh(y11.data)
            bm11.free()
            y11.data.update()
        print(f"FIX2_4S2_RAISED verts={raised_verts} roof_dz={dz_4s2} vent_verts={lifted_vents}")

    # FIX 4: Shift Ballerinas +4.5 m outward (D: 10.0 -> 14.5 m)
    delta_bal = AXIS_OUT * 4.5
    for name in ("YARD010A :: Ballerinas Pedestal", "YARD010A :: Ballerinas Sculpture", "YARD010A :: Ballerinas Footpath"):
        o = bpy.data.objects.get(name)
        if o:
            o.location += delta_bal
    print(f"FIX4_BALLERINAS_SHIFTED delta={tuple(round(x, 3) for x in delta_bal)}")

    # FIX 5: Shift Workout REF-022 +4.5 m along S to clear 4s2 entrance PH-006
    delta_work = AXIS_ALONG * 4.5
    w_col = bpy.data.collections.get("YARD-010B workout REF-022 — estimated position")
    if w_col:
        for o in w_col.objects:
            if o.parent is None:
                o.location += delta_work
        print(f"FIX5_WORKOUT_SHIFTED delta={tuple(round(x, 3) for x in delta_work)}")

    # H4-009: Move Entrance 1 unique left/right boxes from south end (Real E6) to north end (Real E1)
    e1_col = bpy.data.collections.get("Entrance 1 — left and right boxes")
    if e1_col:
        delta_e1 = P_NORTH - P_SOUTH
        for o in e1_col.objects:
            if o.parent is None:
                o.location += delta_e1
        print(f"H4009_ENTRANCE1_BOXES_MOVED delta={tuple(round(x, 2) for x in delta_e1)}")

    scene["sprint9_metric_fixes_applied"] = True
    bpy.context.view_layer.update()
    print(f"SPRINT9_METRIC_FIXES_DONE moved_dog={moved_dog}")


# ---------------------------------------------------------------------------
# Step 2: YARD-013 Details (Corrugated Garage Roofs, Yellow Panel A-01, Shrubs, DogPark Bin)
# ---------------------------------------------------------------------------
def build_yard013_details(tex_paths):
    col = clear_collection("YARD013 :: Courtyard Details & Proportions")

    mat_corr = make_pbr_mat("YARD013 :: Garage Corrugated Roof", (0.42, 0.44, 0.46), roughness=0.58, metallic=0.35)
    mat_yellow = make_pbr_mat(
        "YARD013 :: Garage Yellow Diamond Panel",
        (1.0, 1.0, 1.0),
        roughness=0.52,
        metallic=0.28,
        alb_path=tex_paths["yellow_alb"],
        nrm_path=tex_paths["yellow_nrm"],
        bump_scale=0.85,
    )
    mat_shrub_dark = make_pbr_mat("YARD013 :: Shrub Foliage Dark", (0.06, 0.17, 0.045), roughness=0.86, metallic=0.0)
    mat_shrub_mid = make_pbr_mat("YARD013 :: Shrub Foliage Mid", (0.10, 0.24, 0.06), roughness=0.84, metallic=0.0)
    mat_flower = make_pbr_mat("YARD013 :: Flowerbed Blooms", (0.62, 0.22, 0.28), roughness=0.72, metallic=0.0)
    mat_soil = make_pbr_mat("YARD013 :: Flowerbed Soil", (0.09, 0.065, 0.045), roughness=0.94, metallic=0.0)
    mat_concrete = make_pbr_mat("YARD013 :: Flowerbed Curb", (0.48, 0.48, 0.46), roughness=0.88, metallic=0.0)
    mat_bin = make_pbr_mat("YARD013 :: Metal Trash Bin", (0.12, 0.19, 0.14), roughness=0.52, metallic=0.45)

    # 2A. Garage Corrugated Roof Ribs + Yellow Diamond Panel (A-01)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # Inspect Garage connected roof top faces to span ribs cleanly over the real polygon
    g_roof = bpy.data.objects.get("Garage connected roof")
    if g_roof and g_roof.type == "MESH":
        mw = g_roof.matrix_world
        # Gather top-face polygons in world XY
        top_polys = []
        for p in g_roof.data.polygons:
            wn = (mw.to_3x3() @ p.normal).normalized()
            if wn.z > 0.7:
                pts = [mw @ g_roof.data.vertices[vi].co for vi in p.vertices]
                top_polys.append(pts)
        # Ray-in-polygon helper in 2D
        def point_in_poly2d(x, y, poly):
            inside = False
            n = len(poly)
            j = n - 1
            for i in range(n):
                xi, yi = poly[i].x, poly[i].y
                xj, yj = poly[j].x, poly[j].y
                if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
                    inside = not inside
                j = i
            return inside

        def in_roof(pt: Vector) -> bool:
            return any(point_in_poly2d(pt.x, pt.y, poly) for poly in top_polys)

        rmin, rmax = world_bbox(g_roof)
        # Build longitudinal corrugated ribs aligned with AXIS_ALONG across the garage footprint
        s_min = min((Vector((x, y, 0)) - P_SOUTH).dot(AXIS_ALONG) for x in (rmin.x, rmax.x) for y in (rmin.y, rmax.y))
        s_max = max((Vector((x, y, 0)) - P_SOUTH).dot(AXIS_ALONG) for x in (rmin.x, rmax.x) for y in (rmin.y, rmax.y))
        d_min = min((Vector((x, y, 0)) - P_SOUTH).dot(AXIS_OUT) for x in (rmin.x, rmax.x) for y in (rmin.y, rmax.y))
        d_max = max((Vector((x, y, 0)) - P_SOUTH).dot(AXIS_OUT) for x in (rmin.x, rmax.x) for y in (rmin.y, rmax.y))

        # Slight pitched ridge + ribs along D in 1.1 m increments
        d_cur = d_min + 0.5
        while d_cur < d_max - 0.3:
            # Find continuous segments along S that lie inside the roof polygon
            seg_start = None
            s_cur = s_min
            while s_cur <= s_max + 0.5:
                pt = P_SOUTH + AXIS_ALONG * s_cur + AXIS_OUT * d_cur
                inside = in_roof(pt)
                if inside and seg_start is None:
                    seg_start = s_cur
                elif (not inside or s_cur >= s_max) and seg_start is not None:
                    seg_end = s_cur - 0.4
                    if seg_end - seg_start > 1.2:
                        s_mid = 0.5 * (seg_start + seg_end)
                        c = P_SOUTH + AXIS_ALONG * s_mid + AXIS_OUT * d_cur
                        # Slight pitched crown in the middle of the garage block
                        pitch_h = 0.14 * (1.0 - abs((d_cur - 0.5 * (d_min + d_max)) / max(1.0, 0.5 * (d_max - d_min))))
                        c.z = 2.47 + 0.05 + pitch_h * 0.5
                        add_box_uv(bm, uv, c, AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), seg_end - seg_start, 0.14, 0.11 + pitch_h, mat_idx=0, uv_scale=0.5)
                    seg_start = None
                s_cur += 0.5
            d_cur += 1.15

    # Mount Yellow-Orange Diamond Panel (A-01) flush onto the real SE gable wall of Garage connected wall envelope
    g_wall = bpy.data.objects.get("Garage connected provisional wall envelope")
    panel_placed = False
    if g_wall and g_wall.type == "MESH":
        mw = g_wall.matrix_world
        # Find the SE-facing vertical wall near (-52.9, 6.1) (outward normal pointing roughly +X, -Y)
        best_face = None
        best_score = -1e9
        for p in g_wall.data.polygons:
            wn = (mw.to_3x3() @ p.normal).normalized()
            if abs(wn.z) > 0.25:
                continue
            pts = [mw @ g_wall.data.vertices[vi].co for vi in p.vertices]
            fc = sum(pts, Vector()) / len(pts)
            # SE gable facing courtyard/drive around x in [-60,-46], y in [0,14], normal roughly (+0.85, -0.5)
            dir_score = wn.dot(Vector((0.85, -0.52, 0.0)).normalized())
            dist = (Vector((fc.x, fc.y, 0.0)) - Vector((-52.9, 6.1, 0.0))).length
            if dir_score > 0.45 and dist < 8.0 and p.area > 3.0:
                score = dir_score * 10.0 - dist + p.area * 0.2
                if score > best_score:
                    best_score = score
                    best_face = (fc, wn, pts)
        if best_face is not None:
            fc, wn, pts = best_face
            tang = Vector((-wn.y, wn.x, 0.0)).normalized()
            # Panel 2.65 m wide x 2.15 m tall as a closed thin 3D slab (0.045 m thick) so recalc_face_normals
            # always keeps the front face normal strictly outward (+wn) for Unity URP backface culling!
            center = Vector((fc.x, fc.y, 1.22)) + wn * 0.045
            half_w = 1.32
            half_h = 1.07
            p0 = center - tang * half_w - Vector((0, 0, half_h))
            p1 = center + tang * half_w - Vector((0, 0, half_h))
            p2 = center + tang * half_w + Vector((0, 0, half_h))
            p3 = center - tang * half_w + Vector((0, 0, half_h))
            if (p1 - p0).cross(p2 - p0).dot(wn) < 0.0:
                p0, p1, p2, p3 = p1, p0, p3, p2
            # Closed thin slab for the textured yellow panel itself: front face at center+wn*0.025, back at center-wn*0.02
            off_f = wn * 0.025
            off_b = -wn * 0.020
            vf = [bm.verts.new(p + off_f) for p in (p0, p1, p2, p3)]
            vb = [bm.verts.new(p + off_b) for p in (p0, p1, p2, p3)]
            f_front = bm.faces.new(vf)
            f_front.material_index = 1
            for lp, uv_c in zip(f_front.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
                lp[uv].uv = uv_c
            f_back = bm.faces.new([vb[3], vb[2], vb[1], vb[0]])
            f_back.material_index = 0
            for lp, uv_c in zip(f_back.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
                lp[uv].uv = uv_c
            for i in range(4):
                j = (i + 1) % 4
                fs = bm.faces.new([vb[i], vb[j], vf[j], vf[i]])
                fs.material_index = 0
                for lp, uv_c in zip(fs.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
                    lp[uv].uv = uv_c
            panel_placed = True
            print(f"YARD013_YELLOW_PANEL_PLACED center={tuple(round(x,2) for x in center)} normal={tuple(round(x,2) for x in wn)}")

    if not panel_placed:
        # Fallback at audited SE gable midpoint
        wn = Vector((0.892, -0.452, 0.0)).normalized()
        tang = Vector((-wn.y, wn.x, 0.0)).normalized()
        center = Vector((-52.89, 6.14, 1.22)) + wn * 0.05
        add_quad_uv01(
            bm, uv,
            center - tang * 1.32 - Vector((0, 0, 1.07)),
            center + tang * 1.32 - Vector((0, 0, 1.07)),
            center + tang * 1.32 + Vector((0, 0, 1.07)),
            center - tang * 1.32 + Vector((0, 0, 1.07)),
            mat_idx=1,
        )

    _, tris_gar = finalize_bmesh_object("YARD013 :: Garage Ribbed Roofs & Yellow Panel", bm, [mat_corr, mat_yellow], col)

    # 2B. Ballerinas & 4s2 Flowerbeds/Shrubs + DogPark Trash Bin (A-07)
    bm2 = bmesh.new()
    uv2 = bm2.loops.layers.uv.new("UVMap")

    def add_shrub(center: Vector, radius: float, height: float, mat_i: int, seed_n: int):
        rng = random.Random(seed_n)
        # 3 intersecting faceted bush lobes (low poly ~36 tris per shrub)
        for k in range(3):
            ox = rng.uniform(-radius * 0.35, radius * 0.35)
            oy = rng.uniform(-radius * 0.35, radius * 0.35)
            oz = height * (0.42 + k * 0.14)
            r = radius * rng.uniform(0.58, 0.85)
            ret = bmesh.ops.create_icosphere(bm2, subdivisions=1, radius=r)
            for v in ret["verts"]:
                v.co.x = v.co.x * rng.uniform(0.9, 1.15) + center.x + ox
                v.co.y = v.co.y * rng.uniform(0.9, 1.15) + center.y + oy
                v.co.z = max(0.02, v.co.z * (height / max(0.1, radius * 1.5)) + center.z + oz)
            for f in {f for v in ret["verts"] for f in v.link_faces}:
                f.material_index = mat_i
                for lp in f.loops:
                    lp[uv2].uv = (lp.vert.co.x * 0.5, lp.vert.co.y * 0.5)

    # Flowerbed & shrubs around relocated Ballerinas (-28.68, -6.23)
    bal_obj = bpy.data.objects.get("YARD010A :: Ballerinas Pedestal")
    bal_c = Vector((-28.68, -6.23, 0.0))
    if bal_obj:
        bmin, bmax = world_bbox(bal_obj)
        bal_c = Vector(((bmin.x + bmax.x) * 0.5, (bmin.y + bmax.y) * 0.5, 0.0))

    # Semi-circular concrete flowerbed rim & soil behind/around Ballerinas (towards 4s2/lawn)
    n_seg = 12
    r_bed = 2.05
    for i in range(n_seg):
        a0 = -0.35 + (i / n_seg) * (math.pi + 0.7)
        a1 = -0.35 + ((i + 1) / n_seg) * (math.pi + 0.7)
        am = 0.5 * (a0 + a1)
        p0 = bal_c + AXIS_ALONG * (math.cos(a0) * r_bed) + AXIS_OUT * (math.sin(a0) * r_bed)
        p1 = bal_c + AXIS_ALONG * (math.cos(a1) * r_bed) + AXIS_OUT * (math.sin(a1) * r_bed)
        mid = 0.5 * (p0 + p1) + Vector((0, 0, 0.09))
        seg_dir = (p1 - p0).normalized()
        rad_dir = Vector((-seg_dir.y, seg_dir.x, 0.0))
        add_box_uv(bm2, uv2, mid, seg_dir, rad_dir, Vector((0, 0, 1)), (p1 - p0).length + 0.04, 0.14, 0.18, mat_idx=3, uv_scale=0.8)
        if i % 2 == 0:
            sc = bal_c + AXIS_ALONG * (math.cos(am) * (r_bed - 0.45)) + AXIS_OUT * (math.sin(am) * (r_bed - 0.45))
            add_shrub(sc, 0.42, 0.55, mat_i=(0 if i % 4 == 0 else 1), seed_n=700 + i)
        else:
            fc = bal_c + AXIS_ALONG * (math.cos(am) * (r_bed - 0.55)) + AXIS_OUT * (math.sin(am) * (r_bed - 0.55))
            add_shrub(fc, 0.24, 0.28, mat_i=2, seed_n=800 + i)

    # Low soil disc under Ballerinas flowerbed
    add_box_uv(bm2, uv2, bal_c + AXIS_OUT * 0.45 + Vector((0, 0, 0.03)), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 3.2, 2.1, 0.06, mat_idx=4, uv_scale=0.6)

    # Greenery strip along terracotta facade of Boilerhouse 4s2 (S=34.5..46.8, D=28.3 — leaves PH-006 door at S=49.5 clear!)
    s_strip_c = 40.6
    strip_c = P_SOUTH + AXIS_ALONG * s_strip_c + AXIS_OUT * 28.45
    add_box_uv(bm2, uv2, strip_c + Vector((0, 0, 0.06)), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 12.0, 1.15, 0.12, mat_idx=4, uv_scale=0.5)
    add_box_uv(bm2, uv2, strip_c - AXIS_OUT * 0.62 + Vector((0, 0, 0.09)), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 12.2, 0.14, 0.18, mat_idx=3, uv_scale=0.8)
    for k, s_pos in enumerate((35.5, 37.8, 40.0, 42.3, 44.6, 46.2)):
        sc = P_SOUTH + AXIS_ALONG * s_pos + AXIS_OUT * 28.45
        add_shrub(sc, 0.52 if k % 2 == 0 else 0.40, 0.78 if k % 2 == 0 else 0.58, mat_i=(k % 2), seed_n=900 + k)

    # DogPark Metal Trash Bin right next to relocated DogPark bench against east fence (A-07)
    bin_c = P_SOUTH + AXIS_ALONG * (-2.85) + AXIS_OUT * 11.05
    add_box_uv(bm2, uv2, bin_c + Vector((0, 0, 0.34)), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 0.36, 0.36, 0.68, mat_idx=5, uv_scale=1.0)
    add_box_uv(bm2, uv2, bin_c + Vector((0, 0, 0.71)), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 0.40, 0.40, 0.06, mat_idx=5, uv_scale=1.0)

    _, tris_grn = finalize_bmesh_object(
        "YARD013 :: Ballerinas & 4s2 Shrubs & DogPark Bin",
        bm2,
        [mat_shrub_dark, mat_shrub_mid, mat_flower, mat_concrete, mat_soil, mat_bin],
        col,
    )
    print(f"YARD013_BUILD_PASS garage_tris={tris_gar} greenery_tris={tris_grn} total={tris_gar + tris_grn}")


# ---------------------------------------------------------------------------
# Step 3: S9-02 (H4-009) Courtyard Entrances 1-6 (Real N->S Numbering)
# ---------------------------------------------------------------------------
def build_h4009_entrances(plaque_paths):
    col = clear_collection("H4009 :: Courtyard Entrances 1-6")

    mat_metal = make_pbr_mat("H4009 :: Entrance Handrail Metal", (0.12, 0.14, 0.16), roughness=0.45, metallic=0.72)
    mat_wood = make_pbr_mat("H4009 :: Courtyard Bench Wood", (0.38, 0.21, 0.09), roughness=0.78, metallic=0.0)
    mat_iron = make_pbr_mat("H4009 :: Courtyard Bench Iron", (0.08, 0.09, 0.10), roughness=0.48, metallic=0.68)
    mat_bin = make_pbr_mat("H4009 :: Courtyard Trash Bin", (0.14, 0.22, 0.16), roughness=0.52, metallic=0.40)

    # Real Yandex N->S entrance mapping to Blender legacy Door object names:
    mapping = [
        (1, "House4 entrance 06 — Door"),
        (2, "House4 entrance 05 — Door"),
        (3, "House4 entrance 04 — Door"),
        (4, "House4 entrance 03 — Door"),
        (5, "House4 entrance 02 — Door"),
        (6, "House4 entrance 01 — Door"),
    ]

    total_tris = 0
    # 3A. Numbered Plaques above all 6 entrances
    for real_num, door_name in mapping:
        door = bpy.data.objects.get(door_name)
        if not door:
            print(f"WARNING: Missing door {door_name}")
            continue
        dmin, dmax = world_bbox(door)
        dc = (dmin + dmax) * 0.5
        # Mount plaque centered above door at Z=2.34 m, proud toward courtyard (+AXIS_OUT)
        # Find front-most point of door along AXIS_OUT
        door_front_d = max((Vector((x, y, 0)) - P_SOUTH).dot(AXIS_OUT) for x in (dmin.x, dmax.x) for y in (dmin.y, dmax.y))
        door_s = (Vector((dc.x, dc.y, 0)) - P_SOUTH).dot(AXIS_ALONG)
        # Mount plaque centered on the solid dark transom bar right above door leaves (Z=2.16 m)
        # so it never obscures the transom glass window above!
        out_offset = 0.14 if real_num != 5 else 0.22
        plaque_z = 2.16 if real_num != 5 else 2.48
        pc = P_SOUTH + AXIS_ALONG * door_s + AXIS_OUT * (door_front_d + out_offset) + Vector((0, 0, plaque_z))

        mat_plaque = make_pbr_mat(
            f"H4009 :: Plaque Entrance {real_num}",
            (1.0, 1.0, 1.0),
            roughness=0.35,
            metallic=0.15,
            alb_path=plaque_paths[real_num],
        )
        bm_p = bmesh.new()
        uv_p = bm_p.loops.layers.uv.new("UVMap")
        pw, ph, pd = 0.56, 0.26, 0.025
        # Backing frame box (mat 0 = metal)
        add_box_uv(bm_p, uv_p, pc - AXIS_OUT * (pd * 0.5), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), pw + 0.03, pd, ph + 0.03, mat_idx=0, uv_scale=1.0)
        # When viewer stands in courtyard looking toward building (-AXIS_OUT),
        # viewer's LEFT is +AXIS_ALONG (north) and viewer's RIGHT is -AXIS_ALONG (south).
        # Front face vertices CCW when viewed from +AXIS_OUT: bottom-left -> bottom-right -> top-right -> top-left
        # PNG y=0 is top -> Blender V=1 is top, V=0 is bottom (so UVs map (0,0)->BL, (1,0)->BR, (1,1)->TR, (0,1)->TL)
        p0 = pc + AXIS_ALONG * (pw * 0.5) - Vector((0, 0, ph * 0.5)) + AXIS_OUT * 0.006
        p1 = pc - AXIS_ALONG * (pw * 0.5) - Vector((0, 0, ph * 0.5)) + AXIS_OUT * 0.006
        p2 = pc - AXIS_ALONG * (pw * 0.5) + Vector((0, 0, ph * 0.5)) + AXIS_OUT * 0.006
        p3 = pc + AXIS_ALONG * (pw * 0.5) + Vector((0, 0, ph * 0.5)) + AXIS_OUT * 0.006
        # Note: p0..p3 maps text upright & left-to-right because PNG row 0 is top (V=1)
        verts = [bm_p.verts.new(p) for p in (p0, p1, p2, p3)]
        f = bm_p.faces.new(verts)
        f.material_index = 1
        for lp, uv_c in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            lp[uv_p].uv = uv_c
        _, t_p = finalize_bmesh_object(f"H4009 :: Plaque Entrance {real_num}", bm_p, [mat_metal, mat_plaque], col)
        total_tris += t_p

    # 3B. Handrails, ramp channels & trash bins for Real Entrances 1, 2, 3, 4, 6
    # (Existing courtyard benches & brick planters at entrances 1-4/6 are already built; do NOT duplicate benches!)
    bm_d = bmesh.new()
    uv_d = bm_d.loops.layers.uv.new("UVMap")
    for real_num, door_name in mapping:
        if real_num == 5:
            continue  # Real Entrance 5 already has hero V41 perforated screen & planter
        door = bpy.data.objects.get(door_name)
        if not door:
            continue
        dmin, dmax = world_bbox(door)
        dc = (dmin + dmax) * 0.5
        door_front_d = max((Vector((x, y, 0)) - P_SOUTH).dot(AXIS_OUT) for x in (dmin.x, dmax.x) for y in (dmin.y, dmax.y))
        door_s = (Vector((dc.x, dc.y, 0)) - P_SOUTH).dot(AXIS_ALONG)

        # Metal handrail on right side of entrance steps (-AXIS_ALONG by 1.05 m, projecting +1.05 m along AXIS_OUT)
        hr_base = P_SOUTH + AXIS_ALONG * (door_s - 1.05) + AXIS_OUT * (door_front_d + 0.15)
        add_box_uv(bm_d, uv_d, hr_base + Vector((0, 0, 0.45)), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 0.045, 0.045, 0.90, mat_idx=0)
        add_box_uv(bm_d, uv_d, hr_base + AXIS_OUT * 0.95 + Vector((0, 0, 0.45)), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 0.045, 0.045, 0.90, mat_idx=0)
        add_box_uv(bm_d, uv_d, hr_base + AXIS_OUT * 0.48 + Vector((0, 0, 0.90)), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 0.05, 1.08, 0.045, mat_idx=0)
        add_box_uv(bm_d, uv_d, hr_base + AXIS_OUT * 0.48 + Vector((0, 0, 0.46)), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 0.035, 0.96, 0.035, mat_idx=0)

        # Dual stroller ramp channels on entry steps
        for ch_off in (-0.42, -0.08):
            ch_c = P_SOUTH + AXIS_ALONG * (door_s + ch_off) + AXIS_OUT * (door_front_d + 0.65) + Vector((0, 0, 0.07))
            add_box_uv(bm_d, uv_d, ch_c, AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 0.11, 0.72, 0.04, mat_idx=0)

        # Metal trash bin positioned cleanly on the outer porch apron right of the handrail (never colliding with planter/bench)
        bin_c = P_SOUTH + AXIS_ALONG * (door_s - 1.55) + AXIS_OUT * (door_front_d + 1.55)
        add_box_uv(bm_d, uv_d, bin_c + Vector((0, 0, 0.30)), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 0.34, 0.34, 0.60, mat_idx=3)
        add_box_uv(bm_d, uv_d, bin_c + Vector((0, 0, 0.62)), AXIS_ALONG, AXIS_OUT, Vector((0, 0, 1)), 0.38, 0.38, 0.05, mat_idx=3)

    _, t_d = finalize_bmesh_object("H4009 :: Entrances Handrails Benches Bins", bm_d, [mat_metal, mat_wood, mat_iron, mat_bin], col)
    total_tris += t_d
    print(f"H4009_BUILD_PASS total_tris={total_tris}")


# ---------------------------------------------------------------------------
# Step 4: S9-03 (YARD-012) PBR Normal Maps + Anti-Tiling + Concrete Curbs
# ---------------------------------------------------------------------------
def apply_yard012_materials_and_curbs(tex_paths):
    # 4A. Upgrade District Asphalt & District Grass materials with Albedo + NormalMap
    asph_mat = bpy.data.materials.get("Asphalt")
    if asph_mat is not None:
        make_pbr_mat(
            "Asphalt",
            (1.0, 1.0, 1.0),
            roughness=0.86,
            metallic=0.0,
            alb_path=tex_paths["asph_alb"],
            nrm_path=tex_paths["asph_nrm"],
            bump_scale=0.65,
        )
    grass_mat = bpy.data.materials.get("Grass")
    if grass_mat is not None:
        make_pbr_mat(
            "Grass",
            (1.0, 1.0, 1.0),
            roughness=0.92,
            metallic=0.0,
            alb_path=tex_paths["grass_alb"],
            nrm_path=tex_paths["grass_nrm"],
            bump_scale=0.55,
        )

    # Ensure District Asphalt & Grass have world-scale UV0 (tile every 9.0 m -> visible macro variation without small repeats)
    for obj_name, tile_m in (("District Asphalt", 9.5), ("District Grass", 8.5)):
        obj = bpy.data.objects.get(obj_name)
        if obj and obj.type == "MESH":
            mw = obj.matrix_world
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            uv = bm.loops.layers.uv.verify()
            for f in bm.faces:
                for lp in f.loops:
                    wp = mw @ lp.vert.co
                    lp[uv].uv = (wp.x / tile_m, wp.y / tile_m)
            bm.to_mesh(obj.data)
            bm.free()
            obj.data.update()

    # 4B. Concrete Curbs along courtyard drive & curved garage road turn (by Ballerinas)
    col = clear_collection("YARD012 :: Courtyard Concrete Curbs")
    mat_curb = make_pbr_mat("YARD012 :: Concrete Curb", (0.50, 0.50, 0.48), roughness=0.88, metallic=0.0)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    def add_curb_run(pts_2d):
        for i in range(len(pts_2d) - 1):
            p0 = Vector((pts_2d[i][0], pts_2d[i][1], 0.0))
            p1 = Vector((pts_2d[i + 1][0], pts_2d[i + 1][1], 0.0))
            seg = p1 - p0
            length = seg.length
            if length < 0.1:
                continue
            t = seg.normalized()
            n = Vector((-t.y, t.x, 0.0))
            # Curb block: height 0.14 m, width 0.16 m (chamfered look via slightly narrower top cap)
            mid = (p0 + p1) * 0.5
            add_box_uv(bm, uv, mid + Vector((0, 0, 0.055)), t, n, Vector((0, 0, 1)), length, 0.16, 0.11, mat_idx=0, uv_scale=0.8)
            add_box_uv(bm, uv, mid + Vector((0, 0, 0.125)), t, n, Vector((0, 0, 1)), length, 0.12, 0.03, mat_idx=0, uv_scale=0.8)

    def sd_pt(s, d):
        v = P_SOUTH + AXIS_ALONG * s + AXIS_OUT * d
        return (v.x, v.y)

    # 1. House 4 sidewalk curb (D = 2.9 m) with generous openings in front of all 6 entrances
    # Real entrances sit at S = 0.0, 21.19, 42.37, 63.55, 84.70, 105.90
    sidewalk_runs = [
        (-8.5, -3.5),
        (3.5, 17.5),
        (24.8, 38.8),
        (46.0, 60.0),
        (67.2, 81.2),
        (88.4, 102.2),
    ]
    for s0, s1 in sidewalk_runs:
        add_curb_run([sd_pt(s0, 2.9), sd_pt(s1, 2.9)])

    # 2. Opposite side of main courtyard drive (D = 8.4 m) with clear opening for garage road turn (S=15..30)
    # and clear opening for Dog Park approach (S=-12..10)
    add_curb_run([sd_pt(30.5, 8.4), sd_pt(58.0, 8.4)])
    add_curb_run([sd_pt(63.5, 8.4), sd_pt(98.0, 8.4)])

    # 3. Curved curb turning into garage access road right beside Ballerinas (cleanly flanking asphalt edge without crossing parking lines)
    south_curve = [
        sd_pt(11.0, 8.4),
        sd_pt(13.0, 8.8),
        sd_pt(14.2, 10.2),
        sd_pt(14.5, 13.0),
    ]
    add_curb_run(south_curve)

    # North side of garage road turn (curves cleanly around Ballerinas lawn edge at S=31.0..28.5, D=8.4..13.0)
    north_curve = [
        sd_pt(31.5, 8.4),
        sd_pt(29.8, 9.0),
        sd_pt(28.8, 10.6),
        sd_pt(28.5, 13.2),
    ]
    add_curb_run(north_curve)

    _, tris_curb = finalize_bmesh_object("YARD012 :: Courtyard Concrete Curbs", bm, [mat_curb], col)
    print(f"YARD012_BUILD_PASS curbs_tris={tris_curb}")


def main():
    tex_paths = generate_yard012_textures()
    plaque_paths = generate_entrance_plaques()
    apply_five_metric_fixes()
    build_yard013_details(tex_paths)
    build_h4009_entrances(plaque_paths)
    apply_yard012_materials_and_curbs(tex_paths)
    bpy.ops.wm.save_mainfile()
    print("SPRINT9_BLENDER_ALL_PASS saved=" + bpy.data.filepath)


if __name__ == "__main__":
    main()
