"""Sprint 20 (BUG-002, BUG-003, BUG-004): Atomic Blender-first P0 remediation of all 12 user live-build screenshots
in ArtSource/Blender/District/DorogomilovoUnified.blend.

Fixes:
- DEF-02: Giant floating garage snow slab, floating Cat House white cube, misplaced guard booth snow cap.
- DEF-03: Orphan low polygon poly[0] in 'House4 facade — Roof' sticking crookedly out of north gable orange ramp.
- DEF-04: Floating Radisson drum/dome, floating purple arch, floating sky beam from House 4 to Radisson,
          1-legged Europe Sq portal, flat brown monolith hedge & shared lamp-pole snow material.
- DEF-05: All primitive cylinder V-slingshots/sticks (2A, dogpark wicket on tiles -> moved to lawn, 4s2, A-08)
          replaced with real branching Sapling 'House4 Maple' instances + false green cone at 2A removed.
- DEF-06: Boilerhouse 4s2 rotated east wall alignment (1 gabled canopy over real door, archive duplicate
          'Small pitched canopy', flush plinth & brackets with 0 gap, textured door plaque instead of white box).
- DEF-07: South wicket triple sign (no XX/XXX) & keypad moved off swinging leaf onto fixed catch post (D >= 5.02).
- DEF-08: A06 boxy 3-wall bike shed rebuilt as open arched tubular steel & polycarbonate shelter + arched snow cap.
- DEF-09: All 7 H4010D downspouts moved onto verified solid brick piers (0 window hits), unified 'Light brick'
          on 'Бережковская набережная 4' matching V41, 3 floating 1F grilles removed & 1F glass PBR upgraded.
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Euler, Vector

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "Tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "Tools"))

import courtyard_frame as cf
import build_sprint18_h4010d_upper_courtyard_blender as h4010d_mod

MAPS_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"


def get_or_create_archive(scene):
    arc = bpy.data.collections.get("Archive")
    if arc is None:
        arc = bpy.data.collections.new("Archive")
        scene.collection.children.link(arc)
    arc.hide_viewport = True
    arc.hide_render = True
    return arc


def archive_object(scene, obj):
    if obj is None:
        return
    arc = get_or_create_archive(scene)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    if obj.name not in arc.objects:
        arc.objects.link(obj)
    obj.hide_viewport = True
    obj.hide_render = True


def clear_collection(scene, name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return col


def make_pbr_mat(name, base_color, roughness=0.72, metallic=0.0, alb_path=None):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if alb_path is not None and Path(alb_path).is_file():
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(alb_path), check_existing=True)
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def finalize_obj(name, bm, mats, col):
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
    tris = sum(max(1, len(p.vertices) - 2) for p in me.polygons)
    return obj, tris


def add_sd_box(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0, tile_m=1.5, full_uv_face=None):
    pts = [
        cf.sd_to_world(s0, d0, z0), cf.sd_to_world(s1, d0, z0),
        cf.sd_to_world(s1, d1, z0), cf.sd_to_world(s0, d1, z0),
        cf.sd_to_world(s0, d0, z1), cf.sd_to_world(s1, d0, z1),
        cf.sd_to_world(s1, d1, z1), cf.sd_to_world(s0, d1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    ls, ld, lz = max(0.05, abs(s1 - s0)), max(0.05, abs(d1 - d0)), max(0.05, abs(z1 - z0))
    face_defs = (
        ((0, 3, 2, 1), ls, ld, "Z-"),
        ((4, 5, 6, 7), ls, ld, "Z+"),
        ((0, 1, 5, 4), ls, lz, "D-"),
        ((2, 3, 7, 6), ls, lz, "D+"),
        ((1, 2, 6, 5), ld, lz, "S+"),
        ((3, 0, 4, 7), ld, lz, "S-"),
    )
    for idxs, ulen, vlen, tag in face_defs:
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        if full_uv_face == tag:
            uvs = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
        else:
            u1, v1 = ulen / tile_m, vlen / tile_m
            uvs = ((0.0, 0.0), (u1, 0.0), (u1, v1), (0.0, v1))
        for lp, uvp in zip(f.loops, uvs):
            lp[uv].uv = uvp


def add_cylinder_uv(bm, uv, p0, p1, r0, r1, segs=8, mat_idx=0):
    axis = p1 - p0
    length = axis.length
    if length < 1e-5:
        return
    u = axis.normalized()
    ref = Vector((0.0, 0.0, 1.0)) if abs(u.z) < 0.92 else Vector((1.0, 0.0, 0.0))
    v = u.cross(ref).normalized()
    w = u.cross(v).normalized()
    ring0, ring1 = [], []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        rad = v * math.cos(ang) + w * math.sin(ang)
        ring0.append(bm.verts.new(p0 + rad * r0))
        ring1.append(bm.verts.new(p1 + rad * r1))
    for i in range(segs):
        inext = (i + 1) % segs
        f = bm.faces.new([ring0[i], ring0[inext], ring1[inext], ring1[i]])
        f.material_index = mat_idx
        u0, u1 = i / segs, (i + 1) / segs
        for lp, uvp in zip(f.loops, ((u0, 0.0), (u1, 0.0), (u1, max(0.2, length)), (u0, max(0.2, length)))):
            lp[uv].uv = uvp
    for ring, rev in ((ring0, True), (ring1, False)):
        pts = list(reversed(ring)) if rev else list(ring)
        f = bm.faces.new(pts)
        f.material_index = mat_idx
        for lp in f.loops:
            lp[uv].uv = (0.5, 0.5)


def add_sphere_uv(bm, uv, center, radius, mat_idx=0, subdivs=1):
    ret = bmesh.ops.create_icosphere(bm, subdivisions=subdivs, radius=radius)
    verts = ret["verts"]
    for v in verts:
        v.co += center
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            for lp in f.loops:
                lp[uv].uv = (0.5, 0.5)


def strip_polygons_by_predicate(obj, pred):
    if obj is None or obj.type != "MESH":
        return 0
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    to_del = [f for f in bm.faces if pred(obj, me, f)]
    removed = len(to_del)
    if removed > 0:
        bmesh.ops.delete(bm, geom=to_del, context="FACES")
        loose = [v for v in bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context="VERTS")
        bm.to_mesh(me)
        me.update()
    bm.free()
    return removed


# ---------------------------------------------------------------------------
# 1. DEF-03: Remove orphan low polygon poly[0] in 'House4 facade — Roof'
# ---------------------------------------------------------------------------
def fix_bug002_north_ramp_orphan_roof():
    roof_obj = bpy.data.objects.get("House4 facade — Roof")
    mw = roof_obj.matrix_world if roof_obj else None
    removed = strip_polygons_by_predicate(
        roof_obj,
        lambda o, me, f: (mw @ f.calc_center_median()).z < 10.0,
    )
    # Slightly separate H4010B North Ramp Metal Roof (+0.006m Z) if present to prevent any coplanar shimmer
    ramp_obj = bpy.data.objects.get("H4010B :: North Gable Basement")
    if ramp_obj and ramp_obj.type == "MESH":
        me = ramp_obj.data
        metal_slots = {
            i for i, m in enumerate(me.materials)
            if m and "North Ramp Metal Roof" in m.name
        }
        if metal_slots:
            bm = bmesh.new()
            bm.from_mesh(me)
            moved_v = set()
            for f in bm.faces:
                if f.material_index in metal_slots:
                    for v in f.verts:
                        moved_v.add(v)
            for v in moved_v:
                v.co.z += 0.006
            bm.to_mesh(me)
            me.update()
            bm.free()
    print(f"BUG002_NORTH_RAMP_ORPHAN_ROOF_REMOVED faces_deleted={removed}")


# ---------------------------------------------------------------------------
# 2. DEF-08: Open Arched Polycarbonate Bike Shelter near A06
# ---------------------------------------------------------------------------
def bike_arch_z(d_val, d0=37.06, d1=39.19, z_eave=1.94, z_crown=2.28):
    dm = 0.5 * (d0 + d1)
    hd = max(0.1, 0.5 * (d1 - d0))
    u = max(-1.0, min(1.0, (d_val - dm) / hd))
    return z_eave + (z_crown - z_eave) * max(0.0, 1.0 - u * u)


def fix_bug003_bike_shed(scene):
    col = bpy.data.collections.get("YARD029 :: Green Garage A07, Cat House & Face2") or scene.collection
    mat_dark = bpy.data.materials.get("YARD029 :: Dark Steel Trim") or make_pbr_mat(
        "YARD029 :: Dark Steel Trim", (0.14, 0.15, 0.17), roughness=0.45, metallic=0.65
    )
    mat_poly = make_pbr_mat(
        "YARD029 :: Bike Shed Polycarbonate", (0.58, 0.65, 0.70), roughness=0.22, metallic=0.05
    )

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    bs0, bs1 = 11.25, 13.28
    bd0, bd1 = 37.10, 39.15

    # 6 slim tubular steel posts (open sides & front — zero boxy opaque walls!)
    for sx in (bs0 + 0.04, 0.5 * (bs0 + bs1), bs1 - 0.04):
        for dx in (bd0 + 0.04, bd1 - 0.04):
            add_cylinder_uv(bm, uv, cf.sd_to_world(sx, dx, 0.0), cf.sd_to_world(sx, dx, 1.95), 0.028, 0.028, 8, mat_idx=0)
        # Longitudinal top tie beam along D at eaves
        pass
    for dx in (bd0 + 0.04, bd1 - 0.04):
        add_cylinder_uv(bm, uv, cf.sd_to_world(bs0, dx, 1.93), cf.sd_to_world(bs1, dx, 1.93), 0.024, 0.024, 6, mat_idx=0)
    # 3 longitudinal purlins under arch
    for dp in (37.60, 38.125, 38.65):
        zp = bike_arch_z(dp) - 0.015
        add_cylinder_uv(bm, uv, cf.sd_to_world(bs0 - 0.05, dp, zp), cf.sd_to_world(bs1 + 0.05, dp, zp), 0.018, 0.018, 6, mat_idx=0)

    # 3 curved arch ribs + 8-segment arched polycarbonate roof shell
    segs = 8
    d_arch0, d_arch1 = bd0 - 0.04, bd1 + 0.04
    for sx in (bs0 + 0.04, 0.5 * (bs0 + bs1), bs1 - 0.04):
        for k in range(segs):
            da = d_arch0 + (d_arch1 - d_arch0) * (k / segs)
            db = d_arch0 + (d_arch1 - d_arch0) * ((k + 1) / segs)
            p0 = cf.sd_to_world(sx, da, bike_arch_z(da) - 0.01)
            p1 = cf.sd_to_world(sx, db, bike_arch_z(db) - 0.01)
            add_cylinder_uv(bm, uv, p0, p1, 0.022, 0.022, 6, mat_idx=0)

    # Curved vault roof slab (thin 3cm shell)
    s_r0, s_r1 = bs0 - 0.06, bs1 + 0.06
    for k in range(segs):
        da = d_arch0 + (d_arch1 - d_arch0) * (k / segs)
        db = d_arch0 + (d_arch1 - d_arch0) * ((k + 1) / segs)
        za0, zb0 = bike_arch_z(da), bike_arch_z(db)
        za1, zb1 = za0 + 0.030, zb0 + 0.030
        pts = [
            cf.sd_to_world(s_r0, da, za0), cf.sd_to_world(s_r1, da, za0),
            cf.sd_to_world(s_r1, db, zb0), cf.sd_to_world(s_r0, db, zb0),
            cf.sd_to_world(s_r0, da, za1), cf.sd_to_world(s_r1, da, za1),
            cf.sd_to_world(s_r1, db, zb1), cf.sd_to_world(s_r0, db, zb1),
        ]
        vs = [bm.verts.new(p) for p in pts]
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
            f = bm.faces.new([vs[i] for i in idxs])
            f.material_index = 1
            for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (1, 0.4), (0, 0.4))):
                lp[uv].uv = uvp

    # Realistic tubular wheel-holder bike rack (base rails + 4 curved wheel loops)
    for dr_rail in (37.85, 38.45):
        add_cylinder_uv(bm, uv, cf.sd_to_world(bs0 + 0.22, dr_rail, 0.03), cf.sd_to_world(bs1 - 0.22, dr_rail, 0.03), 0.020, 0.020, 6, mat_idx=0)
    for sr in (11.62, 12.05, 12.48, 12.91):
        loop_pts = [
            cf.sd_to_world(sr, 37.85, 0.03),
            cf.sd_to_world(sr, 37.90, 0.42),
            cf.sd_to_world(sr, 38.15, 0.58),
            cf.sd_to_world(sr, 38.40, 0.42),
            cf.sd_to_world(sr, 38.45, 0.03),
        ]
        for p_a, p_b in zip(loop_pts[:-1], loop_pts[1:]):
            add_cylinder_uv(bm, uv, p_a, p_b, 0.016, 0.016, 6, mat_idx=0)

    _, tris = finalize_obj("YARD029 :: Bike Shed near A06", bm, [mat_dark, mat_poly], col)
    print(f"BUG003_ARCHED_BIKE_SHED_BUILT tris={tris}")


# ---------------------------------------------------------------------------
# 3. DEF-04: Europe Square Portal/Hedge/Lamps & Grounded Radisson Accents
# ---------------------------------------------------------------------------
def fix_bug002_europe_sq_and_radisson(scene):
    # A. Rebuild ENV003H static mesh (keep Kievsky Christmas Tree intact!)
    col_env = bpy.data.collections.get("ENV003H :: Europe Square Esplanade, Radisson & Winter Tree")
    if col_env is None:
        col_env = bpy.data.collections.new("ENV003H :: Europe Square Esplanade, Radisson & Winter Tree")
        scene.collection.children.link(col_env)

    # Distinct lamp metal material (contains 'Lamp' -> NEVER turned white by SeasonController!)
    mat_lamp_iron = make_pbr_mat("ENV003H :: Esplanade Lamp Dark Iron", (0.08, 0.085, 0.095), roughness=0.42, metallic=0.68)
    mat_canopy_roof = make_pbr_mat("ENV003H :: Radisson PortCochere Roof", (0.14, 0.15, 0.16), roughness=0.48, metallic=0.55)
    mat_globe = make_pbr_mat("ENV003H :: Park Lamp Globes", (0.96, 0.94, 0.86), roughness=0.22, metallic=0.05)
    mat_green_led = make_pbr_mat("ENV003H :: Bridge Hedge Green LED", (0.18, 0.85, 0.34), roughness=0.25, metallic=0.10)
    mat_stone = make_pbr_mat("ENV003H :: Radisson Portal Stone", (0.54, 0.51, 0.47), roughness=0.76)
    mat_canopy_trim = make_pbr_mat("ENV003H :: Radisson Canopy Light", (0.94, 0.88, 0.72), roughness=0.28, metallic=0.15)
    mat_portal_sign = make_pbr_mat(
        "ENV003H :: Radisson Portal Sign", (0.95, 0.96, 0.98), roughness=0.32,
        alb_path=MAPS_DIR / "ENV003H_Radisson_PortalSign.png",
    )
    mat_hedge_twig = make_pbr_mat("ENV003H :: Bridge Hedge Twigs", (0.18, 0.15, 0.12), roughness=0.92)

    mats_static = [mat_lamp_iron, mat_globe, mat_green_led, mat_stone, mat_canopy_trim, mat_portal_sign, mat_hedge_twig, mat_canopy_roof]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Organic sculpted multi-cluster winter hedge (h=0.88..1.02m, rounded beveled profile instead of 1.55m brown brick wall!)
    # Low granite border curb under hedge
    add_sd_box(bm, uv, 127.2, 156.8, -24.08, -22.92, 0.0, 0.16, mat_idx=3, tile_m=1.5)
    n_clusters = 16
    for i in range(n_clusters):
        s_a = 127.4 + i * (29.2 / n_clusters)
        s_b = s_a + (29.2 / n_clusters) - 0.06
        h_c = 0.88 + 0.09 * math.sin(i * 1.7)
        w_off = 0.04 * math.cos(i * 2.3)
        # Beveled shrub body + rounded crown strip
        add_sd_box(bm, uv, s_a, s_b, -23.95 + w_off, -23.05 + w_off, 0.15, h_c - 0.14, mat_idx=6, tile_m=0.8)
        add_sd_box(bm, uv, s_a + 0.08, s_b - 0.08, -23.84 + w_off, -23.16 + w_off, h_c - 0.15, h_c, mat_idx=6, tile_m=0.8)

    # 8 low tilted linear green LED fixtures along bridge approach hedge
    for k in range(8):
        sl = 128.5 + k * 3.8
        add_sd_box(bm, uv, sl - 0.35, sl - 0.28, -24.62, -24.52, 0.0, 0.24, mat_idx=0, tile_m=0.5)
        add_sd_box(bm, uv, sl + 0.28, sl + 0.35, -24.62, -24.52, 0.0, 0.24, mat_idx=0, tile_m=0.5)
        add_sd_box(bm, uv, sl - 0.42, sl + 0.42, -24.68, -24.48, 0.22, 0.34, mat_idx=0, tile_m=0.5)
        add_sd_box(bm, uv, sl - 0.38, sl + 0.38, -24.52, -24.44, 0.26, 0.35, mat_idx=2, tile_m=0.5)

    # 2. Multi-globe (5-globe) park lamps along Europe Square esplanade
    lamp_coords = (
        (132.0, -21.0), (146.0, -21.0), (160.0, -21.0), (174.0, -21.0),
        (142.0, -34.0), (156.0, -34.0), (176.0, -6.0), (192.0, 6.0),
    )
    for sl, dl in lamp_coords:
        add_cylinder_uv(bm, uv, cf.sd_to_world(sl, dl, 0.0), cf.sd_to_world(sl, dl, 4.65), 0.11, 0.06, 8, mat_idx=0)
        add_sphere_uv(bm, uv, cf.sd_to_world(sl, dl, 4.92), 0.24, mat_idx=1, subdivs=1)
        for ang_deg in (0, 90, 180, 270):
            ang = math.radians(ang_deg)
            off = cf.AXIS_ALONG * (0.58 * math.cos(ang)) + cf.AXIS_OUT * (0.58 * math.sin(ang))
            p_arm0 = cf.sd_to_world(sl, dl, 4.30)
            p_arm1 = cf.sd_to_world(sl, dl, 4.55) + off
            add_cylinder_uv(bm, uv, p_arm0, p_arm1, 0.025, 0.022, 5, mat_idx=0)
            add_sphere_uv(bm, uv, p_arm1 + cf.UP * 0.22, 0.21, mat_idx=1, subdivs=1)

    # 3. Radisson main entrance port-cochere canopy (S=150..168, attached directly to real facade S=141.88..213.88!)
    add_sd_box(bm, uv, 150.0, 168.0, -22.5, -15.0, 3.88, 4.72, mat_idx=7, tile_m=3.0)
    add_sd_box(bm, uv, 149.9, 168.1, -22.6, -22.42, 4.02, 4.58, mat_idx=4, tile_m=2.0)
    add_sd_box(bm, uv, 149.9, 150.1, -22.6, -15.0, 4.02, 4.58, mat_idx=4, tile_m=2.0)
    add_sd_box(bm, uv, 167.9, 168.1, -22.6, -15.0, 4.02, 4.58, mat_idx=4, tile_m=2.0)
    for sc in (151.0, 156.5, 161.5, 167.0):
        add_cylinder_uv(bm, uv, cf.sd_to_world(sc, -21.8, 0.0), cf.sd_to_world(sc, -21.8, 3.90), 0.22, 0.22, 8, mat_idx=3)

    # 4. Symmetric TWO-COLUMN stone corner portal right by the south-east corner of Radisson (S=[139.0, 142.2])
    add_sd_box(bm, uv, 139.0, 139.85, -17.2, -16.3, 0.0, 4.40, mat_idx=3, tile_m=1.5)
    add_sd_box(bm, uv, 141.35, 142.20, -17.2, -15.25, 0.0, 4.40, mat_idx=3, tile_m=1.5)
    add_sd_box(bm, uv, 138.85, 142.35, -17.32, -15.25, 4.35, 5.15, mat_idx=3, tile_m=1.5)
    add_sd_box(bm, uv, 139.55, 141.65, -17.40, -17.30, 4.48, 5.00, mat_idx=5, full_uv_face="D-")
    add_sphere_uv(bm, uv, cf.sd_to_world(139.42, -17.38, 3.65), 0.17, mat_idx=1, subdivs=1)
    add_sphere_uv(bm, uv, cf.sd_to_world(141.78, -17.38, 3.65), 0.17, mat_idx=1, subdivs=1)

    _, t_env = finalize_obj("ENV003H :: Europe Square Lamps, Radisson Canopy & Bridge LEDs", bm, mats_static, col_env)
    print(f"BUG002_ENV003H_REBUILT tris={t_env}")

    # B. Rebuild SEASON004 :: Evening Bridge, Radisson & Clock Accents (ZERO floating purple arch or sky beam!)
    col_acc = clear_collection(scene, "SEASON004 :: Evening Architectural Accents")
    mat_bridge_green = make_pbr_mat("SEASON004 :: Bridge Green Vault LED", (0.14, 0.36, 0.22), roughness=0.35)
    mat_bridge_white = make_pbr_mat("SEASON004 :: Bridge White Roofline LED", (0.78, 0.80, 0.82), roughness=0.35)
    mat_radisson_purple = make_pbr_mat("SEASON004 :: Radisson Purple Arch LED", (0.24, 0.18, 0.28), roughness=0.45)
    mat_radisson_gold = make_pbr_mat("SEASON004 :: Radisson Gold Dome LED", (0.66, 0.54, 0.24), roughness=0.34, metallic=0.38)
    mat_clock_face = make_pbr_mat("SEASON004 :: Kievsky Clock Face LED", (0.85, 0.82, 0.72), roughness=0.32)
    mats_acc = [mat_bridge_green, mat_bridge_white, mat_radisson_purple, mat_radisson_gold, mat_clock_face]

    bm_a = bmesh.new()
    uv_a = bm_a.loops.layers.uv.new("UVMap")

    # 1. Bogdan Khmelnytsky Bridge arched vault
    segs = 8
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        s0 = 158.0 + t0 * (332.0 - 158.0)
        s1 = 158.0 + t1 * (332.0 - 158.0)
        d0 = -146.0 + t0 * (-186.0 - -146.0)
        d1 = -146.0 + t1 * (-186.0 - -146.0)
        tm = 0.5 * (t0 + t1)
        z_arch = 11.5 + 7.5 * math.sin(math.pi * tm)
        add_sd_box(bm_a, uv_a, min(s0, s1), max(s0, s1), min(d0, d1) - 4.5, max(d0, d1) + 4.5, z_arch, z_arch + 3.6, mat_idx=0)
        add_sd_box(bm_a, uv_a, min(s0, s1), max(s0, s1), min(d0, d1) - 4.8, max(d0, d1) + 4.8, z_arch + 3.65, z_arch + 4.15, mat_idx=1)

    # 2. Clean skyline: do NOT place floating purple bars or placeholder domes in empty sky (ENV-003D owns full Radisson architecture).
    # 3. Kievsky Station Clock Tower luminous clock faces
    add_sd_box(bm_a, uv_a, 272.1, 285.9, 102.0, 109.0, 37.5, 42.8, mat_idx=4)
    add_sd_box(bm_a, uv_a, 275.5, 282.5, 98.6, 112.4, 37.5, 42.8, mat_idx=4)

    _, t_acc = finalize_obj("SEASON004 :: Evening Bridge, Radisson & Clock Accents", bm_a, mats_acc, col_acc)

    # Relocate Kievsky Christmas Tree behind Radisson on actual Kievsky Station Square (S=258, D=12) with natural dark spruce tiers
    old_xmas = bpy.data.objects.get("Season_Winter_Snow :: ENV003H :: Kievsky Christmas Tree")
    if old_xmas is not None:
        mat_pine = make_pbr_mat("ENV003H :: Christmas Tree Pine", (0.04, 0.13, 0.05), roughness=0.88)
        mat_gold = make_pbr_mat("ENV003H :: Christmas Tree Gold Lights", (0.96, 0.80, 0.28), roughness=0.28, metallic=0.35)
        bm_t = bmesh.new()
        uv_t = bm_t.loops.layers.uv.new("UVMap")
        tx, ty = 258.0, 12.0
        tiers = (
            (0.4, 4.4, 4.6, 3.1), (3.6, 7.6, 3.9, 2.5), (6.8, 10.6, 3.2, 1.9),
            (9.8, 13.2, 2.4, 1.25), (12.4, 15.4, 1.65, 0.60), (14.8, 17.4, 0.95, 0.06),
        )
        for z0, z1, r0, r1 in tiers:
            add_cylinder_uv(bm_t, uv_t, cf.sd_to_world(tx, ty, z0), cf.sd_to_world(tx, ty, z1), r0, r1, 12, mat_idx=0)
            add_cylinder_uv(bm_t, uv_t, cf.sd_to_world(tx, ty, z0 + 0.12), cf.sd_to_world(tx, ty, z0 + 0.36), r0 + 0.06, r0 + 0.01, 12, mat_idx=1)
        star_c = cf.sd_to_world(tx, ty, 18.2)
        add_sphere_uv(bm_t, uv_t, star_c, 0.58, mat_idx=1, subdivs=1)
        finalize_obj("Season_Winter_Snow :: ENV003H :: Kievsky Christmas Tree", bm_t, [mat_pine, mat_gold], col_env)

    # Ensure OSM context buildings ('площадь Евразии 2', 'Building way/238320752') are render-visible in Blender QA just like Unity
    for osm_name in ("площадь Евразии 2", "Building way/238320752"):
        osm_o = bpy.data.objects.get(osm_name)
        if osm_o is not None:
            osm_o.hide_render = False
            osm_o.hide_viewport = False

    print(f"BUG002_SEASON004_GROUNDED tris={t_acc}")


# ---------------------------------------------------------------------------
# 4. DEF-06 + DEF-04: Boilerhouse 4s2 Rotated East Wall Alignment & Grounded Radisson Drum
# ---------------------------------------------------------------------------
def d_east_4s2(s_val):
    """Exact rotated east wall D(S) of 'Boilerhouse4s2 provisional wall envelope':
    SE corner (S=33.350, D=29.273) -> NE corner (S=51.648, D=29.651).
    """
    t = (s_val - 33.350) / (51.648 - 33.350)
    return 29.273 + t * (29.651 - 29.273)


def add_4s2_wall_box(bm, uv, s0, s1, out0, out1, z0, z1, mat_idx=0, tile_m=1.0, full_uv_face=None):
    """Box aligned strictly to the rotated east wall of 4s2.
    out > 0 protrudes eastward (-D) toward the footpath; out < 0 embeds cleanly INSIDE the 4s2 wall (zero gap!).
    """
    d_s0_a = d_east_4s2(s0) - out1
    d_s0_b = d_east_4s2(s0) - out0
    d_s1_a = d_east_4s2(s1) - out1
    d_s1_b = d_east_4s2(s1) - out0
    pts = [
        cf.sd_to_world(s0, d_s0_a, z0), cf.sd_to_world(s1, d_s1_a, z0),
        cf.sd_to_world(s1, d_s1_b, z0), cf.sd_to_world(s0, d_s0_b, z0),
        cf.sd_to_world(s0, d_s0_a, z1), cf.sd_to_world(s1, d_s1_a, z1),
        cf.sd_to_world(s1, d_s1_b, z1), cf.sd_to_world(s0, d_s0_b, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    ls, ld, lz = max(0.05, abs(s1 - s0)), max(0.05, abs(out1 - out0)), max(0.05, abs(z1 - z0))
    face_defs = (
        ((0, 3, 2, 1), ls, ld, "Z-"),
        ((4, 5, 6, 7), ls, ld, "Z+"),
        ((0, 1, 5, 4), ls, lz, "D-"),
        ((2, 3, 7, 6), ls, lz, "D+"),
        ((1, 2, 6, 5), ld, lz, "S+"),
        ((3, 0, 4, 7), ld, lz, "S-"),
    )
    for idxs, ulen, vlen, tag in face_defs:
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        if full_uv_face == tag:
            uvs = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
        else:
            u1, v1 = ulen / tile_m, vlen / tile_m
            uvs = ((0.0, 0.0), (u1, 0.0), (u1, v1), (0.0, v1))
        for lp, uvp in zip(f.loops, uvs):
            lp[uv].uv = uvp


def fix_bug003_4s2_and_radisson_drum(scene):
    # 1. Archive duplicate old canopy 'Small pitched canopy' (from '4s2 entrance study PH-006')
    archive_object(scene, bpy.data.objects.get("Small pitched canopy"))
    # Archive old icosphere leaves of YARD030 broomstick tree
    archive_object(scene, bpy.data.objects.get("Season_Summer_Foliage :: YARD030 :: 4s2 Multistem Leaves"))

    # 2. Strip duplicate old 4s2 low plinth & old canopy brackets (Z < 2.28 in 4s2 box) from YARD016
    #    while preserving 3rd Row Extension (S < 25) and 4s2 roof parapet (Z >= 2.28)!
    y16 = bpy.data.objects.get("YARD016 :: 4s2 Plinth Parapet & 3rd Row Extension")
    mw16 = y16.matrix_world if y16 else None
    removed_y16 = strip_polygons_by_predicate(
        y16,
        lambda o, me, f: (
            32.5 <= cf.world_to_sdz(mw16 @ f.calc_center_median())[0] <= 52.5
            and 28.4 <= cf.world_to_sdz(mw16 @ f.calc_center_median())[1] <= 37.0
            and (mw16 @ f.calc_center_median()).z < 2.28
        ),
    )

    col = clear_collection(scene, "YARD030 :: Boilerhouse 4s2 Polish & Radisson Drum")
    mat_plinth = make_pbr_mat("YARD030 :: 4s2 Chocolate Plinth", (0.24, 0.16, 0.11), roughness=0.88)
    mat_block = make_pbr_mat("YARD030 :: 4s2 Frosted Glass Blocks", (0.80, 0.82, 0.83), roughness=0.38, metallic=0.05)
    mat_vent_dark = make_pbr_mat("YARD030 :: 4s2 Window Dark Vent", (0.08, 0.06, 0.05), roughness=0.85)
    mat_white = make_pbr_mat("YARD030 :: 4s2 White Grille & Trim", (0.86, 0.87, 0.86), roughness=0.52, metallic=0.18)
    mat_cabinet = make_pbr_mat("YARD030 :: 4s2 Grey Electrical Cabinet", (0.48, 0.50, 0.52), roughness=0.58, metallic=0.32)
    mat_metal_dark = make_pbr_mat("YARD030 :: 4s2 Bracket & Pipe Dark Iron", (0.14, 0.15, 0.16), roughness=0.48, metallic=0.55)
    mat_concrete = bpy.data.materials.get("YARD012 :: Courtyard Curb Concrete") or make_pbr_mat(
        "YARD030 :: 4s2 Concrete Pit", (0.46, 0.46, 0.44), roughness=0.90
    )
    mat_plaque = make_pbr_mat(
        "YARD030 :: 4s2 Technical Door Plaque", (0.94, 0.95, 0.96), roughness=0.38,
        alb_path=MAPS_DIR / "Yard030_4s2_DoorPlaque.png",
    )
    mat_drum = make_pbr_mat("YARD030 :: Radisson Dome Support Drum", (0.48, 0.47, 0.45), roughness=0.68, metallic=0.12)
    mat_drum_glass = make_pbr_mat("YARD030 :: Radisson Drum Rib Glass", (0.16, 0.20, 0.25), roughness=0.18, metallic=0.25)

    mats = [mat_plinth, mat_block, mat_vent_dark, mat_white, mat_cabinet, mat_metal_dark, mat_concrete, mat_plaque, mat_drum, mat_drum_glass]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # A. Flush rotated chocolate plinth along East wall (Z=0..0.60m, embedded 8cm inside wall, protruding 8cm out!)
    #    Doorway gap matches real 'Dark door' S=[47.84, 48.87]
    add_4s2_wall_box(bm, uv, 33.34, 47.84, -0.08, 0.08, 0.0, 0.60, mat_idx=0, tile_m=2.0)
    add_4s2_wall_box(bm, uv, 48.87, 51.66, -0.08, 0.08, 0.0, 0.60, mat_idx=0, tile_m=2.0)
    # South & North gable plinths seated flush to actual corners SE(33.350,29.273)->SW(33.527,35.810) & NE(51.648,29.651)->NW(51.006,36.587)
    add_sd_box(bm, uv, 33.27, 33.56, 29.20, 35.84, 0.0, 0.60, mat_idx=0, tile_m=2.0)
    add_sd_box(bm, uv, 50.98, 51.72, 29.58, 36.60, 0.0, 0.60, mat_idx=0, tile_m=2.0)

    # B. Flush frosted glass-block window aligned to rotated wall at S=[41.80, 43.60]
    add_4s2_wall_box(bm, uv, 41.76, 43.64, -0.06, 0.14, 0.58, 0.64, mat_idx=3, tile_m=1.0)
    add_4s2_wall_box(bm, uv, 41.82, 43.58, -0.06, 0.05, 0.64, 2.08, mat_idx=1, tile_m=0.4)
    add_4s2_wall_box(bm, uv, 41.88, 42.45, 0.03, 0.07, 1.88, 2.06, mat_idx=2, tile_m=0.5)
    add_4s2_wall_box(bm, uv, 41.78, 41.84, -0.04, 0.11, 0.62, 2.12, mat_idx=3, tile_m=0.5)
    add_4s2_wall_box(bm, uv, 43.56, 43.62, -0.04, 0.11, 0.62, 2.12, mat_idx=3, tile_m=0.5)
    add_4s2_wall_box(bm, uv, 41.78, 43.62, -0.04, 0.11, 2.06, 2.13, mat_idx=3, tile_m=0.5)
    for k in range(9):
        sv = 41.94 + k * (43.46 - 41.94) / 8.0
        add_4s2_wall_box(bm, uv, sv - 0.012, sv + 0.012, 0.08, 0.12, 0.64, 2.08, mat_idx=3, tile_m=0.5)
    for k in range(5):
        zh = 0.84 + k * (1.92 - 0.84) / 4.0
        add_4s2_wall_box(bm, uv, 41.82, 43.58, 0.07, 0.11, zh - 0.022, zh + 0.022, mat_idx=3, tile_m=0.5)

    # C. SINGLE gabled entrance canopy centered strictly over 'Dark door' S=[47.85, 48.86] (center S=48.355!)
    cs0, csm, cs1 = 47.55, 48.355, 49.16
    out_in, out_front = -0.08, 1.16
    g_pts = [
        cf.sd_to_world(cs0, d_east_4s2(cs0) - out_front, 2.16),
        cf.sd_to_world(csm, d_east_4s2(csm) - out_front, 2.52),
        cf.sd_to_world(cs1, d_east_4s2(cs1) - out_front, 2.16),
        cf.sd_to_world(cs0, d_east_4s2(cs0) - out_in, 2.16),
        cf.sd_to_world(csm, d_east_4s2(csm) - out_in, 2.52),
        cf.sd_to_world(cs1, d_east_4s2(cs1) - out_in, 2.16),
        cf.sd_to_world(cs0, d_east_4s2(cs0) - out_front, 2.23),
        cf.sd_to_world(csm, d_east_4s2(csm) - out_front, 2.59),
        cf.sd_to_world(cs1, d_east_4s2(cs1) - out_front, 2.23),
        cf.sd_to_world(cs0, d_east_4s2(cs0) - out_in, 2.23),
        cf.sd_to_world(csm, d_east_4s2(csm) - out_in, 2.59),
        cf.sd_to_world(cs1, d_east_4s2(cs1) - out_in, 2.23),
    ]
    gvs = [bm.verts.new(p) for p in g_pts]
    for idxs in (
        (6, 7, 10, 9), (7, 8, 11, 10), (0, 3, 4, 1), (1, 4, 5, 2),
        (0, 1, 7, 6), (1, 2, 8, 7), (0, 6, 9, 3), (2, 5, 11, 8),
    ):
        f = bm.faces.new([gvs[i] for i in idxs])
        f.material_index = 5
        for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv].uv = uvp

    # Wall mounting bar + two diagonal steel brackets anchored +0.06m INSIDE the rotated wall (ZERO air gap!)
    add_4s2_wall_box(bm, uv, cs0 + 0.04, cs1 - 0.04, -0.06, 0.05, 2.09, 2.17, mat_idx=5, tile_m=1.0)
    for sb in (cs0 + 0.14, cs1 - 0.14):
        p_wall = cf.sd_to_world(sb, d_east_4s2(sb) + 0.06, 1.76)
        p_eave = cf.sd_to_world(sb, d_east_4s2(sb) - 0.96, 2.18)
        add_cylinder_uv(bm, uv, p_wall, p_eave, 0.022, 0.022, 6, mat_idx=5)

    # D. Textured technical plaque mounted flush on 'Dark door' leaf (S=[48.14, 48.56], Z=[1.36, 1.62])
    add_4s2_wall_box(bm, uv, 48.14, 48.56, 0.01, 0.045, 1.36, 1.62, mat_idx=7, full_uv_face="D-")

    # E. Electrical cabinet & junction box aligned to rotated wall near NE corner
    add_4s2_wall_box(bm, uv, 50.25, 51.30, -0.04, 0.56, 0.0, 1.75, mat_idx=4, tile_m=1.0)
    add_4s2_wall_box(bm, uv, 50.20, 51.35, -0.05, 0.60, 1.74, 1.82, mat_idx=5, tile_m=1.0)
    add_4s2_wall_box(bm, uv, 50.76, 50.80, 0.54, 0.58, 0.12, 1.66, mat_idx=5, tile_m=0.5)
    add_4s2_wall_box(bm, uv, 49.40, 49.70, -0.04, 0.14, 1.45, 1.82, mat_idx=3, tile_m=0.5)
    add_cylinder_uv(bm, uv, cf.sd_to_world(49.55, d_east_4s2(49.55) - 0.07, 0.0), cf.sd_to_world(49.55, d_east_4s2(49.55) - 0.07, 1.45), 0.02, 0.02, 6, mat_idx=5)

    # F. Low concrete pit & roof exhaust deflectors (no standalone Radisson silo drum — ENV-003D owns full hotel massing!)
    add_4s2_wall_box(bm, uv, 35.00, 37.20, 1.48, 1.64, 0.0, 0.34, mat_idx=6, tile_m=1.0)
    add_4s2_wall_box(bm, uv, 35.00, 35.16, -0.04, 1.64, 0.0, 0.34, mat_idx=6, tile_m=1.0)
    add_4s2_wall_box(bm, uv, 37.04, 37.20, -0.04, 1.64, 0.0, 0.34, mat_idx=6, tile_m=1.0)
    for sv, dv, h_top, r in ((36.5, 32.5, 4.55, 0.18), (42.5, 32.8, 4.35, 0.14), (48.0, 33.2, 4.65, 0.20)):
        add_cylinder_uv(bm, uv, cf.sd_to_world(sv, dv, 3.35), cf.sd_to_world(sv, dv, h_top), r, r, 10, mat_idx=5)
        add_cylinder_uv(bm, uv, cf.sd_to_world(sv, dv, h_top), cf.sd_to_world(sv, dv, h_top + 0.18), r * 1.65, r * 0.45, 10, mat_idx=5)

    _, t_main = finalize_obj("YARD030 :: Boilerhouse 4s2 Polish & Radisson Drum", bm, mats, col)

    # H. Update aligned snow blanket on the single 4s2 gable canopy
    snow_col = bpy.data.collections.get("Season_Winter_Snow") or col
    mat_snow = bpy.data.materials.get("SEASON003 :: Winter Fresh Snow") or make_pbr_mat("SEASON003 :: Winter Fresh Snow", (0.90, 0.92, 0.96), roughness=0.78)
    bm_sn = bmesh.new()
    uv_sn = bm_sn.loops.layers.uv.new("UVMap")
    s_pts = [
        cf.sd_to_world(cs0 + 0.02, d_east_4s2(cs0) - out_front + 0.02, 2.25),
        cf.sd_to_world(csm, d_east_4s2(csm) - out_front + 0.02, 2.61),
        cf.sd_to_world(cs1 - 0.02, d_east_4s2(cs1) - out_front + 0.02, 2.25),
        cf.sd_to_world(cs0 + 0.02, d_east_4s2(cs0) - 0.02, 2.25),
        cf.sd_to_world(csm, d_east_4s2(csm) - 0.02, 2.61),
        cf.sd_to_world(cs1 - 0.02, d_east_4s2(cs1) - 0.02, 2.25),
        cf.sd_to_world(cs0 + 0.06, d_east_4s2(cs0) - out_front + 0.06, 2.37),
        cf.sd_to_world(csm, d_east_4s2(csm) - out_front + 0.06, 2.73),
        cf.sd_to_world(cs1 - 0.06, d_east_4s2(cs1) - out_front + 0.06, 2.37),
        cf.sd_to_world(cs0 + 0.06, d_east_4s2(cs0) - 0.04, 2.37),
        cf.sd_to_world(csm, d_east_4s2(csm) - 0.04, 2.73),
        cf.sd_to_world(cs1 - 0.06, d_east_4s2(cs1) - 0.04, 2.37),
    ]
    svs = [bm_sn.verts.new(p) for p in s_pts]
    for idxs in ((6, 7, 10, 9), (7, 8, 11, 10), (0, 3, 4, 1), (1, 4, 5, 2), (0, 1, 7, 6), (1, 2, 8, 7), (0, 6, 9, 3), (2, 5, 11, 8)):
        f = bm_sn.faces.new([svs[i] for i in idxs])
        f.material_index = 0
        for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv_sn].uv = uvp
    _, t_sn = finalize_obj("Season_Winter_Snow :: YARD030 :: 4s2 Gable Canopy Snow", bm_sn, [mat_snow], snow_col)
    print(f"BUG003_4S2_ALIGNED tris={t_main} snow_tris={t_sn} y16_old_plinth_deleted={removed_y16}")


# ---------------------------------------------------------------------------
# 5. DEF-02: Rebuild 'Season_Winter_Snow :: SEASON003 :: Roof, Canopy, Bench & Car Caps'
#    strictly over real roofs (ZERO floating garage slab, ZERO Cat House white cube!)
# ---------------------------------------------------------------------------
def add_beveled_snow_cap(bm, uv, s0, s1, d0, d1, z_base, thickness=0.15, inset=0.12, mat_idx=0, slope_ds=0.0, slope_dd=0.0):
    ins_s = min(inset, abs(s1 - s0) * 0.25)
    ins_d = min(inset, abs(d1 - d0) * 0.25)
    sm, dm = 0.5 * (s0 + s1), 0.5 * (d0 + d1)

    def zb(s, d):
        return z_base + (s - sm) * slope_ds + (d - dm) * slope_dd

    b = [
        cf.sd_to_world(s0, d0, zb(s0, d0)),
        cf.sd_to_world(s1, d0, zb(s1, d0)),
        cf.sd_to_world(s1, d1, zb(s1, d1)),
        cf.sd_to_world(s0, d1, zb(s0, d1)),
    ]
    t = [
        cf.sd_to_world(s0 + ins_s, d0 + ins_d, zb(s0 + ins_s, d0 + ins_d) + thickness),
        cf.sd_to_world(s1 - ins_s, d0 + ins_d, zb(s1 - ins_s, d0 + ins_d) + thickness),
        cf.sd_to_world(s1 - ins_s, d1 - ins_d, zb(s1 - ins_s, d1 - ins_d) + thickness),
        cf.sd_to_world(s0 + ins_s, d1 - ins_d, zb(s0 + ins_s, d1 - ins_d) + thickness),
    ]
    vs = [bm.verts.new(p) for p in (b + t)]
    ls, ld = max(0.2, abs(s1 - s0)), max(0.2, abs(d1 - d0))
    for idxs, ulen, vlen in (
        ((0, 3, 2, 1), ls, ld),
        ((4, 5, 6, 7), ls, ld),
        ((0, 1, 5, 4), ls, thickness),
        ((2, 3, 7, 6), ls, thickness),
        ((1, 2, 6, 5), ld, thickness),
        ((3, 0, 4, 7), ld, thickness),
    ):
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        us, vs_ = max(0.05, ulen / 2.0), max(0.05, vlen / 2.0)
        for lp, uvp in zip(f.loops, ((0, 0), (us, 0), (us, vs_), (0, vs_))):
            lp[uv].uv = uvp


def add_exact_roof_polygon_snow(bm, uv, src_obj, z_offset=0.025, thickness=0.13, mat_idx=0):
    """Extrude snow caps strictly over the real upward roof polygons of src_obj (e.g. L-shaped Garage connected roof)
    so 0.0 m^2 ever overhangs empty courtyard air!
    """
    if src_obj is None or src_obj.type != "MESH":
        return 0
    mw = src_obj.matrix_world
    rot = mw.to_3x3()
    me = src_obj.data
    added = 0
    for p in me.polygons:
        nw = (rot @ p.normal).normalized()
        if nw.z < 0.72:
            continue
        pts_w = [mw @ me.vertices[vi].co for vi in p.vertices]
        if len(pts_w) < 3:
            continue
        ctr = sum(pts_w, Vector((0.0, 0.0, 0.0))) / len(pts_w)
        bot_vs, top_vs = [], []
        for pw in pts_w:
            inward = (ctr - pw)
            inward.z = 0.0
            shrink = inward.normalized() * min(0.10, inward.length * 0.15) if inward.length > 0.05 else Vector((0, 0, 0))
            bot_vs.append(bm.verts.new(pw + Vector((0.0, 0.0, z_offset))))
            top_vs.append(bm.verts.new(pw + shrink + Vector((0.0, 0.0, z_offset + thickness))))
        f_top = bm.faces.new(top_vs)
        f_top.material_index = mat_idx
        for lp, v in zip(f_top.loops, top_vs):
            lp[uv].uv = (v.co.x * 0.35, v.co.y * 0.35)
        f_bot = bm.faces.new(list(reversed(bot_vs)))
        f_bot.material_index = mat_idx
        for lp, v in zip(f_bot.loops, reversed(bot_vs)):
            lp[uv].uv = (v.co.x * 0.35, v.co.y * 0.35)
        n = len(bot_vs)
        for i in range(n):
            j = (i + 1) % n
            fs = bm.faces.new([bot_vs[i], bot_vs[j], top_vs[j], top_vs[i]])
            fs.material_index = mat_idx
            for lp, uvp in zip(fs.loops, ((0, 0), (1, 0), (1, 0.15), (0, 0.15))):
                lp[uv].uv = uvp
        added += 1
    return added


def add_pyramid_snow_cap(bm, uv, s0, s1, d0, d1, z_eaves, z_peak, thickness=0.14, mat_idx=0):
    sm, dm = 0.5 * (s0 + s1), 0.5 * (d0 + d1)
    b = [
        bm.verts.new(cf.sd_to_world(s0, d0, z_eaves)),
        bm.verts.new(cf.sd_to_world(s1, d0, z_eaves)),
        bm.verts.new(cf.sd_to_world(s1, d1, z_eaves)),
        bm.verts.new(cf.sd_to_world(s0, d1, z_eaves)),
    ]
    t = [
        bm.verts.new(cf.sd_to_world(s0 + 0.08, d0 + 0.08, z_eaves + thickness)),
        bm.verts.new(cf.sd_to_world(s1 - 0.08, d0 + 0.08, z_eaves + thickness)),
        bm.verts.new(cf.sd_to_world(s1 - 0.08, d1 - 0.08, z_eaves + thickness)),
        bm.verts.new(cf.sd_to_world(s0 + 0.08, d1 - 0.08, z_eaves + thickness)),
    ]
    apex = bm.verts.new(cf.sd_to_world(sm, dm, z_peak + thickness))
    for k in range(4):
        kn = (k + 1) % 4
        f1 = bm.faces.new([b[k], b[kn], t[kn], t[k]])
        f1.material_index = mat_idx
        for lp, uvp in zip(f1.loops, ((0, 0), (1, 0), (1, 0.2), (0, 0.2))):
            lp[uv].uv = uvp
        f2 = bm.faces.new([t[k], t[kn], apex])
        f2.material_index = mat_idx
        for lp, uvp in zip(f2.loops, ((0, 0), (1, 0), (0.5, 1))):
            lp[uv].uv = uvp


def fix_bug002_winter_snow_caps(scene):
    col = bpy.data.collections.get("Season_Winter_Snow")
    if col is None:
        col = bpy.data.collections.new("Season_Winter_Snow")
        scene.collection.children.link(col)
    mat_snow = make_pbr_mat("SEASON003 :: Winter Fresh Snow", (0.90, 0.92, 0.96), roughness=0.78, metallic=0.0)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Boilerhouse 4s2 roof (exact rotated quad corners shrunk by 0.15m, Z=3.42)
    add_exact_roof_polygon_snow(bm, uv, bpy.data.objects.get("Boilerhouse4s2 roof"), z_offset=0.025, thickness=0.15, mat_idx=0)
    if len(bm.faces) == 0:
        add_beveled_snow_cap(bm, uv, 33.50, 51.40, 29.45, 36.35, 3.42, thickness=0.16, inset=0.20, mat_idx=0)

    # 2. Connected L-shaped garage roof + Third row roof (100% exact polygon extrusion — ZERO floating slab!)
    g_added = add_exact_roof_polygon_snow(bm, uv, bpy.data.objects.get("Garage connected roof"), z_offset=0.025, thickness=0.14, mat_idx=0)
    t_added = add_exact_roof_polygon_snow(bm, uv, bpy.data.objects.get("Third row roof"), z_offset=0.025, thickness=0.13, mat_idx=0)
    # 3rd Row eastern extension (S=[12.88, 18.60], D=[36.90, 45.35], Z=2.48 — NO overhang past S=18.60!)
    add_beveled_snow_cap(bm, uv, 12.92, 18.58, 36.95, 45.30, 2.48, thickness=0.13, inset=0.16, mat_idx=0)

    # 3. Green Garage A07 sloped roof (z_base=2.48 so it never clips sloped corrugated roof)
    add_beveled_snow_cap(bm, uv, 30.20, 33.30, 26.78, 32.58, 2.48, thickness=0.14, inset=0.12, mat_idx=0, slope_dd=-0.056)

    # 4. Cat House canopy roof (FIXED coordinates S=[33.40, 34.26], D=[28.06, 29.22], Z=1.25 — NO white cube in driveway!)
    add_beveled_snow_cap(bm, uv, 33.40, 34.25, 28.08, 29.20, 1.25, thickness=0.13, inset=0.07, mat_idx=0, slope_ds=-0.22)

    # 5. Arched Bike Shed near A06 curved snow blanket
    segs = 8
    d_a0, d_a1 = 37.08, 39.17
    for k in range(segs):
        da = d_a0 + (d_a1 - d_a0) * (k / segs)
        db = d_a0 + (d_a1 - d_a0) * ((k + 1) / segs)
        za0, zb0 = bike_arch_z(da) + 0.035, bike_arch_z(db) + 0.035
        za1, zb1 = za0 + 0.085, zb0 + 0.085
        pts = [
            cf.sd_to_world(11.24, da, za0), cf.sd_to_world(13.29, da, za0),
            cf.sd_to_world(13.29, db, zb0), cf.sd_to_world(11.24, db, zb0),
            cf.sd_to_world(11.28, da, za1), cf.sd_to_world(13.25, da, za1),
            cf.sd_to_world(13.25, db, zb1), cf.sd_to_world(11.28, db, zb1),
        ]
        vs = [bm.verts.new(p) for p in pts]
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
            f = bm.faces.new([vs[i] for i in idxs])
            f.material_index = 0
            for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (1, 0.3), (0, 0.3))):
                lp[uv].uv = uvp

    # 6. South Sliding Gate Housing Box cap & FIXED Guard booth roof (D=[1.78, 3.74], NOT 18.25!)
    add_beveled_snow_cap(bm, uv, -11.24, -10.90, 9.18, 13.44, 2.24, thickness=0.11, inset=0.05, mat_idx=0)
    add_beveled_snow_cap(bm, uv, -9.90, -7.80, 1.80, 3.72, 2.45, thickness=0.14, inset=0.10, mat_idx=0)

    # 7. DogPark Square Gazebo, 6 House 4 canopies, Riverfront frieze, South gable ramp, Radisson port-cochere & Europe hedge cap
    add_pyramid_snow_cap(bm, uv, -4.60, -1.26, 28.93, 32.27, z_eaves=2.34, z_peak=3.36, thickness=0.14, mat_idx=0)
    for i in range(6):
        sc = -0.82 + i * 21.18
        add_beveled_snow_cap(bm, uv, sc - 2.20, sc + 2.20, -0.25, 1.50, 3.73, thickness=0.14, inset=0.14, mat_idx=0)
    add_beveled_snow_cap(bm, uv, -11.00, 116.20, -15.95, -12.75, 3.98, thickness=0.15, inset=0.20, mat_idx=0)
    add_beveled_snow_cap(bm, uv, -13.42, -11.02, -2.98, -0.14, 1.28, thickness=0.12, inset=0.10, mat_idx=0, slope_ds=0.68)
    add_beveled_snow_cap(bm, uv, 150.15, 167.85, -22.35, -15.15, 4.75, thickness=0.16, inset=0.22, mat_idx=0)
    add_beveled_snow_cap(bm, uv, 127.50, 156.50, -23.86, -23.14, 0.94, thickness=0.10, inset=0.10, mat_idx=0)

    # 8. Parked cars & open benches
    for s0, s1 in ((8.07, 12.42), (29.25, 33.60), (71.62, 75.97)):
        sm = 0.5 * (s0 + s1)
        add_beveled_snow_cap(bm, uv, sm - 0.95, sm + 0.85, 3.42, 4.68, 1.43, thickness=0.12, inset=0.14, mat_idx=0)
        add_beveled_snow_cap(bm, uv, sm + 1.05, sm + 1.98, 3.38, 4.72, 0.96, thickness=0.10, inset=0.12, mat_idx=0)
    for bs, bd in ((64.0, 12.6), (82.0, 12.6), (-5.8, 31.8), (100.8, 34.0)):
        add_beveled_snow_cap(bm, uv, bs - 0.84, bs + 0.84, bd - 0.22, bd + 0.22, 0.47, thickness=0.08, inset=0.06, mat_idx=0)

    _, t_caps = finalize_obj("Season_Winter_Snow :: SEASON003 :: Roof, Canopy, Bench & Car Caps", bm, [mat_snow], col)
    print(f"BUG002_SNOW_CAPS_REBUILT tris={t_caps} exact_garage_polys={g_added} third_row_polys={t_added}")


# ---------------------------------------------------------------------------
# 6. DEF-05: Replace all primitive V-slingshots/sticks with real Sapling 'House4 Maple' & delete false 2A cone
# ---------------------------------------------------------------------------
def fix_bug003_trees_and_cone(scene):
    # 1. Strip procedural cylinder bark faces from YARD037, YARD033, YARD036 (keeping YARD036's confirmed Thuja!)
    bark_targets = (
        "YARD037 :: NW Workout, Bench, Light Pole, Lower Mesh & V-Tree Bark",
        "YARD033 :: DogPark Sand, Curb, Bench, Economika Border & DoubleTree Bark",
        "YARD036 :: North Alley A08, Vent Columns, Leaning Tree & Evergreen Thuja",
    )
    removed_bark = 0
    for tname in bark_targets:
        tobj = bpy.data.objects.get(tname)
        removed_bark += strip_polygons_by_predicate(
            tobj,
            lambda o, me, f: (
                f.material_index < len(me.materials)
                and me.materials[f.material_index] is not None
                and (
                    "Bark" in me.materials[f.material_index].name
                    or (o.name.startswith("YARD036") and 76.5 <= cf.world_to_sdz(o.matrix_world @ f.calc_center_median())[0] <= 80.5 and 11.5 <= cf.world_to_sdz(o.matrix_world @ f.calc_center_median())[1] <= 15.0 and (o.matrix_world @ f.calc_center_median()).z > 0.08)
                )
            ),
        )

    # 2. Strip false tiny green cone ('ENV003G :: Evergreen Thuja') behind fence at 2A
    env3g = bpy.data.objects.get("ENV003G :: North Retaining Wall, Fire Exit & Trio Drive")
    removed_cone = strip_polygons_by_predicate(
        env3g,
        lambda o, me, f: (
            f.material_index < len(me.materials)
            and me.materials[f.material_index] is not None
            and "Thuja" in me.materials[f.material_index].name
        ),
    )

    # 3. Archive procedural icosphere leaf meshes for those replaced trees
    for leaf_name in (
        "Season_Summer_Foliage :: YARD037 :: V-Tree Leaves",
        "Season_Summer_Foliage :: YARD033 :: DoubleTree Leaves",
        "Season_Summer_Foliage :: YARD030 :: 4s2 Multistem Leaves",
        "Season_Summer_Foliage :: YARD036 :: Leaning Tree Leaves",
        "Season_Summer_Foliage :: YARD036 :: Leaning & Young Tree Leaves",
    ):
        archive_object(scene, bpy.data.objects.get(leaf_name))
    # Also catch any Season_Summer_Foliage :: YARD036* leaf object dynamically
    for o in list(bpy.data.objects):
        if o.name.startswith("Season_Summer_Foliage :: YARD036") or o.name.startswith("Season_Summer_Foliage :: YARD037") or o.name.startswith("Season_Summer_Foliage :: YARD033"):
            archive_object(scene, o)

    # 4. Spawn shared-datablock 'House4 Maple' Sapling instances in 'House4 vegetation — Sapling templates'
    sap_col = bpy.data.collections.get("House4 vegetation — Sapling templates")
    maple_tpl = bpy.data.objects.get("House4 Maple")
    assert sap_col is not None and maple_tpl is not None, "Missing 'House4 Maple' template in Sapling collection!"

    # Remove previous PBR20 Sapling instances for clean idempotency
    for o in list(sap_col.objects):
        if o.name.startswith("House4 Maple PBR20"):
            bpy.data.objects.remove(o, do_unlink=True)

    # CRITICAL FIX caught by Blender QA screenshot #1: compute local trunk base of maple_tpl.data
    # because Sapling vertices in 'House4 Maple' are baked at a non-zero local offset!
    bark_slot_idxs = {
        i for i, m in enumerate(maple_tpl.data.materials)
        if m and "Bark" in m.name
    }
    bark_v_idxs = set()
    for p in maple_tpl.data.polygons:
        if not bark_slot_idxs or p.material_index in bark_slot_idxs:
            bark_v_idxs.update(p.vertices)
    cand_verts = [maple_tpl.data.vertices[i].co for i in bark_v_idxs] if bark_v_idxs else [v.co for v in maple_tpl.data.vertices]
    z_min_local = min(v.z for v in cand_verts)
    low_verts = [v for v in cand_verts if v.z <= z_min_local + 0.35]
    local_base = sum(low_verts, Vector((0.0, 0.0, 0.0))) / max(1, len(low_verts))
    local_base.z = z_min_local
    print(f"BUG003_MAPLE_LOCAL_BASE offset=({local_base.x:.3f},{local_base.y:.3f},{local_base.z:.3f})")

    # Note: 'Maple' in object name triggers automatic cached split_and_decimate_sapling in export_unified_v41_to_unity.py!
    placements = (
        # Twin V-forked mature deciduous tree in front of 2A (S=114.0, D=34.8)
        ("House4 Maple PBR20 2A Fork A", 114.00, 34.80, -0.04, (0.76, 0.76, 0.82), (math.radians(5.5), math.radians(-3.5), 0.4)),
        ("House4 Maple PBR20 2A Fork B", 114.12, 34.88, -0.04, (0.66, 0.66, 0.74), (math.radians(-6.0), math.radians(4.5), 2.3)),
        # Twin double-trunk tree at DogPark wicket — moved OFF stone footpath S=[2.95,4.25] onto lawn (S=5.10, D=12.18)!
        ("House4 Maple PBR20 DogPark A", 5.10, 12.18, -0.04, (0.76, 0.76, 0.82), (math.radians(5.0), math.radians(3.5), 1.1)),
        ("House4 Maple PBR20 DogPark B", 5.20, 12.26, -0.04, (0.66, 0.66, 0.75), (math.radians(-5.5), math.radians(-4.0), 3.4)),
        # Slender multi-branch tree beside 4s2 east wall (S=38.60, D=27.82 — clear of rotated wall & footpath!)
        ("House4 Maple PBR20 4s2 Slender", 38.60, 27.82, -0.03, (0.40, 0.40, 0.54), (math.radians(1.5), math.radians(-2.0), 0.9)),
        # Characteristic leaning tree + young sapling along North Alley A-08 (S=85.0, D=14.4 and S=78.5, D=13.2)
        ("House4 Maple PBR20 A08 Leaning", 85.00, 14.40, -0.04, (0.72, 0.72, 0.78), (math.radians(8.0), math.radians(-3.5), 1.8)),
        ("House4 Maple PBR20 A08 Young", 78.50, 13.20, -0.03, (0.34, 0.34, 0.46), (0.0, 0.0, 0.7)),
    )
    for name, sv, dv, zv, sc, rot_xyz in placements:
        inst = bpy.data.objects.new(name, maple_tpl.data)
        rot_e = Euler(rot_xyz, "XYZ")
        scaled_base = Vector((local_base.x * sc[0], local_base.y * sc[1], local_base.z * sc[2]))
        world_base_offset = rot_e.to_matrix() @ scaled_base
        inst.location = cf.sd_to_world(sv, dv, zv) - world_base_offset
        inst.scale = Vector(sc)
        inst.rotation_euler = rot_e
        sap_col.objects.link(inst)

    print(f"BUG003_SAPLING_TREES_PLACED count={len(placements)} bark_faces_stripped={removed_bark} cone_stripped={removed_cone}")


# ---------------------------------------------------------------------------
# 7. DEF-07: South Wicket Triple Sign (no XX/XXX) & Keypad strictly on Fixed Post (D >= 5.02)
# ---------------------------------------------------------------------------
def fix_bug003_south_wicket_signs_keypad(scene):
    s_gate = -11.072
    d_port = 9.210
    d_back = 13.450

    # Slightly widen fixed catch post to D=[5.01, 5.16] so it cleanly carries signs & keypad outside wicket leaf D=[3.92, 5.00]
    lrail = bpy.data.objects.get("Entry sliding gate left rail")
    if lrail is not None and lrail.type == "MESH":
        mat_rail = lrail.data.materials[0] if lrail.data.materials else make_pbr_mat("YARD010A :: Gate Housing Frame", (0.22, 0.24, 0.26), roughness=0.48, metallic=0.60)
        bm_r = bmesh.new()
        uv_r = bm_r.loops.layers.uv.new("UVMap")
        add_sd_box(bm_r, uv_r, s_gate - 0.065, s_gate + 0.065, 5.01, 5.16, 0.0, 2.18, mat_idx=0, tile_m=1.5)
        add_sd_box(bm_r, uv_r, s_gate - 0.05, s_gate + 0.05, d_back - 0.09, d_back - 0.05, 0.04, 0.88, mat_idx=0, tile_m=1.0)
        add_sd_box(bm_r, uv_r, s_gate - 0.07, s_gate + 0.07, d_port + 0.06, d_port + 0.55, 0.02, 0.16, mat_idx=0, tile_m=1.0)
        bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
        bm_r.to_mesh(lrail.data)
        lrail.data.update()
        bm_r.free()

    col = bpy.data.collections.get("YARD031 :: Cantilever Gate, DogPark Screen & Square Gazebo") or scene.collection
    mat_signs = make_pbr_mat(
        "YARD031 :: Gate Triple Warning Signs", (0.95, 0.96, 0.97), roughness=0.38,
        alb_path=MAPS_DIR / "Yard031_GateSigns_Triple.png",
    )
    mat_keypad = make_pbr_mat(
        "YARD031 :: Wicket Backlit Keypad", (0.92, 0.94, 0.98), roughness=0.28,
        alb_path=MAPS_DIR / "Yard031_Keypad_Backlit.png",
    )
    mat_dark = make_pbr_mat("YARD031 :: Keypad Hood Dark Steel", (0.14, 0.15, 0.17), roughness=0.45, metallic=0.62)

    bm_sg = bmesh.new()
    uv_sg = bm_sg.loops.layers.uv.new("UVMap")
    n_ext = -cf.AXIS_ALONG
    r_ext = cf.right_for_outward_normal(n_ext)

    # Triple vertical sign mounted on fixed post/frame at D=[5.03, 5.31] (width=0.28m, center D=5.17, Z=[1.26, 2.06])
    sign_c = cf.sd_to_world(s_gate - 0.078, 5.17, 1.66)
    cf.add_solid_panel_slab(bm_sg, uv_sg, sign_c, r_ext, n_ext, 0.28, 0.80, 0.022, front_mat_idx=0, back_mat_idx=2)
    # Mounting bracket tying sign right edge to fixed post D=[5.02, 5.16]
    add_sd_box(bm_sg, uv_sg, s_gate - 0.068, s_gate - 0.04, 5.03, 5.30, 1.62, 1.70, mat_idx=2, tile_m=0.5)

    # Backlit keypad + rain hood mounted directly on fixed central post at D=5.085 (D=[5.025, 5.145], Z=[0.96, 1.18] — 0.0m over leaf!)
    kp_c = cf.sd_to_world(s_gate - 0.088, 5.085, 1.07)
    cf.add_solid_panel_slab(bm_sg, uv_sg, kp_c, r_ext, n_ext, 0.10, 0.17, 0.028, front_mat_idx=1, back_mat_idx=2)
    add_sd_box(bm_sg, uv_sg, s_gate - 0.135, s_gate - 0.065, 5.025, 5.145, 1.155, 1.18, mat_idx=2, tile_m=0.5)
    add_sd_box(bm_sg, uv_sg, s_gate - 0.135, s_gate - 0.065, 5.025, 5.042, 0.97, 1.17, mat_idx=2, tile_m=0.5)
    add_sd_box(bm_sg, uv_sg, s_gate - 0.135, s_gate - 0.065, 5.128, 5.145, 0.97, 1.17, mat_idx=2, tile_m=0.5)

    obj_sg, tris_sg = finalize_obj("YARD031 :: Gate Catch Post Signs & Keypad", bm_sg, [mat_signs, mat_keypad, mat_dark], col)
    _, _, wd0, wd1, _, _ = cf.obj_sdz(obj_sg)
    assert wd0 >= 5.015, f"Wicket signs/keypad still encroach into leaf opening: D=[{wd0:.3f}, {wd1:.3f}]"
    print(f"BUG003_WICKET_SIGNS_ON_POST tris={tris_sg} D=[{wd0:.3f},{wd1:.3f}]")


# ---------------------------------------------------------------------------
# 8. DEF-09: House 4 Downspouts on Solid Piers, Unified Light Brick, 1F Glass & Grilles
# ---------------------------------------------------------------------------
def fix_bug004_house4_facade():
    # A. Rebuild H4010D upper courtyard & 7 pier-aligned downspouts
    t_a, t_b, t_tot = h4010d_mod.build_h4010d_upper()

    # B. Unify 'Бережковская набережная 4' polygons onto 'Light brick' so V41 color seam disappears 100%!
    h4 = bpy.data.objects.get("Бережковская набережная 4")
    assert h4 is not None and h4.type == "MESH", "Missing 'Бережковская набережная 4'!"
    light_idx = None
    for idx, m in enumerate(h4.data.materials):
        if m and m.name == "Light brick":
            light_idx = idx
            break
    if light_idx is None:
        lb = bpy.data.materials.get("Light brick")
        assert lb is not None, "Missing 'Light brick' material!"
        h4.data.materials.append(lb)
        light_idx = len(h4.data.materials) - 1
    for p in h4.data.polygons:
        p.material_index = light_idx
    h4.data.update()

    # C. Remove the 3 floating white diamond grilles on blank brick (S > 6.3) from H4012,
    #    and shift the single valid 1F window grille (S~4.20) to exact 1F window center S=4.95!
    h412 = bpy.data.objects.get("H4012 :: Courtyard Ground Floor Details")
    if h412 and h412.type == "MESH":
        me = h412.data
        mw = h412.matrix_world
        inv_mw = mw.inverted()
        grille_slots = {i for i, m in enumerate(me.materials) if m and "Grille" in m.name and "White" in m.name}
        if not grille_slots:
            grille_slots = {8} if len(me.materials) > 8 else set()
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        to_del = []
        keep_verts = set()
        for f in bm.faces:
            if f.material_index in grille_slots:
                cs, cd, cz = cf.world_to_sdz(mw @ f.calc_center_median())
                if cs > 6.30:
                    to_del.append(f)
                else:
                    for v in f.verts:
                        keep_verts.add(v)
        # Measure current mean S of kept grille and center it cleanly on S=4.95 (real 1F window [4.115, 5.785])
        if keep_verts:
            mean_s = sum(cf.world_to_sdz(mw @ v.co)[0] for v in keep_verts) / len(keep_verts)
            delta_s = 4.95 - mean_s
            if abs(delta_s) > 0.03:
                shift_w = cf.AXIS_ALONG * delta_s
                for v in keep_verts:
                    v.co = inv_mw @ ((mw @ v.co) + shift_w)
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
            loose = [v for v in bm.verts if not v.link_faces]
            if loose:
                bmesh.ops.delete(bm, geom=loose, context="VERTS")
        bm.to_mesh(me)
        me.update()
        bm.free()
        print(f"BUG004_H4012_FLOATING_GRILLES_PRUNED deleted_faces={len(to_del)}")

    # D. Upgrade Glass dark / Glass / Glass pale PBR roughness & tint so 1F windows reflect sky & depth!
    glass_specs = {
        "Glass dark": ((0.09, 0.14, 0.19), 0.14, 0.22),
        "Glass": ((0.14, 0.21, 0.27), 0.12, 0.28),
        "Glass pale": ((0.28, 0.35, 0.40), 0.18, 0.18),
    }
    for gname, (rgb, rough, met) in glass_specs.items():
        gm = bpy.data.materials.get(gname)
        if gm and gm.use_nodes and gm.node_tree:
            for n in gm.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Base Color"].default_value = (*rgb, 1.0)
                    n.inputs["Roughness"].default_value = rough
                    n.inputs["Metallic"].default_value = met

    # E. Strict geometric verification: ZERO downspout intersections with courtyard windows!
    ds_obj = bpy.data.objects.get("H4010D :: Courtyard Balconies & Downspouts")
    assert ds_obj is not None
    mw_ds = ds_obj.matrix_world
    galv_s = []
    for p in ds_obj.data.polygons:
        mn = ds_obj.data.materials[p.material_index].name if p.material_index < len(ds_obj.data.materials) and ds_obj.data.materials[p.material_index] else ""
        if "Galvanized" in mn:
            cs, cd, cz = cf.world_to_sdz(mw_ds @ p.center)
            if 4.0 <= cz <= 28.0 and -0.35 <= cd <= 0.45:
                galv_s.append(cs)
    win_ranges = []
    for wn in ("House4 facade — Glass", "House4 facade — Glass dark", "House4 facade — Glass pale"):
        wo = bpy.data.objects.get(wn)
        if not wo:
            continue
        mw_w = wo.matrix_world
        for p in wo.data.polygons:
            pts_sdz = [cf.world_to_sdz(mw_w @ wo.data.vertices[vi].co) for vi in p.vertices]
            dm = sum(x[1] for x in pts_sdz) / len(pts_sdz)
            zm = sum(x[2] for x in pts_sdz) / len(pts_sdz)
            if -0.50 <= dm <= 0.50 and 0.8 <= zm <= 30.0:
                win_ranges.append((min(x[0] for x in pts_sdz), max(x[0] for x in pts_sdz)))
    for gs in galv_s:
        for ws0, ws1 in win_ranges:
            assert not ((ws0 - 0.05) <= gs <= (ws1 + 0.05)), f"Downspout at S={gs:.2f} hits window [{ws0:.2f}, {ws1:.2f}]!"

    print(f"BUG004_HOUSE4_FACADE_PASS h4010d_tris={t_tot} light_brick_slot={light_idx} downspout_window_hits=0")


def main():
    scene = bpy.context.scene
    fix_bug002_north_ramp_orphan_roof()
    fix_bug003_bike_shed(scene)
    fix_bug002_europe_sq_and_radisson(scene)
    fix_bug003_4s2_and_radisson_drum(scene)
    fix_bug002_winter_snow_caps(scene)
    fix_bug003_trees_and_cone(scene)
    fix_bug003_south_wicket_signs_keypad(scene)
    fix_bug004_house4_facade()
    h4010d_mod.run_v41_aperture_check()

    bpy.ops.wm.save_mainfile()
    print("SPRINT20_BLENDER_P0_REMEDIATION_PASS")


if __name__ == "__main__":
    main()
