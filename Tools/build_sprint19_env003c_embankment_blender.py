"""Sprint 19 (S19-02 ENV-003C): Asymmetric Moskva River embankments (Berezhkovskaya solid granite
parapet & clean 2025 promenade + bridge stairs vs two-tier Savvinskaya quay with cast-iron oval
railings, sloped revetment, lower promenade, stairs & chains), inverted District Water / Europe
Square fountain normal fix, new Moskva River water surface at Z = -3.80m (from REF-068 library.json),
and Season_Winter_Snow parapet caps & river ice rim.

Strictly NO 'Retaining' in mesh names (avoids Umbra OccluderStatic false occlusion!).
Budget <= 12 000 tris, 100% UV0, assert normal.z > 0.99 on all water/promenade/fountain faces.

Run headless:
  blender --factory-startup --python-exit-code 1 -b ArtSource/Blender/District/DorogomilovoUnified.blend \
    --python Tools/build_sprint19_env003c_embankment_blender.py
"""
import json
import math
import os
import shutil
import struct
import sys
import zlib
import bpy
import bmesh
from mathutils import Vector

REPO = r"C:\Users\U_M16X2\Documents\Game\DorogomilovoUnity"
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from Tools import courtyard_frame as cf

TEX_DIR = os.path.join(REPO, "ArtSource", "Blender", "District", "CourtyardMaps")
UNITY_TEX_DIR = os.path.join(REPO, "Assets", "Game", "Art", "Reconstruction", "CourtyardMaps")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(UNITY_TEX_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Load REF-068 SI metrics from References/Dimensions/library.json
# ---------------------------------------------------------------------------
def load_ref068_metrics() -> dict:
    lib_path = os.path.join(REPO, "References", "Dimensions", "library.json")
    data = json.loads(open(lib_path, encoding="utf-8").read())
    by_key = {r["key"]: float(r["value"]) for r in data["records"]}
    return {
        "z_water": -by_key.get("embankment.moskva_river.summer_water_drop_below_sidewalk", 3.80),
        "parapet_h": by_key.get("embankment.berezhkovskaya.parapet_height", 0.95),
        "parapet_t": by_key.get("embankment.berezhkovskaya.parapet_thickness", 0.48),
        "wall_batter": by_key.get("embankment.berezhkovskaya.wall_batter_run", 0.45),
        "savv_z_lower": -by_key.get("embankment.savvinskaya.lower_tier_drop_below_upper", 2.85),
        "savv_revet_run": by_key.get("embankment.savvinskaya.revetment_horizontal_run", 2.10),
        "savv_lower_w": by_key.get("embankment.savvinskaya.lower_promenade_width", 3.20),
        "savv_rail_h": by_key.get("embankment.savvinskaya.upper_balustrade_height", 1.08),
    }


# ---------------------------------------------------------------------------
# Pure-Python PNG generators (Granite Ashlar, River Normal, Savvinskaya Oval Railing RGBA)
# ---------------------------------------------------------------------------
def _write_png(path: str, w: int, h: int, pixels: bytearray, channels: int = 3) -> None:
    raw = bytearray()
    stride = w * channels
    for y in range(h):
        raw.append(0)
        raw.extend(pixels[y * stride : (y + 1) * stride])

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ctype = 2 if channels == 3 else 6
    ihdr = struct.pack(">IIBBBBB", w, h, 8, ctype, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def _clamp_u8(v: float) -> int:
    return 0 if v < 0 else (255 if v > 255 else int(v))


def _hash2(x: int, y: int) -> float:
    n = (x * 374761393 + y * 668265263) ^ (x * 1274126177)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFFFF) / float(0xFFFFFF)


def generate_env003c_textures() -> dict:
    out = {}

    # 1. Moscow Granite Ashlar (BaseColor + Normal, 512x512)
    w, h = 512, 512
    bc = bytearray(w * h * 3)
    nm = bytearray(w * h * 3)
    rows, cols = 8, 4
    rh, cw = h // rows, w // cols
    hmap = [0.0] * (w * h)
    for y in range(h):
        r = y // rh
        ly = y % rh
        shift = (cw // 2) if (r % 2 == 1) else 0
        for x in range(w):
            sx = (x + shift) % w
            c = sx // cw
            lx = sx % cw
            seam = (ly < 3) or (lx < 3)
            bevel = (ly < 6) or (ly > rh - 4) or (lx < 6) or (lx > cw - 4)
            idx = (y * w + x) * 3
            if seam:
                bc[idx] = 74
                bc[idx + 1] = 73
                bc[idx + 2] = 75
                hmap[y * w + x] = 0.08
            else:
                blk = (_hash2(c * 19 + r * 37, r * 11 + 5) - 0.5) * 20.0
                speck = (_hash2(x, y) - 0.5) * 22.0
                # Grey-pink Moscow dressed granite
                warm = 4.0 if ((c + r) % 3 == 0) else 0.0
                base = 128.0 + blk + speck
                bc[idx] = _clamp_u8(base + warm)
                bc[idx + 1] = _clamp_u8(base - 1.0)
                bc[idx + 2] = _clamp_u8(base + 1.0 - warm * 0.4)
                hmap[y * w + x] = (0.62 if bevel else 0.85) + speck * 0.005

    for y in range(h):
        ym, yp = (y - 1) % h, (y + 1) % h
        for x in range(w):
            xm, xp = (x - 1) % w, (x + 1) % w
            dx = (hmap[y * w + xp] - hmap[y * w + xm]) * 3.2
            dy = (hmap[yp * w + x] - hmap[ym * w + x]) * 3.2
            inv = 1.0 / math.sqrt(dx * dx + dy * dy + 1.0)
            idx = (y * w + x) * 3
            nm[idx] = _clamp_u8((-dx * inv * 0.5 + 0.5) * 255)
            nm[idx + 1] = _clamp_u8((-dy * inv * 0.5 + 0.5) * 255)
            nm[idx + 2] = _clamp_u8((inv * 0.5 + 0.5) * 255)

    p_gr_bc = os.path.join(TEX_DIR, "ENV003C_Granite_Ashlar_BaseColor.png")
    p_gr_n = os.path.join(TEX_DIR, "ENV003C_Granite_Ashlar_Normal.png")
    _write_png(p_gr_bc, w, h, bc, 3)
    _write_png(p_gr_n, w, h, nm, 3)
    out["granite_bc"] = p_gr_bc
    out["granite_n"] = p_gr_n

    # 2. Seamless River Water Ripple Normal Map (512x512)
    rw, rh2 = 512, 512
    wnm = bytearray(rw * rh2 * 3)
    wh = [0.0] * (rw * rh2)
    tau = 2.0 * math.pi
    for y in range(rh2):
        ny = y / float(rh2)
        for x in range(rw):
            nx = x / float(rw)
            v = (
                0.35 * math.sin(tau * (nx * 4.0 + ny * 2.0))
                + 0.25 * math.sin(tau * (nx * 7.0 - ny * 5.0 + 0.3))
                + 0.20 * math.sin(tau * (nx * 13.0 + ny * 9.0 + 0.7))
                + 0.12 * math.cos(tau * (nx * 19.0 - ny * 15.0 + 0.15))
                + 0.08 * math.sin(tau * (nx * 29.0 + ny * 23.0))
            )
            wh[y * rw + x] = v
    for y in range(rh2):
        ym, yp = (y - 1) % rh2, (y + 1) % rh2
        for x in range(rw):
            xm, xp = (x - 1) % rw, (x + 1) % rw
            dx = (wh[y * rw + xp] - wh[y * rw + xm]) * 2.8
            dy = (wh[yp * rw + x] - wh[ym * rw + x]) * 2.8
            inv = 1.0 / math.sqrt(dx * dx + dy * dy + 1.0)
            idx = (y * rw + x) * 3
            wnm[idx] = _clamp_u8((-dx * inv * 0.5 + 0.5) * 255)
            wnm[idx + 1] = _clamp_u8((-dy * inv * 0.5 + 0.5) * 255)
            wnm[idx + 2] = _clamp_u8((inv * 0.5 + 0.5) * 255)

    p_wn = os.path.join(TEX_DIR, "ENV003C_RiverWater_Normal.png")
    _write_png(p_wn, rw, rh2, wnm, 3)
    out["water_n"] = p_wn

    # 3. Savvinskaya Cast-Iron Oval-Ring Railing Alpha (256x128 RGBA)
    aw, ah = 256, 128
    ra = bytearray(aw * ah * 4)
    for y in range(ah):
        ny = y / float(ah)
        for x in range(aw):
            nx = (x % 64) / 64.0  # 4 bold ovals per tile
            solid = False
            # Top & bottom horizontal bars
            if ny < 0.12 or ny > 0.88:
                solid = True
            # Vertical posts between ovals
            if nx < 0.08 or nx > 0.92:
                solid = True
            # Bold oval ring centered at (0.5, 0.5)
            ox = (nx - 0.5) / 0.36
            oy = (ny - 0.5) / 0.34
            rad = math.sqrt(ox * ox + oy * oy)
            if 0.68 <= rad <= 1.02:
                solid = True
            # Small central rosette bar
            if abs(ny - 0.5) < 0.05 and abs(nx - 0.5) < 0.28:
                solid = True
            idx = (y * aw + x) * 4
            ra[idx] = 28
            ra[idx + 1] = 30
            ra[idx + 2] = 34
            ra[idx + 3] = 255 if solid else 0

    p_rail = os.path.join(TEX_DIR, "ENV003C_Savvinskaya_Railing_Alpha.png")
    _write_png(p_rail, aw, ah, ra, 4)
    out["rail_alpha"] = p_rail

    # Sync textures directly to Unity CourtyardMaps folder
    for path in out.values():
        shutil.copy2(path, os.path.join(UNITY_TEX_DIR, os.path.basename(path)))

    return out


# ---------------------------------------------------------------------------
# Shoreline Polylines (exact OSM relation/222973 in courtyard_frame.py S, D)
# ---------------------------------------------------------------------------
WEST_BANK_PTS = [
    (-360.00, -74.50),
    (-55.80, -74.48),
    (-3.64, -74.39),
    (4.03, -81.34),
    (95.93, -81.52),
    (105.14, -74.34),
    (256.09, -75.69),
    (268.00, -82.40),
    (280.30, -85.47),
    (284.90, -85.47),
    (300.66, -75.06),
    (383.80, -74.04),
    (540.00, -73.00),
]

EAST_BANK_PTS = [
    (-360.00, -245.00),
    (-106.04, -243.12),
    (-60.23, -240.68),
    (-18.67, -238.42),
    (99.32, -229.26),
    (194.72, -222.72),
    (208.00, -215.00),
    (217.60, -210.55),
    (222.90, -210.77),
    (242.88, -220.00),
    (300.00, -215.36),
    (399.70, -207.93),
    (540.00, -200.00),
]


def interp_d(pts, s: float) -> float:
    if s <= pts[0][0]:
        return pts[0][1]
    for i in range(len(pts) - 1):
        s0, d0 = pts[i]
        s1, d1 = pts[i + 1]
        if s0 <= s <= s1:
            t = (s - s0) / max(1e-6, s1 - s0)
            return d0 + t * (d1 - d0)
    return pts[-1][1]


# ---------------------------------------------------------------------------
# Blender Helpers
# ---------------------------------------------------------------------------
def get_or_create_collection(name: str):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    col.hide_viewport = False
    col.hide_render = False
    return col


def make_mat(name: str, color=(0.5, 0.5, 0.5), roughness=0.75, metallic=0.0,
             tex_bc=None, tex_n=None, bump_strength=0.5, alpha_clip_tex=None):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out_node = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])

    if alpha_clip_tex and os.path.exists(alpha_clip_tex):
        img_a = bpy.data.images.load(alpha_clip_tex, check_existing=True)
        img_a.reload()
        img_a.colorspace_settings.name = "sRGB"
        ta = nt.nodes.new("ShaderNodeTexImage")
        ta.image = img_a
        nt.links.new(ta.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(ta.outputs["Alpha"], bsdf.inputs["Alpha"])
    elif tex_bc and os.path.exists(tex_bc):
        img = bpy.data.images.load(tex_bc, check_existing=True)
        img.reload()
        img.colorspace_settings.name = "sRGB"
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = img
        nt.links.new(tb.outputs["Color"], bsdf.inputs["Base Color"])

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


def add_quad_up(bm, uv, p0, p1, p2, p3, mat_idx=0, uv_scale=4.0):
    vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
    f = bm.faces.new(vs)
    f.material_index = mat_idx
    f.normal_update()
    if f.normal.z < 0.0:
        f.normal_flip()
    for lp in f.loops:
        s, d, _ = cf.world_to_sdz(lp.vert.co)
        lp[uv].uv = (s / uv_scale, d / uv_scale)
    return f


def add_quad_dir(bm, uv, p0, p1, p2, p3, target_dir: Vector, mat_idx=0, uv_scale=2.5):
    vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
    f = bm.faces.new(vs)
    f.material_index = mat_idx
    f.normal_update()
    if f.normal.dot(target_dir) < 0.0:
        f.normal_flip()
    # Meter-based UV using S and Z
    for lp in f.loops:
        s, d, z = cf.world_to_sdz(lp.vert.co)
        lp[uv].uv = ((s + d * 0.25) / uv_scale, z / uv_scale)
    return f


def add_box_sdz(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0, uv_scale=2.0):
    if s0 > s1:
        s0, s1 = s1, s0
    if d0 > d1:
        d0, d1 = d1, d0
    if z0 > z1:
        z0, z1 = z1, z0
    pts = [
        cf.sd_to_world(s0, d0, z0), cf.sd_to_world(s1, d0, z0),
        cf.sd_to_world(s1, d1, z0), cf.sd_to_world(s0, d1, z0),
        cf.sd_to_world(s0, d0, z1), cf.sd_to_world(s1, d0, z1),
        cf.sd_to_world(s1, d1, z1), cf.sd_to_world(s0, d1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    ds, dd, dz = max(0.05, s1 - s0), max(0.05, d1 - d0), max(0.05, z1 - z0)
    faces = [
        ([vs[0], vs[3], vs[2], vs[1]], dd, ds),
        ([vs[4], vs[5], vs[6], vs[7]], ds, dd),
        ([vs[0], vs[1], vs[5], vs[4]], ds, dz),
        ([vs[2], vs[3], vs[7], vs[6]], ds, dz),
        ([vs[1], vs[2], vs[6], vs[5]], dd, dz),
        ([vs[3], vs[0], vs[4], vs[7]], dd, dz),
    ]
    created = []
    for fv, wu, hv in faces:
        f = bm.faces.new(fv)
        f.material_index = mat_idx
        u_max, v_max = wu / uv_scale, hv / uv_scale
        for lp, coord in zip(f.loops, [(0, 0), (u_max, 0), (u_max, v_max), (0, v_max)]):
            lp[uv].uv = coord
        created.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=created)
    return created


def add_extruded_strip_along_poly(bm, uv, pts_sd, d_off0, d_off1, z0, z1, mat_idx=0, uv_scale=2.0):
    """Build closed granite/parapet beam following a polyline in (S, D)."""
    for i in range(len(pts_sd) - 1):
        s0, d0 = pts_sd[i]
        s1, d1 = pts_sd[i + 1]
        p_b00 = cf.sd_to_world(s0, d0 + d_off0, z0)
        p_b10 = cf.sd_to_world(s1, d1 + d_off0, z0)
        p_b11 = cf.sd_to_world(s1, d1 + d_off1, z0)
        p_b01 = cf.sd_to_world(s0, d0 + d_off1, z0)
        p_t00 = cf.sd_to_world(s0, d0 + d_off0, z1)
        p_t10 = cf.sd_to_world(s1, d1 + d_off0, z1)
        p_t11 = cf.sd_to_world(s1, d1 + d_off1, z1)
        p_t01 = cf.sd_to_world(s0, d0 + d_off1, z1)
        vs = [bm.verts.new(p) for p in (p_b00, p_b10, p_b11, p_b01, p_t00, p_t10, p_t11, p_t01)]
        seg_l = max(0.1, math.hypot(s1 - s0, d1 - d0))
        thick = max(0.05, abs(d_off1 - d_off0))
        h = max(0.05, z1 - z0)
        quads = [
            ([vs[0], vs[3], vs[2], vs[1]], thick, seg_l),
            ([vs[4], vs[5], vs[6], vs[7]], seg_l, thick),
            ([vs[0], vs[1], vs[5], vs[4]], seg_l, h),
            ([vs[2], vs[3], vs[7], vs[6]], seg_l, h),
            ([vs[1], vs[2], vs[6], vs[5]], thick, h),
            ([vs[3], vs[0], vs[4], vs[7]], thick, h),
        ]
        created = []
        for fv, wu, hv in quads:
            f = bm.faces.new(fv)
            f.material_index = mat_idx
            for lp, c in zip(f.loops, [(0, 0), (wu / uv_scale, 0), (wu / uv_scale, hv / uv_scale), (0, hv / uv_scale)]):
                lp[uv].uv = c
            created.append(f)
        bmesh.ops.recalc_face_normals(bm, faces=created)


def finalize_bmesh_object(name: str, bm, mats: list, col, recalc_normals=True):
    if recalc_normals:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    old = bpy.data.objects.get(name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    for m in mats:
        obj.data.materials.append(m)
    col.objects.link(obj)
    tri_count = sum(max(1, len(p.vertices) - 2) for p in mesh.polygons)
    return obj, tri_count


# ---------------------------------------------------------------------------
# Step 1: Fix District Water (delete old inverted river, flip Europe Square fountain +Z!)
#         + Surgically prune erroneous legacy quay railings/slopes within 2.6m of banks
# ---------------------------------------------------------------------------
def cleanup_legacy_river_and_quays() -> dict:
    rep = {}

    # 1A. District Water: remove river faces (Z < -0.5 or D < -50), flip Europe fountain (+Z)
    dw = bpy.data.objects.get("District Water")
    if dw and dw.type == "MESH":
        mw = dw.matrix_world
        rot = mw.to_3x3()
        bm = bmesh.new()
        bm.from_mesh(dw.data)
        bm.normal_update()
        to_del = []
        for f in bm.faces:
            s, d, z = cf.world_to_sdz(mw @ f.calc_center_median())
            if z < -0.5 or d < -50.0:
                to_del.append(f)
        removed_river = len(to_del)
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
            loose = [v for v in bm.verts if not v.link_faces]
            if loose:
                bmesh.ops.delete(bm, geom=loose, context="VERTS")
        bm.normal_update()
        down_fountain = [f for f in bm.faces if (rot @ f.normal).z < 0.0]
        if down_fountain:
            bmesh.ops.reverse_faces(bm, faces=down_fountain)
            bm.normal_update()
        still_down = sum(1 for f in bm.faces if (rot @ f.normal).z < 0.0)
        assert still_down == 0, f"Europe fountain still has {still_down} downward faces!"
        fountain_kept = len(bm.faces)
        bm.to_mesh(dw.data)
        dw.data.update()
        bm.free()
        rep["district_water"] = {"river_removed": removed_river, "fountain_kept_up": fountain_kept, "fountain_flipped": len(down_fountain)}

    # 1B. Prune legacy erroneous quay slopes/bollards/railings within 2.6m of banks & Z in [-2.15, 1.35]
    pruned = {}
    for oname in ("District Pale stone", "District White stone", "District Metal"):
        obj = bpy.data.objects.get(oname)
        if not obj or obj.type != "MESH":
            continue
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        to_del = []
        for f in bm.faces:
            s, d, z = cf.world_to_sdz(mw @ f.calc_center_median())
            if (-360.0 <= s <= 540.0) and (-2.15 <= z <= 1.35):
                dw_s = interp_d(WEST_BANK_PTS, s)
                de_s = interp_d(EAST_BANK_PTS, s)
                if abs(d - dw_s) <= 2.75 or abs(d - de_s) <= 2.75:
                    to_del.append(f)
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
            loose = [v for v in bm.verts if not v.link_faces]
            if loose:
                bmesh.ops.delete(bm, geom=loose, context="VERTS")
            bm.to_mesh(obj.data)
            obj.data.update()
        bm.free()
        pruned[oname] = len(to_del)
    rep["legacy_quay_pruned"] = pruned
    return rep


# ---------------------------------------------------------------------------
# Step 2: Build ENV-003C meshes (<= 12 000 tris, 100% UV0, NO 'Retaining' in names!)
# ---------------------------------------------------------------------------
def build_env003c(metrics: dict, tex: dict) -> dict:
    col = get_or_create_collection("ENV003C :: Moskva River & Embankments")

    zw = metrics["z_water"]          # -3.80
    z_foot = zw - 0.80               # -4.60
    par_h = metrics["parapet_h"]     # 0.95
    par_t = metrics["parapet_t"]     # 0.48
    batter = metrics["wall_batter"]  # 0.45
    z_low = metrics["savv_z_lower"]  # -2.85
    rev_run = metrics["savv_revet_run"]  # 2.10
    low_w = metrics["savv_lower_w"]  # 3.20

    # Materials (strictly clean SeasonController token mapping!)
    m_water = make_mat("ENV003C :: Moscow River Water", color=(0.11, 0.20, 0.22), roughness=0.14, metallic=0.10, tex_n=tex["water_n"], bump_strength=0.60)
    m_prom_asph = make_mat("ENV003C :: Berezhkovskaya Promenade Asphalt", color=(0.24, 0.25, 0.27), roughness=0.82, metallic=0.0)
    m_granite = make_mat("ENV003C :: Moscow Granite Ashlar", color=(0.50, 0.49, 0.50), roughness=0.72, metallic=0.04, tex_bc=tex["granite_bc"], tex_n=tex["granite_n"], bump_strength=0.65)
    m_granite_cap = make_mat("ENV003C :: Moscow Granite Coping", color=(0.58, 0.57, 0.58), roughness=0.62, metallic=0.05, tex_bc=tex["granite_bc"], tex_n=tex["granite_n"], bump_strength=0.45)
    m_bridge_stairs = make_mat("ENV003C :: Bridge Granite Stairs", color=(0.46, 0.46, 0.48), roughness=0.76, metallic=0.04, tex_bc=tex["granite_bc"], tex_n=tex["granite_n"], bump_strength=0.55)
    m_iron = make_mat("ENV003C :: Savvinskaya Cast Iron", color=(0.045, 0.048, 0.054), roughness=0.48, metallic=0.72)
    m_rail_alpha = make_mat("ENV003C :: Savvinskaya Oval Railing", color=(0.05, 0.055, 0.06), roughness=0.50, metallic=0.65, alpha_clip_tex=tex["rail_alpha"])
    m_snow = make_mat("ENV003C :: Winter Snow Cap", color=(0.88, 0.90, 0.94), roughness=0.88, metallic=0.0)
    m_ice = make_mat("ENV003C :: River Ice Rim", color=(0.76, 0.82, 0.88), roughness=0.32, metallic=0.05)

    tris = {}

    # --- 1. ENV003C :: Moscow River Water (Z = -3.80m, strictly upward normals!) ---
    bm_w = bmesh.new()
    uv_w = bm_w.loops.layers.uv.new("UVMap")
    s_samples = [-360.0, -240.0, -140.0, -80.0, -55.8, -3.64, 4.03, 35.0, 65.0, 95.93, 105.14, 140.0, 175.0, 194.72, 217.6, 242.88, 256.09, 280.3, 300.66, 340.0, 420.0, 540.0]
    n_cross = 4
    grid = []
    for s in s_samples:
        dw = interp_d(WEST_BANK_PTS, s) + 1.20  # +1.2m under west granite wall
        de = interp_d(EAST_BANK_PTS, s) - 1.20  # -1.2m under east granite wall
        row = []
        for j in range(n_cross + 1):
            t = j / float(n_cross)
            d = de + t * (dw - de)
            row.append(cf.sd_to_world(s, d, zw))
        grid.append(row)
    for i in range(len(grid) - 1):
        for j in range(n_cross):
            add_quad_up(bm_w, uv_w, grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1], mat_idx=0, uv_scale=8.0)
    obj_w, tris["water"] = finalize_bmesh_object("ENV003C :: Moscow River Water", bm_w, [m_water], col, recalc_normals=False)
    rot_w = obj_w.matrix_world.to_3x3()
    assert all((rot_w @ p.normal).z > 0.99 for p in obj_w.data.polygons), "ENV003C water normal check failed!"

    # --- 2. ENV003C :: Berezhkovskaya Promenade Asphalt & Curb (clean 2025, Z=+0.06) ---
    bm_p = bmesh.new()
    uv_p = bm_p.loops.layers.uv.new("UVMap")
    z_prom = 0.06
    for i in range(len(WEST_BANK_PTS) - 1):
        s0, d0 = WEST_BANK_PTS[i]
        s1, d1 = WEST_BANK_PTS[i + 1]
        d_in0 = -66.15
        d_in1 = -66.15
        # Promenade top quad (strictly +Z)
        add_quad_up(
            bm_p, uv_p,
            cf.sd_to_world(s0, d0 + 0.05, z_prom),
            cf.sd_to_world(s1, d1 + 0.05, z_prom),
            cf.sd_to_world(s1, d_in1, z_prom),
            cf.sd_to_world(s0, d_in0, z_prom),
            mat_idx=0, uv_scale=4.0,
        )
    # Granite road edge curb along D=-66.20, S=[-60, 260]
    add_box_sdz(bm_p, uv_p, -60.0, 260.0, -66.38, -66.12, 0.00, 0.16, mat_idx=1, uv_scale=2.0)
    obj_p, tris["promenade"] = finalize_bmesh_object("ENV003C :: Berezhkovskaya Promenade Asphalt & Curb", bm_p, [m_prom_asph, m_granite_cap], col, recalc_normals=False)

    # --- 3. ENV003C :: Berezhkovskaya Granite Wall & Parapet (NO 'Retaining' in name!) ---
    bm_bw = bmesh.new()
    uv_bw = bm_bw.loops.layers.uv.new("UVMap")
    # Solid granite parapet body (Z=0.06..0.91) + coping cap (Z=0.91..1.01) along entire Berezhkovskaya
    add_extruded_strip_along_poly(bm_bw, uv_bw, WEST_BANK_PTS, 0.02, par_t + 0.02, z_prom, z_prom + par_h - 0.10, mat_idx=0, uv_scale=2.2)
    add_extruded_strip_along_poly(bm_bw, uv_bw, WEST_BANK_PTS, -0.02, par_t + 0.06, z_prom + par_h - 0.10, z_prom + par_h, mat_idx=1, uv_scale=2.0)
    # Granite pedestals along Hero zone S=[-55, 298] (at all corners + ~14m spacing)
    ped_s = set([-55.8, -3.64, 4.03, 95.93, 105.14, 256.09, 268.0, 280.3, 284.9, 300.66])
    sc = -42.0
    while sc <= 252.0:
        if all(abs(sc - ps) > 5.0 for ps in ped_s):
            ped_s.add(sc)
        sc += 14.0
    for ps in sorted(ped_s):
        pd = interp_d(WEST_BANK_PTS, ps)
        add_box_sdz(bm_bw, uv_bw, ps - 0.34, ps + 0.34, pd - 0.06, pd + par_t + 0.10, z_prom, z_prom + par_h + 0.08, mat_idx=0, uv_scale=1.5)
        add_box_sdz(bm_bw, uv_bw, ps - 0.38, ps + 0.38, pd - 0.10, pd + par_t + 0.14, z_prom + par_h + 0.08, z_prom + par_h + 0.15, mat_idx=1, uv_scale=1.5)
    # Nearly vertical battered granite wall Z=+0.06 -> Z=-4.60 (batter 0.45m toward river -D)
    n_west_river = (-cf.AXIS_OUT).normalized()
    for i in range(len(WEST_BANK_PTS) - 1):
        s0, d0 = WEST_BANK_PTS[i]
        s1, d1 = WEST_BANK_PTS[i + 1]
        add_quad_dir(
            bm_bw, uv_bw,
            cf.sd_to_world(s0, d0, z_prom),
            cf.sd_to_world(s1, d1, z_prom),
            cf.sd_to_world(s1, d1 - batter, z_foot),
            cf.sd_to_world(s0, d0 - batter, z_foot),
            target_dir=n_west_river, mat_idx=0, uv_scale=2.5,
        )
    _, tris["berezh_wall"] = finalize_bmesh_object("ENV003C :: Berezhkovskaya Granite Wall & Parapet", bm_bw, [m_granite, m_granite_cap], col, recalc_normals=False)

    # --- 4. ENV003C :: Berezhkovskaya Bridge Granite Stairs (west abutment S=270..291, clears pylon!) ---
    bm_bs = bmesh.new()
    uv_bs = bm_bs.loops.layers.uv.new("UVMap")
    # South & North approach granite steps near west bridge abutment (leaving pylon S=265..276, D=-85..-78 clear for ENV-003D)
    for (s_st0, s_st1, d_start, d_end) in ((270.6, 273.6, -75.5, -69.5), (288.6, 291.2, -79.0, -69.5)):
        n_steps = 8
        for k in range(n_steps):
            t0 = k / float(n_steps)
            t1 = (k + 1) / float(n_steps)
            dk0 = d_start + t0 * (d_end - d_start)
            dk1 = d_start + t1 * (d_end - d_start)
            zk = 0.06 + (n_steps - k) * 0.14
            add_box_sdz(bm_bs, uv_bs, s_st0, s_st1, dk0, dk1, 0.06, zk, mat_idx=0, uv_scale=1.5)
        # Granite cheek walls
        add_box_sdz(bm_bs, uv_bs, s_st0 - 0.35, s_st0, d_start, d_end, 0.06, 1.35, mat_idx=1, uv_scale=1.8)
        add_box_sdz(bm_bs, uv_bs, s_st1, s_st1 + 0.35, d_start, d_end, 0.06, 1.35, mat_idx=1, uv_scale=1.8)
    _, tris["bridge_stairs"] = finalize_bmesh_object("ENV003C :: Berezhkovskaya Bridge Granite Stairs", bm_bs, [m_bridge_stairs, m_granite_cap], col, recalc_normals=False)

    # --- 5. ENV003C :: Savvinskaya Granite Levels & Stairs (2-tier quay, Z_lower = -2.85m) ---
    bm_sv = bmesh.new()
    uv_sv = bm_sv.loops.layers.uv.new("UVMap")
    n_east_river = cf.AXIS_OUT.normalized()
    z_sv_top = 0.05
    for i in range(len(EAST_BANK_PTS) - 1):
        s0, d0 = EAST_BANK_PTS[i]
        s1, d1 = EAST_BANK_PTS[i + 1]
        # Lower vertical wall (water edge Z=-4.60 -> Z_lower=-2.85)
        add_quad_dir(
            bm_sv, uv_sv,
            cf.sd_to_world(s0, d0, z_foot),
            cf.sd_to_world(s1, d1, z_foot),
            cf.sd_to_world(s1, d1, z_low),
            cf.sd_to_world(s0, d0, z_low),
            target_dir=n_east_river, mat_idx=0, uv_scale=2.5,
        )
        # Lower promenade horizontal deck (width low_w = 3.2m)
        add_quad_up(
            bm_sv, uv_sv,
            cf.sd_to_world(s0, d0 - low_w, z_low),
            cf.sd_to_world(s1, d1 - low_w, z_low),
            cf.sd_to_world(s1, d1, z_low),
            cf.sd_to_world(s0, d0, z_low),
            mat_idx=1, uv_scale=3.0,
        )
        # Sloped granite revetment (batter ~54 deg, run=2.1m: Z_lower=-2.85 -> Z_top=+0.05)
        add_quad_dir(
            bm_sv, uv_sv,
            cf.sd_to_world(s0, d0 - low_w, z_low),
            cf.sd_to_world(s1, d1 - low_w, z_low),
            cf.sd_to_world(s1, d1 - low_w - rev_run, z_sv_top),
            cf.sd_to_world(s0, d0 - low_w - rev_run, z_sv_top),
            target_dir=(n_east_river + cf.UP * 0.7).normalized(), mat_idx=0, uv_scale=2.2,
        )
        # Upper sidewalk deck (from top of revetment 5.0m inland)
        add_quad_up(
            bm_sv, uv_sv,
            cf.sd_to_world(s0, d0 - low_w - rev_run - 5.0, z_sv_top),
            cf.sd_to_world(s1, d1 - low_w - rev_run - 5.0, z_sv_top),
            cf.sd_to_world(s1, d1 - low_w - rev_run, z_sv_top),
            cf.sd_to_world(s0, d0 - low_w - rev_run, z_sv_top),
            mat_idx=1, uv_scale=3.5,
        )
    # Upper granite balustrade curb (Z=0.05..0.37) along Savvinskaya
    east_top_pts = [(s, d - low_w - rev_run) for (s, d) in EAST_BANK_PTS]
    add_extruded_strip_along_poly(bm_sv, uv_sv, east_top_pts, -0.36, 0.02, z_sv_top, z_sv_top + 0.32, mat_idx=1, uv_scale=2.0)
    # Granite balustrade pedestals every 8.0m along Hero Savvinskaya S=[-80, 296]
    sv_ped_s = []
    sp = -80.0
    while sp <= 296.0:
        sv_ped_s.append(sp)
        pd = interp_d(EAST_BANK_PTS, sp) - low_w - rev_run
        add_box_sdz(bm_sv, uv_sv, sp - 0.24, sp + 0.24, pd - 0.44, pd + 0.06, z_sv_top, z_sv_top + 1.15, mat_idx=1, uv_scale=1.5)
        sp += 8.0
    # 3 Granite staircases connecting Upper (Z=0.05) <-> Lower (Z=-2.85) on Savvinskaya
    for s_stair in (56.0, 211.0, 230.0):
        d_edge = interp_d(EAST_BANK_PTS, s_stair)
        d_top = d_edge - low_w - rev_run
        n_st = 10  # coarse 10-tread visual stair flights at 150m distance
        for k in range(n_st):
            t0 = k / float(n_st)
            t1 = (k + 1) / float(n_st)
            zk = z_sv_top - t1 * (z_sv_top - z_low)
            add_box_sdz(bm_sv, uv_sv, s_stair + t0 * 6.0, s_stair + t1 * 6.0, d_top - 0.1, d_edge - low_w + 0.3, z_low, zk, mat_idx=0, uv_scale=1.6)
        # Stair cheek wall
        add_box_sdz(bm_sv, uv_sv, s_stair, s_stair + 6.0, d_edge - low_w, d_edge - low_w + 0.42, z_low, z_sv_top + 0.35, mat_idx=1, uv_scale=1.8)
    _, tris["savv_granite"] = finalize_bmesh_object("ENV003C :: Savvinskaya Granite Levels & Stairs", bm_sv, [m_granite, m_granite_cap], col, recalc_normals=False)

    # --- 6. ENV003C :: Savvinskaya Cast Iron Railings & Chains (0 MeshCollider!) ---
    bm_sr = bmesh.new()
    uv_sr = bm_sr.loops.layers.uv.new("UVMap")
    # Oval cast-iron railing panels between pedestals (Z=0.37..1.10) + top handrail
    for i in range(len(sv_ped_s) - 1):
        sa, sb = sv_ped_s[i] + 0.24, sv_ped_s[i + 1] - 0.24
        da = interp_d(EAST_BANK_PTS, sa) - low_w - rev_run - 0.18
        db = interp_d(EAST_BANK_PTS, sb) - low_w - rev_run - 0.18
        # Top handrail bar
        add_extruded_strip_along_poly(bm_sr, uv_sr, [(sa, da), (sb, db)], -0.04, 0.04, z_sv_top + 1.04, z_sv_top + 1.10, mat_idx=0, uv_scale=1.0)
        # Alpha-cutout oval iron panel (facing river + back side for clean silhouette)
        p0 = cf.sd_to_world(sa, da, z_sv_top + 0.32)
        p1 = cf.sd_to_world(sb, db, z_sv_top + 0.32)
        p2 = cf.sd_to_world(sb, db, z_sv_top + 1.05)
        p3 = cf.sd_to_world(sa, da, z_sv_top + 1.05)
        f1 = bm_sr.faces.new([bm_sr.verts.new(p) for p in (p0, p1, p2, p3)])
        f1.material_index = 1
        f1.normal_update()
        if f1.normal.dot(n_east_river) < 0:
            f1.normal_flip()
        seg_tiles = max(1.0, (sb - sa) / 2.2)
        for lp, c in zip(f1.loops, [(0, 0), (seg_tiles, 0), (seg_tiles, 1), (0, 1)]):
            lp[uv_sr].uv = c
    # Lower promenade iron bollards + sagging chain rails along water edge (S=[-40, 260], step 9m)
    sb_s = -40.0
    prev_bol = None
    while sb_s <= 260.0:
        bd = interp_d(EAST_BANK_PTS, sb_s) - 0.28
        add_box_sdz(bm_sr, uv_sr, sb_s - 0.11, sb_s + 0.11, bd - 0.11, bd + 0.11, z_low, z_low + 0.68, mat_idx=0, uv_scale=1.0)
        if prev_bol is not None:
            ps_prev, pd_prev = prev_bol
            sm = 0.5 * (ps_prev + sb_s)
            dm = 0.5 * (pd_prev + bd)
            # 2-segment sagging chain between bollards
            add_extruded_strip_along_poly(bm_sr, uv_sr, [(ps_prev, pd_prev), (sm, dm)], -0.025, 0.025, z_low + 0.44, z_low + 0.50, mat_idx=0, uv_scale=1.0)
            add_extruded_strip_along_poly(bm_sr, uv_sr, [(sm, dm), (sb_s, bd)], -0.025, 0.025, z_low + 0.44, z_low + 0.50, mat_idx=0, uv_scale=1.0)
        prev_bol = (sb_s, bd)
        sb_s += 9.0
    _, tris["savv_iron"] = finalize_bmesh_object("ENV003C :: Savvinskaya Cast Iron Railings & Chains", bm_sr, [m_iron, m_rail_alpha], col, recalc_normals=False)

    # --- 7. Season_Winter_Snow :: ENV003C :: Parapet Snow & Ice Rim (0 BatchingStatic, 0 Collider!) ---
    bm_sn = bmesh.new()
    uv_sn = bm_sn.loops.layers.uv.new("UVMap")
    # Snow cap strip along Berezhkovskaya solid granite parapet (S=[-60, 305], +0.02m clearance above coping)
    west_hero = [p for p in WEST_BANK_PTS if -60.0 <= p[0] <= 310.0]
    add_extruded_strip_along_poly(bm_sn, uv_sn, west_hero, 0.01, par_t + 0.03, z_prom + par_h + 0.02, z_prom + par_h + 0.09, mat_idx=0, uv_scale=3.0)
    # Winter ice rim / shore slush along both banks at Z = Z_water + 0.04m
    for bank_pts, sign in ((WEST_BANK_PTS, -1.0), (EAST_BANK_PTS, 1.0)):
        for i in range(len(bank_pts) - 1):
            s0, d0 = bank_pts[i]
            s1, d1 = bank_pts[i + 1]
            if s1 < -80.0 or s0 > 320.0:
                continue
            add_quad_up(
                bm_sn, uv_sn,
                cf.sd_to_world(s0, d0, zw + 0.04),
                cf.sd_to_world(s1, d1, zw + 0.04),
                cf.sd_to_world(s1, d1 + sign * 2.0, zw + 0.04),
                cf.sd_to_world(s0, d0 + sign * 2.0, zw + 0.04),
                mat_idx=1, uv_scale=4.0,
            )
    _, tris["winter_snow"] = finalize_bmesh_object("Season_Winter_Snow :: ENV003C :: Parapet Snow & Ice Rim", bm_sn, [m_snow, m_ice], col, recalc_normals=False)

    total_tris = sum(tris.values())
    assert total_tris <= 12000, f"ENV003C exceeds 12000 tris budget: {total_tris} ({tris})"
    tris["total"] = total_tris
    return tris


def main():
    metrics = load_ref068_metrics()
    tex = generate_env003c_textures()
    clean_rep = cleanup_legacy_river_and_quays()
    tris = build_env003c(metrics, tex)

    bpy.ops.wm.save_mainfile()
    print(f"ENV003C_SPRINT19_PASS z_water={metrics['z_water']} clean={clean_rep} tris={tris}")


if __name__ == "__main__":
    main()
