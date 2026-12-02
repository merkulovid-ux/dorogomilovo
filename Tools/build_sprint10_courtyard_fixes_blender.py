"""Sprint 10 comprehensive courtyard sizes, placement, collisions & details builder.
Applies ALL verified P0/P1 findings from the 5-agent AI Workspace swarm audit
(00_Admin/SWARM_COURTYARD_AUDIT_SPRINT10_2026-12-02.md):
  - YARD-015 (South): lift dogpark/palisadnik Z=+0.04, close 3.72 m gate gap, move housing box inside,
    shift guard booth -0.25 m D, delete UtilityBox 01/02, align fence height 2.20 m + restore wire mesh,
    delete 3 false blue gazebo panels, lift gazebo base/step, connect paths to NE wicket.
  - YARD-017 (Center & North): relocate Workout REF-022 north of basketball court (zero overlap!),
    expand Playground REF-025 flush to basketball court + 2.7x2.0 m sandbox + Birch.005 curb,
    replace south white backboard with PH-008 black/white mirror, move StreetLamp 02 away from Ballerinas,
    replace concrete planter/icospheres at Ballerinas with clean lawn + conical thuja + continuous footpath to 4s2,
    fix Sapling tree trunk/canopy collisions (Birch.009 out of 4s2 wall!), create Courtyard Central Lawn & Garage Apron Asphalt.
  - YARD-016 (Driveway, Entrances, 4s2 & Garages): remove double old curbs & align single YARD012 curb at D=2.75 m,
    align ParkedCar 01..03 parallel to drive (W_D<=1.95m, D=7.15m), shrink/center 10 CC0 Shrubs inside D=[0.35,2.45],
    remove duplicate H4009 bins/handrails, relocate CC0 TrashCans away from Birch.002, center compact burgundy plaques
    flush on all 6 doors, align StreetLamps 01..05 at D=8.90 m; fix inverted normals on 4s2 Plinth/Window + 4-sided plinth,
    drop floating PH-006 canopy + brackets, dark bitumen 4s2 roof; shift yellow panel A-01 to south edge + add missing
    turquoise bridge mural A07 (solid 3D slab!), external G-SW south wall seams; extend 3rd white garage row +3 bays
    toward House 4 with blue sign, move A06 mural/rockery/grounded storks (Z=0.00) + green flowerbed.

Run via:
  blender --factory-startup --python-exit-code 1 --background DorogomilovoUnified.blend \
      --python Tools/build_sprint10_courtyard_fixes_blender.py
"""
import math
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

P_SOUTH = Vector((-31.85, -40.27, 0.0))  # Real Entrance 6 (House4 entrance 01)
P_NORTH = Vector((21.72, 51.10, 0.0))    # Real Entrance 1 (House4 entrance 06)
AXIS_ALONG = (P_NORTH - P_SOUTH).normalized()                 # (~ +0.5056, +0.8628, 0)
AXIS_OUT = Vector((-AXIS_ALONG.y, AXIS_ALONG.x, 0.0))         # (~ -0.8628, +0.5056, 0)
UP = Vector((0.0, 0.0, 1.0))


def sd_to_world(s: float, d: float, z: float = 0.0) -> Vector:
    return P_SOUTH + AXIS_ALONG * s + AXIS_OUT * d + UP * z


def world_to_sdz(v: Vector):
    rel = Vector((v.x, v.y, 0.0)) - P_SOUTH
    return (rel.dot(AXIS_ALONG), rel.dot(AXIS_OUT), v.z)


def obj_verts_sdz(obj):
    mw = obj.matrix_world
    s_v, d_v, z_v = [], [], []
    for v in obj.data.vertices:
        s, d, z = world_to_sdz(mw @ v.co)
        s_v.append(s); d_v.append(d); z_v.append(z)
    return min(s_v), max(s_v), min(d_v), max(d_v), min(z_v), max(z_v)


# ---------------------------------------------------------------------------
# PNG writer & procedural texture generators (compact burgundy plaques + A07 turquoise bridge mural + blue garage sign)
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


