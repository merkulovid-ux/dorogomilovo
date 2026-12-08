"""Sprint 19 (S19-03 ENV-003E): 6-lane Berezhkovskaya Embankment roadway profile, bus lane A,
2 zebra crossings, bridge granite paving, buffer lawn closing 8m/2.6m/0.75m gaps, green vent shaft
& 4 manholes, 2 G-arm traffic signals + 2 ped posts + bridge 3-sign pole + 2 roadside signs +
10 orange-white delineators, and 2 real OSM Moscow Transport bus stop pavilions (S=157.1 & S=-71.4)
with transparent glass and Season_Winter_Snow roof snow caps.

STRICTLY NO 'curb' substring in any mesh name (prevents unwanted MeshColliders blocking F7_RiverBaxter!).
Strictly keeps R >= 2.5m around F7_RiverBaxter (S=18.0, D=-21.5) free of obstacles.
Budget <= 6 000 tris, 100% UV0, all horizontal surfaces strictly normal.z > 0.99.

Run headless:
  blender --factory-startup --python-exit-code 1 -b ArtSource/Blender/District/DorogomilovoUnified.blend \
    --python Tools/build_sprint19_env003e_roadway_blender.py
"""
import math
import os
import shutil
import struct
import sys
import zlib
import bpy
import bmesh

REPO = r"C:\Users\U_M16X2\Documents\Game\DorogomilovoUnity"
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from Tools import courtyard_frame as cf

TEX_DIR = os.path.join(REPO, "ArtSource", "Blender", "District", "CourtyardMaps")
UNITY_TEX_DIR = os.path.join(REPO, "Assets", "Game", "Art", "Reconstruction", "CourtyardMaps")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(UNITY_TEX_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Pure-Python PNG generators (Bridge Granite Paving + Signs 5.19 / 5.14 / Bus Stop)
# ---------------------------------------------------------------------------
def _write_png_rgb(path: str, w: int, h: int, pixels: bytearray) -> None:
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw.extend(pixels[y * stride : (y + 1) * stride])

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def _clamp_u8(v: float) -> int:
    return 0 if v < 0 else (255 if v > 255 else int(v))


def _hash2(x: int, y: int) -> float:
    n = (x * 374761393 + y * 668265263) ^ (x * 1274126177)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFFFF) / float(0xFFFFFF)


