"""Sprint 13 Blender-first builder (H4-010A, ENV-003B, H4-010B).

Uses canonical coordinate frame & pure-Python PNG writers from Tools/courtyard_frame.py (PROCESS-085):
  1. Backup DorogomilovoUnified.blend -> Evidence/Backups/DorogomilovoUnified_pre_sprint13.blend
  2. Generate BaseColor + Normal Map PNGs in Assets/Game/Art/Reconstruction/CourtyardMaps/
  3. H4-010A:
     - Archive House4 facade — Signboard, House4 south services (38 objs), South gable — GP09 pipe (9 objs incl. CURVE)
     - Trim overlapping river/gable faces of House4 facade — Stone base & White stone (preserving courtyard plinth)
     - Build 2025-2026 river commercial ground floor: continuous dark-anthracite frieze-canopy, 2x ИНТЕРЬЕРНЫЙ САЛОН
       slabs, 2x blue БЕРЕЖКОВСКАЯ 4 address plaques, 4 storefront glazing sections (OPAQUE showroom glass),
       3 projecting warm-white portals (S1: BAXTER brass, S2: ТРИО ИНТЕРЬЕР, S3: mirrored FLEXFORM red badge) + steps + bollards
     - Build south gable: peach-orange plinth, sloped orange basement ramp (~2.02m west high end with dark-red door -> 0.52m east),
       full closed MESH yellow gas pipe (black sleeve, elbow, riser, valve, T-branch, left+right runs, clamps),
       light vertical cable to roof, 2 lower windows with diagonal grilles + 3 white AC units below existing H4-006 white balcony
  4. ENV-003B:
     - Archive 15.25m OSM ghost rotunda (Building way/553147929) & flat OSM box (Киевская)
     - Surgically remove baked District * faces overlapping 2A & rotunda footprints (prevents Z-fighting & 15m roof!)
     - Build 2A red-brick arched substation (5 semicircular arches with Gibbs white rusticated surrounds, 5 blind medallions,
       south gable 2 windows + 2 glazed round portholes, white cornice, roof railing, hipped grey seam roof, west stepped block, retaining wall)
     - Build 8-sided rotunda at exact OSM center (95.144, 40.725), R=2.95m, Z=0..5.45m (plinth, 8 pilasters, 8 louvered openings,
       frieze, low-pitch 8-sided grey metal roof) + black metal perimeter fence of 2A
  5. H4-010B:
     - Surgically cut uncut House4 facade — Stone base across all 5 cloned courtyard entrances (half_width=0.72m + end caps!)
     - Archive House4 facade — Ochre brick
     - Build north gable: orange plinth, NW sloped basement ramp with grey roof, left-axis dark 2nd-floor balcony + 3 ACs + 1 right AC,
       NE storefront return matching river frieze
  6. Assert triangle budgets (<= 15 000 tris per block) & 100% UV0, save DorogomilovoUnified.blend.
"""

import math
import os
import shutil
import sys

import bmesh
import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import courtyard_frame as cf

BLEND_PATH = os.path.join(PROJECT_ROOT, "ArtSource", "Blender", "District", "DorogomilovoUnified.blend")
BACKUP_PATH = os.path.join(PROJECT_ROOT, "Evidence", "Backups", "DorogomilovoUnified_pre_sprint13.blend")
TEX_DIR = os.path.join(PROJECT_ROOT, "Assets", "Game", "Art", "Reconstruction", "CourtyardMaps")


# ---------------------------------------------------------------------------
# Procedural Texture Generators (pure Python PNG via courtyard_frame)
# ---------------------------------------------------------------------------
def _clamp_u8(v: float) -> int:
    return max(0, min(255, int(round(v))))


