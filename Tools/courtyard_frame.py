"""PROCESS-085: Canonical Courtyard Coordinate Frame, Pure-Python PNG & Solid Slab Helpers.

Single Source of Truth for all Blender courtyard/district scripts and export audits.
Zero third-party dependencies (stdlib + optional mathutils/bmesh/bpy inside Blender).
"""
import math
import struct
import zlib
from pathlib import Path

# Canonical House 4 courtyard basis (verified against way/35815252 rear wall to 0.0015 deg)
P_SOUTH_TUPLE = (-31.85, -40.27, 0.0)   # Real Entrance 6 (House4 entrance 01)
P_NORTH_TUPLE = (21.72, 51.10, 0.0)     # Real Entrance 1 (House4 entrance 06), L = 105.916 m

_DX = P_NORTH_TUPLE[0] - P_SOUTH_TUPLE[0]
_DY = P_NORTH_TUPLE[1] - P_SOUTH_TUPLE[1]
_LEN = math.hypot(_DX, _DY)
AXIS_ALONG_TUPLE = (_DX / _LEN, _DY / _LEN, 0.0)             # (+0.50577765, +0.86266388, 0.0) South -> North (+S)
AXIS_OUT_TUPLE = (-AXIS_ALONG_TUPLE[1], AXIS_ALONG_TUPLE[0], 0.0)  # (-0.86266388, +0.50577765, 0.0) House4 -> Courtyard (+D)
UP_TUPLE = (0.0, 0.0, 1.0)
RIGHT_FACING_HOUSE4_TUPLE = (-AXIS_ALONG_TUPLE[0], -AXIS_ALONG_TUPLE[1], 0.0)

try:
    from mathutils import Vector
    P_SOUTH = Vector(P_SOUTH_TUPLE)
    P_NORTH = Vector(P_NORTH_TUPLE)
    ORIGIN = P_SOUTH
    AXIS_ALONG = Vector(AXIS_ALONG_TUPLE)
    AXIS_OUT = Vector(AXIS_OUT_TUPLE)
    UP = Vector(UP_TUPLE)
    RIGHT_FACING_HOUSE4 = Vector(RIGHT_FACING_HOUSE4_TUPLE)
except ImportError:
    Vector = None
    P_SOUTH = P_SOUTH_TUPLE
    P_NORTH = P_NORTH_TUPLE
    ORIGIN = P_SOUTH_TUPLE
    AXIS_ALONG = AXIS_ALONG_TUPLE
    AXIS_OUT = AXIS_OUT_TUPLE
    UP = UP_TUPLE
    RIGHT_FACING_HOUSE4 = RIGHT_FACING_HOUSE4_TUPLE


def sd_to_world_tuple(s: float, d: float, z: float = 0.0):
    return (
        P_SOUTH_TUPLE[0] + AXIS_ALONG_TUPLE[0] * s + AXIS_OUT_TUPLE[0] * d,
        P_SOUTH_TUPLE[1] + AXIS_ALONG_TUPLE[1] * s + AXIS_OUT_TUPLE[1] * d,
        z,
    )


def world_to_sdz_tuple(x: float, y: float, z: float = 0.0):
    rx = x - P_SOUTH_TUPLE[0]
    ry = y - P_SOUTH_TUPLE[1]
    return (
        rx * AXIS_ALONG_TUPLE[0] + ry * AXIS_ALONG_TUPLE[1],
        rx * AXIS_OUT_TUPLE[0] + ry * AXIS_OUT_TUPLE[1],
        z,
    )


def right_for_outward_normal_tuple(nx: float, ny: float):
    """Orthonormal 'right' vector for a viewer facing a vertical surface with outward normal (nx, ny, 0)."""
    ln = math.hypot(nx, ny)
    if ln < 1e-8:
        raise ValueError("Zero horizontal normal")
    ux, uy = nx / ln, ny / ln
    # UP x n = (0,0,1) x (ux,uy,0) = (-uy, ux, 0)
    return (-uy, ux, 0.0)


def sd_to_world(s: float, d: float, z: float = 0.0):
    t = sd_to_world_tuple(s, d, z)
    return Vector(t) if Vector is not None else t


def world_to_sdz(v):
    return world_to_sdz_tuple(v[0], v[1], v[2])


def right_for_outward_normal(n):
    t = right_for_outward_normal_tuple(n[0], n[1])
    return Vector(t) if Vector is not None else t


def obj_sdz(obj):
    mw = obj.matrix_world
    s_vals, d_vals, z_vals = [], [], []
    if obj.type == "MESH" and len(obj.data.vertices) > 0:
        for v in obj.data.vertices:
            wp = mw @ v.co
            s, d, z = world_to_sdz_tuple(wp.x, wp.y, wp.z)
            s_vals.append(s); d_vals.append(d); z_vals.append(z)
    else:
        wp = mw.translation
        s, d, z = world_to_sdz_tuple(wp.x, wp.y, wp.z)
        s_vals.append(s); d_vals.append(d); z_vals.append(z)
    return (min(s_vals), max(s_vals), min(d_vals), max(d_vals), min(z_vals), max(z_vals))