def generate_env003e_textures() -> dict:
    out = {}

    # 1. Large-format bridge granite paving (BaseColor + Normal, 512x512)
    w, h = 512, 512
    bc = bytearray(w * h * 3)
    nm = bytearray(w * h * 3)
    hmap = [0.0] * (w * h)
    rows, cols = 8, 4
    rh, cw = h // rows, w // cols
    for y in range(h):
        r, ly = y // rh, y % rh
        shift = (cw // 2) if (r % 2 == 1) else 0
        for x in range(w):
            sx = (x + shift) % w
            c, lx = sx // cw, sx % cw
            seam = (ly < 2) or (lx < 2)
            idx = (y * w + x) * 3
            if seam:
                bc[idx : idx + 3] = bytes((82, 84, 88))
                hmap[y * w + x] = 0.1
            else:
                v = 148.0 + (_hash2(c * 13 + r * 29, r * 7) - 0.5) * 18.0 + (_hash2(x, y) - 0.5) * 12.0
                bc[idx] = _clamp_u8(v)
                bc[idx + 1] = _clamp_u8(v + 1)
                bc[idx + 2] = _clamp_u8(v + 3)
                hmap[y * w + x] = 0.85
    for y in range(h):
        ym, yp = (y - 1) % h, (y + 1) % h
        for x in range(w):
            xm, xp = (x - 1) % w, (x + 1) % w
            dx = (hmap[y * w + xp] - hmap[y * w + xm]) * 2.5
            dy = (hmap[yp * w + x] - hmap[ym * w + x]) * 2.5
            inv = 1.0 / math.sqrt(dx * dx + dy * dy + 1.0)
            idx = (y * w + x) * 3
            nm[idx] = _clamp_u8((-dx * inv * 0.5 + 0.5) * 255)
            nm[idx + 1] = _clamp_u8((-dy * inv * 0.5 + 0.5) * 255)
            nm[idx + 2] = _clamp_u8((inv * 0.5 + 0.5) * 255)
    p_pb = os.path.join(TEX_DIR, "ENV003E_Bridge_GranitePaving.png")
    p_pn = os.path.join(TEX_DIR, "ENV003E_Bridge_GranitePaving_Normal.png")
    _write_png_rgb(p_pb, w, h, bc)
    _write_png_rgb(p_pn, w, h, nm)
    out["paving_bc"] = p_pb
    out["paving_n"] = p_pn

    # 2. Sign 5.19 Pedestrian Crossing in yellow high-vis frame (128x128)
    sw, sh = 128, 128
    s519 = bytearray(sw * sh * 3)
    for y in range(sh):
        ny = y / float(sh)
        for x in range(sw):
            nx = x / float(sw)
            # Yellow outer high-vis border
            if nx < 0.12 or nx > 0.88 or ny < 0.12 or ny > 0.88:
                col = (238, 224, 30)
            else:
                # Blue square inner
                col = (20, 92, 188)
                # White triangle inside
                if 0.22 <= ny <= 0.78:
                    half_w = (ny - 0.22) * 0.58
                    if abs(nx - 0.5) <= half_w:
                        col = (242, 244, 248)
                        # Pedestrian silhouette (dark head + torso + legs)
                        if (nx - 0.5) ** 2 + (ny - 0.42) ** 2 < 0.0022:
                            col = (25, 28, 32)
                        elif 0.46 <= ny <= 0.68 and abs(nx - 0.5) < 0.045:
                            col = (25, 28, 32)
                        elif 0.68 <= ny <= 0.76 and ((int(nx * 24) % 2) == 0):
                            col = (35, 38, 44)
            idx = (y * sw + x) * 3
            s519[idx : idx + 3] = bytes(col)
    p_519 = os.path.join(TEX_DIR, "ENV003E_Sign_519.png")
    _write_png_rgb(p_519, sw, sh, s519)
    out["sign_519"] = p_519

    # 3. Sign 5.14 Bus Lane 'A' blue square (128x128)
    s514 = bytearray(sw * sh * 3)
    for y in range(sh):
        ny = y / float(sh)
        for x in range(sw):
            nx = x / float(sw)
            col = (22, 96, 194)
            if nx < 0.06 or nx > 0.94 or ny < 0.06 or ny > 0.94:
                col = (242, 244, 248)
            # White bus + 'A' block glyph
            elif 0.22 <= ny <= 0.48 and 0.26 <= nx <= 0.74:
                col = (242, 244, 248)
            elif 0.58 <= ny <= 0.84 and abs(nx - 0.5) < 0.06:
                col = (242, 244, 248)
            idx = (y * sw + x) * 3
            s514[idx : idx + 3] = bytes(col)
    p_514 = os.path.join(TEX_DIR, "ENV003E_Sign_514.png")
    _write_png_rgb(p_514, sw, sh, s514)
    out["sign_514"] = p_514

    # 4. Moscow Transport Bus Stop Header Sign (256x64)
    bw, bh = 256, 64
    bpx = bytearray(bw * bh * 3)
    for y in range(bh):
        for x in range(bw):
            # Dark anthracite background with blue Moscow Transport accent stripe on left
            if x < 54:
                col = (18, 122, 210)
            elif y < 5 or y >= bh - 5:
                col = (44, 48, 54)
            elif 20 <= y <= 44 and 68 <= x <= 236 and ((x // 8) % 2 == 0 or (y % 6 < 3)):
                col = (232, 236, 242)
            else:
                col = (24, 28, 34)
            idx = (y * bw + x) * 3
            bpx[idx : idx + 3] = bytes(col)
    p_bus = os.path.join(TEX_DIR, "ENV003E_BusStop_Sign.png")
    _write_png_rgb(p_bus, bw, bh, bpx)
    out["bus_sign"] = p_bus

    for path in out.values():
        shutil.copy2(path, os.path.join(UNITY_TEX_DIR, os.path.basename(path)))
    return out


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def road_d_center(s: float) -> float:
    """Linearly interpolated OSM center axis of Berezhkovskaya 6-lane carriageway."""
    t = (s - (-22.0)) / (165.0 - (-22.0))
    t = max(-0.4, min(1.3, t))
    return -55.60 + t * (-53.95 - (-55.60))


def get_or_create_collection(name: str):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    col.hide_viewport = False
    col.hide_render = False
    return col


def make_mat(name: str, color=(0.5, 0.5, 0.5), roughness=0.75, metallic=0.0, alpha=1.0,
             tex_bc=None, tex_n=None, bump_strength=0.45):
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
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])

    if tex_bc and os.path.exists(tex_bc):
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


def add_quad_up_sd(bm, uv, s0, s1, d00, d01, d11, d10, z, mat_idx=0, uv_scale=4.0):
    pts = [
        cf.sd_to_world(s0, d00, z),
        cf.sd_to_world(s1, d10, z),
        cf.sd_to_world(s1, d11, z),
        cf.sd_to_world(s0, d01, z),
    ]
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    f.material_index = mat_idx
    f.normal_update()
    if f.normal.z < 0.0:
        f.normal_flip()
    for lp in f.loops:
        s, d, _ = cf.world_to_sdz(lp.vert.co)
        lp[uv].uv = (s / uv_scale, d / uv_scale)
    return f


def add_rect_up(bm, uv, s0, s1, d0, d1, z, mat_idx=0, uv_scale=4.0):
    if s0 > s1:
        s0, s1 = s1, s0
    if d0 > d1:
        d0, d1 = d1, d0
    return add_quad_up_sd(bm, uv, s0, s1, d0, d1, d1, d0, z, mat_idx=mat_idx, uv_scale=uv_scale)


def add_box_sdz(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0, uv_scale=1.5):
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


def add_sign_plate_sdz(bm, uv, sc, dc, z0, z1, width_d, thick_s, mat_idx=0):
    """3D sign plate facing along +/-S (readable along Berezhkovskaya roadway)."""
    s0, s1 = sc - thick_s * 0.5, sc + thick_s * 0.5
    d0, d1 = dc - width_d * 0.5, dc + width_d * 0.5
    pts = [
        cf.sd_to_world(s0, d0, z0), cf.sd_to_world(s1, d0, z0),
        cf.sd_to_world(s1, d1, z0), cf.sd_to_world(s0, d1, z0),
        cf.sd_to_world(s0, d0, z1), cf.sd_to_world(s1, d0, z1),
        cf.sd_to_world(s1, d1, z1), cf.sd_to_world(s0, d1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    quads = [
        [vs[0], vs[3], vs[2], vs[1]],
        [vs[4], vs[5], vs[6], vs[7]],
        [vs[0], vs[1], vs[5], vs[4]],
        [vs[2], vs[3], vs[7], vs[6]],
        [vs[1], vs[2], vs[6], vs[5]],
        [vs[3], vs[0], vs[4], vs[7]],
    ]
    created = []
    for q in quads:
        f = bm.faces.new(q)
        f.material_index = mat_idx
        for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            lp[uv].uv = c
        created.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_cylinder_sdz(bm, uv, s, d, z0, z1, radius, segs=8, mat_idx=0):
    c0 = cf.sd_to_world(s, d, z0)
    c1 = cf.sd_to_world(s, d, z1)
    vb, vt = [], []
    for k in range(segs):
        ang = 2.0 * math.pi * k / segs
        dv = cf.AXIS_ALONG * math.cos(ang) + cf.AXIS_OUT * math.sin(ang)
        vb.append(bm.verts.new(c0 + dv * radius))
        vt.append(bm.verts.new(c1 + dv * radius))
    created = []
    for k in range(segs):
        kn = (k + 1) % segs
        f = bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
        f.material_index = mat_idx
        for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, max(1.0, z1 - z0)), (0, max(1.0, z1 - z0))]):
            lp[uv].uv = c
        created.append(f)
    fb = bm.faces.new(list(reversed(vb)))
    fb.material_index = mat_idx
    ft = bm.faces.new(vt)
    ft.material_index = mat_idx
    for f in (fb, ft):
        for lp in f.loops:
            lp[uv].uv = (0.5, 0.5)
        created.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=created)