def _hash2(x: int, y: int) -> float:
    n = (x * 374761393 + y * 668265263) ^ 0x5BF03635
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def generate_sprint13_textures() -> dict:
    os.makedirs(TEX_DIR, exist_ok=True)
    paths = {}

    # 1. H4010A Frieze Sign: ИНТЕРЬЕРНЫЙ САЛОН (1024x160)
    w, h = 1024, 160
    buf = bytearray(w * h * 3)
    for y in range(h):
        for x in range(w):
            seam = 0.88 if (x % 128) < 2 else 1.0
            base = (44 * seam, 48 * seam, 54 * seam)
            p = (y * w + x) * 3
            buf[p:p + 3] = bytes((_clamp_u8(base[0]), _clamp_u8(base[1]), _clamp_u8(base[2])))
    cf.draw_text_5x7(buf, w, h, "ИНТЕРЬЕРНЫЙ САЛОН", w // 2, h // 2, 7, (242, 242, 240))
    p_frieze = os.path.join(TEX_DIR, "H4010A_Frieze_InterierSalon.png")
    cf.write_rgb_png(p_frieze, w, h, buf)
    paths["frieze_salon"] = p_frieze

    # 2. H4010A Portal 1 Brass Panel: BAXTER (256x512)
    w, h = 256, 512
    buf = bytearray(w * h * 3)
    for y in range(h):
        grad = 0.90 + 0.16 * math.sin(y / h * math.pi)
        for x in range(w):
            streak = 0.97 + 0.06 * _hash2(x // 2, y // 16)
            r = _clamp_u8(158 * grad * streak)
            g = _clamp_u8(124 * grad * streak)
            b = _clamp_u8(62 * grad * streak)
            p = (y * w + x) * 3
            buf[p:p + 3] = bytes((r, g, b))
    # subtle border frame
    for y in range(h):
        for x in range(w):
            if x < 6 or x >= w - 6 or y < 6 or y >= h - 6:
                p = (y * w + x) * 3
                buf[p:p + 3] = bytes((95, 74, 38))
    cf.draw_text_5x7(buf, w, h, "BAXTER", w // 2, int(h * 0.45), 5, (248, 245, 236))
    cf.draw_text_5x7(buf, w, h, "ITALY", w // 2, int(h * 0.54), 3, (238, 230, 210))
    p_baxter = os.path.join(TEX_DIR, "H4010A_Portal_Baxter.png")
    cf.write_rgb_png(p_baxter, w, h, buf)
    paths["portal_baxter"] = p_baxter

    # 3. H4010A Portal 2 Graphite Panel: ТРИО ИНТЕРЬЕР (256x512)
    buf = bytearray(w * h * 3)
    for y in range(h):
        for x in range(w):
            n = 0.96 + 0.08 * _hash2(x // 4, y // 4)
            p = (y * w + x) * 3
            buf[p:p + 3] = bytes((_clamp_u8(42 * n), _clamp_u8(45 * n), _clamp_u8(50 * n)))
    cf.draw_text_5x7(buf, w, h, "ТРИО", w // 2, int(h * 0.44), 6, (245, 245, 245))
    cf.draw_text_5x7(buf, w, h, "ИНТЕРЬЕР", w // 2, int(h * 0.54), 3, (220, 224, 228))
    p_trio = os.path.join(TEX_DIR, "H4010A_Portal_Trio.png")
    cf.write_rgb_png(p_trio, w, h, buf)
    paths["portal_trio"] = p_trio

    # 4. H4010A Portal 3 Graphite + Red Badge: FLEXFORM (256x512)
    buf = bytearray(w * h * 3)
    for y in range(h):
        for x in range(w):
            in_red = (18 <= x < w - 18) and (int(h * 0.38) <= y < int(h * 0.52))
            p = (y * w + x) * 3
            if in_red:
                buf[p:p + 3] = bytes((196, 42, 47))
            else:
                buf[p:p + 3] = bytes((42, 45, 50))
    cf.draw_text_5x7(buf, w, h, "FLEXFORM", w // 2, int(h * 0.45), 4, (248, 248, 248))
    cf.draw_text_5x7(buf, w, h, "ITALY", w // 2, int(h * 0.57), 3, (220, 220, 220))
    p_flex = os.path.join(TEX_DIR, "H4010A_Portal_Flexform.png")
    cf.write_rgb_png(p_flex, w, h, buf)
    paths["portal_flexform"] = p_flex

    # 5. H4010A Blue Moscow Address Plaque: БЕРЕЖКОВСКАЯ 4 (512x128)
    w, h = 512, 128
    buf = bytearray(w * h * 3)
    for y in range(h):
        for x in range(w):
            border = (4 <= x < w - 4 and 4 <= y < h - 4) and (x < 9 or x >= w - 9 or y < 9 or y >= h - 9)
            p = (y * w + x) * 3
            buf[p:p + 3] = bytes((240, 244, 248) if border else (28, 72, 148))
    cf.draw_text_5x7(buf, w, h, "БЕРЕЖКОВСКАЯ 4", w // 2, h // 2, 4, (246, 248, 252))
    p_addr = os.path.join(TEX_DIR, "H4010A_Address_4.png")
    cf.write_rgb_png(p_addr, w, h, buf)
    paths["address_4"] = p_addr

    # 6. H4010A Storefront Glass BaseColor + Normal (256x256, strictly OPAQUE!)
    w, h = 256, 256
    buf = bytearray(w * h * 3)
    hmap = [0.5] * (w * h)
    for y in range(h):
        t = y / (h - 1)  # 0 top -> 1 bottom
        for x in range(w):
            # Subtle sky reflection at top, warm showroom glow hint in lower third
            sky = max(0.0, 1.0 - t * 1.6)
            glow = max(0.0, 1.0 - abs(t - 0.72) * 3.2) * (0.6 + 0.4 * math.sin(x / w * math.pi * 2.0))
            r = _clamp_u8(24 + 34 * sky + 26 * glow)
            g = _clamp_u8(34 + 44 * sky + 22 * glow)
            b = _clamp_u8(46 + 56 * sky + 14 * glow)
            p = (y * w + x) * 3
            buf[p:p + 3] = bytes((r, g, b))
            hmap[y * w + x] = 0.5 + 0.04 * math.sin(x * 0.08) * math.cos(y * 0.08)
    p_glass = os.path.join(TEX_DIR, "H4010A_Storefront_Glass_BaseColor.png")
    p_glass_n = os.path.join(TEX_DIR, "H4010A_Storefront_Glass_Normal.png")
    cf.write_rgb_png(p_glass, w, h, buf)
    cf.height_to_normal_png(p_glass_n, w, hmap, strength=1.2)
    paths["glass_bc"] = p_glass
    paths["glass_n"] = p_glass_n

    # 7. H4010A Orange Plinth / Slope Painted Brick BaseColor + Normal (256x256)
    w, h = 256, 256
    buf = bytearray(w * h * 3)
    hmap = [0.5] * (w * h)
    bh, bw = 16, 42
    for y in range(h):
        row = y // bh
        off = (bw // 2) if (row % 2 == 1) else 0
        vy = y % bh
        for x in range(w):
            vx = (x + off) % bw
            bx = (x + off) // bw
            mortar = (vy < 2) or (vx < 2)
            jitter = (_hash2(bx, row) - 0.5) * 14.0
            grime = 1.0 - 0.14 * max(0.0, (y / h - 0.72) / 0.28)
            if mortar:
                r, g, b = 188 * grime, 114 * grime, 58 * grime
                hv = 0.25
            else:
                r = (224 + jitter) * grime
                g = (140 + jitter * 0.7) * grime
                b = (74 + jitter * 0.4) * grime
                hv = 0.72 + (_hash2(x // 2, y // 2) - 0.5) * 0.08
            p = (y * w + x) * 3
            buf[p:p + 3] = bytes((_clamp_u8(r), _clamp_u8(g), _clamp_u8(b)))
            hmap[y * w + x] = hv
    p_or = os.path.join(TEX_DIR, "H4010A_OrangeSlope_BaseColor.png")
    p_or_n = os.path.join(TEX_DIR, "H4010A_OrangeSlope_Normal.png")
    cf.write_rgb_png(p_or, w, h, buf)
    cf.height_to_normal_png(p_or_n, w, hmap, strength=1.8)
    paths["orange_bc"] = p_or
    paths["orange_n"] = p_or_n

    # 8. ENV003B 2A Terracotta Red Brick BaseColor + Normal (512x512)
    w, h = 512, 512
    buf = bytearray(w * h * 3)
    hmap = [0.5] * (w * h)
    bh, bw = 20, 56
    for y in range(h):
        row = y // bh
        off = (bw // 2) if (row % 2 == 1) else 0
        vy = y % bh
        for x in range(w):
            vx = (x + off) % bw
            bx = (x + off) // bw
            mortar = (vy < 3) or (vx < 3)
            if mortar:
                m = 0.92 + 0.14 * _hash2(x // 2, y // 2)
                r, g, b = 178 * m, 170 * m, 158 * m
                hv = 0.18
            else:
                tone = (_hash2(bx, row) - 0.5) * 32.0
                grain = (_hash2(x // 2, y // 2) - 0.5) * 10.0
                r = 166 + tone + grain
                g = 76 + tone * 0.48 + grain * 0.5
                b = 54 + tone * 0.35 + grain * 0.4
                hv = 0.78 + (_hash2(x // 2, y // 2) - 0.5) * 0.14
            p = (y * w + x) * 3
            buf[p:p + 3] = bytes((_clamp_u8(r), _clamp_u8(g), _clamp_u8(b)))
            hmap[y * w + x] = hv
    p_rb = os.path.join(TEX_DIR, "ENV003B_2A_RedBrick_BaseColor.png")
    p_rb_n = os.path.join(TEX_DIR, "ENV003B_2A_RedBrick_Normal.png")
    cf.write_rgb_png(p_rb, w, h, buf)
    cf.height_to_normal_png(p_rb_n, w, hmap, strength=2.4)
    paths["brick2a_bc"] = p_rb
    paths["brick2a_n"] = p_rb_n

    # 9. ENV003B White Stucco (2A arches/medallions & Rotunda) BaseColor + Normal (256x256)
    w, h = 256, 256
    buf = bytearray(w * h * 3)
    hmap = [0.5] * (w * h)
    for y in range(h):
        for x in range(w):
            n = (_hash2(x // 2, y // 2) - 0.5) * 10.0
            r, g, b = 232 + n, 228 + n, 218 + n
            p = (y * w + x) * 3
            buf[p:p + 3] = bytes((_clamp_u8(r), _clamp_u8(g), _clamp_u8(b)))
            hmap[y * w + x] = 0.5 + (_hash2(x, y) - 0.5) * 0.12
    p_st = os.path.join(TEX_DIR, "ENV003B_2A_WhiteStucco_BaseColor.png")
    p_st_n = os.path.join(TEX_DIR, "ENV003B_2A_WhiteStucco_Normal.png")
    cf.write_rgb_png(p_st, w, h, buf)
    cf.height_to_normal_png(p_st_n, w, hmap, strength=1.2)
    paths["stucco_bc"] = p_st
    paths["stucco_n"] = p_st_n

    # 10. ENV003B Standing Seam Grey Metal Roof BaseColor + Normal (256x256)
    w, h = 256, 256
    buf = bytearray(w * h * 3)
    hmap = [0.5] * (w * h)
    for y in range(h):
        for x in range(w):
            seam = (x % 32) < 3
            n = (_hash2(x // 4, y // 4) - 0.5) * 8.0
            if seam:
                r, g, b = 72 + n, 76 + n, 82 + n
                hv = 0.90
            else:
                r, g, b = 104 + n, 108 + n, 114 + n
                hv = 0.45
            p = (y * w + x) * 3
            buf[p:p + 3] = bytes((_clamp_u8(r), _clamp_u8(g), _clamp_u8(b)))
            hmap[y * w + x] = hv
    p_rf = os.path.join(TEX_DIR, "ENV003B_RotundaRoof_Metal_BaseColor.png")
    p_rf_n = os.path.join(TEX_DIR, "ENV003B_RotundaRoof_Metal_Normal.png")
    cf.write_rgb_png(p_rf, w, h, buf)
    cf.height_to_normal_png(p_rf_n, w, hmap, strength=2.2)
    paths["roof_bc"] = p_rf
    paths["roof_n"] = p_rf_n

    return paths


# ---------------------------------------------------------------------------
# Blender Material / Collection / BMesh Helpers
# ---------------------------------------------------------------------------
def get_or_create_collection(name: str):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    col.hide_viewport = False
    col.hide_render = False
    return col


def get_archive_collection():
    col = bpy.data.collections.get("Archive — replaced district geometry")
    if col is None:
        col = bpy.data.collections.new("Archive — replaced district geometry")
        bpy.context.scene.collection.children.link(col)
    return col


def archive_object(obj) -> bool:
    if obj is None:
        return False
    arch = get_archive_collection()
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    if obj.name not in arch.objects:
        arch.objects.link(obj)
    obj.hide_viewport = True
    obj.hide_render = True
    return True


def make_mat(name: str, color=(0.5, 0.5, 0.5), roughness=0.75, metallic=0.0, tex_bc=None, tex_n=None, bump_strength=0.5):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if tex_bc and os.path.exists(tex_bc):
        img = bpy.data.images.load(tex_bc, check_existing=True)
        img.reload()
        img.colorspace_settings.name = "sRGB"
        t_node = nt.nodes.new("ShaderNodeTexImage")
        t_node.image = img
        nt.links.new(t_node.outputs["Color"], bsdf.inputs["Base Color"])
    if tex_n and os.path.exists(tex_n):
        img_n = bpy.data.images.load(tex_n, check_existing=True)
        img_n.reload()
        img_n.colorspace_settings.name = "Non-Color"
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = img_n
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = bump_strength
        nt.links.new(tn.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_box_sdz(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0, uv_scale=1.0):
    if s0 > s1:
        s0, s1 = s1, s0
    if d0 > d1:
        d0, d1 = d1, d0
    if z0 > z1:
        z0, z1 = z1, z0
    pts = [
        cf.sd_to_world(s0, d0, z0),
        cf.sd_to_world(s1, d0, z0),
        cf.sd_to_world(s1, d1, z0),
        cf.sd_to_world(s0, d1, z0),
        cf.sd_to_world(s0, d0, z1),
        cf.sd_to_world(s1, d0, z1),
        cf.sd_to_world(s1, d1, z1),
        cf.sd_to_world(s0, d1, z1),
    ]
    v = [bm.verts.new(p) for p in pts]
    ds = (s1 - s0) / uv_scale
    dd = (d1 - d0) / uv_scale
    dz = (z1 - z0) / uv_scale
    face_defs = [
        ([v[0], v[3], v[2], v[1]], [(0, 0), (0, dd), (ds, dd), (ds, 0)]),  # bottom (-Z)
        ([v[4], v[5], v[6], v[7]], [(0, 0), (ds, 0), (ds, dd), (0, dd)]),  # top (+Z)
        ([v[0], v[1], v[5], v[4]], [(0, 0), (ds, 0), (ds, dz), (0, dz)]),  # -D face (river)
        ([v[2], v[3], v[7], v[6]], [(0, 0), (ds, 0), (ds, dz), (0, dz)]),  # +D face (courtyard)
        ([v[1], v[2], v[6], v[5]], [(0, 0), (dd, 0), (dd, dz), (0, dz)]),  # +S face (north)
        ([v[3], v[0], v[4], v[7]], [(0, 0), (dd, 0), (dd, dz), (0, dz)]),  # -S face (south)
    ]
    for verts, uvs in face_defs:
        f = bm.faces.new(verts)
        f.material_index = mat_idx
        for lp, c in zip(f.loops, uvs):
            lp[uv].uv = c


def add_wedge_sdz(bm, uv, s0, s1, d0, d1, z_bot, z_d0, z_d1, mat_side=0, mat_top=0, uv_scale=1.0):
    """Closed 6-face sloped ramp box: at d=d0 top is z_d0, at d=d1 top is z_d1."""
    if s0 > s1:
        s0, s1 = s1, s0
    if d0 > d1:
        d0, d1 = d1, d0
        z_d0, z_d1 = z_d1, z_d0
    pts = [
        cf.sd_to_world(s0, d0, z_bot),
        cf.sd_to_world(s1, d0, z_bot),
        cf.sd_to_world(s1, d1, z_bot),
        cf.sd_to_world(s0, d1, z_bot),
        cf.sd_to_world(s0, d0, z_d0),
        cf.sd_to_world(s1, d0, z_d0),
        cf.sd_to_world(s1, d1, z_d1),
        cf.sd_to_world(s0, d1, z_d1),
    ]
    v = [bm.verts.new(p) for p in pts]
    ds = (s1 - s0) / uv_scale
    dd = (d1 - d0) / uv_scale
    dz0 = (z_d0 - z_bot) / uv_scale
    dz1 = (z_d1 - z_bot) / uv_scale
    slope_len = math.hypot(d1 - d0, z_d1 - z_d0) / uv_scale
    face_defs = [
        ([v[0], v[3], v[2], v[1]], [(0, 0), (0, dd), (ds, dd), (ds, 0)], mat_side),
        ([v[4], v[5], v[6], v[7]], [(0, 0), (ds, 0), (ds, slope_len), (0, slope_len)], mat_top),
        ([v[0], v[1], v[5], v[4]], [(0, 0), (ds, 0), (ds, dz0), (0, dz0)], mat_side),
        ([v[2], v[3], v[7], v[6]], [(0, 0), (ds, 0), (ds, dz1), (0, dz1)], mat_side),
        ([v[1], v[2], v[6], v[5]], [(0, 0), (dd, 0), (dd, dz1), (0, dz0)], mat_side),
        ([v[3], v[0], v[4], v[7]], [(0, 0), (dd, 0), (dd, dz0), (0, dz1)], mat_side),
    ]
    for verts, uvs, mi in face_defs:
        f = bm.faces.new(verts)
        f.material_index = mi
        for lp, c in zip(f.loops, uvs):
            lp[uv].uv = c


def add_sloped_cap_slab(bm, uv, s0, s1, d0, d1, z_d0, z_d1, thickness=0.08, mat_idx=1, uv_scale=1.5):
    """Thin sloped cap plate sitting cleanly ON TOP of a ramp without hiding the orange brick side wall."""
    if s0 > s1:
        s0, s1 = s1, s0
    if d0 > d1:
        d0, d1 = d1, d0
        z_d0, z_d1 = z_d1, z_d0
    pts = [
        cf.sd_to_world(s0, d0, z_d0),
        cf.sd_to_world(s1, d0, z_d0),
        cf.sd_to_world(s1, d1, z_d1),
        cf.sd_to_world(s0, d1, z_d1),
        cf.sd_to_world(s0, d0, z_d0 + thickness),
        cf.sd_to_world(s1, d0, z_d0 + thickness),
        cf.sd_to_world(s1, d1, z_d1 + thickness),
        cf.sd_to_world(s0, d1, z_d1 + thickness),
    ]
    v = [bm.verts.new(p) for p in pts]
    ds = (s1 - s0) / uv_scale
    sl = math.hypot(d1 - d0, z_d1 - z_d0) / uv_scale
    face_defs = [
        ([v[0], v[3], v[2], v[1]], [(0, 0), (0, sl), (ds, sl), (ds, 0)]),
        ([v[4], v[5], v[6], v[7]], [(0, 0), (ds, 0), (ds, sl), (0, sl)]),
        ([v[0], v[1], v[5], v[4]], [(0, 0), (ds, 0), (ds, 0.1), (0, 0.1)]),
        ([v[2], v[3], v[7], v[6]], [(0, 0), (ds, 0), (ds, 0.1), (0, 0.1)]),
        ([v[1], v[2], v[6], v[5]], [(0, 0), (sl, 0), (sl, 0.1), (0, 0.1)]),
        ([v[3], v[0], v[4], v[7]], [(0, 0), (sl, 0), (sl, 0.1), (0, 0.1)]),
    ]
    for verts, uvs in face_defs:
        f = bm.faces.new(verts)
        f.material_index = mat_idx
        for lp, c in zip(f.loops, uvs):
            lp[uv].uv = c


def add_cylinder_between(bm, uv, p0: Vector, p1: Vector, radius: float, segs: int = 8, mat_idx: int = 0):
    axis = p1 - p0
    length = axis.length
    if length < 1e-4:
        return
    u = axis.normalized()
    ref = Vector((0, 0, 1)) if abs(u.z) < 0.9 else Vector((1, 0, 0))
    t1 = u.cross(ref).normalized()
    t2 = u.cross(t1).normalized()
    ring0 = []
    ring1 = []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        offset = (t1 * math.cos(ang) + t2 * math.sin(ang)) * radius
        ring0.append(bm.verts.new(p0 + offset))
        ring1.append(bm.verts.new(p1 + offset))
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new([ring0[i], ring0[j], ring1[j], ring1[i]])
        f.material_index = mat_idx
        u0, u1 = i / segs, (i + 1) / segs
        for lp, c in zip(f.loops, [(u0, 0), (u1, 0), (u1, length), (u0, length)]):
            lp[uv].uv = c
    f0 = bm.faces.new(list(reversed(ring0)))
    f0.material_index = mat_idx
    for lp in f0.loops:
        lp[uv].uv = (0.5, 0.5)
    f1 = bm.faces.new(ring1)
    f1.material_index = mat_idx
    for lp in f1.loops:
        lp[uv].uv = (0.5, 0.5)


def add_hemisphere_sdz(bm, uv, sc: float, dc: float, z0: float, radius: float = 0.24, height: float = 0.26, segs: int = 8, rings: int = 3, mat_idx: int = 0):
    center = cf.sd_to_world(sc, dc, z0)
    ring_verts = []
    for r in range(rings):
        phi = (math.pi * 0.5) * (r / rings)
        rr = radius * math.cos(phi)
        zz = height * math.sin(phi)
        row = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            p = center + cf.AXIS_ALONG * (rr * math.cos(ang)) + cf.AXIS_OUT * (rr * math.sin(ang)) + cf.UP * zz
            row.append(bm.verts.new(p))
        ring_verts.append(row)
    top_v = bm.verts.new(center + cf.UP * height)
    # base cap
    fb = bm.faces.new(list(reversed(ring_verts[0])))
    fb.material_index = mat_idx
    for lp in fb.loops:
        lp[uv].uv = (0.5, 0.5)
    for r in range(rings - 1):
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new([ring_verts[r][i], ring_verts[r][j], ring_verts[r + 1][j], ring_verts[r + 1][i]])
            f.material_index = mat_idx
            for lp, c in zip(f.loops, [(i / segs, r / rings), ((i + 1) / segs, r / rings), ((i + 1) / segs, (r + 1) / rings), (i / segs, (r + 1) / rings)]):
                lp[uv].uv = c
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new([ring_verts[-1][i], ring_verts[-1][j], top_v])
        f.material_index = mat_idx
        for lp, c in zip(f.loops, [(i / segs, 0.8), ((i + 1) / segs, 0.8), ((i + 0.5) / segs, 1.0)]):
            lp[uv].uv = c


def add_ring_disc_sdz(bm, uv, center_s: float, center_d: float, center_z: float, axis_u: Vector, axis_v: Vector, normal_out: Vector, r_outer: float, r_inner: float, depth: float, segs: int = 16, mat_ring: int = 0, mat_fill: int = 1):
    """3D circular medallion or round porthole window protruding along normal_out."""
    c_back = cf.sd_to_world(center_s, center_d, center_z)
    c_front = c_back + normal_out.normalized() * depth
    u = axis_u.normalized()
    v = axis_v.normalized()
    if u.cross(v).dot(normal_out) < 0:
        u = -u
    ob, of, ib, inf = [], [], [], []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        dir_r = u * math.cos(ang) + v * math.sin(ang)
        ob.append(bm.verts.new(c_back + dir_r * r_outer))
        of.append(bm.verts.new(c_front + dir_r * r_outer))
        ib.append(bm.verts.new(c_back + dir_r * r_inner + normal_out.normalized() * (depth * 0.35)))
        inf.append(bm.verts.new(c_front + dir_r * r_inner))
    for i in range(segs):
        j = (i + 1) % segs
        # front ring
        f1 = bm.faces.new([of[i], of[j], inf[j], inf[i]])
        f1.material_index = mat_ring
        for lp, c in zip(f1.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            lp[uv].uv = c
        # outer rim
        f2 = bm.faces.new([ob[i], ob[j], of[j], of[i]])
        f2.material_index = mat_ring
        for lp, c in zip(f2.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            lp[uv].uv = c
        # inner bevel
        f3 = bm.faces.new([inf[i], inf[j], ib[j], ib[i]])
        f3.material_index = mat_ring
        for lp, c in zip(f3.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            lp[uv].uv = c
    # recessed center fill disc
    fc = bm.faces.new(ib)
    fc.material_index = mat_fill
    for lp in fc.loops:
        lp[uv].uv = (0.5, 0.5)


def finalize_bmesh_object(name: str, bm, mats: list, col):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    old = bpy.data.objects.get(name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    tris = sum(max(0, len(p.vertices) - 2) for p in me.polygons)
    assert len(me.uv_layers) == 1, f"{name} must have exactly 1 UV0 layer!"
    return obj, tris


def remove_faces_in_sdz_boxes(obj, boxes: list) -> int:
    """Surgically remove faces whose centroid lies inside any (s0, s1, d0, d1, z0, z1) box."""
    if obj is None or obj.type != "MESH":
        return 0
    me = obj.data
    mw = obj.matrix_world
    bm = bmesh.new()
    bm.from_mesh(me)
    to_del = []
    for f in bm.faces:
        c_world = mw @ f.calc_center_median()
        s, d, z = cf.world_to_sdz(c_world)
        for (s0, s1, d0, d1, z0, z1) in boxes:
            if s0 <= s <= s1 and d0 <= d <= d1 and z0 <= z <= z1:
                to_del.append(f)
                break
    removed = len(to_del)
    if removed:
        bmesh.ops.delete(bm, geom=to_del, context="FACES")
        bm.to_mesh(me)
        me.update()
    bm.free()
    return removed


# ---------------------------------------------------------------------------
# Surgical Stone Base Doorway Cutout across all 5 cloned entrances (H4-010B)
# ---------------------------------------------------------------------------
def cut_stone_base_all_courtyard_doorways() -> list:
    sb = bpy.data.objects.get("House4 facade — Stone base")
    if sb is None or sb.type != "MESH":
        return []

    # Discover exact courtyard doorway centers S from existing plaques / entrances
    door_centers_s = []
    # Known 5 cloned entrances (Real E1, E2, E3, E4, E6) — exclude Real E5 (~21.2, already cut by V41)
    # Detect from Door / Plaque objects near courtyard wall (D in [-0.2, 0.3], S not in [18, 25])
    plaque_s = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        if any(c.name.startswith("Archive") for c in o.users_collection):
            continue
        if "Plaque Entrance" in o.name or "Plaque" in o.name and "H4009" in o.name:
            b = cf.obj_sdz(o)
            sc = 0.5 * (b[0] + b[1])
            dc = 0.5 * (b[2] + b[3])
            if -0.5 <= dc <= 1.0 and not (18.0 <= sc <= 25.0):
                plaque_s.append(sc)
    # Deduplicate within 5m
    plaque_s.sort()
    for sc in plaque_s:
        if not door_centers_s or abs(sc - door_centers_s[-1]) > 5.0:
            door_centers_s.append(sc)

    if len(door_centers_s) < 5:
        # Fallback canonical 5 cloned entrance S centers from Sprint 11/12 inspection
        door_centers_s = [-0.35, 42.02, 63.20, 84.384, 105.57]

    me = sb.data
    mw = sb.matrix_world
    mw_inv = mw.inverted()
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()

    half_w = 0.72
    cut_report = []

    for sc in door_centers_s:
        # Select only courtyard-side faces near this doorway (D > -0.35, Z < 0.72)
        for sign in (-1.0, 1.0):
            plane_co_w = cf.sd_to_world(sc + sign * half_w, 0.0, 0.32)
            plane_co_l = mw_inv @ plane_co_w
            plane_no_l = (mw_inv.to_3x3() @ cf.AXIS_ALONG).normalized()
            geom_near = []
            for f in bm.faces:
                cw = mw @ f.calc_center_median()
                fs, fd, fz = cf.world_to_sdz(cw)
                if fd > -0.35 and fz < 0.75 and abs(fs - sc) < 42.0:
                    geom_near.append(f)
            edges_near = list({e for f in geom_near for e in f.edges})
            verts_near = list({v for f in geom_near for v in v_from_f(geom_near)})
            bmesh.ops.bisect_plane(
                bm,
                geom=geom_near + edges_near + verts_near,
                plane_co=plane_co_l,
                plane_no=plane_no_l,
                clear_inner=False,
                clear_outer=False,
            )

        # Delete faces strictly inside [sc - half_w, sc + half_w] on courtyard side (D > -0.20, Z < 0.72)
        del_faces = []
        for f in bm.faces:
            cw = mw @ f.calc_center_median()
            fs, fd, fz = cf.world_to_sdz(cw)
            if (sc - half_w + 0.01) <= fs <= (sc + half_w - 0.01) and fd > -0.20 and fz < 0.72:
                del_faces.append(f)
        if del_faces:
            bmesh.ops.delete(bm, geom=del_faces, context="FACES")

        # Add clean closed end-cap quads on left & right sides of the cut (D in [-0.115, 0.064], Z in [0.0, 0.640])
        for sign in (-1.0, 1.0):
            s_cap = sc + sign * half_w
            pts_w = [
                cf.sd_to_world(s_cap, -0.115, 0.00),
                cf.sd_to_world(s_cap, 0.064, 0.00),
                cf.sd_to_world(s_cap, 0.064, 0.640),
                cf.sd_to_world(s_cap, -0.115, 0.640),
            ]
            pts_l = [mw_inv @ p for p in pts_w]
            vs = [bm.verts.new(p) for p in (pts_l if sign < 0 else list(reversed(pts_l)))]
            fc = bm.faces.new(vs)
            fc.material_index = 0
            for lp, c in zip(fc.loops, [(0, 0), (0.2, 0), (0.2, 0.64), (0, 0.64)]):
                lp[uv].uv = c

        cut_report.append((round(sc, 3), len(del_faces)))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.update()
    return cut_report


def v_from_f(faces):
    out = set()
    for f in faces:
        for v in f.verts:
            out.add(v)
    return out


# ---------------------------------------------------------------------------
# Block 1: H4-010A (River Commercial Ground Floor 2025-2026 + South Gable)
# ---------------------------------------------------------------------------
def build_h4010a(tex: dict):
    col = get_or_create_collection("H4010A :: River Storefront & South Gable")

    # 1. Archive legacy overlapping objects & collections
    archived = 0
    if archive_object(bpy.data.objects.get("House4 facade — Signboard")):
        archived += 1
    for col_name in (
        "House4 south services — source identified, placement CANDIDATE",
        "South gable — GP09 pipe",
    ):
        legacy_col = bpy.data.collections.get(col_name)
        if legacy_col is not None:
            for o in list(legacy_col.objects):
                if archive_object(o):
                    archived += 1

    # Trim overlapping river & gable faces of House4 facade — Stone base & White stone
    trimmed_sb = remove_faces_in_sdz_boxes(
        bpy.data.objects.get("House4 facade — Stone base"),
        [
            (-12.0, 118.0, -14.5, -12.60, -0.2, 1.0),  # river base
            (-12.0, -10.85, -13.0, -0.05, -0.2, 1.0),  # south gable base
            (116.05, 118.0, -13.0, -0.05, -0.2, 1.0),  # north gable base
        ],
    )
    trimmed_ws = remove_faces_in_sdz_boxes(
        bpy.data.objects.get("House4 facade — White stone"),
        [
            (-12.0, 118.0, -14.5, -12.55, -0.2, 4.0),  # old river ground piers
        ],
    )

    # Materials
    m_anthracite = make_mat("H4010A :: Anthracite Frieze", color=(0.032, 0.036, 0.044), roughness=0.42, metallic=0.25)
    m_plinth_dark = make_mat("H4010A :: Storefront Plinth", color=(0.028, 0.030, 0.034), roughness=0.62, metallic=0.10)
    m_frame_black = make_mat("H4010A :: Black Mullion", color=(0.015, 0.016, 0.020), roughness=0.35, metallic=0.50)
    m_glass = make_mat("H4010A :: Storefront Glass", color=(0.05, 0.08, 0.11), roughness=0.10, metallic=0.35, tex_bc=tex["glass_bc"], tex_n=tex["glass_n"], bump_strength=0.15)
    m_portal_white = make_mat("H4010A :: Warm White Portal", color=(0.76, 0.74, 0.69), roughness=0.76, metallic=0.0)
    m_steps_tile = make_mat("H4010A :: Portal Steps Tile", color=(0.50, 0.48, 0.43), roughness=0.74, metallic=0.0)
    m_bollard = make_mat("H4010A :: Concrete Bollard", color=(0.68, 0.68, 0.66), roughness=0.80, metallic=0.0)
    m_frieze_sign = make_mat("H4010A :: Frieze Interier Salon", color=(1, 1, 1), roughness=0.35, metallic=0.15, tex_bc=tex["frieze_salon"])
    m_baxter_panel = make_mat("H4010A :: Portal Baxter Brass", color=(1, 1, 1), roughness=0.32, metallic=0.65, tex_bc=tex["portal_baxter"])
    m_trio_panel = make_mat("H4010A :: Portal Trio Panel", color=(1, 1, 1), roughness=0.36, metallic=0.15, tex_bc=tex["portal_trio"])
    m_flex_panel = make_mat("H4010A :: Portal Flexform Panel", color=(1, 1, 1), roughness=0.36, metallic=0.15, tex_bc=tex["portal_flexform"])
    m_addr4 = make_mat("H4010A :: Address Plaque 4", color=(1, 1, 1), roughness=0.38, metallic=0.10, tex_bc=tex["address_4"])
    m_orange = make_mat("H4010A :: Peach Orange Brick", color=(0.78, 0.34, 0.12), roughness=0.82, metallic=0.0, tex_bc=tex["orange_bc"], tex_n=tex["orange_n"], bump_strength=0.50)
    m_concrete_cap = make_mat("H4010A :: Slope Concrete Cap", color=(0.35, 0.35, 0.34), roughness=0.84, metallic=0.0)
    m_red_door = make_mat("H4010A :: South Red Door", color=(0.28, 0.045, 0.035), roughness=0.55, metallic=0.25)
    m_gas_yellow = make_mat("H4010A :: Gas Pipe Yellow", color=(0.78, 0.50, 0.04), roughness=0.40, metallic=0.20)
    m_gas_black = make_mat("H4010A :: Gas Sleeve Black", color=(0.025, 0.025, 0.028), roughness=0.50, metallic=0.40)
    m_cable = make_mat("H4010A :: Light Vertical Cable", color=(0.72, 0.70, 0.65), roughness=0.65, metallic=0.0)
    m_ac_white = make_mat("H4010A :: AC Unit White", color=(0.74, 0.74, 0.72), roughness=0.50, metallic=0.15)
    m_win_white = make_mat("H4010A :: Window Frame White", color=(0.82, 0.82, 0.80), roughness=0.50, metallic=0.0)

    # --- Mesh 1A: H4010A :: River Storefront Base (capital collision volume + storefront) ---
    mats_r = [m_anthracite, m_plinth_dark, m_frame_black, m_glass, m_portal_white, m_steps_tile, m_bollard]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    S0, S1 = -10.94, 116.16
    D_WALL = -12.70
    D_STORE = -14.55  # +1.85m projection toward river
    D_PORTAL = -14.95

    # Solid core enclosure (back wall + ceiling + floor plinth + continuous flat dark-anthracite frieze canopy)
    add_box_sdz(bm, uv, S0, S1, D_STORE, D_WALL, 0.00, 0.22, mat_idx=1, uv_scale=2.0)  # dark base plinth
    add_box_sdz(bm, uv, S0 - 0.08, S1 + 0.08, D_STORE - 0.20, D_WALL + 0.02, 3.06, 3.80, mat_idx=0, uv_scale=2.0)  # frieze-canopy
    add_box_sdz(bm, uv, S0 - 0.12, S1 + 0.12, D_STORE - 0.24, D_WALL + 0.02, 3.80, 3.86, mat_idx=2, uv_scale=2.0)  # top drip edge
    # Storefront glazing shell recessed slightly behind mullions
    add_box_sdz(bm, uv, S0 + 0.04, S1 - 0.04, D_STORE + 0.06, D_WALL - 0.02, 0.22, 3.06, mat_idx=3, uv_scale=3.0)

    # 3 Projecting Warm-White Portals (S_center = 16.0 Baxter, 54.0 Trio, 92.0 Flexform mirrored)
    portals = [
        (16.0, "baxter", False),
        (54.0, "trio", False),
        (92.0, "flexform", True),
    ]
    portal_spans = []
    for sc, _tag, mirrored in portals:
        ps0, ps1 = sc - 3.40, sc + 3.40
        portal_spans.append((ps0, ps1))
        # Left & right wide warm-white piers + top lintel
        add_box_sdz(bm, uv, ps0, ps0 + 0.85, D_PORTAL, D_STORE + 0.08, 0.00, 3.06, mat_idx=4, uv_scale=2.0)
        add_box_sdz(bm, uv, ps1 - 0.85, ps1, D_PORTAL, D_STORE + 0.08, 0.00, 3.06, mat_idx=4, uv_scale=2.0)
        add_box_sdz(bm, uv, ps0, ps1, D_PORTAL, D_STORE + 0.08, 2.68, 3.06, mat_idx=4, uv_scale=2.0)
        # Black double-door frame inside portal (left for Baxter/Trio, right for mirrored Flexform)
        inner_l, inner_r = ps0 + 0.85, ps1 - 0.85  # width = 5.10m
        if not mirrored:
            door_s0, door_s1 = inner_l, inner_l + 1.55
            disp_s0, disp_s1 = inner_l + 2.85, inner_r
        else:
            disp_s0, disp_s1 = inner_l, inner_l + 2.25
            door_s0, door_s1 = inner_r - 1.55, inner_r
        # Door frame & center vertical stile
        for sx in (door_s0 + 0.04, 0.5 * (door_s0 + door_s1), door_s1 - 0.04):
            add_box_sdz(bm, uv, sx - 0.04, sx + 0.04, D_STORE - 0.04, D_STORE + 0.08, 0.22, 2.68, mat_idx=2)
        add_box_sdz(bm, uv, door_s0, door_s1, D_STORE - 0.04, D_STORE + 0.08, 2.58, 2.68, mat_idx=2)
        # Display side horizontal transom
        add_box_sdz(bm, uv, disp_s0, disp_s1, D_STORE - 0.02, D_STORE + 0.08, 0.22, 0.30, mat_idx=2)
        # Open 2-step tiled stoop in front of each portal
        add_box_sdz(bm, uv, ps0 + 0.30, ps1 - 0.30, D_PORTAL - 0.90, D_PORTAL + 0.05, 0.00, 0.28, mat_idx=5, uv_scale=1.5)
        add_box_sdz(bm, uv, ps0 + 0.30, ps1 - 0.30, D_PORTAL - 1.25, D_PORTAL - 0.88, 0.00, 0.14, mat_idx=5, uv_scale=1.5)
        # Downspouts flanking portal
        for sx in (ps0 - 0.08, ps1 + 0.08):
            add_cylinder_between(bm, uv, cf.sd_to_world(sx, D_STORE - 0.08, 0.05), cf.sd_to_world(sx, D_STORE - 0.08, 3.06), 0.045, segs=6, mat_idx=2)

    # Vertical black aluminum mullions across the 4 storefront sections
    sections = [
        (S0 + 0.06, portal_spans[0][0] - 0.06, 8),
        (portal_spans[0][1] + 0.06, portal_spans[1][0] - 0.06, 15),
        (portal_spans[1][1] + 0.06, portal_spans[2][0] - 0.06, 15),
        (portal_spans[2][1] + 0.06, S1 - 0.06, 8),
    ]
    for a, b, bays in sections:
        step = (b - a) / bays
        for i in range(bays + 1):
            sx = a + i * step
            add_box_sdz(bm, uv, sx - 0.035, sx + 0.035, D_STORE - 0.02, D_STORE + 0.08, 0.22, 3.06, mat_idx=2)
    # South & North return glazing mullions on storefront ends
    for s_end in (S0, S1):
        for dx in (-13.65, -14.50):
            add_box_sdz(bm, uv, s_end - 0.04, s_end + 0.04, dx - 0.04, dx + 0.04, 0.22, 3.06, mat_idx=2)

    # Concrete bollards along river sidewalk curb (D = -16.10, keeping D = -17.0.. -19.0 completely open!)
    for i in range(18):
        sb_pos = -6.0 + i * 7.0
        add_hemisphere_sdz(bm, uv, sb_pos, -16.05, 0.01, radius=0.22, height=0.25, segs=8, rings=2, mat_idx=6)

    _, t_river = finalize_bmesh_object("H4010A :: River Storefront Base", bm, mats_r, col)

    # --- Mesh 1B: H4010A :: Signs & Branded Portal Panels (closed 3D slabs, strict_uv_basis=True) ---
    mats_s = [m_anthracite, m_frieze_sign, m_baxter_panel, m_trio_panel, m_flex_panel, m_addr4]
    bm_s = bmesh.new()
    uv_s = bm_s.loops.layers.uv.new("UVMap")
    n_river = (-cf.AXIS_OUT).normalized()
    r_river = cf.right_for_outward_normal(n_river)

    # 2 symmetrical ИНТЕРЬЕРНЫЙ САЛОН frieze signs on sections 2 & 3
    for sc in (35.0, 73.0):
        cf.add_solid_panel_slab(
            bm_s, uv_s,
            cf.sd_to_world(sc, D_STORE - 0.23, 3.43),
            r_river, n_river,
            width=11.5, height=0.62, thickness=0.05,
            front_mat_idx=1, back_mat_idx=0, strict_uv_basis=True,
        )
    # 3 branded vertical portal panels (Baxter brass, Trio graphite, Flexform red badge)
    panel_specs = [
        (16.0 - 3.40 + 0.85 + 2.20, 2),  # Baxter center-left-right
        (54.0 - 3.40 + 0.85 + 2.20, 3),  # Trio
        (92.0 - 3.40 + 0.85 + 2.90, 4),  # Flexform (mirrored)
    ]
    for sc, mi in panel_specs:
        cf.add_solid_panel_slab(
            bm_s, uv_s,
            cf.sd_to_world(sc, D_STORE - 0.06, 1.45),
            r_river, n_river,
            width=1.24, height=2.44, thickness=0.05,
            front_mat_idx=mi, back_mat_idx=0, strict_uv_basis=True,
        )
    # 2 blue Moscow address plaques БЕРЕЖКОВСКАЯ 4 near south & north corners of frieze
    for sc in (-9.60, 114.80):
        cf.add_solid_panel_slab(
            bm_s, uv_s,
            cf.sd_to_world(sc, D_STORE - 0.23, 3.43),
            r_river, n_river,
            width=1.35, height=0.34, thickness=0.04,
            front_mat_idx=5, back_mat_idx=0, strict_uv_basis=True,
        )
    _, t_signs = finalize_bmesh_object("H4010A :: Sign Trio-Interior & Portals", bm_s, mats_s, col)

    # --- Mesh 1C: H4010A :: South Orange Slope & Plinth (capital collision volume on south gable) ---
    mats_so = [m_orange, m_concrete_cap, m_red_door, m_bollard]
    bm_so = bmesh.new()
    uv_so = bm_so.loops.layers.uv.new("UVMap")
    # Peach-orange plinth along full residential width of south gable (S=-10.94, D=[-12.70, -0.11])
    add_box_sdz(bm_so, uv_so, -11.01, -10.92, -12.70, -0.11, 0.00, 1.08, mat_idx=0, uv_scale=1.6)
    # Sloped orange basement ramp in western half of south gable:
    # West (courtyard) high end D=-1.75 (Z=2.02m) -> East low end D=-6.35 (Z=0.52m), protruding S=[-12.22, -10.94]
    add_wedge_sdz(bm_so, uv_so, -12.22, -10.94, -6.35, -1.75, 0.00, 0.52, 2.02, mat_side=0, mat_top=1, uv_scale=1.6)
    # Thin 8cm grey concrete sloped cap slab overhanging only the top slope (leaves full orange brick side wall visible!)
    add_sloped_cap_slab(bm_so, uv_so, -12.28, -10.94, -6.42, -1.68, 0.52, 2.02, thickness=0.08, mat_idx=1, uv_scale=1.5)
    # Dark-red metal basement door recessed on western (high) end of ramp (facing +D courtyard driveway)
    add_box_sdz(bm_so, uv_so, -12.06, -11.12, -1.75, -1.69, 0.04, 1.90, mat_idx=2, uv_scale=1.0)
    # 4 white concrete bollards along narrow south gable sidewalk (S = -13.45, keeping S=-15.5 walk point clear!)
    for d_pos in (-2.5, -5.8, -9.2, -12.4):
        add_hemisphere_sdz(bm_so, uv_so, -13.45, d_pos, 0.01, radius=0.22, height=0.25, segs=8, rings=2, mat_idx=3)
    _, t_slope = finalize_bmesh_object("H4010A :: South Orange Slope", bm_so, mats_so, col)

    # --- Mesh 1D: H4010A :: South Gable Gas Pipe, Cable, Windows & ACs (NO MeshCollider needed!) ---
    mats_sg = [m_gas_yellow, m_gas_black, m_cable, m_ac_white, m_win_white, m_glass, m_frame_black]
    bm_sg = bmesh.new()
    uv_sg = bm_sg.loops.layers.uv.new("UVMap")

    # Full closed MESH yellow gas pipe (replaces invisible CURVE GP09!)
    sp = -11.12
    # Black protective sleeve emerging from asphalt at D = -6.90
    add_cylinder_between(bm_sg, uv_sg, cf.sd_to_world(sp, -6.90, 0.00), cf.sd_to_world(sp, -6.90, 0.42), 0.055, segs=8, mat_idx=1)
    # Yellow pipe elbow & vertical riser with valve flange
    pipe_pts = [
        cf.sd_to_world(sp, -6.90, 0.40),
        cf.sd_to_world(sp, -7.32, 0.40),
        cf.sd_to_world(sp, -7.32, 2.88),
    ]
    for a, b in zip(pipe_pts, pipe_pts[1:]):
        add_cylinder_between(bm_sg, uv_sg, a, b, 0.038, segs=8, mat_idx=0)
    # Valve body on riser at Z = 1.25
    add_cylinder_between(bm_sg, uv_sg, cf.sd_to_world(sp, -7.32, 1.15), cf.sd_to_world(sp, -7.32, 1.38), 0.068, segs=8, mat_idx=1)
    # T-branch horizontal left run (to courtyard corner D = -0.04) & right run (under white balcony -> upturn over storefront canopy)
    add_cylinder_between(bm_sg, uv_sg, cf.sd_to_world(sp, -0.04, 2.88), cf.sd_to_world(sp, -10.75, 2.88), 0.038, segs=8, mat_idx=0)
    add_cylinder_between(bm_sg, uv_sg, cf.sd_to_world(sp, -10.75, 2.88), cf.sd_to_world(sp, -10.75, 3.65), 0.038, segs=8, mat_idx=0)
    add_cylinder_between(bm_sg, uv_sg, cf.sd_to_world(sp, -10.75, 3.65), cf.sd_to_world(sp, -12.85, 3.65), 0.038, segs=8, mat_idx=0)
    # Steel clamps into wall
    for (dc, zc) in ((-2.2, 2.88), (-5.3, 2.88), (-8.8, 2.88), (-7.32, 1.90)):
        add_box_sdz(bm_sg, uv_sg, -11.16, -10.94, dc - 0.04, dc + 0.04, zc - 0.04, zc + 0.04, mat_idx=1)

    # Vertical light cable from junction box (Z=1.08) up to roof parapet (Z=29.80) at D=-5.95
    add_box_sdz(bm_sg, uv_sg, -11.06, -10.94, -6.08, -5.82, 1.05, 1.35, mat_idx=2)
    add_cylinder_between(bm_sg, uv_sg, cf.sd_to_world(-11.00, -5.95, 1.35), cf.sd_to_world(-11.00, -5.95, 29.80), 0.015, segs=6, mat_idx=2)

    # 2 Lower windows (1st floor) with white frames & diagonal fan grilles (MESH, UV0)
    for d0, d1 in ((-4.22, -3.04), (-10.02, -8.84)):
        add_box_sdz(bm_sg, uv_sg, -11.04, -10.93, d0, d1, 1.12, 2.44, mat_idx=5)  # glass
        # perimeter white frame
        add_box_sdz(bm_sg, uv_sg, -11.10, -10.94, d0 - 0.04, d1 + 0.04, 1.08, 1.15, mat_idx=4)
        add_box_sdz(bm_sg, uv_sg, -11.10, -10.94, d0 - 0.04, d1 + 0.04, 2.41, 2.48, mat_idx=4)
        for dx in (d0, 0.5 * (d0 + d1), d1):
            add_box_sdz(bm_sg, uv_sg, -11.10, -10.94, dx - 0.03, dx + 0.03, 1.08, 2.48, mat_idx=4)
        # exterior diagonal/vertical security grille bars
        for i in range(5):
            gx = d0 + 0.12 + i * ((d1 - d0 - 0.24) / 4.0)
            add_cylinder_between(bm_sg, uv_sg, cf.sd_to_world(-11.13, gx, 1.12), cf.sd_to_world(-11.13, gx, 2.44), 0.010, segs=4, mat_idx=6)
        add_cylinder_between(bm_sg, uv_sg, cf.sd_to_world(-11.13, d0 + 0.06, 1.14), cf.sd_to_world(-11.13, d1 - 0.06, 2.42), 0.010, segs=4, mat_idx=6)
        add_cylinder_between(bm_sg, uv_sg, cf.sd_to_world(-11.13, d1 - 0.06, 1.14), cf.sd_to_world(-11.13, d0 + 0.06, 2.42), 0.010, segs=4, mat_idx=6)

    # 3 White external AC units (1 between windows, 2 side-by-side above right window under H4-006 balcony)
    for (d0, d1, z0, z1) in (
        (-5.65, -4.85, 1.95, 2.50),
        (-9.95, -9.15, 1.98, 2.58),
        (-8.95, -8.15, 1.98, 2.58),
    ):
        add_box_sdz(bm_sg, uv_sg, -11.34, -10.98, d0, d1, z0, z1, mat_idx=3)
        add_box_sdz(bm_sg, uv_sg, -11.35, -11.33, d0 + 0.08, d0 + 0.48, z0 + 0.08, z1 - 0.08, mat_idx=6)  # fan grille

    _, t_sg = finalize_bmesh_object("H4010A :: South Gable Gas & Windows", bm_sg, mats_sg, col)

    total_tris = t_river + t_signs + t_slope + t_sg
    assert total_tris <= 15000, f"H4010A exceeds 15000 tris budget: {total_tris}"
    print(f"H4010A_BUILD_PASS archived={archived} trimmed_sb={trimmed_sb} trimmed_ws={trimmed_ws} tris={total_tris}")
    return total_tris


# ---------------------------------------------------------------------------
# Block 2: ENV-003B (Building 2A Red-Brick Arched Facade + 8-Sided Rotunda)
# ---------------------------------------------------------------------------
def build_env003b(tex: dict):
    col = get_or_create_collection("ENV003B :: Building 2A & Rotunda")

    # 1. Archive 15.25m OSM ghost rotunda & flat OSM box Киевская
    archived_rot = archive_object(bpy.data.objects.get("Building way/553147929"))
    archived_2a = archive_object(bpy.data.objects.get("Киевская"))

    # 2. Surgically cut baked District * faces overlapping 2A and rotunda footprints (removes Z-fighting & 15.25m roof!)
    boxes_2a_rot = [
        (106.0, 146.5, 40.0, 58.5, -0.5, 18.0),  # 2A substation
        (91.5, 98.8, 37.0, 44.5, -0.5, 18.0),    # Rotunda
    ]
    district_trimmed = 0
    for dname in ("District White stone", "District Recess", "District Stone base", "District Roof"):
        district_trimmed += remove_faces_in_sdz_boxes(bpy.data.objects.get(dname), boxes_2a_rot)

    # Materials
    m_brick2a = make_mat("ENV003B :: 2A Red Brick", color=(0.56, 0.16, 0.10), roughness=0.82, metallic=0.0, tex_bc=tex["brick2a_bc"], tex_n=tex["brick2a_n"], bump_strength=0.65)
    m_stucco = make_mat("ENV003B :: 2A White Stucco", color=(0.82, 0.80, 0.75), roughness=0.76, metallic=0.0, tex_bc=tex["stucco_bc"], tex_n=tex["stucco_n"], bump_strength=0.35)
    m_plinth = make_mat("ENV003B :: 2A Plinth Grey", color=(0.24, 0.24, 0.25), roughness=0.84, metallic=0.0)
    m_roof = make_mat("ENV003B :: Standing Seam Roof", color=(0.26, 0.28, 0.31), roughness=0.48, metallic=0.42, tex_bc=tex["roof_bc"], tex_n=tex["roof_n"], bump_strength=0.55)
    m_glass_dark = make_mat("ENV003B :: Arched Window Glass", color=(0.04, 0.05, 0.07), roughness=0.14, metallic=0.30, tex_bc=tex["glass_bc"])
    m_frame_dark = make_mat("ENV003B :: Window Mullion Dark", color=(0.05, 0.04, 0.035), roughness=0.45, metallic=0.25)
    m_retaining = make_mat("ENV003B :: Concrete Retaining Wall", color=(0.56, 0.56, 0.54), roughness=0.84, metallic=0.0)
    m_fence_blk = make_mat("ENV003B :: 2A Black Fence", color=(0.025, 0.028, 0.032), roughness=0.45, metallic=0.55)

    # --- Mesh 2A: ENV003B :: Building 2A Shell (capital collision volume) ---
    mats_2a = [m_brick2a, m_plinth, m_stucco, m_roof, m_retaining]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # Main eastern arched hall: S=[108.01, 144.46], D=[40.78, 49.60]
    add_box_sdz(bm, uv, 108.01, 144.46, 40.78, 49.60, 0.00, 1.00, mat_idx=1, uv_scale=2.5)
    add_box_sdz(bm, uv, 108.01, 144.46, 40.78, 49.60, 1.00, 9.50, mat_idx=0, uv_scale=2.4)
    # White horizontal band (Z=7.95), profiled cornice (Z=8.25..9.05) & parapet cap
    add_box_sdz(bm, uv, 107.88, 144.58, 40.66, 49.70, 7.88, 8.04, mat_idx=2, uv_scale=2.0)
    add_box_sdz(bm, uv, 107.55, 144.90, 40.32, 49.85, 8.30, 8.95, mat_idx=2, uv_scale=2.0)
    add_box_sdz(bm, uv, 107.90, 144.56, 40.68, 49.68, 9.44, 9.56, mat_idx=2, uv_scale=2.0)
    # Hipped grey metal roof above main volume (Z=9.50 -> ridge Z=10.85)
    p_bot = [
        cf.sd_to_world(107.90, 40.68, 9.50),
        cf.sd_to_world(144.56, 40.68, 9.50),
        cf.sd_to_world(144.56, 49.68, 9.50),
        cf.sd_to_world(107.90, 49.68, 9.50),
    ]
    p_top = [
        cf.sd_to_world(112.50, 45.18, 10.85),
        cf.sd_to_world(139.96, 45.18, 10.85),
    ]
    vb = [bm.verts.new(p) for p in p_bot]
    vt = [bm.verts.new(p) for p in p_top]
    roof_faces = [
        [vb[0], vb[1], vt[1], vt[0]],
        [vb[2], vb[3], vt[0], vt[1]],
        [vb[3], vb[0], vt[0]],
        [vb[1], vb[2], vt[1]],
    ]
    for rf in roof_faces:
        f = bm.faces.new(rf)
        f.material_index = 3
        for idx_l, lp in enumerate(f.loops):
            lp[uv].uv = [(0, 0), (4, 0), (3, 2), (1, 2)][idx_l % 4]

    # Western stepped volume: S=[106.82, 145.51], D=[49.60, 57.73], Z=[0, 11.40]
    add_box_sdz(bm, uv, 106.82, 145.51, 49.60, 57.73, 0.00, 1.00, mat_idx=1, uv_scale=2.5)
    add_box_sdz(bm, uv, 106.82, 145.51, 49.60, 57.73, 1.00, 11.20, mat_idx=0, uv_scale=2.4)
    add_box_sdz(bm, uv, 106.55, 145.78, 49.50, 57.95, 8.35, 8.95, mat_idx=2, uv_scale=2.0)
    add_box_sdz(bm, uv, 106.65, 145.68, 49.55, 57.90, 11.15, 11.40, mat_idx=3, uv_scale=3.0)

    # Front light-grey concrete retaining wall along east facade (D=38.2, S=[111.5, 136.5], Z=[0, 1.55])
    add_box_sdz(bm, uv, 111.50, 136.50, 38.05, 38.35, 0.00, 1.55, mat_idx=4, uv_scale=2.0)
    add_box_sdz(bm, uv, 111.45, 136.55, 38.00, 38.40, 1.55, 1.63, mat_idx=2, uv_scale=2.0)

    _, t_2a_shell = finalize_bmesh_object("ENV003B :: Building 2A Shell", bm, mats_2a, col)

    # --- Mesh 2B: ENV003B :: Building 2A Arches, Medallions & Roof Rail (NO MeshCollider!) ---
    mats_2d = [m_stucco, m_glass_dark, m_frame_dark, m_fence_blk]
    bm_d = bmesh.new()
    uv_d = bm_d.loops.layers.uv.new("UVMap")

    # 5 Semicircular Arched Windows + Gibbs Rusticated White Surrounds + 5 Blind Medallions on East Facade (D = 40.78)
    arch_centers_s = [114.6, 120.4, 126.2, 132.0, 137.8]
    n_east_2a = (-cf.AXIS_OUT).normalized()
    for sc in arch_centers_s:
        # Glazing & dark gridded mullions (rectangular lower + arched upper approximation)
        add_box_sdz(bm_d, uv_d, sc - 0.96, sc + 0.96, 40.70, 40.80, 1.08, 4.12, mat_idx=1)
        # Semicircular arch glass fan (8 segments)
        arch_r = 0.96
        z_spring = 4.12
        for k in range(8):
            a0 = math.pi * (k / 8.0)
            a1 = math.pi * ((k + 1) / 8.0)
            s_a0, z_a0 = sc + arch_r * math.cos(a0), z_spring + arch_r * math.sin(a0)
            s_a1, z_a1 = sc + arch_r * math.cos(a1), z_spring + arch_r * math.sin(a1)
            # glass wedge
            vg = [
                bm_d.verts.new(cf.sd_to_world(sc, 40.72, z_spring)),
                bm_d.verts.new(cf.sd_to_world(s_a0, 40.72, z_a0)),
                bm_d.verts.new(cf.sd_to_world(s_a1, 40.72, z_a1)),
            ]
            fg = bm_d.faces.new(vg)
            fg.material_index = 1
            for lp in fg.loops:
                lp[uv_d].uv = (0.5, 0.5)
            # white radial voussoir block around arch (outer radius arch_r + 0.38)
            r_out = arch_r + (0.44 if k % 2 == 0 else 0.34)
            s_o0, z_o0 = sc + r_out * math.cos(a0), z_spring + r_out * math.sin(a0)
            s_o1, z_o1 = sc + r_out * math.cos(a1), z_spring + r_out * math.sin(a1)
            # front + outer rim of voussoir
            p_in0_f = cf.sd_to_world(s_a0, 40.64, z_a0)
            p_in1_f = cf.sd_to_world(s_a1, 40.64, z_a1)
            p_ou1_f = cf.sd_to_world(s_o1, 40.64, z_o1)
            p_ou0_f = cf.sd_to_world(s_o0, 40.64, z_o0)
            p_ou1_b = cf.sd_to_world(s_o1, 40.80, z_o1)
            p_ou0_b = cf.sd_to_world(s_o0, 40.80, z_o0)
            vv = [bm_d.verts.new(p) for p in (p_in0_f, p_in1_f, p_ou1_f, p_ou0_f, p_ou1_b, p_ou0_b)]
            f_fr = bm_d.faces.new([vv[0], vv[1], vv[2], vv[3]])
            f_fr.material_index = 0
            for lp, c in zip(f_fr.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
                lp[uv_d].uv = c
            f_rm = bm_d.faces.new([vv[3], vv[2], vv[4], vv[5]])
            f_rm.material_index = 0
            for lp, c in zip(f_rm.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
                lp[uv_d].uv = c

        # Dark gridded mullions inside window
        for ms in (sc - 0.34, sc + 0.34):
            add_box_sdz(bm_d, uv_d, ms - 0.03, ms + 0.03, 40.68, 40.74, 1.08, 4.95, mat_idx=2)
        for mz in (1.75, 2.50, 3.30, 4.12):
            add_box_sdz(bm_d, uv_d, sc - 0.96, sc + 0.96, 40.68, 40.74, mz - 0.03, mz + 0.03, mat_idx=2)

        # Gibbs rusticated alternating white blocks along left & right vertical jambs
        for side in (-1.0, 1.0):
            for bi in range(6):
                zb0 = 1.05 + bi * 0.51
                zb1 = zb0 + 0.45
                bw = 0.46 if (bi % 2 == 0) else 0.30
                x0 = sc + side * 0.96
                x1 = x0 + side * bw
                add_box_sdz(bm_d, uv_d, x0, x1, 40.65, 40.80, zb0, zb1, mat_idx=0)
        # Window sill
        add_box_sdz(bm_d, uv_d, sc - 1.38, sc + 1.38, 40.58, 40.80, 0.98, 1.10, mat_idx=0)

        # Blind white circular medallion strictly centered above each arch (Z=6.80, outer R=0.72, inner R=0.52)
        add_ring_disc_sdz(
            bm_d, uv_d, sc, 40.78, 6.80,
            cf.AXIS_ALONG, cf.UP, n_east_2a,
            r_outer=0.72, r_inner=0.52, depth=0.10, segs=14,
            mat_ring=0, mat_fill=0,
        )

    # South Gable of 2A (S = 108.01): 2 lower rectangular windows + 2 glazed round portholes (gallery14.webp / 6475695.jpg)
    n_south_2a = (-cf.AXIS_ALONG).normalized()
    for dc in (43.30, 47.20):
        # Lower tall rectangular window with white surround & keystone
        add_box_sdz(bm_d, uv_d, 107.94, 108.03, dc - 0.58, dc + 0.58, 1.40, 4.05, mat_idx=1)
        add_box_sdz(bm_d, uv_d, 107.88, 108.03, dc - 0.78, dc + 0.78, 1.32, 1.44, mat_idx=0)
        add_box_sdz(bm_d, uv_d, 107.88, 108.03, dc - 0.78, dc + 0.78, 4.02, 4.22, mat_idx=0)
        add_box_sdz(bm_d, uv_d, 107.88, 108.03, dc - 0.78, dc - 0.56, 1.40, 4.05, mat_idx=0)
        add_box_sdz(bm_d, uv_d, 107.88, 108.03, dc + 0.56, dc + 0.78, 1.40, 4.05, mat_idx=0)
        # Upper glazed round porthole window (Ø 1.35m, Z=6.75)
        add_ring_disc_sdz(
            bm_d, uv_d, 108.01, dc, 6.75,
            cf.AXIS_OUT, cf.UP, n_south_2a,
            r_outer=0.68, r_inner=0.48, depth=0.11, segs=14,
            mat_ring=0, mat_fill=1,
        )
    # Western stepped volume south gable: 3 vertical narrow windows (D = 53.6)
    for zw0, zw1 in ((1.5, 3.8), (4.8, 7.1), (9.2, 10.4)):
        add_box_sdz(bm_d, uv_d, 106.74, 106.84, 53.1, 54.1, zw0, zw1, mat_idx=1)
        add_box_sdz(bm_d, uv_d, 106.70, 106.84, 52.98, 54.22, zw0 - 0.10, zw0 + 0.02, mat_idx=0)

    # Perimeter roof safety railing on main 2A parapet (Z=9.56..10.22)
    add_box_sdz(bm_d, uv_d, 108.05, 144.40, 40.76, 40.82, 10.16, 10.22, mat_idx=3)
    add_box_sdz(bm_d, uv_d, 108.05, 108.11, 40.76, 49.55, 10.16, 10.22, mat_idx=3)
    for i in range(13):
        sp_r = 108.1 + i * 3.02
        add_box_sdz(bm_d, uv_d, sp_r - 0.02, sp_r + 0.02, 40.76, 40.82, 9.54, 10.22, mat_idx=3)

    _, t_2a_det = finalize_bmesh_object("ENV003B :: Building 2A Arches & Trim", bm_d, mats_2d, col)

    # --- Mesh 2C: ENV003B :: Rotunda Shell (8-sided pavilion, R=2.95m, Z=0..5.45m, exact OSM center!) ---
    mats_rot = [m_plinth, m_stucco, m_glass_dark, m_roof, m_fence_blk]
    bm_r = bmesh.new()
    uv_r = bm_r.loops.layers.uv.new("UVMap")

    rc_s, rc_d = 95.144, 40.725
    R_ROT = 2.95
    N_SIDES = 8
    rot_center = cf.sd_to_world(rc_s, rc_d, 0.0)

    def add_oct_prism(z0, z1, r_bot, r_top, mat_side, mat_top=None):
        vb_o, vt_o = [], []
        for i in range(N_SIDES):
            ang = 2.0 * math.pi * (i + 0.5) / N_SIDES
            dv = cf.AXIS_ALONG * math.cos(ang) + cf.AXIS_OUT * math.sin(ang)
            vb_o.append(bm_r.verts.new(rot_center + dv * r_bot + cf.UP * z0))
            vt_o.append(bm_r.verts.new(rot_center + dv * r_top + cf.UP * z1))
        for i in range(N_SIDES):
            j = (i + 1) % N_SIDES
            f = bm_r.faces.new([vb_o[i], vb_o[j], vt_o[j], vt_o[i]])
            f.material_index = mat_side
            for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, (z1 - z0) / 2.0), (0, (z1 - z0) / 2.0)]):
                lp[uv_r].uv = c
        if mat_top is not None:
            ft = bm_r.faces.new(vt_o)
            ft.material_index = mat_top
            for lp in ft.loops:
                lp[uv_r].uv = (0.5, 0.5)

    # Plinth (0..0.90), recessed louvered drum (0.90..4.10), frieze (4.10..4.85)
    add_oct_prism(0.00, 0.90, R_ROT + 0.08, R_ROT + 0.08, mat_side=0, mat_top=1)
    add_oct_prism(0.90, 4.10, R_ROT - 0.12, R_ROT - 0.12, mat_side=2, mat_top=None)
    add_oct_prism(4.10, 4.85, R_ROT + 0.06, R_ROT + 0.10, mat_side=1, mat_top=1)

    # 8 Corner white pilasters (Z=0.90..4.10) + vertical center mullion on each louvered face
    for i in range(N_SIDES):
        ang = 2.0 * math.pi * (i + 0.5) / N_SIDES
        dv = cf.AXIS_ALONG * math.cos(ang) + cf.AXIS_OUT * math.sin(ang)
        p_c = rot_center + dv * (R_ROT - 0.02)
        ps, pd, _ = cf.world_to_sdz(p_c)
        add_box_sdz(bm_r, uv_r, ps - 0.22, ps + 0.22, pd - 0.22, pd + 0.22, 0.90, 4.10, mat_idx=1)

    # Low-pitch 8-sided grey metal roof (Z=4.85 -> apex Z=5.45, overhang R + 0.28)
    v_eave = []
    for i in range(N_SIDES):
        ang = 2.0 * math.pi * (i + 0.5) / N_SIDES
        dv = cf.AXIS_ALONG * math.cos(ang) + cf.AXIS_OUT * math.sin(ang)
        v_eave.append(bm_r.verts.new(rot_center + dv * (R_ROT + 0.28) + cf.UP * 4.85))
    v_apex = bm_r.verts.new(rot_center + cf.UP * 5.45)
    for i in range(N_SIDES):
        j = (i + 1) % N_SIDES
        fr = bm_r.faces.new([v_eave[i], v_eave[j], v_apex])
        fr.material_index = 3
        for lp, c in zip(fr.loops, [(0, 0), (2, 0), (1, 2)]):
            lp[uv_r].uv = c

    # Black perimeter fence segment of 2A separating rotunda from driveway (D=36.9, S=[90.5, 108.0], Z=[0, 2.05])
    add_box_sdz(bm_r, uv_r, 90.5, 108.0, 36.85, 36.93, 0.00, 0.14, mat_idx=0)
    add_box_sdz(bm_r, uv_r, 90.5, 108.0, 36.87, 36.91, 1.98, 2.04, mat_idx=4)
    add_box_sdz(bm_r, uv_r, 90.5, 108.0, 36.87, 36.91, 0.24, 0.30, mat_idx=4)
    for i in range(36):
        sf = 90.6 + i * 0.49
        w_bar = 0.035 if (i % 6 == 0) else 0.014
        add_box_sdz(bm_r, uv_r, sf - w_bar, sf + w_bar, 36.87, 36.91, 0.14, 2.04, mat_idx=4)

    _, t_rot = finalize_bmesh_object("ENV003B :: Rotunda Shell", bm_r, mats_rot, col)

    total_tris = t_2a_shell + t_2a_det + t_rot
    assert total_tris <= 15000, f"ENV003B exceeds 15000 tris budget: {total_tris}"
    print(f"ENV003B_BUILD_PASS archived_rot={archived_rot} archived_2a={archived_2a} district_trimmed={district_trimmed} tris={total_tris}")
    return total_tris


# ---------------------------------------------------------------------------
# Block 3: H4-010B (North Gable + Surgical Stone Base Cutout on 5 Entrances)
# ---------------------------------------------------------------------------
def build_h4010b(tex: dict):
    col = get_or_create_collection("H4010B :: North Gable & Doorway Cutouts")

    # 1. Surgical cutout of uncut House4 facade — Stone base across all 5 cloned entrances
    cut_report = cut_stone_base_all_courtyard_doorways()

    # 2. Archive old displaced House4 facade — Ochre brick box
    archived_ochre = archive_object(bpy.data.objects.get("House4 facade — Ochre brick"))

    # Materials
    m_orange = bpy.data.materials.get("H4010A :: Peach Orange Brick") or make_mat("H4010B :: North Orange Brick", color=(0.78, 0.34, 0.12), roughness=0.82, tex_bc=tex["orange_bc"], tex_n=tex["orange_n"])
    m_cap_grey = make_mat("H4010B :: North Ramp Metal Roof", color=(0.54, 0.55, 0.56), roughness=0.58, metallic=0.25)
    m_balc_brown = make_mat("H4010B :: North Balcony Brown", color=(0.11, 0.07, 0.05), roughness=0.58, metallic=0.15)
    m_glass = bpy.data.materials.get("H4010A :: Storefront Glass") or make_mat("H4010B :: Dark Balcony Glass", color=(0.05, 0.07, 0.10), roughness=0.12, metallic=0.30)
    m_ac_white = bpy.data.materials.get("H4010A :: AC Unit White") or make_mat("H4010B :: AC Unit White", color=(0.74, 0.74, 0.72), roughness=0.50, metallic=0.15)
    m_frame_dark = make_mat("H4010B :: North Dark Trim", color=(0.03, 0.03, 0.035), roughness=0.42, metallic=0.35)
    m_curb = make_mat("H4010B :: Sidewalk Curb Grey", color=(0.48, 0.48, 0.46), roughness=0.82, metallic=0.0)

    # --- Mesh 3A: H4010B :: North Gable Basement & Plinth (capital collision volume) ---
    mats_nb = [m_orange, m_cap_grey, m_curb]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    SN = 116.16
    # Peach-orange plinth from storefront return (D=-9.20) to NW courtyard corner (D=-0.11), Z=[0, 1.35]
    add_box_sdz(bm, uv, SN - 0.02, SN + 0.07, -9.20, -0.11, 0.00, 1.35, mat_idx=0, uv_scale=1.6)
    # Sloped orange basement ramp at NW (courtyard) corner: D=[-4.50, -0.11], S=[116.16, 117.55], Z=0.55 (east) -> 2.22 (west NW corner)
    add_wedge_sdz(bm, uv, SN, SN + 1.38, -4.50, -0.11, 0.00, 0.55, 2.22, mat_side=0, mat_top=1, uv_scale=1.6)
    add_sloped_cap_slab(bm, uv, SN, SN + 1.45, -4.58, -0.05, 0.55, 2.22, thickness=0.08, mat_idx=1, uv_scale=1.5)
    # Clean concrete sidewalk curb apron along north gable linking river sidewalk to courtyard
    add_box_sdz(bm, uv, SN + 1.44, SN + 2.40, -14.60, -0.10, 0.00, 0.08, mat_idx=2, uv_scale=2.0)

    _, t_nb = finalize_bmesh_object("H4010B :: North Gable Basement", bm, mats_nb, col)

    # --- Mesh 3B: H4010B :: North Gable Balcony, ACs & Storefront Return (NO MeshCollider!) ---
    mats_nd = [m_balc_brown, m_glass, m_ac_white, m_frame_dark]
    bm_d = bmesh.new()
    uv_d = bm_d.loops.layers.uv.new("UVMap")

    # Dark 2nd-floor enclosed balcony on LEFT (central-river) axis D=[-9.00, -6.00], S=[116.16, 117.12], Z=[3.80, 6.45]
    add_box_sdz(bm_d, uv_d, SN, SN + 0.96, -9.00, -6.00, 3.74, 3.88, mat_idx=3)  # bottom slab
    add_box_sdz(bm_d, uv_d, SN, SN + 0.96, -9.00, -6.00, 3.88, 4.85, mat_idx=0)  # dark brown parapet
    add_box_sdz(bm_d, uv_d, SN + 0.04, SN + 0.92, -8.94, -6.06, 4.85, 6.38, mat_idx=1)  # 4-bay dark glazing
    add_box_sdz(bm_d, uv_d, SN, SN + 1.02, -9.06, -5.94, 6.38, 6.48, mat_idx=0)  # top canopy
    for dm in (-8.96, -8.22, -7.50, -6.78, -6.04):
        add_box_sdz(bm_d, uv_d, SN + 0.90, SN + 0.97, dm - 0.03, dm + 0.03, 4.85, 6.38, mat_idx=0)

    # 3 White external AC units in horizontal row below left balcony (Z = 2.95..3.48) + 1 AC right of right 1st-floor window
    for (d0, d1, z0, z1) in (
        (-8.85, -8.05, 2.92, 3.46),
        (-7.85, -7.05, 2.92, 3.46),
        (-6.85, -6.05, 2.92, 3.46),
        (-1.65, -0.85, 2.92, 3.46),
    ):
        add_box_sdz(bm_d, uv_d, SN + 0.04, SN + 0.40, d0, d1, z0, z1, mat_idx=2)
        add_box_sdz(bm_d, uv_d, SN + 0.39, SN + 0.42, d0 + 0.08, d0 + 0.48, z0 + 0.08, z1 - 0.08, mat_idx=3)

    # NE Storefront return extending around corner onto north gable (D=[-14.55, -9.20], S=[116.16, 116.50])
    add_box_sdz(bm_d, uv_d, SN, SN + 0.32, -14.55, -9.20, 0.00, 0.22, mat_idx=3)
    add_box_sdz(bm_d, uv_d, SN, SN + 0.28, -14.50, -9.24, 0.22, 3.06, mat_idx=1)
    add_box_sdz(bm_d, uv_d, SN, SN + 0.45, -14.75, -9.16, 3.06, 3.80, mat_idx=3)

    _, t_nd = finalize_bmesh_object("H4010B :: North Gable Balcony & ACs", bm_d, mats_nd, col)

    total_tris = t_nb + t_nd
    assert total_tris <= 15000, f"H4010B exceeds 15000 tris budget: {total_tris}"
    print(f"H4010B_BUILD_PASS archived_ochre={archived_ochre} stone_base_cuts={cut_report} tris={total_tris}")
    return total_tris


def main():
    os.makedirs(os.path.dirname(BACKUP_PATH), exist_ok=True)
    shutil.copy2(BLEND_PATH, BACKUP_PATH)
    print(f"BACKUP_CREATED {BACKUP_PATH}")

    tex = generate_sprint13_textures()
    t1 = build_h4010a(tex)
    t2 = build_env003b(tex)
    t3 = build_h4010b(tex)

    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"SPRINT13_BLENDER_ALL_PASS H4010A={t1} ENV003B={t2} H4010B={t3} saved={BLEND_PATH}")


if __name__ == "__main__":
    main()