# ---------------------------------------------------------------------------
# Pure-Python PNG & Procedural Map Helpers (zero external deps)
# ---------------------------------------------------------------------------
def _png_chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_rgb_png(path, w: int, h: int, buf):
    path = Path(path)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw.extend(buf[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + _png_chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def height_to_normal_png(path: Path, size: int, height_buf, strength: float = 2.0):
    """Convert periodic [0..1] height grid (size*size) to tangent-space OpenGL NormalMap PNG."""
    out = bytearray(size * size * 3)
    for y in range(size):
        ym = (y - 1) % size
        yp = (y + 1) % size
        row_m = ym * size
        row_0 = y * size
        row_p = yp * size
        for x in range(size):
            xm = (x - 1) % size
            xp = (x + 1) % size
            dx = (height_buf[row_0 + xp] - height_buf[row_0 + xm]) * strength
            dy = (height_buf[row_p + x] - height_buf[row_m + x]) * strength
            nx, ny, nz = -dx, dy, 1.0
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            i = (row_0 + x) * 3
            out[i] = max(0, min(255, int((nx / ln * 0.5 + 0.5) * 255)))
            out[i + 1] = max(0, min(255, int((ny / ln * 0.5 + 0.5) * 255)))
            out[i + 2] = max(0, min(255, int((nz / ln * 0.5 + 0.5) * 255)))
    write_rgb_png(path, size, size, out)


FONT_5X7 = {
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "А": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "Б": ["11111", "10000", "11110", "10001", "10001", "10001", "11110"],
    "В": ["11110", "10001", "11110", "10001", "10001", "10001", "11110"],
    "Г": ["11111", "10000", "10000", "10000", "10000", "10000", "10000"],
    "Д": ["00110", "01010", "01010", "01010", "01010", "11111", "10001"],
    "Е": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "Ж": ["10101", "10101", "01110", "01110", "10101", "10101", "10101"],
    "З": ["01110", "10001", "00001", "00110", "00001", "10001", "01110"],
    "И": ["10001", "10001", "10011", "10101", "11001", "10001", "10001"],
    "Й": ["01110", "10001", "10011", "10101", "11001", "10001", "10001"],
    "К": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "Л": ["00111", "01001", "01001", "01001", "01001", "01001", "10001"],
    "М": ["10001", "11011", "10101", "10001", "10001", "10001", "10001"],
    "Н": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "О": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "П": ["11111", "10001", "10001", "10001", "10001", "10001", "10001"],
    "Р": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "С": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "Т": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "У": ["10001", "10001", "01010", "00100", "00100", "01000", "10000"],
    "Х": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Ф": ["00100", "01110", "10101", "10101", "01110", "00100", "00100"],
    "Ц": ["10010", "10010", "10010", "10010", "10010", "11111", "00001"],
    "Ч": ["10001", "10001", "10001", "01111", "00001", "00001", "00001"],
    "Ш": ["10101", "10101", "10101", "10101", "10101", "10101", "11111"],
    "Щ": ["10101", "10101", "10101", "10101", "10101", "11111", "00001"],
    "Ы": ["10001", "10001", "11101", "10101", "10101", "10101", "11101"],
    "Ь": ["10000", "10000", "11110", "10001", "10001", "10001", "11110"],
    "Ю": ["10010", "10101", "10101", "11101", "10101", "10101", "10010"],
    "Я": ["01111", "10001", "10001", "01111", "00101", "01001", "10001"],
    "Э": ["01110", "10001", "00001", "00111", "00001", "10001", "01110"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10001", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
}


def draw_text_5x7(buf: bytearray, w: int, h: int, text: str, cx: int, cy: int, scale: int, rgb):
    chars = list(text.upper())
    total_w = len(chars) * 6 * scale - scale
    x0 = cx - total_w // 2
    y0 = cy - (7 * scale) // 2
    for idx, ch in enumerate(chars):
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        gx0 = x0 + idx * 6 * scale
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit != "1":
                    continue
                for dy in range(scale):
                    yy = y0 + r * scale + dy
                    if 0 <= yy < h:
                        for dx in range(scale):
                            xx = gx0 + c * scale + dx
                            if 0 <= xx < w:
                                p = (yy * w + xx) * 3
                                buf[p:p + 3] = bytes(rgb)


# ---------------------------------------------------------------------------
# Blender Solid 3D Slab Helper (PROCESS-085 strict UV basis + positive volume)
# ---------------------------------------------------------------------------
def add_solid_panel_slab(bm, uv, center, right_dir, outward_normal, width: float, height: float, thickness: float, front_mat_idx: int, back_mat_idx: int, strict_uv_basis: bool = True):
    """Build a closed 6-face 3D slab with front face normal strictly along +outward_normal and non-mirrored 0..1 UVs."""
    if thickness < 0.01:
        raise ValueError(f"PROCESS-085 slab thickness too thin: {thickness}")
    r = right_dir.normalized()
    n = outward_normal.normalized()
    if strict_uv_basis and r.cross(UP).dot(n) < 0.90:
        raise ValueError(
            f"PROCESS-085 UV text basis mismatch: right_dir x UP ({r.cross(UP)}) must align with outward_normal ({n}). "
            "Use right_for_outward_normal(outward_normal)."
        )
    p0 = center - r * (width * 0.5) - UP * (height * 0.5)
    p1 = center + r * (width * 0.5) - UP * (height * 0.5)
    p2 = center + r * (width * 0.5) + UP * (height * 0.5)
    p3 = center - r * (width * 0.5) + UP * (height * 0.5)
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