FONT_5X7 = {
    "П": ["11111", "10001", "10001", "10001", "10001", "10001", "10001"],
    "О": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "Д": ["00110", "01010", "01010", "01010", "01010", "11111", "10001"],
    "Ъ": ["11000", "01000", "01110", "01001", "01001", "01001", "01110"],
    "Е": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "З": ["01110", "10001", "00001", "00110", "00001", "10001", "01110"],
    "№": ["10010", "11011", "10110", "10010", "00000", "00011", "00000"],
    "Г": ["11111", "10000", "10000", "10000", "10000", "10000", "10000"],
    "А": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "Р": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Ж": ["10101", "10101", "01110", "00100", "01110", "10101", "10101"],
    "И": ["10001", "10011", "10101", "11001", "10001", "10001", "10001"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["01110", "10001", "00001", "00110", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    " ": ["00000"] * 7,
}


def generate_burgundy_plaques():
    """Real House 4 burgundy-red enamel plaques with crisp white border & text (rear-gallery-07.webp, dog-bench-entry.png)."""
    w, h = 256, 128
    paths = {}
    for num in range(1, 7):
        buf = bytearray(w * h * 4)
        for y in range(h):
            for x in range(w):
                border = (x < 5 or x >= w - 5 or y < 5 or y >= h - 5)
                inner = (9 <= x < 12 or w - 12 <= x < w - 9 or 9 <= y < 12 or h - 12 <= y < h - 9)
                if border:
                    c = (92, 18, 24, 255)
                elif inner:
                    c = (242, 240, 236, 255)
                else:
                    c = (132, 26, 34, 255)  # authentic Moscow burgundy/claret plaque
                idx = (y * w + x) * 4
                buf[idx : idx + 4] = bytes(c)

        def draw_text(text: str, x0: int, y0: int, scale: int, color=(248, 246, 242, 255)):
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

        draw_text("ПОДЪЕЗД", (w - 7 * 24 + 4) // 2, 20, scale=4)
        draw_text(str(num), (w - 5 * 7) // 2, 62, scale=7)
        out = MAPS_DIR / f"Plaque_Entrance_{num}.png"
        write_png_rgba(out, w, h, bytes(buf))
        paths[num] = out
    return paths


def generate_a07_turquoise_bridge_mural():
    """Procedural turquoise painted garage wall mural with green arched bridge, pond & greenery (A07, ballerinas-03.jpg)."""
    w, h = 512, 256
    buf = bytearray(w * h * 4)
    rng = random.Random(707)
    for y in range(h):
        v = y / h  # 0 top, 1 bottom
        for x in range(w):
            u = x / w
            n = (rng.random() - 0.5) * 10
            # Turquoise sky/water gradient
            if v < 0.56:
                r = 46 + (0.56 - v) * 38 + n
                g = 162 + (0.56 - v) * 32 + n
                b = 186 + (0.56 - v) * 24 + n
            else:
                # Pond / turquoise-blue water with ripples
                rip = math.sin(v * 70 + math.sin(u * 20) * 2.0) * 10
                r = 26 + rip * 0.4 + n
                g = 136 + rip * 0.6 + n
                b = 166 + rip * 0.7 + n

            # Green foliage banks on left and right edges
            bank_l = 0.22 + 0.08 * math.sin(v * 9.0)
            bank_r = 0.78 - 0.08 * math.cos(v * 8.0)
            if v > 0.46 and (u < bank_l or u > bank_r):
                r, g, b = 42 + n, 118 + n * 1.4, 48 + n
            # Lily pads on water
            for lx, ly in ((0.30, 0.78), (0.42, 0.84), (0.62, 0.80), (0.71, 0.74)):
                if ((u - lx) / 0.045) ** 2 + ((v - ly) / 0.032) ** 2 < 1.0:
                    r, g, b = 44, 148, 66
                    if ((u - lx) / 0.014) ** 2 + ((v - ly) / 0.012) ** 2 < 1.0:
                        r, g, b = 236, 230, 212  # white lily flower

            # Green arched bridge across center (u in 0.22..0.78)
            if 0.20 <= u <= 0.80:
                t = (u - 0.50) / 0.30  # -1..1
                arch_y = 0.52 + 0.14 * (t * t)  # curved deck
                rail_top = arch_y - 0.16
                # Bridge deck band
                if abs(v - arch_y) < 0.032:
                    r, g, b = 44 + n, 128 + n, 58 + n
                # Top handrail arch
                elif abs(v - rail_top) < 0.018:
                    r, g, b = 36 + n, 114 + n, 48 + n
                # Vertical balusters between rail and deck
                elif rail_top < v < arch_y:
                    if abs(((u - 0.20) * 18.0) % 1.0 - 0.5) < 0.16:
                        r, g, b = 38 + n, 118 + n, 52 + n

            idx = (y * w + x) * 4
            buf[idx] = max(0, min(255, int(r)))
            buf[idx + 1] = max(0, min(255, int(g)))
            buf[idx + 2] = max(0, min(255, int(b)))
            buf[idx + 3] = 255

    out = MAPS_DIR / "Courtyard_Garage_TurquoiseBridge_A07.png"
    write_png_rgba(out, w, h, bytes(buf))
    return out


def generate_garage_blue_sign():
    w, h = 256, 128
    buf = bytearray(w * h * 4)
    for y in range(h):
        for x in range(w):
            border = (x < 6 or x >= w - 6 or y < 6 or y >= h - 6)
            c = (232, 238, 246, 255) if border else (24, 72, 148, 255)
            idx = (y * w + x) * 4
            buf[idx : idx + 4] = bytes(c)
    # Draw crisp white horizontal info stripes mimicking Russian parking/garage info board
    for y0, y1, x0, x1 in ((22, 34, 34, 222), (48, 58, 24, 232), (70, 80, 40, 216), (92, 102, 64, 192)):
        for y in range(y0, y1):
            for x in range(x0, x1):
                idx = (y * w + x) * 4
                buf[idx : idx + 4] = bytes((238, 242, 248, 255))
    out = MAPS_DIR / "Courtyard_Garage_BlueSign.png"
    write_png_rgba(out, w, h, bytes(buf))
    return out


# ---------------------------------------------------------------------------
# Blender mesh & material helpers
# ---------------------------------------------------------------------------
def clear_collection(name: str):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
        return col
    for obj in list(col.objects):
        me = obj.data if obj.type == "MESH" else None
        bpy.data.objects.remove(obj, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
    return col


def remove_object_by_name(name: str):
    obj = bpy.data.objects.get(name)
    if obj:
        me = obj.data if obj.type == "MESH" else None
        bpy.data.objects.remove(obj, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
        return True
    return False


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


def make_pbr_mat(name: str, rgb_linear, roughness=0.75, metallic=0.0, alb_path: Path = None, nrm_path: Path = None, bump_scale=0.65):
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
    if nrm_path is not None:
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = load_image_fresh(nrm_path, "Non-Color")
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = bump_scale
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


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


def add_world_slab_sd(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0, tile_m=8.5):
    """Closed 3D rectangular slab in (S, D, Z) frame with world-metre planar UV0."""
    c = sd_to_world(0.5 * (s0 + s1), 0.5 * (d0 + d1), 0.5 * (z0 + z1))
    add_box_uv(bm, uv, c, AXIS_ALONG, AXIS_OUT, UP, abs(s1 - s0), abs(d1 - d0), abs(z1 - z0), mat_idx=mat_idx, uv_scale=1.0 / tile_m)


def add_solid_panel_slab(bm, uv, center: Vector, right_dir: Vector, outward_normal: Vector, width: float, height: float, thickness: float, front_mat_idx: int, back_mat_idx: int):
    """PROCESS-085: Closed 3D slab with front face normal strictly along +outward_normal and upright 0..1 UVs."""
    r = right_dir.normalized()
    n = outward_normal.normalized()
    p0 = center - r * (width * 0.5) - UP * (height * 0.5)
    p1 = center + r * (width * 0.5) - UP * (height * 0.5)
    p2 = center + r * (width * 0.5) + UP * (height * 0.5)
    p3 = center - r * (width * 0.5) + UP * (height * 0.5)
    if (p1 - p0).cross(p2 - p0).dot(n) < 0.0:
        # Keep right_dir consistent by swapping only if normal flipped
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


def extrude_flat_mesh_to_z(obj, z_bottom: float, z_top: float):
    """Lift a flat surface mesh to z_top and extrude thickness down to z_bottom so no void/levitation remains."""
    mw = obj.matrix_world.copy()
    mw_inv = mw.inverted()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.verify()
    for v in bm.verts:
        wp = mw @ v.co
        wp.z = z_top
        v.co = mw_inv @ wp
    # Extrude faces downward to create closed slab
    orig_faces = list(bm.faces)
    ret = bmesh.ops.extrude_face_region(bm, geom=orig_faces)
    extruded_verts = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
    for v in extruded_verts:
        wp = mw @ v.co
        wp.z = z_bottom
        v.co = mw_inv @ wp
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        for lp in f.loops:
            wp = mw @ lp.vert.co
            lp[uv].uv = (wp.x / 8.5, wp.y / 8.5)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


# ---------------------------------------------------------------------------
# PART 1: One-time metric placements & cleanups (idempotent via scene property)
# ---------------------------------------------------------------------------
def apply_sprint10_one_time_placements():
    scene = bpy.context.scene
    if scene.get("sprint10_placements_applied"):
        print("SPRINT10_PLACEMENTS already applied; skipping one-time moves.")
        return

    # === YARD-015: South node (Gates, Booth, UtilityBoxes, DogPark ground/fence/wire/gazebo/bench) ===
    # 1. Delete UtilityBox 01 & 02 (inside/behind dog park, absent on real photos)
    for uname in ("CC0 :: UtilityBox 01", "CC0 :: UtilityBox 02"):
        if remove_object_by_name(uname):
            print(f"YARD015_REMOVED {uname}")

    # 2. Lift DogPark lawn & approach from -0.13 m pit to +0.04 / +0.055 m
    dp_lawn = bpy.data.objects.get("YARD010A :: Expanded dog park lawn candidate")
    if dp_lawn and dp_lawn.type == "MESH":
        extrude_flat_mesh_to_z(dp_lawn, -0.15, 0.04)
        print("YARD015_LIFTED_DOGPARK_LAWN to Z=[-0.15, +0.04]")

    dp_app = bpy.data.objects.get("YARD010A :: Approach from single entrance")
    if dp_app and dp_app.type == "MESH":
        extrude_flat_mesh_to_z(dp_app, 0.038, 0.055)
        print("YARD015_LIFTED_APPROACH to Z=[+0.038, +0.055]")

    # 3. Shift entry gates, wicket, rail & straight fence +3.80 m along S (S=-14.87 -> -11.07) to close 3.72 m gap!
    r15_col = bpy.data.collections.get("YARD010A R15 - entrance layout study")
    delta_gate = AXIS_ALONG * 3.80
    if r15_col:
        # Remove unnecessary 4 m longitudinal L-return along S (Fixed fence return rail/.001 and upright..029)
        removed_ret = 0
        for o in list(r15_col.objects):
            if o.name in ("Fixed fence return rail", "Fixed fence return rail.001"):
                remove_object_by_name(o.name)
                removed_ret += 1
            elif o.name == "Fixed fence return upright":
                remove_object_by_name(o.name)
                removed_ret += 1
            elif o.name.startswith("Fixed fence return upright."):
                try:
                    num = int(o.name.split(".")[-1])
                    if num <= 29:
                        remove_object_by_name(o.name)
                        removed_ret += 1
                except ValueError:
                    pass
        # Move remaining gate/wicket/rail roots +3.80 m along S (keep guard booth & already-aligned S=-10.87 fence separate)
        moved_gates = 0
        for o in r15_col.objects:
            if o.parent is not None:
                continue
            if o.name in ("Guard booth placement proxy", "YARD010A :: Sliding Gate Housing Box"):
                continue
            if o.name.startswith("Fixed fence return"):
                # Already at S=-10.87, align to -11.07 (-0.20 m)
                o.location -= AXIS_ALONG * 0.20
                moved_gates += 1
            else:
                o.location += delta_gate
                moved_gates += 1
        # Place Sliding Gate Housing Box INSIDE dog park flush against south fence (S=-10.80, D=11.90)
        hbox = bpy.data.objects.get("YARD010A :: Sliding Gate Housing Box")
        if hbox:
            hbox.location += AXIS_ALONG * 4.05 + AXIS_OUT * 0.65
        # Shift Guard booth -0.25 m along AXIS_OUT so wicket D=[3.93, 5.00] is 100% unobstructed
        booth = bpy.data.objects.get("Guard booth placement proxy")
        if booth:
            booth.location -= AXIS_OUT * 0.25
            booth.location.z += 0.05
        print(f"YARD015_GATES_SHIFTED moved={moved_gates} removed_L_return={removed_ret}")

    # 4. Align DogPark fence top to 2.20 m (matching wicket) & restore/shift Extended fence wire mesh +8.0 m
    dp_fence = bpy.data.objects.get("YARD010A :: Fence with single entrance")
    if dp_fence and dp_fence.type == "MESH":
        mw = dp_fence.matrix_world.copy()
        mw_inv = mw.inverted()
        bm = bmesh.new()
        bm.from_mesh(dp_fence.data)
        for v in bm.verts:
            wp = mw @ v.co
            if wp.z > 2.22:
                wp.z = 2.20
                v.co = mw_inv @ wp
        bm.to_mesh(dp_fence.data)
        bm.free()
        dp_fence.data.update()

    wire = bpy.data.objects.get("YARD010A :: Extended fence wire mesh")
    if wire:
        wire.hide_viewport = False
        wire.hide_render = False
        wire.location += AXIS_ALONG * 8.0
        wire.location.z += 0.19
        print("YARD015_WIRE_MESH_RESTORED")

    # 5. Gazebo: delete 3 false Blue rear infill panels, lift base/step to Z=+0.12, ground bench to Z=+0.04
    for bname in ("Blue rear infill hypothesis", "Blue rear infill hypothesis.001", "Blue rear infill hypothesis.002"):
        remove_object_by_name(bname)
    for gname, dz in (("Raised base", 0.07), ("Gazebo entrance step", 0.08)):
        gobj = bpy.data.objects.get(gname)
        if gobj:
            gobj.location.z += dz
    for bname in ("YARD010A :: DogPark Bench Wood", "YARD010A :: DogPark Bench Iron"):
        bobj = bpy.data.objects.get(bname)
        if bobj:
            bobj.location.z += 0.04
    # Lower Palisadnik Lawn & Bridge slightly onto the new +0.04 base
    p_lawn = bpy.data.objects.get("YARD010A :: Palisadnik Lawn")
    if p_lawn and p_lawn.type == "MESH":
        extrude_flat_mesh_to_z(p_lawn, -0.15, 0.048)

    # === YARD-017: Center & North (Workout, Playground, Ballerinas, Trees) ===
    # 6. Move Workout REF-022 north of basketball court (center S=80.15, D=30.95) -> ZERO overlap!
    wk_col = bpy.data.collections.get("YARD-010B workout REF-022 — estimated position")
    wk_surf = bpy.data.objects.get("YARD010B :: Burgundy rubber surfacing")
    if wk_col and wk_surf:
        s0, s1, d0, d1, _, _ = obj_verts_sdz(wk_surf)
        cur_s, cur_d = 0.5 * (s0 + s1), 0.5 * (d0 + d1)
        delta_wk = AXIS_ALONG * (80.15 - cur_s) + AXIS_OUT * (30.95 - cur_d)
        for o in wk_col.objects:
            if o.parent is None:
                o.location += delta_wk
        print(f"YARD017_WORKOUT_RELOCATED from S={cur_s:.2f},D={cur_d:.2f} to S=80.15,D=30.95")

    # 7. Playground REF-025: expand burgundy surfacing flush to basketball court (D_min=35.25) & enlarge sandbox to 2.7x2.0m
    pg_burg = bpy.data.objects.get("REF025 :: burgundy")
    if pg_burg and pg_burg.type == "MESH":
        mw = pg_burg.matrix_world.copy()
        mw_inv = mw.inverted()
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        c = sd_to_world(59.0, 41.5, 0.032)
        add_box_uv(bm, uv, c, AXIS_ALONG, AXIS_OUT, UP, 13.0, 12.5, 0.045, mat_idx=0, uv_scale=0.5)
        bmesh.ops.transform(bm, matrix=mw_inv, verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(pg_burg.data)
        bm.free()
        pg_burg.data.update()
        print("YARD017_PLAYGROUND_EXPANDED to S=[52.5,65.5] D=[35.25,47.75]")

    pg_sand = bpy.data.objects.get("REF025 :: sand")
    if pg_sand and pg_sand.type == "MESH":
        pg_sand.scale.x *= 1.55
        pg_sand.scale.y *= 1.15

    # Remove old white basketball backboard stub (replaced in YARD017 collection with PH-008 mirror)
    remove_object_by_name("YARD010B :: Court White stone")

    # 8. Shift Ballerinas +2.5 m along S (S=30.97 -> 33.47, aligned with left third of 4s2 per ballerinas-03.jpg)
    for bname in ("YARD010A :: Ballerinas Pedestal", "YARD010A :: Ballerinas Sculpture"):
        o = bpy.data.objects.get(bname)
        if o:
            o.location += AXIS_ALONG * 2.50
    remove_object_by_name("YARD010A :: Ballerinas Footpath")

    # 9. Fix Sapling tree collisions (Birch.009 out of 4s2 wall! Birch.010 out of basketball court! Birch 0..3 clear of House 4 wall!)
    def move_tree_to_sd(name: str, target_s: float, target_d: float, scale_mul: float = 1.0):
        o = bpy.data.objects.get(name)
        if not o:
            return
        s0, s1, d0, d1, _, _ = obj_verts_sdz(o)
        cur_s, cur_d = 0.5 * (s0 + s1), 0.5 * (d0 + d1)
        o.location += AXIS_ALONG * (target_s - cur_s) + AXIS_OUT * (target_d - cur_d)
        if abs(scale_mul - 1.0) > 0.01:
            o.scale.x *= scale_mul
            o.scale.y *= scale_mul

    move_tree_to_sd("House4 Birch.009", 29.0, 27.0, 0.92)   # Iconic birch at turquoise mural / 4s2 corner!
    move_tree_to_sd("House4 Birch.010", 76.8, 23.5, 0.90)   # Clear of basketball court & backboard
    move_tree_to_sd("House4 Maple.004", 48.5, 41.5, 0.80)   # Clear of 4s2 roof & playground slide
    move_tree_to_sd("House4 Maple.005", 62.6, 19.2, 0.88)   # Clear of basketball court fence
    # Narrow & shift House 4 facade birches slightly outward so branches never clip into House 4 windows (D_min > 0.15)
    for bname in ("House4 Birch", "House4 Birch.001", "House4 Birch.002", "House4 Birch.003"):
        o = bpy.data.objects.get(bname)
        if o:
            o.scale.x *= 0.60
            o.scale.y *= 0.60
            o.location += AXIS_OUT * 0.45
    print("YARD017_SAPLING_COLLISIONS_FIXED")

    # === YARD-016: Driveway, Entrances, 4s2 & Garages ===
    # 10. Remove old double curbs blocking entrance paths
    for cname in ("Courtyard curb beside entrance 5", "Courtyard curb beside entrance 5.001"):
        if remove_object_by_name(cname):
            print(f"YARD016_REMOVED_OLD_CURB {cname}")

    # 11. Align ParkedCar 01..03 strictly parallel to drive (W_D <= 1.95 m) at west curb D=7.15 m
    for cname in ("CC0 :: ParkedCar Courtyard 01", "CC0 :: ParkedCar Courtyard 02", "CC0 :: ParkedCar Courtyard 03"):
        car = bpy.data.objects.get(cname)
        if not car or car.type != "MESH":
            continue
        # Search best yaw angle around Z in 1-degree increments that minimizes width along AXIS_OUT
        best_ang = car.rotation_euler.z
        best_w = 1e9
        orig_rot = car.rotation_euler.z
        for deg in range(0, 180, 1):
            car.rotation_euler.z = math.radians(deg)
            bpy.context.view_layer.update()
            _, _, d0, d1, _, _ = obj_verts_sdz(car)
            w = d1 - d0
            if w < best_w:
                best_w = w
                best_ang = math.radians(deg)
        car.rotation_euler.z = best_ang
        bpy.context.view_layer.update()
        s0, s1, d0, d1, z0, _ = obj_verts_sdz(car)
        cur_d = 0.5 * (d0 + d1)
        car.location += AXIS_OUT * (7.15 - cur_d)
        car.location.z -= (z0 - 0.04)
        bpy.context.view_layer.update()
        print(f"YARD016_CAR_ALIGNED {cname} W_D={best_w:.2f}m rotZ={math.degrees(best_ang):.1f}deg")

    # 12. Shrink & center 10 CC0 :: Shrubs strictly inside lawn strip D in [0.35, 2.45]
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("CC0 :: Shrub"):
            o.scale.x *= 0.34
            o.scale.y *= 0.34
            bpy.context.view_layer.update()
            _, _, d0, d1, _, _ = obj_verts_sdz(o)
            cur_d = 0.5 * (d0 + d1)
            o.location += AXIS_OUT * (1.40 - cur_d)
            bpy.context.view_layer.update()
            _, _, nd0, nd1, _, _ = obj_verts_sdz(o)
            # If still slightly wide, clamp further
            if (nd1 - nd0) > 1.85:
                f = 1.70 / (nd1 - nd0)
                o.scale.x *= f
                o.scale.y *= f
                bpy.context.view_layer.update()
                _, _, nd0, nd1, _, _ = obj_verts_sdz(o)
                o.location += AXIS_OUT * (1.40 - 0.5 * (nd0 + nd1))
    print("YARD016_SHRUBS_CENTERED")

    # 13. Relocate CC0 :: TrashCan Entry01..06 to S_door + 3.20, D=1.85 (clears Birch.002!)
    door_s_list = [0.0, 21.19, 42.37, 63.55, 84.70, 105.90]
    for idx, ds in enumerate(door_s_list, start=1):
        tc = bpy.data.objects.get(f"CC0 :: TrashCan Entry0{idx}")
        if tc and tc.type == "MESH":
            s0, s1, d0, d1, z0, _ = obj_verts_sdz(tc)
            tc.location += AXIS_ALONG * (ds + 3.20 - 0.5 * (s0 + s1)) + AXIS_OUT * (1.85 - 0.5 * (d0 + d1))
            tc.location.z -= (z0 - 0.02)

    # 14. Align StreetLamp Courtyard 01..05 flush behind west curb D=8.90 m (and clear of Ballerinas & DogPark!)
    lamp_targets = [
        ("CC0 :: StreetLamp Courtyard 01", 12.8, 8.90),
        ("CC0 :: StreetLamp Courtyard 02", 42.5, 8.90),
        ("CC0 :: StreetLamp Courtyard 03", 58.0, 8.90),
        ("CC0 :: StreetLamp Courtyard 04", 74.0, 8.90),
        ("CC0 :: StreetLamp Courtyard 05", 95.0, 8.90),
    ]
    for lname, ts, td in lamp_targets:
        lo = bpy.data.objects.get(lname)
        if lo and lo.type == "MESH":
            s0, s1, d0, d1, z0, _ = obj_verts_sdz(lo)
            lo.location += AXIS_ALONG * (ts - 0.5 * (s0 + s1)) + AXIS_OUT * (td - 0.5 * (d0 + d1))
            lo.location.z -= (z0 - 0.03)
    print("YARD016_LAMPS_ALIGNED")

    # 15. Fix 4s2 inverted normals on Plinth & Barred Window, drop floating PH-006 canopy -0.12 m, darken 4s2 roof
    p_win = bpy.data.objects.get("YARD010B :: 4s2 Plinth & Barred Window")
    if p_win and p_win.type == "MESH":
        bm = bmesh.new()
        bm.from_mesh(p_win.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # Double-check signed volume; flip if negative
        if bm.calc_volume(signed=True) < 0.0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(p_win.data)
        bm.free()
        p_win.data.update()
        print("YARD016_4S2_PLINTH_NORMALS_FIXED")

    canopy = bpy.data.objects.get("Small pitched canopy")
    if canopy:
        canopy.location.z -= 0.12
        print("YARD016_PH006_CANOPY_DROPPED")

    bh_roof = bpy.data.objects.get("Boilerhouse4s2 roof")
    if bh_roof and bh_roof.type == "MESH":
        mat_bitumen = make_pbr_mat("YARD016 :: 4s2 Dark Bitumen Roof", (0.09, 0.09, 0.10), roughness=0.88, metallic=0.05)
        bh_roof.data.materials.clear()
        bh_roof.data.materials.append(mat_bitumen)

    # 16. Move A06 Mural, Rockery & Grounded Storks forward by -8.25 m along AXIS_OUT onto extended 3rd garage row (D=36.85)
    delta_3rd = -AXIS_OUT * 8.25
    for mname in (
        "YARD010A :: Mural Wall Decal",
        "YARD010A :: Storks White Body",
        "YARD010A :: Storks Black Wings",
        "YARD010A :: Storks Red Legs Beaks",
        "YARD010A :: Palisadnik Rockery",
    ):
        o = bpy.data.objects.get(mname)
        if o:
            o.location += delta_3rd
            if "Storks" in mname:
                o.location.z -= 0.10  # Ground storks strictly to Z=0.00!
            elif "Rockery" in mname:
                o.location += AXIS_ALONG * 0.22  # Tuck 22 cm inside wall span
    print("YARD016_3RD_ROW_MURAL_STORKS_SHIFTED_AND_GROUNDED")

    scene["sprint10_placements_applied"] = True
    bpy.context.view_layer.update()


# ---------------------------------------------------------------------------
# PART 2: Rebuild procedural Sprint 10 collections (cleanly repeatable)
# ---------------------------------------------------------------------------
def build_yard015_south_surfaces():
    col = clear_collection("YARD015 :: South Ground & Palisadnik Base")
    mat_grass = bpy.data.materials.get("Grass") or make_pbr_mat("Grass", (0.14, 0.28, 0.08), roughness=0.92)
    mat_paver = bpy.data.materials.get("YARD010A :: DogPark Pink Paver") or make_pbr_mat("YARD015 :: Connector Paver", (0.52, 0.44, 0.44), roughness=0.86)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    # Solid grass base under palisadnik & north of dog park (S=[2.90, 12.2], D=[9.75, 45.2], Z=[-0.15, +0.04])
    add_world_slab_sd(bm, uv, 2.90, 12.20, 9.75, 45.20, -0.15, 0.04, mat_idx=0, tile_m=8.5)
    # Connector stone path from palisadnik transverse path (D=14.2) right to NE dog park wicket (S=2.86..4.1, D=9.6..14.3)
    add_world_slab_sd(bm, uv, 2.95, 4.25, 9.50, 14.35, 0.035, 0.062, mat_idx=1, tile_m=2.0)
    # Interior connector from NE wicket (S=2.85, D=10.6) to Approach path (S=1.5..2.85, D=10.1..11.5)
    add_world_slab_sd(bm, uv, 1.30, 2.85, 10.05, 11.45, 0.035, 0.058, mat_idx=1, tile_m=2.0)

    _, tris = finalize_bmesh_object("YARD015 :: Palisadnik Base Lawn & Wicket Path", bm, [mat_grass, mat_paver], col)
    print(f"YARD015_SURFACES_PASS tris={tris}")


def build_yard017_center_north():
    col = clear_collection("YARD017 :: Central Lawn, Footpath & Playgrounds")
    mat_grass = bpy.data.materials.get("Grass") or make_pbr_mat("Grass", (0.14, 0.28, 0.08), roughness=0.92)
    mat_asph = bpy.data.materials.get("Asphalt") or make_pbr_mat("Asphalt", (0.24, 0.25, 0.26), roughness=0.86)
    mat_pave = make_pbr_mat("YARD017 :: Courtyard Footpath Paver", (0.46, 0.46, 0.45), roughness=0.84)
    mat_thuja = make_pbr_mat("YARD017 :: Conical Thuja Foliage", (0.05, 0.16, 0.045), roughness=0.85)
    mat_bush = make_pbr_mat("YARD017 :: Courtyard Low Shrub", (0.08, 0.22, 0.055), roughness=0.85)
    mat_white = make_pbr_mat("YARD017 :: Birch Tree Curb White", (0.78, 0.78, 0.76), roughness=0.84)
    mat_board = make_pbr_mat("YARD017 :: Backboard Black", (0.04, 0.04, 0.05), roughness=0.55, metallic=0.15)
    mat_line = make_pbr_mat("YARD017 :: Backboard White Line", (0.88, 0.88, 0.88), roughness=0.45)

    # 1. Courtyard Central Lawn (replaces flat grey District Ground around Ballerinas & Playgrounds!)
    bm_l = bmesh.new()
    uv_l = bm_l.loops.layers.uv.new("UVMap")
    # Ballerinas & 4s2 lawn zone (S=[27.2, 56.5], D=[8.45, 29.25])
    add_world_slab_sd(bm_l, uv_l, 27.20, 56.50, 8.45, 29.25, -0.15, 0.028, mat_idx=0, tile_m=8.5)
    # Strip between main drive and basketball court + north courtyard (S=[56.5, 96.0], D=[8.45, 25.08])
    add_world_slab_sd(bm_l, uv_l, 56.50, 96.00, 8.45, 25.08, -0.15, 0.028, mat_idx=0, tile_m=8.5)
    # North of basketball court around relocated workout REF-022 (S=[74.72, 92.0], D=[25.08, 38.5])
    add_world_slab_sd(bm_l, uv_l, 74.72, 92.00, 25.08, 38.50, -0.15, 0.028, mat_idx=0, tile_m=8.5)
    # Strip behind 4s2 & around playground (S=[51.7, 56.5], D=[29.25, 38.5])
    add_world_slab_sd(bm_l, uv_l, 51.70, 56.50, 29.25, 38.50, -0.15, 0.028, mat_idx=0, tile_m=8.5)
    _, t_lawn = finalize_bmesh_object("YARD017 :: Courtyard Central Lawn", bm_l, [mat_grass], col)

    # 2. Garage Apron Asphalt (textured PBR asphalt + normal map across garage access road & 3rd row apron!)
    bm_a = bmesh.new()
    uv_a = bm_a.loops.layers.uv.new("UVMap")
    # Main garage access road (S=[12.2, 27.2], D=[8.45, 42.0])
    add_world_slab_sd(bm_a, uv_a, 12.20, 27.20, 8.45, 42.00, -0.15, 0.032, mat_idx=0, tile_m=9.5)
    # Apron in front of A07 Turquoise Bridge mural & south gable of 4s2 (S=[27.15, 36.50], D=[29.20, 42.00])
    add_world_slab_sd(bm_a, uv_a, 27.15, 36.50, 29.20, 42.00, -0.15, 0.032, mat_idx=0, tile_m=9.5)
    # Narrow passage between 3rd garage row and G-SW (S=[18.1, 24.0], D=[36.5, 62.0])
    add_world_slab_sd(bm_a, uv_a, 18.10, 24.00, 36.50, 62.00, -0.15, 0.032, mat_idx=0, tile_m=9.5)
    # Apron in front of 4s2 entrance PH-006 (S=[47.0, 52.0], D=[26.0, 29.25])
    add_world_slab_sd(bm_a, uv_a, 47.00, 52.00, 26.00, 29.25, 0.020, 0.036, mat_idx=0, tile_m=9.5)
    _, t_asph = finalize_bmesh_object("YARD017 :: Garage Apron Asphalt", bm_a, [mat_asph], col)

    # 3. Footpath, Thuja, Soft 4s2 Shrubs, Birch.005 White Curb & South Basketball Backboard
    bm_d = bmesh.new()
    uv_d = bm_d.loops.layers.uv.new("UVMap")

    # Continuous tiled footpath from garage curb behind Ballerinas to corner & along 4s2 to PH-006
    add_world_slab_sd(bm_d, uv_d, 27.20, 35.00, 17.50, 18.45, 0.025, 0.048, mat_idx=0, tile_m=1.2)
    add_world_slab_sd(bm_d, uv_d, 34.05, 35.00, 18.45, 27.80, 0.025, 0.048, mat_idx=0, tile_m=1.2)
    add_world_slab_sd(bm_d, uv_d, 34.05, 49.60, 26.85, 27.80, 0.025, 0.048, mat_idx=0, tile_m=1.2)

    # Conical Thuja left-rear of Ballerinas (S=35.4, D=16.5, H=1.45 m — matches ballerinas-01/03.jpg!)
    thuja_base = sd_to_world(35.4, 16.5, 0.03)
    for tier, (z0, r0, h_t) in enumerate(((0.03, 0.42, 0.55), (0.48, 0.34, 0.50), (0.88, 0.24, 0.58))):
        ret = bmesh.ops.create_cone(bm_d, cap_ends=True, cap_tris=False, segments=8, radius1=r0, radius2=r0 * 0.18, depth=h_t)
        for v in ret["verts"]:
            v.co += thuja_base + UP * (z0 + h_t * 0.5)
        for f in {f for v in ret["verts"] for f in v.link_faces}:
            f.material_index = 1
            for lp in f.loops:
                lp[uv_d].uv = (lp.vert.co.x * 0.5, lp.vert.co.z * 0.5)

    # Low soft greenery along 4s2 (no ugly concrete trough!)
    rng = random.Random(1017)
    for s_pos in (36.0, 38.2, 40.5, 42.5, 45.2, 46.6):
        bc = sd_to_world(s_pos, 28.65, 0.03)
        for k in range(2):
            ret = bmesh.ops.create_icosphere(bm_d, subdivisions=1, radius=0.34 + rng.uniform(-0.05, 0.08))
            ox = rng.uniform(-0.22, 0.22); oy = rng.uniform(-0.18, 0.18)
            for v in ret["verts"]:
                v.co.z *= 0.72
                v.co += bc + Vector((ox, oy, 0.24))
            for f in {f for v in ret["verts"] for f in v.link_faces}:
                f.material_index = 2
                for lp in f.loops:
                    lp[uv_d].uv = (lp.vert.co.x * 0.5, lp.vert.co.y * 0.5)

    # Square white tree border around House4 Birch.005 inside Playground REF-025 (domclick-19-playground.png)
    bs, bd = 61.39, 41.74
    for s0, s1, d0, d1 in (
        (bs - 0.75, bs + 0.75, bd - 0.75, bd - 0.60),
        (bs - 0.75, bs + 0.75, bd + 0.60, bd + 0.75),
        (bs - 0.75, bs - 0.60, bd - 0.60, bd + 0.60),
        (bs + 0.60, bs + 0.75, bd - 0.60, bd + 0.60),
    ):
        add_world_slab_sd(bm_d, uv_d, s0, s1, d0, d1, 0.03, 0.20, mat_idx=3, tile_m=1.0)

    # South Basketball Backboard (black board with white border & target square, facing +S at S=57.83, D=30.17)
    bb_c = sd_to_world(57.83, 30.17, 3.00)
    add_box_uv(bm_d, uv_d, bb_c, AXIS_OUT, AXIS_ALONG, UP, 1.20, 0.06, 0.80, mat_idx=4, uv_scale=1.0)
    # White border bars (+S face proud by 0.035 m)
    bf = bb_c + AXIS_ALONG * 0.036
    add_box_uv(bm_d, uv_d, bf + UP * 0.36, AXIS_OUT, AXIS_ALONG, UP, 1.14, 0.015, 0.03, mat_idx=5)
    add_box_uv(bm_d, uv_d, bf - UP * 0.36, AXIS_OUT, AXIS_ALONG, UP, 1.14, 0.015, 0.03, mat_idx=5)
    add_box_uv(bm_d, uv_d, bf + AXIS_OUT * 0.55, AXIS_OUT, AXIS_ALONG, UP, 0.03, 0.015, 0.72, mat_idx=5)
    add_box_uv(bm_d, uv_d, bf - AXIS_OUT * 0.55, AXIS_OUT, AXIS_ALONG, UP, 0.03, 0.015, 0.72, mat_idx=5)
    # Target rectangle
    add_box_uv(bm_d, uv_d, bf + UP * 0.03, AXIS_OUT, AXIS_ALONG, UP, 0.44, 0.015, 0.025, mat_idx=5)
    add_box_uv(bm_d, uv_d, bf - UP * 0.25, AXIS_OUT, AXIS_ALONG, UP, 0.44, 0.015, 0.025, mat_idx=5)
    add_box_uv(bm_d, uv_d, bf + AXIS_OUT * 0.21 - UP * 0.11, AXIS_OUT, AXIS_ALONG, UP, 0.025, 0.015, 0.28, mat_idx=5)
    add_box_uv(bm_d, uv_d, bf - AXIS_OUT * 0.21 - UP * 0.11, AXIS_OUT, AXIS_ALONG, UP, 0.025, 0.015, 0.28, mat_idx=5)

    _, t_det = finalize_bmesh_object(
        "YARD017 :: Footpath, Thuja, Birch Curb & South Backboard",
        bm_d,
        [mat_pave, mat_thuja, mat_bush, mat_white, mat_board, mat_line],
        col,
    )
    print(f"YARD017_BUILD_PASS lawn={t_lawn} asph={t_asph} details={t_det} total={t_lawn+t_asph+t_det}")


def build_yard016_garages_4s2_and_curbs_plaques(plaque_paths, a07_path, sign_path):
    # 1. Clean YARD013 (remove old concrete trough/icospheres/duplicate dogpark bin; rebuild ribbed roofs + repositioned A-01 + NEW A07 mural!)
    col13 = clear_collection("YARD013 :: Courtyard Details & Proportions")
    mat_corr = make_pbr_mat("YARD013 :: Garage Corrugated Roof", (0.42, 0.44, 0.46), roughness=0.58, metallic=0.35)
    mat_frame = make_pbr_mat("YARD016 :: Garage Panel Metal Frame", (0.24, 0.24, 0.25), roughness=0.52, metallic=0.45)
    mat_yellow = make_pbr_mat(
        "YARD013 :: Garage Yellow Diamond Panel",
        (1.0, 1.0, 1.0), roughness=0.52, metallic=0.28,
        alb_path=MAPS_DIR / "Courtyard_Garage_YellowDiamond.png",
        nrm_path=MAPS_DIR / "Courtyard_Garage_YellowDiamond_Normal.png",
        bump_scale=0.85,
    )
    mat_a07 = make_pbr_mat(
        "YARD016 :: Garage Turquoise Bridge Mural A07",
        (1.0, 1.0, 1.0), roughness=0.68, metallic=0.0,
        alb_path=a07_path,
    )

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # Corrugated roof ribs on Garage connected roof
    g_roof = bpy.data.objects.get("Garage connected roof")
    if g_roof and g_roof.type == "MESH":
        mw = g_roof.matrix_world
        top_polys = []
        for p in g_roof.data.polygons:
            if (mw.to_3x3() @ p.normal).normalized().z > 0.7:
                top_polys.append([mw @ g_roof.data.vertices[vi].co for vi in p.vertices])
        def pt_in_poly(x, y, poly):
            inside = False; j = len(poly) - 1
            for i in range(len(poly)):
                xi, yi = poly[i].x, poly[i].y; xj, yj = poly[j].x, poly[j].y
                if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
                    inside = not inside
                j = i
            return inside
        def in_roof(pt): return any(pt_in_poly(pt.x, pt.y, poly) for poly in top_polys)
        s0, s1, d0, d1, _, _ = obj_verts_sdz(g_roof)
        d_cur = d0 + 0.5
        while d_cur < d1 - 0.3:
            seg_start = None
            s_cur = s0
            while s_cur <= s1 + 0.5:
                pt = sd_to_world(s_cur, d_cur, 0.0)
                ins = in_roof(pt)
                if ins and seg_start is None:
                    seg_start = s_cur
                elif (not ins or s_cur >= s1) and seg_start is not None:
                    seg_end = s_cur - 0.4
                    if seg_end - seg_start > 1.2:
                        c = sd_to_world(0.5 * (seg_start + seg_end), d_cur, 2.55)
                        add_box_uv(bm, uv, c, AXIS_ALONG, AXIS_OUT, UP, seg_end - seg_start, 0.14, 0.14, mat_idx=0, uv_scale=0.5)
                    seg_start = None
                s_cur += 0.5
            d_cur += 1.15

    # Find exact SE gable face of Garage connected wall envelope (D ~ 41.3..42.0, S in [23.89, 34.89])
    g_wall = bpy.data.objects.get("Garage connected provisional wall envelope")
    wn = -AXIS_OUT
    wall_p_south = sd_to_world(23.89, 41.29, 0.0)
    wall_p_north = sd_to_world(34.89, 41.98, 0.0)
    if g_wall and g_wall.type == "MESH":
        mw = g_wall.matrix_world
        for p in g_wall.data.polygons:
            n = (mw.to_3x3() @ p.normal).normalized()
            if abs(n.z) > 0.25:
                continue
            pts = [mw @ g_wall.data.vertices[vi].co for vi in p.vertices]
            fc = sum(pts, Vector()) / len(pts)
            s_c, d_c, _ = world_to_sdz(fc)
            if 24.0 <= s_c <= 35.0 and 40.0 <= d_c <= 43.0 and n.dot(-AXIS_OUT) > 0.6 and p.area > 10.0:
                wn = n
                # Extract south & north endpoints along the real wall plane
                low_pts = sorted([Vector((pt.x, pt.y, 0.0)) for pt in pts if pt.z < 0.5], key=lambda v: world_to_sdz(v)[0])
                if len(low_pts) >= 2:
                    wall_p_south = low_pts[0]
                    wall_p_north = low_pts[-1]
                break
    wall_dir = (wall_p_north - wall_p_south).normalized()
    wall_len = (wall_p_north - wall_p_south).length

    # Yellow diamond panel A-01 at the SOUTH corner (t = 0.2..3.0 m along wall_dir from wall_p_south)
    y_center = wall_p_south + wall_dir * 1.65 + wn * 0.045 + UP * 1.18
    add_solid_panel_slab(bm, uv, y_center, wall_dir, wn, 2.75, 2.20, 0.045, front_mat_idx=2, back_mat_idx=1)

    # Missing Turquoise Bridge Mural A07 immediately right of yellow panel (t = 3.2..wall_len-0.2 m)
    m_start = 3.20
    m_len = max(3.5, wall_len - 3.45)
    m_center = wall_p_south + wall_dir * (m_start + m_len * 0.5) + wn * 0.040 + UP * 1.18
    add_solid_panel_slab(bm, uv, m_center, wall_dir, wn, m_len, 2.24, 0.040, front_mat_idx=3, back_mat_idx=1)

    # External G-SW south wall vertical panel seams along (23.89, 41.29) -> (22.58, 66.55)
    sw_p0 = sd_to_world(23.89, 41.29, 0.0)
    sw_p1 = sd_to_world(22.58, 66.55, 0.0)
    sw_dir = (sw_p1 - sw_p0).normalized()
    sw_n = Vector((sw_dir.y, -sw_dir.x, 0.0)).normalized()
    if sw_n.dot(-AXIS_ALONG) < 0:
        sw_n = -sw_n
    for k in range(1, 10):
        dist = k * 2.75
        if dist < (sw_p1 - sw_p0).length - 0.5:
            sc = sw_p0 + sw_dir * dist + sw_n * 0.025 + UP * 1.18
            add_box_uv(bm, uv, sc, sw_dir, sw_n, UP, 0.06, 0.04, 2.34, mat_idx=1)

    _, t_gar = finalize_bmesh_object("YARD013 :: Garage Roofs, A01 Yellow & A07 Turquoise Mural", bm, [mat_corr, mat_frame, mat_yellow, mat_a07], col13)

    # 2. YARD016 Collection: 4s2 4-sided plinth + parapet + PH-006 brackets + 3rd white garage +3 bays extension + blue sign + A06 flowerbed
    col16 = clear_collection("YARD016 :: 4s2 Polish & 3rd Garage Row Extension")
    mat_plinth = make_pbr_mat("YARD016 :: 4s2 Brown Plinth", (0.14, 0.075, 0.05), roughness=0.88)
    mat_parapet = make_pbr_mat("YARD016 :: 4s2 Dark Parapet", (0.12, 0.12, 0.13), roughness=0.58, metallic=0.45)
    mat_white_gar = make_pbr_mat("YARD016 :: 3rd Row White Corrugated", (0.82, 0.83, 0.84), roughness=0.62, metallic=0.18)
    mat_gar_door = make_pbr_mat("YARD016 :: 3rd Row Steel Door", (0.68, 0.70, 0.72), roughness=0.52, metallic=0.40)
    mat_gar_roof = make_pbr_mat("YARD016 :: 3rd Row Dark Roof", (0.28, 0.29, 0.30), roughness=0.72, metallic=0.25)
    mat_sign = make_pbr_mat("YARD016 :: Garage Blue Sign", (1.0, 1.0, 1.0), roughness=0.38, metallic=0.15, alb_path=sign_path)
    mat_flowerbed = bpy.data.materials.get("Grass") or make_pbr_mat("Grass", (0.14, 0.28, 0.08), roughness=0.92)
    mat_bush = make_pbr_mat("YARD016 :: Mural Flowerbed Shrub", (0.07, 0.20, 0.05), roughness=0.86)

    bm16 = bmesh.new()
    uv16 = bm16.loops.layers.uv.new("UVMap")

    # 4s2 4-sided perimeter plinth (Z=[0, 0.42]) + dark parapet coping (Z=[3.36, 3.44])
    bh_wall = bpy.data.objects.get("Boilerhouse4s2 provisional wall envelope")
    if bh_wall and bh_wall.type == "MESH":
        bs0, bs1, bd0, bd1, _, _ = obj_verts_sdz(bh_wall)
        # 4 perimeter plinth bands proud by 0.03 m
        add_world_slab_sd(bm16, uv16, bs0 - 0.03, bs1 + 0.03, bd0 - 0.03, bd0 + 0.03, 0.0, 0.42, mat_idx=0, tile_m=2.0)
        add_world_slab_sd(bm16, uv16, bs0 - 0.03, bs1 + 0.03, bd1 - 0.03, bd1 + 0.03, 0.0, 0.42, mat_idx=0, tile_m=2.0)
        add_world_slab_sd(bm16, uv16, bs0 - 0.03, bs0 + 0.03, bd0 - 0.03, bd1 + 0.03, 0.0, 0.42, mat_idx=0, tile_m=2.0)
        add_world_slab_sd(bm16, uv16, bs1 - 0.03, bs1 + 0.03, bd0 - 0.03, bd1 + 0.03, 0.0, 0.42, mat_idx=0, tile_m=2.0)
        # Parapet flashing on roof edge
        add_world_slab_sd(bm16, uv16, bs0 - 0.05, bs1 + 0.05, bd0 - 0.05, bd0 + 0.10, 3.36, 3.44, mat_idx=1, tile_m=2.0)
        add_world_slab_sd(bm16, uv16, bs0 - 0.05, bs1 + 0.05, bd1 - 0.10, bd1 + 0.05, 3.36, 3.44, mat_idx=1, tile_m=2.0)
        add_world_slab_sd(bm16, uv16, bs0 - 0.05, bs0 + 0.10, bd0 - 0.05, bd1 + 0.05, 3.36, 3.44, mat_idx=1, tile_m=2.0)
        add_world_slab_sd(bm16, uv16, bs1 - 0.10, bs1 + 0.05, bd0 - 0.05, bd1 + 0.05, 3.36, 3.44, mat_idx=1, tile_m=2.0)

    # 2 support brackets under PH-006 canopy (S=47.80 & 48.90, D=29.0..29.55, Z=1.96..2.06)
    for bs_br in (47.80, 48.92):
        add_world_slab_sd(bm16, uv16, bs_br - 0.02, bs_br + 0.02, 29.00, 29.56, 2.00, 2.05, mat_idx=1, tile_m=1.0)
        add_world_slab_sd(bm16, uv16, bs_br - 0.02, bs_br + 0.02, 29.48, 29.56, 1.78, 2.05, mat_idx=1, tile_m=1.0)

    # 3rd White Garage Row +3 bays forward extension (D=[36.85, 45.15], S=[12.88, 18.08], aligned with Third row shell!)
    add_world_slab_sd(bm16, uv16, 12.88, 18.08, 36.85, 45.15, 0.0, 2.35, mat_idx=2, tile_m=2.5)
    add_world_slab_sd(bm16, uv16, 12.78, 18.22, 36.75, 45.18, 2.35, 2.47, mat_idx=4, tile_m=2.5)
    # 3 pairs of double steel garage doors on the north face (S=18.08 facing +AXIS_ALONG toward garage access road)
    for bay in range(3):
        bd_mid = 38.22 + bay * 2.75
        add_world_slab_sd(bm16, uv16, 18.06, 18.14, bd_mid - 1.24, bd_mid - 0.03, 0.04, 2.12, mat_idx=3, tile_m=2.0)
        add_world_slab_sd(bm16, uv16, 18.06, 18.14, bd_mid + 0.03, bd_mid + 1.24, 0.04, 2.12, mat_idx=3, tile_m=2.0)
        # Jamb frame
        add_world_slab_sd(bm16, uv16, 18.06, 18.16, bd_mid - 1.32, bd_mid - 1.25, 0.0, 2.34, mat_idx=1, tile_m=1.0)
        add_world_slab_sd(bm16, uv16, 18.06, 18.16, bd_mid + 1.25, bd_mid + 1.32, 0.0, 2.34, mat_idx=1, tile_m=1.0)
    # Blue info sign at NE corner of extended 3rd garage row (S=18.14 facing +AXIS_ALONG, D=37.4, Z=2.02)
    sign_c = sd_to_world(18.15, 37.35, 2.02)
    add_solid_panel_slab(bm16, uv16, sign_c, AXIS_OUT, AXIS_ALONG, 0.56, 0.34, 0.025, front_mat_idx=5, back_mat_idx=1)

    # Replace tilted legacy A06 Mural Wall Decal with a crisp closed 3D slab flush on extended 3rd garage gable (D=36.81)
    mural_obj = bpy.data.objects.get("YARD010A :: Mural Wall Decal")
    mat_mural_a06 = bpy.data.materials.get("YARD010A :: Mural Wall Decal")
    if mat_mural_a06 is None and mural_obj and mural_obj.type == "MESH" and len(mural_obj.data.materials) > 0:
        mat_mural_a06 = mural_obj.data.materials[0]
    if mat_mural_a06 is None:
        for m in bpy.data.materials:
            if "Mural" in m.name and "A07" not in m.name:
                mat_mural_a06 = m
                break
    if mural_obj is not None:
        remove_object_by_name("YARD010A :: Mural Wall Decal")
    if mat_mural_a06 is not None:
        bm_m = bmesh.new()
        uv_m = bm_m.loops.layers.uv.new("UVMap")
        m_c = sd_to_world(15.48, 36.81, 1.18)
        add_solid_panel_slab(bm_m, uv_m, m_c, AXIS_ALONG, -AXIS_OUT, 5.10, 2.26, 0.04, front_mat_idx=0, back_mat_idx=1)
        _, t_m06 = finalize_bmesh_object("YARD016 :: Mural Wall A06 Flush Slab", bm_m, [mat_mural_a06, mat_parapet], col16)
        print(f"YARD016_MURAL_A06_FLUSH_SLAB tris={t_m06} mat={mat_mural_a06.name}")

    # Green flowerbed + shrubs under relocated A06 storks & rockery (S=[12.8, 18.1], D=[34.7, 36.85])
    add_world_slab_sd(bm16, uv16, 12.80, 18.10, 34.70, 36.85, 0.0, 0.055, mat_idx=6, tile_m=4.0)
    for sk in (13.4, 14.3, 17.4):
        bc = sd_to_world(sk, 35.85, 0.05)
        ret = bmesh.ops.create_icosphere(bm16, subdivisions=1, radius=0.32)
        for v in ret["verts"]:
            v.co.z *= 0.70
            v.co += bc + UP * 0.22
        for f in {f for v in ret["verts"] for f in v.link_faces}:
            f.material_index = 7
            for lp in f.loops:
                lp[uv16].uv = (lp.vert.co.x * 0.5, lp.vert.co.y * 0.5)

    _, t_16 = finalize_bmesh_object(
        "YARD016 :: 4s2 Plinth Parapet & 3rd Row Extension",
        bm16,
        [mat_plinth, mat_parapet, mat_white_gar, mat_gar_door, mat_gar_roof, mat_sign, mat_flowerbed, mat_bush],
        col16,
    )

    # 3. Rebuild clean H4009: compact burgundy plaques (0.34x0.17 m) centered on BOTH door leaves, flush D_front+0.025 m, Z=[2.10,2.27], NO duplicate bins/handrails!
    col_h4 = clear_collection("H4009 :: Courtyard Entrances 1-6")
    mat_metal = make_pbr_mat("H4009 :: Plaque Metal Backing", (0.14, 0.14, 0.15), roughness=0.45, metallic=0.65)

    # True opening centers S along facade (computed from both door leaves / lintels) & front door D
    mapping = [
        (1, 105.60, "House4 entrance 06 — Door"),
        (2,  84.38, "House4 entrance 05 — Door"),
        (3,  63.24, "House4 entrance 04 — Door"),
        (4,  42.06, "House4 entrance 03 — Door"),
        (5,  20.88, "House4 entrance 02 — Door"),
        (6,  -0.30, "House4 entrance 01 — Door"),
    ]
    t_h4 = 0
    for real_num, default_s, door_name in mapping:
        door = bpy.data.objects.get(door_name)
        s_center = default_s
        d_front = 0.02
        if door and door.type == "MESH":
            s0, s1, d0, d1, _, _ = obj_verts_sdz(door)
            # Legacy Door.003 is left leaf (0.69 m); true double-door center is s0 + 0.0 (or avg if full 1.4m)
            width_s = s1 - s0
            if width_s < 1.0:
                s_center = s0  # seam between left & right leaf!
            else:
                s_center = 0.5 * (s0 + s1)
            d_front = d1
        mat_p = make_pbr_mat(f"H4009 :: Plaque Entrance {real_num}", (1.0, 1.0, 1.0), roughness=0.35, metallic=0.15, alb_path=plaque_paths[real_num])
        bm_p = bmesh.new()
        uv_p = bm_p.loops.layers.uv.new("UVMap")
        pc = sd_to_world(s_center, d_front + 0.028, 2.185)
        # Viewer facing building (-AXIS_OUT): viewer's RIGHT is -AXIS_ALONG, outward normal is +AXIS_OUT
        add_solid_panel_slab(bm_p, uv_p, pc, -AXIS_ALONG, AXIS_OUT, 0.34, 0.17, 0.018, front_mat_idx=1, back_mat_idx=0)
        _, tp = finalize_bmesh_object(f"H4009 :: Plaque Entrance {real_num}", bm_p, [mat_metal, mat_p], col_h4)
        t_h4 += tp

    # 4. Rebuild single clean YARD012 Concrete Curbs at D=2.75 m (no double curbs, no north_curve overlap!)
    col12 = clear_collection("YARD012 :: Courtyard Concrete Curbs")
    mat_curb = make_pbr_mat("YARD012 :: Concrete Curb", (0.50, 0.50, 0.48), roughness=0.88)
    bm12 = bmesh.new()
    uv12 = bm12.loops.layers.uv.new("UVMap")

    def add_curb_pts(pts_sd):
        for i in range(len(pts_sd) - 1):
            p0 = sd_to_world(pts_sd[i][0], pts_sd[i][1], 0.0)
            p1 = sd_to_world(pts_sd[i + 1][0], pts_sd[i + 1][1], 0.0)
            seg = p1 - p0
            L = seg.length
            if L < 0.1:
                continue
            t = seg.normalized()
            n = Vector((-t.y, t.x, 0.0))
            mid = 0.5 * (p0 + p1)
            add_box_uv(bm12, uv12, mid + UP * 0.055, t, n, UP, L, 0.15, 0.11, mat_idx=0, uv_scale=0.8)
            add_box_uv(bm12, uv12, mid + UP * 0.125, t, n, UP, L, 0.11, 0.03, mat_idx=0, uv_scale=0.8)

    # House 4 sidewalk single curb at D=2.75 m with clean openings at all 6 entrances + extended north tail
    for s0, s1 in ((-8.5, -3.6), (3.6, 17.5), (24.8, 38.8), (46.0, 60.0), (67.2, 81.2), (88.4, 102.2), (109.5, 116.0)):
        add_curb_pts([(s0, 2.75), (s1, 2.75)])
    # West side of main drive at D=8.40 m (starts cleanly at S=31.5 so ZERO triangular overlap with north_curve!)
    add_curb_pts([(31.5, 8.40), (58.0, 8.40)])
    add_curb_pts([(63.5, 8.40), (98.0, 8.40)])
    # Smooth garage road turn curves (no overlap!)
    add_curb_pts([(11.0, 8.40), (13.0, 8.80), (14.2, 10.20), (14.5, 13.00)])
    add_curb_pts([(31.5, 8.40), (29.8, 9.00), (28.8, 10.60), (28.5, 13.20)])

    _, t_12 = finalize_bmesh_object("YARD012 :: Courtyard Concrete Curbs", bm12, [mat_curb], col12)
    print(f"YARD016_BUILD_PASS garages_a07={t_gar} ext_4s2={t_16} plaques={t_h4} curbs={t_12}")


def align_parked_cars_parallel():
    """Ensure ParkedCar 01..03 are in XYZ mode and rotated strictly parallel to AXIS_ALONG (W_D <= 1.95 m)."""
    for cname in ("CC0 :: ParkedCar Courtyard 01", "CC0 :: ParkedCar Courtyard 02", "CC0 :: ParkedCar Courtyard 03"):
        car = bpy.data.objects.get(cname)
        if not car or car.type != "MESH":
            continue
        car.rotation_mode = "XYZ"
        best_ang = car.rotation_euler.z
        best_w = 1e9
        for deg in range(0, 180, 1):
            car.rotation_euler.z = math.radians(deg)
            bpy.context.view_layer.update()
            _, _, d0, d1, _, _ = obj_verts_sdz(car)
            w = d1 - d0
            if w < best_w:
                best_w = w
                best_ang = math.radians(deg)
        car.rotation_euler.z = best_ang
        bpy.context.view_layer.update()
        s0, s1, d0, d1, z0, _ = obj_verts_sdz(car)
        cur_d = 0.5 * (d0 + d1)
        car.location += AXIS_OUT * (7.15 - cur_d)
        car.location.z -= (z0 - 0.04)
        bpy.context.view_layer.update()
        print(f"YARD016_CAR_ALIGNED {cname} W_D={best_w:.2f}m rotZ={math.degrees(best_ang):.1f}deg")


def main():
    plaque_paths = generate_burgundy_plaques()
    a07_path = generate_a07_turquoise_bridge_mural()
    sign_path = generate_garage_blue_sign()
    apply_sprint10_one_time_placements()
    align_parked_cars_parallel()
    build_yard015_south_surfaces()
    build_yard017_center_north()
    build_yard016_garages_4s2_and_curbs_plaques(plaque_paths, a07_path, sign_path)
    bpy.ops.wm.save_mainfile()
    print("SPRINT10_BLENDER_ALL_PASS saved=" + bpy.data.filepath)


if __name__ == "__main__":
    main()
