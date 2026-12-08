"""Sprint 18 (S18-01 YARD-022): Northern perimeter cleanup, north gable 2F balcony surgery,
Ballerinas Thuja cone duplicate removal, YARD017 0.73m lawn overlap trim,
and 4K-calibrated Building 2A (sand brick, closed 10-voussoir arches, dentils, burgundy mullions,
3 western trims, SE downspout), dark-concrete Rotunda & dark-blue stepped fence to YARD035.

Strictly does NOT duplicate YARD-035 (NE gate/vent/signs 3.1 & 3.27) or ENV-003G.
Run headless:
  blender --factory-startup --python-exit-code 1 -b ArtSource/Blender/District/DorogomilovoUnified.blend \
    --python Tools/build_sprint18_yard022_north_cleanup_blender.py
"""
import math
import os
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
os.makedirs(TEX_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Pure-Python PNG texture generator (light-sand brick 2A + raw dark concrete)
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


def generate_yard022_textures() -> dict:
    out = {}

    # 1. Building 2A Light-Sand Brick (4K ref 093639/F0002-F0004: warm sand ~204,174,138)
    w, h = 512, 512
    bc = bytearray(w * h * 3)
    nm = bytearray(w * h * 3)
    rows, cols = 16, 8
    rh, cw = h // rows, w // cols
    heights = [0.0] * (w * h)
    for y in range(h):
        r = y // rh
        ly = y % rh
        shift = (cw // 2) if (r % 2 == 1) else 0
        for x in range(w):
            sx = (x + shift) % w
            c = sx // cw
            lx = sx % cw
            mortar = (ly < 2) or (lx < 2)
            idx = (y * w + x) * 3
            if mortar:
                m_var = (_hash2(x, y) - 0.5) * 14.0
                bc[idx] = _clamp_u8(168 + m_var)
                bc[idx + 1] = _clamp_u8(158 + m_var)
                bc[idx + 2] = _clamp_u8(146 + m_var)
                heights[y * w + x] = 0.12
            else:
                b_var = (_hash2(c * 17 + r * 31, r * 13 + 7) - 0.5) * 26.0
                grain = (_hash2(x, y) - 0.5) * 12.0
                # Slight darker weathering blotches like 093639/F0003
                patch = -12.0 if _hash2(c + 3, r // 2 + 11) > 0.84 else 0.0
                bc[idx] = _clamp_u8(204 + b_var + grain + patch)
                bc[idx + 1] = _clamp_u8(172 + b_var * 0.85 + grain + patch * 0.9)
                bc[idx + 2] = _clamp_u8(136 + b_var * 0.70 + grain + patch * 0.8)
                heights[y * w + x] = 0.78 + grain * 0.008

    for y in range(h):
        ym = (y - 1) % h
        yp = (y + 1) % h
        for x in range(w):
            xm = (x - 1) % w
            xp = (x + 1) % w
            dx = (heights[y * w + xp] - heights[y * w + xm]) * 3.0
            dy = (heights[yp * w + x] - heights[ym * w + x]) * 3.0
            dz = 1.0
            inv = 1.0 / math.sqrt(dx * dx + dy * dy + dz * dz)
            idx = (y * w + x) * 3
            nm[idx] = _clamp_u8((-dx * inv * 0.5 + 0.5) * 255)
            nm[idx + 1] = _clamp_u8((-dy * inv * 0.5 + 0.5) * 255)
            nm[idx + 2] = _clamp_u8((dz * inv * 0.5 + 0.5) * 255)

    p_sb = os.path.join(TEX_DIR, "ENV003B_2A_SandBrick_BaseColor.png")
    p_sbn = os.path.join(TEX_DIR, "ENV003B_2A_SandBrick_Normal.png")
    _write_png_rgb(p_sb, w, h, bc)
    _write_png_rgb(p_sbn, w, h, nm)
    out["sand_bc"] = p_sb
    out["sand_n"] = p_sbn

    # 2. Rotunda Raw Dark Weathered Concrete (093639/F0002)
    w2, h2 = 256, 256
    rc = bytearray(w2 * h2 * 3)
    rn = bytearray(w2 * h2 * 3)
    hmap = [0.0] * (w2 * h2)
    for y in range(h2):
        streak = (_hash2(y // 4, 91) - 0.5) * 14.0
        for x in range(w2):
            coarse = (_hash2(x // 8, y // 8) - 0.5) * 22.0
            fine = (_hash2(x, y) - 0.5) * 16.0
            v = 112.0 + coarse + fine + streak * 0.4
            idx = (y * w2 + x) * 3
            rc[idx] = _clamp_u8(v - 2.0)
            rc[idx + 1] = _clamp_u8(v)
            rc[idx + 2] = _clamp_u8(v + 3.0)
            hmap[y * w2 + x] = (v - 80.0) / 80.0
    for y in range(h2):
        ym = (y - 1) % h2
        yp = (y + 1) % h2
        for x in range(w2):
            xm = (x - 1) % w2
            xp = (x + 1) % w2
            dx = (hmap[y * w2 + xp] - hmap[y * w2 + xm]) * 1.8
            dy = (hmap[yp * w2 + x] - hmap[ym * w2 + x]) * 1.8
            inv = 1.0 / math.sqrt(dx * dx + dy * dy + 1.0)
            idx = (y * w2 + x) * 3
            rn[idx] = _clamp_u8((-dx * inv * 0.5 + 0.5) * 255)
            rn[idx + 1] = _clamp_u8((-dy * inv * 0.5 + 0.5) * 255)
            rn[idx + 2] = _clamp_u8((inv * 0.5 + 0.5) * 255)

    p_rc = os.path.join(TEX_DIR, "ENV003B_Rotunda_Concrete_BaseColor.png")
    p_rcn = os.path.join(TEX_DIR, "ENV003B_Rotunda_Concrete_Normal.png")
    _write_png_rgb(p_rc, w2, h2, rc)
    _write_png_rgb(p_rcn, w2, h2, rn)
    out["rot_bc"] = p_rc
    out["rot_n"] = p_rcn

    return out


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


def make_mat(name: str, color=(0.5, 0.5, 0.5), roughness=0.75, metallic=0.0, tex_bc=None, tex_n=None, bump_strength=0.5):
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

    if tex_bc and os.path.exists(tex_bc):
        img = bpy.data.images.load(tex_bc, check_existing=True)
        img.reload()
        img.colorspace_settings.name = "sRGB"
        tex_node = nt.nodes.new("ShaderNodeTexImage")
        tex_node.image = img
        nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
    if tex_n and os.path.exists(tex_n):
        img_n = bpy.data.images.load(tex_n, check_existing=True)
        img_n.reload()
        img_n.colorspace_settings.name = "Non-Color"
        tn_node = nt.nodes.new("ShaderNodeTexImage")
        tn_node.image = img_n
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = bump_strength
        nt.links.new(tn_node.outputs["Color"], nmap.inputs["Color"])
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
    vs = [bm.verts.new(p) for p in pts]
    ds = max(0.05, s1 - s0)
    dd = max(0.05, d1 - d0)
    dz = max(0.05, z1 - z0)
    faces = [
        ([vs[0], vs[3], vs[2], vs[1]], dd, ds),
        ([vs[4], vs[5], vs[6], vs[7]], ds, dd),
        ([vs[0], vs[1], vs[5], vs[4]], ds, dz),
        ([vs[2], vs[3], vs[7], vs[6]], ds, dz),
        ([vs[1], vs[2], vs[6], vs[5]], dd, dz),
        ([vs[3], vs[0], vs[4], vs[7]], dd, dz),
    ]
    for fverts, wu, hv in faces:
        f = bm.faces.new(fverts)
        f.material_index = mat_idx
        u_max = wu / uv_scale
        v_max = hv / uv_scale
        for lp, coord in zip(f.loops, [(0, 0), (u_max, 0), (u_max, v_max), (0, v_max)]):
            lp[uv].uv = coord


def add_closed_hex_prism(bm, uv, pts8, mat_idx=0, uv_scale=0.5):
    """Build a closed 6-face hexahedron from 8 world points:
    [0..3] = front quad (CCW), [4..7] = back quad matching [0..3]."""
    vs = [bm.verts.new(p) for p in pts8]
    quads = [
        [vs[0], vs[1], vs[2], vs[3]],  # front
        [vs[7], vs[6], vs[5], vs[4]],  # back
        [vs[0], vs[4], vs[5], vs[1]],  # inner
        [vs[3], vs[2], vs[6], vs[7]],  # outer
        [vs[1], vs[5], vs[6], vs[2]],  # side1
        [vs[0], vs[3], vs[7], vs[4]],  # side0
    ]
    created = []
    for q in quads:
        f = bm.faces.new(q)
        f.material_index = mat_idx
        for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            lp[uv].uv = (c[0] * uv_scale, c[1] * uv_scale)
        created.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=created)
    return created


def add_ring_disc_sdz(bm, uv, center_s, center_d, center_z, axis_u, axis_v, normal,
                      r_outer, r_inner, depth, segs=14, mat_ring=0, mat_fill=1):
    c0 = cf.sd_to_world(center_s, center_d, center_z)
    c1 = c0 + normal * depth
    vo0, vo1, vi0, vi1 = [], [], [], []
    for k in range(segs):
        ang = 2.0 * math.pi * k / segs
        dv = axis_u * math.cos(ang) + axis_v * math.sin(ang)
        vo0.append(bm.verts.new(c0 + dv * r_outer))
        vo1.append(bm.verts.new(c1 + dv * r_outer))
        vi0.append(bm.verts.new(c0 + dv * r_inner))
        vi1.append(bm.verts.new(c1 + dv * r_inner))
    created = []
    for k in range(segs):
        kn = (k + 1) % segs
        for fv in (
            [vo1[k], vo1[kn], vi1[kn], vi1[k]],
            [vo0[k], vo0[kn], vo1[kn], vo1[k]],
            [vi1[k], vi1[kn], vi0[kn], vi0[k]],
        ):
            f = bm.faces.new(fv)
            f.material_index = mat_ring
            for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
                lp[uv].uv = c
            created.append(f)
    if mat_fill is not None:
        vc = bm.verts.new(c0 + normal * (depth * 0.35))
        for k in range(segs):
            kn = (k + 1) % segs
            f = bm.faces.new([vc, vi0[k], vi0[kn]])
            f.material_index = mat_fill
            for lp in f.loops:
                lp[uv].uv = (0.5, 0.5)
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


def finalize_bmesh_object(name: str, bm, mats: list, col):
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
# Step 1: Delete parasitic north 1.80m walls from BOTH YARD010B & House4 courtyard
# ---------------------------------------------------------------------------
def remove_north_parasitic_walls() -> dict:
    report = {}
    for oname in ("YARD010B :: OSM boundary walls", "House4 courtyard — Concrete"):
        obj = bpy.data.objects.get(oname)
        if obj is None or obj.type != "MESH":
            report[oname] = -1
            continue
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        to_del = []
        for f in bm.faces:
            cw = mw @ f.calc_center_median()
            s, d, z = cf.world_to_sdz(cw)
            if s > 50.0:
                to_del.append(f)
        removed = len(to_del)
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
            loose_v = [v for v in bm.verts if not v.link_faces]
            if loose_v:
                bmesh.ops.delete(bm, geom=loose_v, context="VERTS")
            bm.to_mesh(obj.data)
            obj.data.update()
        bm.free()
        report[oname] = removed
    return report


# ---------------------------------------------------------------------------
# Step 2: Delete inherited right 2F balcony on North Gable (4 legacy meshes, 131 faces)
#         and rebuild H4010B :: North Gable Balcony & ACs (+2F glass/sill, 2+1 ACs, NE trim)
# ---------------------------------------------------------------------------
def fix_north_gable_balcony_and_h4010b() -> dict:
    balc_cuts = {}
    targets = ("House4 facade — Brown frame", "House4 facade — Concrete", "House4 facade — Glass dark", "House4 facade — Frame")
    for oname in targets:
        obj = bpy.data.objects.get(oname)
        if obj is None or obj.type != "MESH":
            balc_cuts[oname] = 0
            continue
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        to_del = []
        for f in bm.faces:
            cw = mw @ f.calc_center_median()
            s, d, z = cf.world_to_sdz(cw)
            # Strictly 2F right balcony: S>116.10, D in [-4.86, -2.41], Z in [3.70, 7.15] (preserves 3F sill Z>=7.2!)
            if s > 116.10 and (-4.86 <= d <= -2.41) and (3.70 <= z <= 7.15):
                to_del.append(f)
        removed = len(to_del)
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
            loose_v = [v for v in bm.verts if not v.link_faces]
            if loose_v:
                bmesh.ops.delete(bm, geom=loose_v, context="VERTS")
            bm.to_mesh(obj.data)
            obj.data.update()
        bm.free()
        balc_cuts[oname] = removed

    # Rebuild H4010B :: North Gable Balcony & ACs
    col = get_or_create_collection("H4010B :: North Gable & Doorway Cutouts")
    m_balc_brown = bpy.data.materials.get("H4010B :: North Balcony Brown") or make_mat("H4010B :: North Balcony Brown", color=(0.11, 0.07, 0.05), roughness=0.58, metallic=0.15)
    m_glass = bpy.data.materials.get("H4010A :: Storefront Glass") or make_mat("H4010B :: Dark Balcony Glass", color=(0.05, 0.07, 0.10), roughness=0.12, metallic=0.30)
    m_ac_white = bpy.data.materials.get("H4010A :: AC Unit White") or make_mat("H4010B :: AC Unit White", color=(0.74, 0.74, 0.72), roughness=0.50, metallic=0.15)
    m_frame_dark = bpy.data.materials.get("H4010B :: North Dark Trim") or make_mat("H4010B :: North Dark Trim", color=(0.03, 0.03, 0.035), roughness=0.42, metallic=0.35)
    m_sill_white = make_mat("H4010B :: Window Sill White", color=(0.76, 0.76, 0.74), roughness=0.45, metallic=0.20)
    # Use existing House4 Glass material if available for 2F right window night emission parity, else dark glass
    m_win_glass = bpy.data.materials.get("Glass") or m_glass

    mats_nd = [m_balc_brown, m_glass, m_ac_white, m_frame_dark, m_sill_white, m_win_glass]
    bm_d = bmesh.new()
    uv_d = bm_d.loops.layers.uv.new("UVMap")
    SN = 116.16

    # 1. Single dark 2nd-floor enclosed balcony on LEFT axis D=[-9.00, -6.00]
    add_box_sdz(bm_d, uv_d, SN, SN + 0.96, -9.00, -6.00, 3.74, 3.88, mat_idx=3)
    add_box_sdz(bm_d, uv_d, SN, SN + 0.96, -9.00, -6.00, 3.88, 4.85, mat_idx=0)
    add_box_sdz(bm_d, uv_d, SN + 0.04, SN + 0.92, -8.94, -6.06, 4.85, 6.38, mat_idx=1)
    add_box_sdz(bm_d, uv_d, SN, SN + 1.02, -9.06, -5.94, 6.38, 6.48, mat_idx=0)
    for dm in (-8.96, -8.22, -7.50, -6.78, -6.04):
        add_box_sdz(bm_d, uv_d, SN + 0.90, SN + 0.97, dm - 0.03, dm + 0.03, 4.85, 6.38, mat_idx=0)

    # 2. Glazing + sill for uncovered right 2F window (behind removed right balcony, D=[-4.36, -2.90], Z=[4.56, 6.20])
    add_box_sdz(bm_d, uv_d, SN + 0.10, SN + 0.16, -4.28, -2.98, 4.68, 6.18, mat_idx=5)
    add_box_sdz(bm_d, uv_d, SN + 0.06, SN + 0.30, -4.36, -2.90, 4.56, 4.64, mat_idx=4)

    # 3. 2 White ACs below left balcony + 1 White AC right of right 1F window (182941/F0002-F0003)
    for (d0, d1, z0, z1) in (
        (-8.25, -7.45, 2.92, 3.46),
        (-7.15, -6.35, 2.92, 3.46),
        (-1.65, -0.85, 2.92, 3.46),
    ):
        add_box_sdz(bm_d, uv_d, SN + 0.04, SN + 0.40, d0, d1, z0, z1, mat_idx=2)
        add_box_sdz(bm_d, uv_d, SN + 0.39, SN + 0.42, d0 + 0.08, d0 + 0.48, z0 + 0.08, z1 - 0.08, mat_idx=3)

    # 4. NE Storefront return trimmed cleanly to D=[-12.68, -9.20], aligned with H4010E frieze (Z=3.36..3.96)
    add_box_sdz(bm_d, uv_d, SN, SN + 0.30, -12.68, -9.20, 0.00, 0.22, mat_idx=3)
    add_box_sdz(bm_d, uv_d, SN, SN + 0.26, -12.66, -9.24, 0.22, 3.36, mat_idx=1)
    add_box_sdz(bm_d, uv_d, SN, SN + 0.42, -12.68, -9.16, 3.36, 3.96, mat_idx=3)

    _, t_nd = finalize_bmesh_object("H4010B :: North Gable Balcony & ACs", bm_d, mats_nd, col)
    return {"balc_cuts": balc_cuts, "h4010b_tris": t_nd}


# ---------------------------------------------------------------------------
# Step 3: Remove legacy Conical Thuja duplicate in YARD017 (preserve YARD036!)
#         + trim 0.73m lawn/rotunda overlap in YARD017 :: Courtyard Central Lawn
# ---------------------------------------------------------------------------
def cleanup_yard017_thuja_and_lawn() -> dict:
    # 3A. Remove 30 Thuja cone faces ONLY inside YARD017 :: Footpath, Thuja, Birch Curb & South Backboard
    fp_obj = bpy.data.objects.get("YARD017 :: Footpath, Thuja, Birch Curb & South Backboard")
    thuja_removed = 0
    if fp_obj is not None and fp_obj.type == "MESH":
        thuja_slot_idxs = [i for i, m in enumerate(fp_obj.data.materials) if m and m.name == "YARD017 :: Conical Thuja Foliage"]
        if thuja_slot_idxs:
            bm = bmesh.new()
            bm.from_mesh(fp_obj.data)
            to_del = [f for f in bm.faces if f.material_index in thuja_slot_idxs]
            thuja_removed = len(to_del)
            if to_del:
                bmesh.ops.delete(bm, geom=to_del, context="FACES")
                loose_v = [v for v in bm.verts if not v.link_faces]
                if loose_v:
                    bmesh.ops.delete(bm, geom=loose_v, context="VERTS")
                bm.to_mesh(fp_obj.data)
                fp_obj.data.update()
            bm.free()

    # Safety assert: verify YARD036 real Thuja still intact!
    y36 = bpy.data.objects.get("YARD036 :: North Alley A08, Vent Columns, Leaning Tree & Evergreen Thuja")
    assert y36 is not None, "YARD036 missing!"
    y36_thuja_faces = sum(
        1 for p in y36.data.polygons
        if p.material_index < len(y36.data.materials)
        and y36.data.materials[p.material_index]
        and y36.data.materials[p.material_index].name == "YARD017 :: Conical Thuja Foliage"
    )
    assert y36_thuja_faces >= 10, f"YARD036 real Thuja unexpectedly lost! faces={y36_thuja_faces}"

    # 3B. Trim north lawn overlap in YARD017 :: Courtyard Central Lawn (S > 70, D > 36.85 -> D = 36.85)
    lawn_obj = bpy.data.objects.get("YARD017 :: Courtyard Central Lawn")
    lawn_verts_trimmed = 0
    if lawn_obj is not None and lawn_obj.type == "MESH":
        mw = lawn_obj.matrix_world
        mwi = mw.inverted()
        for v in lawn_obj.data.vertices:
            pw = mw @ v.co
            s, d, z = cf.world_to_sdz(pw)
            if s > 70.0 and d > 36.85:
                v.co = mwi @ cf.sd_to_world(s, 36.85, z)
                lawn_verts_trimmed += 1
        lawn_obj.data.update()

    return {
        "yard017_thuja_removed": thuja_removed,
        "yard036_thuja_preserved": y36_thuja_faces,
        "yard017_lawn_verts_trimmed": lawn_verts_trimmed,
    }


# ---------------------------------------------------------------------------
# Step 4: Recalibrate ENV003B (2A sand brick, closed 10-voussoir arches,
#         burgundy radial mullions, dentils, 3 western trims, SE downspout,
#         dark concrete rotunda & dark-blue stepped fence to YARD035)
# ---------------------------------------------------------------------------
def rebuild_env003b_calibrated(tex: dict) -> int:
    col = get_or_create_collection("ENV003B :: Building 2A & Rotunda")

    # Reuse existing stucco/roof/glass textures from CourtyardMaps if present
    stucco_bc = os.path.join(TEX_DIR, "ENV003B_Stucco_BaseColor.png")
    stucco_n = os.path.join(TEX_DIR, "ENV003B_Stucco_Normal.png")
    roof_bc = os.path.join(TEX_DIR, "ENV003B_Roof_BaseColor.png")
    roof_n = os.path.join(TEX_DIR, "ENV003B_Roof_Normal.png")
    glass_bc = os.path.join(TEX_DIR, "H4010A_Glass_BaseColor.png")

    m_brick2a = make_mat(
        "ENV003B :: 2A Sand Brick",
        color=(0.74, 0.56, 0.39),
        roughness=0.84,
        metallic=0.0,
        tex_bc=tex["sand_bc"],
        tex_n=tex["sand_n"],
        bump_strength=0.60,
    )
    m_stucco = make_mat(
        "ENV003B :: 2A White Stucco",
        color=(0.84, 0.83, 0.80),
        roughness=0.76,
        metallic=0.0,
        tex_bc=stucco_bc if os.path.exists(stucco_bc) else None,
        tex_n=stucco_n if os.path.exists(stucco_n) else None,
        bump_strength=0.30,
    )
    m_plinth_burg = make_mat("ENV003B :: 2A Plinth Burgundy", color=(0.26, 0.11, 0.10), roughness=0.84, metallic=0.0)
    m_roof = make_mat(
        "ENV003B :: Standing Seam Roof",
        color=(0.26, 0.28, 0.31),
        roughness=0.50,
        metallic=0.40,
        tex_bc=roof_bc if os.path.exists(roof_bc) else None,
        tex_n=roof_n if os.path.exists(roof_n) else None,
        bump_strength=0.50,
    )
    m_glass_dark = make_mat(
        "ENV003B :: Arched Window Glass",
        color=(0.04, 0.05, 0.07),
        roughness=0.14,
        metallic=0.30,
        tex_bc=glass_bc if os.path.exists(glass_bc) else None,
    )
    m_frame_burg = make_mat("ENV003B :: Window Mullion Dark", color=(0.18, 0.032, 0.030), roughness=0.45, metallic=0.22)
    m_downspout = make_mat("ENV003B :: Galvanized Downspout", color=(0.42, 0.44, 0.46), roughness=0.46, metallic=0.65)
    m_fence_rail = make_mat("ENV003B :: 2A Black Fence", color=(0.05, 0.06, 0.07), roughness=0.48, metallic=0.55)

    # Rotunda materials (093639/F0002)
    m_rot_dark = make_mat(
        "ENV003B :: Rotunda Raw Concrete",
        color=(0.22, 0.23, 0.24),
        roughness=0.88,
        metallic=0.0,
        tex_bc=tex["rot_bc"],
        tex_n=tex["rot_n"],
        bump_strength=0.45,
    )
    m_rot_plinth = make_mat("ENV003B :: Rotunda Plinth Concrete", color=(0.34, 0.35, 0.36), roughness=0.86, metallic=0.0)
    m_rot_louver = make_mat("ENV003B :: Rotunda Dark Louver", color=(0.035, 0.038, 0.042), roughness=0.65, metallic=0.35)
    m_blue_fence = bpy.data.materials.get("YARD035 :: North Fence Dark Blue Metal") or make_mat(
        "YARD035 :: North Fence Dark Blue Metal", color=(0.035, 0.075, 0.19), roughness=0.42, metallic=0.55
    )

    # --- Mesh 2A: ENV003B :: Building 2A Shell (NO duplicate front retaining wall!) ---
    mats_2a = [m_brick2a, m_plinth_burg, m_stucco, m_roof]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # Main eastern arched hall: S=[108.01, 144.46], D=[40.78, 49.60]
    add_box_sdz(bm, uv, 108.01, 144.46, 40.78, 49.60, 0.00, 0.96, mat_idx=1, uv_scale=2.5)
    add_box_sdz(bm, uv, 107.94, 144.52, 40.72, 49.66, 0.96, 1.04, mat_idx=2, uv_scale=2.0)  # white plinth flashing
    add_box_sdz(bm, uv, 108.01, 144.46, 40.78, 49.60, 1.04, 9.50, mat_idx=0, uv_scale=2.4)
    # White cornice band (Z=8.32..8.95) & parapet cap
    add_box_sdz(bm, uv, 107.55, 144.90, 40.32, 49.85, 8.32, 8.95, mat_idx=2, uv_scale=2.0)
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
    for rf in (
        [vb[0], vb[1], vt[1], vt[0]],
        [vb[2], vb[3], vt[0], vt[1]],
        [vb[3], vb[0], vt[0]],
        [vb[1], vb[2], vt[1]],
    ):
        f = bm.faces.new(rf)
        f.material_index = 3
        for idx_l, lp in enumerate(f.loops):
            lp[uv].uv = [(0, 0), (4, 0), (3, 2), (1, 2)][idx_l % 4]

    # Western stepped volume: S=[106.82, 145.51], D=[49.60, 57.73], Z=[0, 11.40]
    add_box_sdz(bm, uv, 106.82, 145.51, 49.60, 57.73, 0.00, 0.96, mat_idx=1, uv_scale=2.5)
    add_box_sdz(bm, uv, 106.76, 145.57, 49.54, 57.79, 0.96, 1.04, mat_idx=2, uv_scale=2.0)
    add_box_sdz(bm, uv, 106.82, 145.51, 49.60, 57.73, 1.04, 11.20, mat_idx=0, uv_scale=2.4)
    add_box_sdz(bm, uv, 106.55, 145.78, 49.50, 57.95, 8.32, 8.95, mat_idx=2, uv_scale=2.0)
    add_box_sdz(bm, uv, 106.65, 145.68, 49.55, 57.90, 11.15, 11.40, mat_idx=3, uv_scale=3.0)

    _, t_2a_shell = finalize_bmesh_object("ENV003B :: Building 2A Shell", bm, mats_2a, col)

    # --- Mesh 2B: ENV003B :: Building 2A Arches & Trim (NO MeshCollider!) ---
    mats_2d = [m_stucco, m_glass_dark, m_frame_burg, m_fence_rail, m_downspout]
    bm_d = bmesh.new()
    uv_d = bm_d.loops.layers.uv.new("UVMap")

    arch_centers_s = [114.6, 120.4, 126.2, 132.0, 137.8]
    n_east_2a = (-cf.AXIS_OUT).normalized()
    for sc in arch_centers_s:
        # Rectangular lower glazing
        add_box_sdz(bm_d, uv_d, sc - 0.96, sc + 0.96, 40.70, 40.80, 1.08, 4.12, mat_idx=1)

        # Semicircular arch glass fan (10 segments) + 10 CLOSED 6-face 3D voussoir blocks!
        arch_r = 0.96
        z_spring = 4.12
        n_seg = 10
        for k in range(n_seg):
            a0 = math.pi * (k / float(n_seg))
            a1 = math.pi * ((k + 1) / float(n_seg))
            s_a0, z_a0 = sc + arch_r * math.cos(a0), z_spring + arch_r * math.sin(a0)
            s_a1, z_a1 = sc + arch_r * math.cos(a1), z_spring + arch_r * math.sin(a1)

            # Glass fan triangle (strictly facing east = -AXIS_OUT)
            vg = [
                bm_d.verts.new(cf.sd_to_world(sc, 40.72, z_spring)),
                bm_d.verts.new(cf.sd_to_world(s_a0, 40.72, z_a0)),
                bm_d.verts.new(cf.sd_to_world(s_a1, 40.72, z_a1)),
            ]
            fg = bm_d.faces.new(vg)
            fg.material_index = 1
            for lp in fg.loops:
                lp[uv_d].uv = (0.5, 0.5)
            bmesh.ops.recalc_face_normals(bm_d, faces=[fg])
            if fg.normal.dot(n_east_2a) < 0:
                fg.normal_flip()

            # Closed 6-face voussoir block (alternating radius + emphasized central keystone k=4,5)
            if k in (4, 5):
                r_out = arch_r + 0.48
                d_front = 40.58
            elif k % 2 == 0:
                r_out = arch_r + 0.42
                d_front = 40.62
            else:
                r_out = arch_r + 0.34
                d_front = 40.65
            d_back = 40.82
            s_o0, z_o0 = sc + r_out * math.cos(a0), z_spring + r_out * math.sin(a0)
            s_o1, z_o1 = sc + r_out * math.cos(a1), z_spring + r_out * math.sin(a1)
            pts8 = [
                cf.sd_to_world(s_a0, d_front, z_a0),
                cf.sd_to_world(s_a1, d_front, z_a1),
                cf.sd_to_world(s_o1, d_front, z_o1),
                cf.sd_to_world(s_o0, d_front, z_o0),
                cf.sd_to_world(s_a0, d_back, z_a0),
                cf.sd_to_world(s_a1, d_back, z_a1),
                cf.sd_to_world(s_o1, d_back, z_o1),
                cf.sd_to_world(s_o0, d_back, z_o0),
            ]
            add_closed_hex_prism(bm_d, uv_d, pts8, mat_idx=0, uv_scale=0.5)

            # Burgundy radial inner ring arc (r=0.55*arch_r) inside upper semicircle (093639/F0003)
            r_in1 = arch_r * 0.52
            r_in2 = arch_r * 0.58
            pts_arc = [
                cf.sd_to_world(sc + r_in1 * math.cos(a0), 40.67, z_spring + r_in1 * math.sin(a0)),
                cf.sd_to_world(sc + r_in1 * math.cos(a1), 40.67, z_spring + r_in1 * math.sin(a1)),
                cf.sd_to_world(sc + r_in2 * math.cos(a1), 40.67, z_spring + r_in2 * math.sin(a1)),
                cf.sd_to_world(sc + r_in2 * math.cos(a0), 40.67, z_spring + r_in2 * math.sin(a0)),
                cf.sd_to_world(sc + r_in1 * math.cos(a0), 40.73, z_spring + r_in1 * math.sin(a0)),
                cf.sd_to_world(sc + r_in1 * math.cos(a1), 40.73, z_spring + r_in1 * math.sin(a1)),
                cf.sd_to_world(sc + r_in2 * math.cos(a1), 40.73, z_spring + r_in2 * math.sin(a1)),
                cf.sd_to_world(sc + r_in2 * math.cos(a0), 40.73, z_spring + r_in2 * math.sin(a0)),
            ]
            add_closed_hex_prism(bm_d, uv_d, pts_arc, mat_idx=2, uv_scale=0.3)

        # 3 burgundy radial spokes in semicircular fan (45, 90, 135 deg)
        for deg in (45.0, 90.0, 135.0):
            rad = math.radians(deg)
            ca, sa = math.cos(rad), math.sin(rad)
            tx, tz = -sa * 0.025, ca * 0.025
            r0, r1 = 0.0, arch_r - 0.02
            pts_sp = [
                cf.sd_to_world(sc + r0 * ca - tx, 40.67, z_spring + r0 * sa - tz),
                cf.sd_to_world(sc + r1 * ca - tx, 40.67, z_spring + r1 * sa - tz),
                cf.sd_to_world(sc + r1 * ca + tx, 40.67, z_spring + r1 * sa + tz),
                cf.sd_to_world(sc + r0 * ca + tx, 40.67, z_spring + r0 * sa + tz),
                cf.sd_to_world(sc + r0 * ca - tx, 40.73, z_spring + r0 * sa - tz),
                cf.sd_to_world(sc + r1 * ca - tx, 40.73, z_spring + r1 * sa - tz),
                cf.sd_to_world(sc + r1 * ca + tx, 40.73, z_spring + r1 * sa + tz),
                cf.sd_to_world(sc + r0 * ca + tx, 40.73, z_spring + r0 * sa + tz),
            ]
            add_closed_hex_prism(bm_d, uv_d, pts_sp, mat_idx=2, uv_scale=0.3)

        # Burgundy vertical & horizontal mullions in lower rectangular window
        for ms in (sc - 0.34, sc + 0.34):
            add_box_sdz(bm_d, uv_d, ms - 0.03, ms + 0.03, 40.67, 40.73, 1.08, 4.12, mat_idx=2)
        for mz in (1.75, 2.50, 3.30, 4.12):
            add_box_sdz(bm_d, uv_d, sc - 0.96, sc + 0.96, 40.67, 40.73, mz - 0.03, mz + 0.03, mat_idx=2)

        # Gibbs rusticated alternating white jamb blocks
        for side in (-1.0, 1.0):
            for bi in range(6):
                zb0 = 1.05 + bi * 0.51
                zb1 = zb0 + 0.45
                bw = 0.46 if (bi % 2 == 0) else 0.30
                x0 = sc + side * 0.96
                x1 = x0 + side * bw
                add_box_sdz(bm_d, uv_d, x0, x1, 40.63, 40.80, zb0, zb1, mat_idx=0)
        add_box_sdz(bm_d, uv_d, sc - 1.38, sc + 1.38, 40.58, 40.80, 0.98, 1.10, mat_idx=0)

        # Blind white circular medallion above arch
        add_ring_disc_sdz(
            bm_d, uv_d, sc, 40.78, 6.80,
            cf.AXIS_ALONG, cf.UP, n_east_2a,
            r_outer=0.72, r_inner=0.52, depth=0.10, segs=14,
            mat_ring=0, mat_fill=0,
        )

    # Continuous white 3D dentil row under cornice (093639/F0003: Z=8.10..8.32, step 0.46m)
    s_dent = 108.15
    while s_dent <= 144.25:
        add_box_sdz(bm_d, uv_d, s_dent - 0.09, s_dent + 0.09, 40.48, 40.78, 8.10, 8.32, mat_idx=0)
        s_dent += 0.48
    d_dent = 40.95
    while d_dent <= 49.45:
        add_box_sdz(bm_d, uv_d, 107.70, 108.01, d_dent - 0.09, d_dent + 0.09, 8.10, 8.32, mat_idx=0)
        d_dent += 0.48

    # South Gable of 2A (S = 108.01): 2 lower windows with white rusticated crown trims + keystones + 2 portholes
    n_south_2a = (-cf.AXIS_ALONG).normalized()
    for dc in (43.30, 47.20):
        add_box_sdz(bm_d, uv_d, 107.94, 108.03, dc - 0.56, dc + 0.56, 1.40, 4.05, mat_idx=1)
        add_box_sdz(bm_d, uv_d, 107.88, 108.03, dc - 0.72, dc + 0.72, 1.32, 1.44, mat_idx=0)  # sill
        # White rusticated crown lintel + raised keystone (093639/F0003)
        add_box_sdz(bm_d, uv_d, 107.86, 108.03, dc - 0.74, dc + 0.74, 4.04, 4.46, mat_idx=0)
        add_box_sdz(bm_d, uv_d, 107.82, 108.03, dc - 0.16, dc + 0.16, 4.00, 4.58, mat_idx=0)  # keystone
        add_box_sdz(bm_d, uv_d, 107.89, 108.03, dc - 0.70, dc - 0.54, 1.40, 4.05, mat_idx=0)
        add_box_sdz(bm_d, uv_d, 107.89, 108.03, dc + 0.54, dc + 0.70, 1.40, 4.05, mat_idx=0)
        add_ring_disc_sdz(
            bm_d, uv_d, 108.01, dc, 6.75,
            cf.AXIS_OUT, cf.UP, n_south_2a,
            r_outer=0.68, r_inner=0.48, depth=0.11, segs=14,
            mat_ring=0, mat_fill=1,
        )

    # 3rd white rusticated trim on lower window of stepped western wing (S=106.82, D=53.60) + 2 upper narrow windows
    add_box_sdz(bm_d, uv_d, 106.74, 106.84, 53.08, 54.12, 1.40, 3.85, mat_idx=1)
    add_box_sdz(bm_d, uv_d, 106.66, 106.84, 52.92, 54.28, 3.84, 4.26, mat_idx=0)
    add_box_sdz(bm_d, uv_d, 106.62, 106.84, 53.44, 53.76, 3.80, 4.38, mat_idx=0)  # keystone
    add_box_sdz(bm_d, uv_d, 106.70, 106.84, 52.96, 54.24, 1.30, 1.42, mat_idx=0)
    for zw0, zw1 in ((4.8, 7.1), (9.2, 10.4)):
        add_box_sdz(bm_d, uv_d, 106.74, 106.84, 53.1, 54.1, zw0, zw1, mat_idx=1)
        add_box_sdz(bm_d, uv_d, 106.70, 106.84, 52.98, 54.22, zw0 - 0.10, zw0 + 0.02, mat_idx=0)

    # SE corner galvanized downspout (093639/F0003: S=108.01, D=40.78, Z=0.20..8.95)
    add_cylinder_sdz(bm_d, uv_d, 107.92, 40.66, 0.35, 8.92, radius=0.06, segs=8, mat_idx=4)
    add_box_sdz(bm_d, uv_d, 107.82, 108.02, 40.54, 40.74, 8.75, 9.05, mat_idx=4)  # hopper
    add_box_sdz(bm_d, uv_d, 107.84, 107.98, 40.48, 40.72, 0.18, 0.38, mat_idx=4)  # lower spout elbow

    # Perimeter roof safety railing on main 2A parapet
    add_box_sdz(bm_d, uv_d, 108.05, 144.40, 40.76, 40.82, 10.16, 10.22, mat_idx=3)
    add_box_sdz(bm_d, uv_d, 108.05, 108.11, 40.76, 49.55, 10.16, 10.22, mat_idx=3)
    for i in range(13):
        sp_r = 108.1 + i * 3.02
        add_box_sdz(bm_d, uv_d, sp_r - 0.02, sp_r + 0.02, 40.76, 40.82, 9.54, 10.22, mat_idx=3)

    _, t_2a_det = finalize_bmesh_object("ENV003B :: Building 2A Arches & Trim", bm_d, mats_2d, col)

    # --- Mesh 2C: ENV003B :: Rotunda Shell (raw dark concrete, 1.25m plinth, louvers, flared cornice, blue stepped fence) ---
    mats_rot = [m_rot_plinth, m_rot_dark, m_rot_louver, m_roof, m_blue_fence]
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

    # 1. High solid plinth Z=0.00..1.25m (093639/F0002)
    add_oct_prism(0.00, 1.25, R_ROT + 0.08, R_ROT + 0.08, mat_side=0, mat_top=1)
    # 2. Recessed dark louvered drum Z=1.25..4.15m
    add_oct_prism(1.25, 4.15, R_ROT - 0.16, R_ROT - 0.16, mat_side=2, mat_top=None)
    # Horizontal dark louver slats around drum (8 tiers)
    for lz in (1.55, 1.90, 2.25, 2.60, 2.95, 3.30, 3.65, 3.95):
        add_oct_prism(lz, lz + 0.07, R_ROT - 0.07, R_ROT - 0.12, mat_side=2, mat_top=None)
    # 3. Massive dark-concrete corner pilasters Z=1.25..4.15m
    for i in range(N_SIDES):
        ang = 2.0 * math.pi * (i + 0.5) / N_SIDES
        dv = cf.AXIS_ALONG * math.cos(ang) + cf.AXIS_OUT * math.sin(ang)
        p_c = rot_center + dv * (R_ROT - 0.02)
        ps, pd, _ = cf.world_to_sdz(p_c)
        add_box_sdz(bm_r, uv_r, ps - 0.24, ps + 0.24, pd - 0.24, pd + 0.24, 1.25, 4.15, mat_idx=1)
    # 4. Flared conical dark-concrete cornice Z=4.15..4.95m (R=3.02 -> 3.48m, 093639/F0002!)
    add_oct_prism(4.15, 4.95, R_ROT + 0.07, R_ROT + 0.53, mat_side=1, mat_top=1)
    # 5. Low-pitch dark cap roof Z=4.95..5.35m (satisfies 4.0 <= Z_max <= 7.2)
    v_eave = []
    for i in range(N_SIDES):
        ang = 2.0 * math.pi * (i + 0.5) / N_SIDES
        dv = cf.AXIS_ALONG * math.cos(ang) + cf.AXIS_OUT * math.sin(ang)
        v_eave.append(bm_r.verts.new(rot_center + dv * (R_ROT + 0.55) + cf.UP * 4.95))
    v_apex = bm_r.verts.new(rot_center + cf.UP * 5.35)
    for i in range(N_SIDES):
        j = (i + 1) % N_SIDES
        fr = bm_r.faces.new([v_eave[i], v_eave[j], v_apex])
        fr.material_index = 3
        for lp, c in zip(fr.loops, [(0, 0), (2, 0), (1, 2)]):
            lp[uv_r].uv = c

    # 6. Unified dark-blue stepped fence along D=36.89 from S=90.50 cleanly to YARD035 corner S=124.80
    #    (093639/F0001-F0004: vertical pickets + stepped double top bar Z=1.92..2.18)
    s_start, s_end = 90.50, 124.80
    add_box_sdz(bm_r, uv_r, s_start, s_end, 36.85, 36.93, 0.00, 0.14, mat_idx=0)  # low curb
    add_box_sdz(bm_r, uv_r, s_start, s_end, 36.87, 36.91, 0.24, 0.30, mat_idx=4)  # bottom rail
    add_box_sdz(bm_r, uv_r, s_start, s_end, 36.87, 36.91, 1.92, 1.98, mat_idx=4)  # upper rail
    # Stepped top frame panels every ~2.85m
    panel_len = (s_end - s_start) / 12.0
    for pi in range(12):
        ps0 = s_start + pi * panel_len
        ps1 = ps0 + panel_len
        z_top = 2.18 if (pi % 2 == 0) else 2.12
        # Main posts
        add_box_sdz(bm_r, uv_r, ps0 - 0.032, ps0 + 0.032, 36.85, 36.93, 0.08, z_top, mat_idx=4)
        # Stepped top bar
        add_box_sdz(bm_r, uv_r, ps0 + 0.03, ps1 - 0.03, 36.87, 36.91, z_top - 0.04, z_top, mat_idx=4)
        # 5 vertical pickets per panel (clean silhouette, low polycount)
        for pk in range(1, 6):
            sp = ps0 + panel_len * (pk / 6.0)
            add_box_sdz(bm_r, uv_r, sp - 0.013, sp + 0.013, 36.875, 36.905, 0.14, 1.96, mat_idx=4)
    # End post at S=124.80 meeting YARD035
    add_box_sdz(bm_r, uv_r, s_end - 0.035, s_end + 0.035, 36.85, 36.93, 0.08, 2.18, mat_idx=4)

    _, t_rot = finalize_bmesh_object("ENV003B :: Rotunda Shell", bm_r, mats_rot, col)

    total_tris = t_2a_shell + t_2a_det + t_rot
    assert total_tris <= 15000, f"ENV003B exceeds 15000 tris budget: {total_tris}"
    print(f"YARD022_ENV003B_REBUILD_PASS 2a_shell={t_2a_shell} 2a_det={t_2a_det} rotunda_fence={t_rot} total_tris={total_tris}")
    return total_tris


def main():
    tex = generate_yard022_textures()
    wall_rep = remove_north_parasitic_walls()
    gable_rep = fix_north_gable_balcony_and_h4010b()
    y17_rep = cleanup_yard017_thuja_and_lawn()
    env_tris = rebuild_env003b_calibrated(tex)

    # Verify post-conditions inside Blender before saving
    for oname in ("YARD010B :: OSM boundary walls", "House4 courtyard — Concrete"):
        obj = bpy.data.objects.get(oname)
        if obj and obj.type == "MESH":
            mw = obj.matrix_world
            rem = sum(1 for p in obj.data.polygons if cf.world_to_sdz(mw @ p.center)[0] > 50.0)
            assert rem == 0, f"{oname} still has {rem} north faces S>50!"

    # Verify lawn max D for S > 70
    lawn_obj = bpy.data.objects.get("YARD017 :: Courtyard Central Lawn")
    if lawn_obj:
        mw = lawn_obj.matrix_world
        max_d_n = max(
            (cf.world_to_sdz(mw @ v.co)[1] for v in lawn_obj.data.vertices if cf.world_to_sdz(mw @ v.co)[0] > 70.0),
            default=0.0,
        )
        assert max_d_n <= 36.90, f"YARD017 north lawn still exceeds 36.90: {max_d_n:.3f}"

    bpy.ops.wm.save_mainfile()
    print(
        f"YARD022_SPRINT18_PASS walls={wall_rep} gable={gable_rep} "
        f"yard017={y17_rep} env003b_tris={env_tris}"
    )


if __name__ == "__main__":
    main()