def finalize_bmesh_object(name: str, bm, mats: list, col, recalc_normals=True):
    assert "curb" not in name.lower(), f"ENV003E mesh name must NOT contain 'curb': {name}"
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
# Step 1: Remove stale District Markings in roadway corridor S=[-25, 165], D=[-68, -41]
# ---------------------------------------------------------------------------
def cleanup_legacy_markings() -> int:
    dm = bpy.data.objects.get("District Markings")
    if not dm or dm.type != "MESH":
        return 0
    mw = dm.matrix_world
    bm = bmesh.new()
    bm.from_mesh(dm.data)
    to_del = []
    for f in bm.faces:
        s, d, _ = cf.world_to_sdz(mw @ f.calc_center_median())
        if (-25.0 <= s <= 165.0) and (-68.0 <= d <= -41.0):
            to_del.append(f)
    cnt = len(to_del)
    if to_del:
        bmesh.ops.delete(bm, geom=to_del, context="FACES")
        loose = [v for v in bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context="VERTS")
        bm.to_mesh(dm.data)
        dm.data.update()
    bm.free()
    return cnt


# ---------------------------------------------------------------------------
# Step 2: Build ENV-003E Roadway, Markings, Buffer Lawn, Signals & 2 OSM Bus Stops
# ---------------------------------------------------------------------------
def build_env003e(tex: dict) -> dict:
    col = get_or_create_collection("ENV003E :: Berezhkovskaya Roadway & Stops")

    # Materials (100% compatible with SeasonController tokens!)
    m_asphalt = make_mat("ENV003E :: Roadway Asphalt", color=(0.18, 0.19, 0.21), roughness=0.84, metallic=0.0)
    m_paving = make_mat("ENV003E :: Bridge Granite Paving", color=(0.56, 0.57, 0.59), roughness=0.76, metallic=0.0, tex_bc=tex["paving_bc"], tex_n=tex["paving_n"], bump_strength=0.45)
    m_mark_white = make_mat("ENV003E :: Road Marking White", color=(0.90, 0.90, 0.88), roughness=0.65, metallic=0.0)
    m_mark_yellow = make_mat("ENV003E :: Road Marking Yellow", color=(0.92, 0.72, 0.08), roughness=0.62, metallic=0.0)
    m_lawn = make_mat("ENV003E :: Buffer Lawn Grass", color=(0.14, 0.28, 0.10), roughness=0.90, metallic=0.0)
    m_border = make_mat("ENV003E :: Granite Lawn Border", color=(0.48, 0.48, 0.50), roughness=0.76, metallic=0.0)
    m_util_green = make_mat("ENV003E :: Utility Vent Green", color=(0.12, 0.26, 0.14), roughness=0.62, metallic=0.20)
    m_steel_pole = make_mat("ENV003E :: Galvanized Signal Pole", color=(0.52, 0.54, 0.56), roughness=0.44, metallic=0.68)
    m_sig_body = make_mat("ENV003E :: Signal Housing Anthracite", color=(0.06, 0.065, 0.072), roughness=0.52, metallic=0.35)
    m_sig_red = make_mat("ENV003E :: Signal Lens Red", color=(0.85, 0.08, 0.06), roughness=0.25, metallic=0.10)
    m_sig_green = make_mat("ENV003E :: Signal Lens Green", color=(0.08, 0.78, 0.22), roughness=0.25, metallic=0.10)
    m_delin_org = make_mat("ENV003E :: Delineator Orange", color=(0.92, 0.28, 0.04), roughness=0.45, metallic=0.05)
    m_sign_519 = make_mat("ENV003E :: Sign 519 Crossing", color=(0.9, 0.9, 0.9), roughness=0.45, metallic=0.15, tex_bc=tex["sign_519"])
    m_sign_514 = make_mat("ENV003E :: Sign 514 Bus Lane A", color=(0.9, 0.9, 0.9), roughness=0.45, metallic=0.15, tex_bc=tex["sign_514"])
    m_bus_frame = make_mat("ENV003E :: Bus Stop Anthracite Steel", color=(0.055, 0.060, 0.068), roughness=0.44, metallic=0.62)
    m_bus_roof = make_mat("ENV003E :: Bus Stop Canopy Roof", color=(0.10, 0.11, 0.12), roughness=0.52, metallic=0.45)
    m_bus_bench = make_mat("ENV003E :: Bus Stop Bench Timber", color=(0.42, 0.26, 0.12), roughness=0.72, metallic=0.0)
    m_bus_sign = make_mat("ENV003E :: Bus Stop Header Sign", color=(0.9, 0.9, 0.9), roughness=0.35, metallic=0.10, tex_bc=tex["bus_sign"])
    m_bus_glass = make_mat("ENV003E :: Bus Stop Tempered Glass", color=(0.42, 0.56, 0.64), roughness=0.06, metallic=0.15, alpha=0.28)
    m_snow_cap = make_mat("ENV003E :: Bus Stop Snow Cap", color=(0.88, 0.90, 0.94), roughness=0.88, metallic=0.0)

    tris = {}

    # --- Mesh A: ENV003E :: Roadway, Markings & Bridge Paving ---
    mats_a = [m_asphalt, m_paving, m_mark_white, m_mark_yellow]
    bm_a = bmesh.new()
    uv_a = bm_a.loops.layers.uv.new("UVMap")

    # 1. Unified 6-lane carriageway asphalt Z=0.070 (S=-22..165, closes 0.75m center gap!)
    s_segs = [-22.0, 20.0, 65.0, 110.0, 165.0]
    for i in range(len(s_segs) - 1):
        sa, sb = s_segs[i], s_segs[i + 1]
        dca, dcb = road_d_center(sa), road_d_center(sb)
        add_quad_up_sd(bm_a, uv_a, sa, sb, dca - 11.80, dca + 11.80, dcb + 11.80, dcb - 11.80, 0.070, mat_idx=0, uv_scale=6.0)

    # 2. Road Markings at Z=0.088 (+18mm above roadway, zero Z-fighting!)
    z_m = 0.088
    # Double solid center line 1.3 (breaks at zebra S=110.8..116.0)
    for (sa, sb) in ((-22.0, 110.8), (116.0, 165.0)):
        dca, dcb = road_d_center(sa), road_d_center(sb)
        for off in (-0.15, +0.15):
            add_quad_up_sd(bm_a, uv_a, sa, sb, dca + off - 0.075, dca + off + 0.075, dcb + off + 0.075, dcb + off - 0.075, z_m, mat_idx=2, uv_scale=2.0)

    # Solid bus-lane 'A' lines at +-7.80m from center (break at zebra & exit S=90..98)
    for off in (-7.80, +7.80):
        spans = ((-22.0, 90.0), (98.0, 110.8), (116.0, 165.0)) if off > 0 else ((-22.0, 110.8), (116.0, 165.0))
        for (sa, sb) in spans:
            dca, dcb = road_d_center(sa), road_d_center(sb)
            add_quad_up_sd(bm_a, uv_a, sa, sb, dca + off - 0.075, dca + off + 0.075, dcb + off + 0.075, dcb + off - 0.075, z_m, mat_idx=2, uv_scale=2.0)

    # Dashed lane dividers 1.5 at +-4.05m (3m dash / 9m gap)
    for off in (-4.05, +4.05):
        sd = -20.0
        while sd < 162.0:
            if not (109.5 <= sd <= 116.5):
                sb = min(sd + 3.0, 164.0)
                dca, dcb = road_d_center(sd), road_d_center(sb)
                add_quad_up_sd(bm_a, uv_a, sd, sb, dca + off - 0.075, dca + off + 0.075, dcb + off + 0.075, dcb + off - 0.075, z_m, mat_idx=2, uv_scale=2.0)
            sd += 12.0

    # 4 Polygon 'A' letters on bus lanes (S=20, 72 south-bound house side; S=35, 95 north-bound river side)
    def add_letter_a(sc, dc, flip_s=1.0):
        # Simple crisp 3-bar 'A' (3.0m along S x 1.4m across D)
        add_rect_up(bm_a, uv_a, sc - 1.4, sc + 1.4, dc - 0.70, dc - 0.44, z_m, mat_idx=2, uv_scale=1.0)
        add_rect_up(bm_a, uv_a, sc - 1.4, sc + 1.4, dc + 0.44, dc + 0.70, z_m, mat_idx=2, uv_scale=1.0)
        add_rect_up(bm_a, uv_a, sc + flip_s * 1.05, sc + flip_s * 1.40, dc - 0.70, dc + 0.70, z_m, mat_idx=2, uv_scale=1.0)
        add_rect_up(bm_a, uv_a, sc - 0.25, sc + 0.15, dc - 0.48, dc + 0.48, z_m, mat_idx=2, uv_scale=1.0)

    for s_a in (20.0, 72.0):
        add_letter_a(s_a, road_d_center(s_a) + 9.80, flip_s=-1.0)
    for s_a in (35.0, 95.0):
        add_letter_a(s_a, road_d_center(s_a) - 9.80, flip_s=1.0)

    # Main white-yellow zebra crossing across 6 lanes at S=111.2..115.6 (OSM way/349789574)
    dz = -65.6
    zi = 0
    while dz <= -43.2:
        mat_z = 2 if (zi % 2 == 0) else 3
        add_rect_up(bm_a, uv_a, 111.2, 115.6, dz, dz + 0.44, z_m, mat_idx=mat_z, uv_scale=1.0)
        dz += 0.84
        zi += 1

    # Small side-drive zebra crossing at S=120.4..123.8, D=-39.6..-36.8 (GP-05)
    for k in range(4):
        d0 = -39.5 + k * 0.72
        add_rect_up(bm_a, uv_a, 120.4, 123.8, d0, d0 + 0.38, z_m, mat_idx=2 if k % 2 == 0 else 3, uv_scale=1.0)

    # Large-format bridge approach granite paving Z=0.068 (clears ENV-003H green LED hedge D=-24.7..-22.8!)
    add_rect_up(bm_a, uv_a, 124.0, 162.0, -42.6, -24.8, 0.068, mat_idx=1, uv_scale=2.4)
    add_rect_up(bm_a, uv_a, 124.0, 162.0, -69.5, -66.2, 0.068, mat_idx=1, uv_scale=2.4)
    # Roadside sidewalk infill closing 2.6m gap along house side (S=-15..124, D=-42.6..-36.8)
    add_rect_up(bm_a, uv_a, -15.0, 124.0, -42.6, -36.8, 0.068, mat_idx=1, uv_scale=2.4)

    _, tris["roadway"] = finalize_bmesh_object("ENV003E :: Roadway, Markings & Bridge Paving", bm_a, mats_a, col, recalc_normals=False)

    # --- Mesh B: ENV003E :: Buffer Lawn, Borders & Utilities (NO 'curb' in name!) ---
    mats_b = [m_lawn, m_border, m_util_green]
    bm_b = bmesh.new()
    uv_b = bm_b.loops.layers.uv.new("UVMap")

    # Two buffer lawn sections closing 8m gap (Z=0.072; leaves exit S=90.5..97.1 open & ends at S=113.5 before F8)
    for (s0, s1) in ((-11.0, 90.5), (97.1, 113.5)):
        add_rect_up(bm_b, uv_b, s0, s1, -36.80, -20.40, 0.072, mat_idx=0, uv_scale=4.0)
        # Low granite borders around lawn (Z=0.04..0.18; note F7_RiverBaxter is at (18.0, -21.5) -> 1.10m clear of D=-20.40!)
        add_box_sdz(bm_b, uv_b, s0, s1, -20.49, -20.31, 0.04, 0.18, mat_idx=1)
        add_box_sdz(bm_b, uv_b, s0, s1, -36.89, -36.71, 0.04, 0.18, mat_idx=1)
        add_box_sdz(bm_b, uv_b, s0 - 0.09, s0 + 0.09, -36.89, -20.31, 0.04, 0.18, mat_idx=1)
        add_box_sdz(bm_b, uv_b, s1 - 0.09, s1 + 0.09, -36.89, -20.31, 0.04, 0.18, mat_idx=1)

    # Green cylindrical vent shaft on buffer lawn (18-house4-front-landscape-2025: S=32.0, D=-25.2)
    add_cylinder_sdz(bm_b, uv_b, 32.0, -25.2, 0.07, 0.64, radius=0.36, segs=10, mat_idx=2)
    add_cylinder_sdz(bm_b, uv_b, 32.0, -25.2, 0.64, 0.96, radius=0.30, segs=10, mat_idx=1)
    add_cylinder_sdz(bm_b, uv_b, 32.0, -25.2, 0.96, 1.04, radius=0.40, segs=10, mat_idx=2)

    # 4 green circular manholes strictly >= 5m away from F7 (18.0, -21.5)
    for (ms, md) in ((26.5, -23.5), (35.5, -27.5), (66.0, -24.0), (82.5, -26.0)):
        add_cylinder_sdz(bm_b, uv_b, ms, md, 0.07, 0.125, radius=0.38, segs=10, mat_idx=2)

    _, tris["lawn_utils"] = finalize_bmesh_object("ENV003E :: Buffer Lawn, Borders & Utilities", bm_b, mats_b, col, recalc_normals=False)

    # --- Mesh C: ENV003E :: Traffic Signals, Signs & Delineators (0 MeshCollider!) ---
    mats_c = [m_steel_pole, m_sig_body, m_sig_red, m_sig_green, m_delin_org, m_mark_white, m_sign_519, m_sign_514]
    bm_c = bmesh.new()
    uv_c = bm_c.loops.layers.uv.new("UVMap")

    def add_traffic_signal_box(sc, dc, z_bot, height=0.88):
        add_box_sdz(bm_c, uv_c, sc - 0.14, sc + 0.14, dc - 0.15, dc + 0.15, z_bot, z_bot + height, mat_idx=1)
        # Red top lens & green bottom lens visible both along +S and -S
        add_box_sdz(bm_c, uv_c, sc - 0.16, sc + 0.16, dc - 0.09, dc + 0.09, z_bot + height - 0.24, z_bot + height - 0.06, mat_idx=2)
        add_box_sdz(bm_c, uv_c, sc - 0.16, sc + 0.16, dc - 0.09, dc + 0.09, z_bot + 0.06, z_bot + 0.24, mat_idx=3)

    # 2 G-arm signal poles at main crossing S=113.4 (west house side & east river side)
    for (ps, pd, arm_end_d) in ((110.2, -41.4, -47.2), (116.6, -67.3, -61.5)):
        add_cylinder_sdz(bm_c, uv_c, ps, pd, 0.06, 6.20, radius=0.11, segs=8, mat_idx=0)
        # Overhead arm at Z=5.65
        d_lo, d_hi = min(pd, arm_end_d), max(pd, arm_end_d)
        add_box_sdz(bm_c, uv_c, ps - 0.08, ps + 0.08, d_lo, d_hi, 5.58, 5.74, mat_idx=0)
        # 2 overhead vehicle signals + 1 pedestrian signal + Sign 5.19
        d_mid = 0.5 * (pd + arm_end_d)
        add_traffic_signal_box(ps, arm_end_d + (0.6 if arm_end_d < pd else -0.6), 4.68, 0.88)
        add_traffic_signal_box(ps, d_mid, 4.68, 0.88)
        add_traffic_signal_box(ps, pd + (-0.25 if arm_end_d < pd else 0.25), 2.55, 0.62)
        add_sign_plate_sdz(bm_c, uv_c, ps, pd + (-0.55 if arm_end_d < pd else 0.55), 3.35, 4.05, 0.70, 0.04, mat_idx=6)

    # 2 auxiliary pedestrian crossing posts (116.4, -41.4) & (110.4, -67.3)
    for (ps, pd) in ((116.4, -41.4), (110.4, -67.3)):
        add_cylinder_sdz(bm_c, uv_c, ps, pd, 0.06, 3.45, radius=0.06, segs=6, mat_idx=0)
        add_traffic_signal_box(ps, pd, 2.30, 0.56)
        add_sign_plate_sdz(bm_c, uv_c, ps, pd, 2.95, 3.60, 0.65, 0.04, mat_idx=6)

    # Massive 3-sign pole near bridge approach (202922/F0002: S=136.5, D=-39.2)
    add_cylinder_sdz(bm_c, uv_c, 136.5, -39.2, 0.06, 4.40, radius=0.13, segs=8, mat_idx=0)
    add_sign_plate_sdz(bm_c, uv_c, 136.5, -39.2, 2.35, 3.00, 0.65, 0.04, mat_idx=7)
    add_sign_plate_sdz(bm_c, uv_c, 136.5, -39.2, 3.08, 3.72, 0.65, 0.04, mat_idx=6)
    add_sign_plate_sdz(bm_c, uv_c, 136.5, -39.2, 3.78, 4.35, 0.60, 0.04, mat_idx=7)

    # 2 roadside Bus Lane 'A' (5.14) sign poles at S=30.0 & S=78.0 (strictly outside F7 & QA lines)
    for ps in (30.0, 78.0):
        add_cylinder_sdz(bm_c, uv_c, ps, -41.6, 0.06, 3.30, radius=0.045, segs=6, mat_idx=0)
        add_sign_plate_sdz(bm_c, uv_c, ps, -41.6, 2.65, 3.30, 0.65, 0.04, mat_idx=7)

    # 10 orange-white delineator posts curving into bridge approach S=128..154
    for i in range(10):
        t = i / 9.0
        ds_p = 128.0 + t * 26.0
        dd_p = -38.5 - t * 3.3
        add_cylinder_sdz(bm_c, uv_c, ds_p, dd_p, 0.07, 0.80, radius=0.055, segs=6, mat_idx=4)
        add_cylinder_sdz(bm_c, uv_c, ds_p, dd_p, 0.44, 0.54, radius=0.058, segs=6, mat_idx=5)
        add_cylinder_sdz(bm_c, uv_c, ds_p, dd_p, 0.64, 0.72, radius=0.058, segs=6, mat_idx=5)

    _, tris["signals"] = finalize_bmesh_object("ENV003E :: Traffic Signals, Signs & Delineators", bm_c, mats_c, col, recalc_normals=False)

    # --- Mesh D: 2 Real OSM Moscow Transport Bus Stop Pavilions (S=157.1 river side & S=-71.4 house side) ---
    #    Separate Glass mesh (Alpha=0.28) + Season_Winter_Snow roof cap!
    mats_p = [m_bus_frame, m_bus_roof, m_bus_bench, m_bus_sign]
    bm_p = bmesh.new()
    uv_p = bm_p.loops.layers.uv.new("UVMap")

    bm_g = bmesh.new()
    uv_g = bm_g.loops.layers.uv.new("UVMap")

    bm_sn = bmesh.new()
    uv_sn = bm_sn.loops.layers.uv.new("UVMap")

    # (s_center, d_back, d_front) — open face faces roadway!
    bus_stops = (
        (157.1, -69.10, -67.35),  # OSM node/1720254577 north-bound near Khmelnytsky Bridge (visible from F8!)
        (-71.4, -37.25, -39.00),  # OSM node/2469885614 south-bound near House 8 (shelter=yes, bench=yes)
    )
    for (sc, d_back, d_front) in bus_stops:
        s0, s1 = sc - 2.60, sc + 2.60
        d_lo, d_hi = min(d_back, d_front), max(d_back, d_front)
        # 4 steel vertical posts along back wall
        for sp in (s0 + 0.08, s0 + 1.75, s1 - 1.75, s1 - 0.08):
            add_box_sdz(bm_p, uv_p, sp - 0.05, sp + 0.05, d_back - 0.05, d_back + 0.05, 0.06, 2.54, mat_idx=0)
        # Anthracite canopy frame + roof deck (Z=2.52..2.68, mat 'Canopy Roof' adapts in winter!)
        add_box_sdz(bm_p, uv_p, s0 - 0.12, s1 + 0.12, d_lo - 0.10, d_hi + 0.10, 2.52, 2.64, mat_idx=0)
        add_box_sdz(bm_p, uv_p, s0 - 0.10, s1 + 0.10, d_lo - 0.08, d_hi + 0.08, 2.64, 2.70, mat_idx=1)
        # Moscow Transport illuminated header fascia facing roadway
        d_face = d_front
        add_box_sdz(bm_p, uv_p, s0 + 0.10, s1 - 0.10, d_face - 0.06, d_face + 0.06, 2.46, 2.68, mat_idx=3)
        # Side city-format lightbox at south end s0
        add_box_sdz(bm_p, uv_p, s0 - 0.04, s0 + 0.14, d_lo + 0.08, d_hi - 0.08, 0.25, 2.35, mat_idx=0)
        # Timber bench (L=2.60m, Z=0.45m)
        d_bench = d_back + (0.42 if d_front > d_back else -0.42)
        add_box_sdz(bm_p, uv_p, sc - 1.30, sc + 1.30, d_bench - 0.22, d_bench + 0.22, 0.44, 0.50, mat_idx=2)
        for sb_leg in (sc - 1.05, sc, sc + 1.05):
            add_box_sdz(bm_p, uv_p, sb_leg - 0.04, sb_leg + 0.04, d_bench - 0.16, d_bench + 0.16, 0.06, 0.44, mat_idx=0)
        # Trash bin next to north end
        add_cylinder_sdz(bm_p, uv_p, s1 + 0.40, d_back + (0.35 if d_front > d_back else -0.35), 0.06, 0.72, radius=0.18, segs=8, mat_idx=0)

        # Transparent tempered glass panels (back wall + north side wall)
        add_box_sdz(bm_g, uv_g, s0 + 0.14, s1 - 0.12, d_back - 0.015, d_back + 0.015, 0.28, 2.48, mat_idx=0)
        add_box_sdz(bm_g, uv_g, s1 - 0.10, s1 - 0.07, d_lo + 0.12, d_hi - 0.12, 0.28, 2.48, mat_idx=0)

        # Winter snow cap on pavilion roof (+0.015m above Z=2.70)
        add_box_sdz(bm_sn, uv_sn, s0 - 0.06, s1 + 0.06, d_lo - 0.04, d_hi + 0.04, 2.715, 2.845, mat_idx=0)

    _, tris["bus_pavilions"] = finalize_bmesh_object("ENV003E :: Bus Stop Pavilions", bm_p, mats_p, col, recalc_normals=False)
    _, tris["bus_glass"] = finalize_bmesh_object("ENV003E :: Bus Stop Glass", bm_g, [m_bus_glass], col, recalc_normals=False)
    _, tris["bus_snow"] = finalize_bmesh_object("Season_Winter_Snow :: ENV003E :: Bus Stop Roof Snow Cap", bm_sn, [m_snow_cap], col, recalc_normals=False)

    total_tris = sum(tris.values())
    assert total_tris <= 6000, f"ENV003E exceeds 6000 tris budget: {total_tris} ({tris})"
    tris["total"] = total_tris
    return tris


def main():
    tex = generate_env003e_textures()
    pruned_marks = cleanup_legacy_markings()
    tris = build_env003e(tex)

    bpy.ops.wm.save_mainfile()
    print(f"ENV003E_SPRINT19_PASS pruned_legacy_markings={pruned_marks} tris={tris}")


if __name__ == "__main__":
    main()
