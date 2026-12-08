"""Sprint 15 Wave 3 (YARD-034, YARD-033, YARD-036, YARD-037) in DorogomilovoUnified.blend.
Strictly follows courtyard_frame.py, PROCESS-085 (3D slabs, UV0 100%), ADR-0002 (Season_Summer_Foliage
on deciduous leaves while keeping Evergreen Thuja STATIC), and triangle budgets <= 10k per card.
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Tools"))
import courtyard_frame as cf

MAPS_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"


def make_pbr_mat(name, base_color, roughness=0.65, metallic=0.10, alb_path=None, alpha_clip=False):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    if alb_path and Path(alb_path).is_file():
        img = bpy.data.images.load(str(alb_path), check_existing=True)
        img.reload()
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if alpha_clip:
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    return mat


def clear_collection(scene, name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return col


def archive_object(scene, obj):
    if obj is None:
        return
    arch = bpy.data.collections.get("Archive")
    if arch is None:
        arch = bpy.data.collections.new("Archive")
        scene.collection.children.link(arch)
        arch.hide_viewport = True
        arch.hide_render = True
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    if obj.name not in arch.objects:
        arch.objects.link(obj)
    obj.hide_viewport = True
    obj.hide_render = True


def add_sd_box(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0, tile_m=1.5):
    pts = [
        cf.sd_to_world(s0, d0, z0), cf.sd_to_world(s1, d0, z0),
        cf.sd_to_world(s1, d1, z0), cf.sd_to_world(s0, d1, z0),
        cf.sd_to_world(s0, d0, z1), cf.sd_to_world(s1, d0, z1),
        cf.sd_to_world(s1, d1, z1), cf.sd_to_world(s0, d1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    ls, ld, lz = abs(s1 - s0), abs(d1 - d0), abs(z1 - z0)
    for idxs, ulen, vlen in (
        ((0, 3, 2, 1), ls, ld), ((4, 5, 6, 7), ls, ld),
        ((0, 1, 5, 4), ls, lz), ((2, 3, 7, 6), ls, lz),
        ((1, 2, 6, 5), ld, lz), ((3, 0, 4, 7), ld, lz),
    ):
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        us, vs_ = max(0.01, ulen / tile_m), max(0.01, vlen / tile_m)
        for lp, (u, v) in zip(f.loops, ((0, 0), (us, 0), (us, vs_), (0, vs_))):
            lp[uv].uv = (u, v)


def add_cylinder_uv(bm, uv, p0, p1, r0, r1, segs=8, mat_idx=0):
    axis = p1 - p0
    length = axis.length
    if length < 1e-5:
        return
    zdir = axis.normalized()
    ref = Vector((0, 0, 1)) if abs(zdir.z) < 0.9 else Vector((1, 0, 0))
    xdir = zdir.cross(ref).normalized()
    ydir = zdir.cross(xdir).normalized()
    ring0, ring1 = [], []
    for k in range(segs):
        ang = 2.0 * math.pi * k / segs
        ca, sa = math.cos(ang), math.sin(ang)
        ring0.append(bm.verts.new(p0 + (xdir * ca + ydir * sa) * r0))
        ring1.append(bm.verts.new(p1 + (xdir * ca + ydir * sa) * r1))
    for k in range(segs):
        kn = (k + 1) % segs
        f = bm.faces.new([ring0[k], ring0[kn], ring1[kn], ring1[k]])
        f.material_index = mat_idx
        u0, u1 = k / segs, (k + 1) / segs
        for lp, uvp in zip(f.loops, ((u0, 0), (u1, 0), (u1, length), (u0, length))):
            lp[uv].uv = uvp
    for ring, rev in ((ring0, True), (ring1, False)):
        f = bm.faces.new(list(reversed(ring)) if rev else ring)
        f.material_index = mat_idx
        for i, lp in enumerate(f.loops):
            ang = 2.0 * math.pi * i / segs
            lp[uv].uv = (0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang))


def add_leaf_cluster(bm, uv, center, rx, ry, rz, mat_idx=0):
    """Low-poly organic faceted foliage ellipsoid for Season_Summer_Foliage canopy clusters."""
    ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    verts = ret["verts"]
    for v in verts:
        v.co = center + cf.AXIS_ALONG * (v.co.x * rx) + cf.AXIS_OUT * (v.co.y * ry) + cf.UP * (v.co.z * rz)
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            for lp in f.loops:
                lp[uv].uv = (0.5 + 0.4 * lp.vert.co.x, 0.5 + 0.4 * lp.vert.co.y)


def finalize_obj(name, bm, mats, col):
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


def add_park_bench_and_bin(bm, uv, s_c, d_c, face_dir, mat_iron, mat_wood, mat_bin):
    """Add authentic Moscow cast-iron + slatted wood park bench & cylindrical slatted bin."""
    # face_dir: +1 faces +AXIS_OUT (west), -1 faces -AXIS_OUT (east)
    # Bench length 1.75m along S, depth 0.58m along D
    add_sd_box(bm, uv, s_c - 0.88, s_c + 0.88, d_c - 0.24, d_c + 0.24, 0.40, 0.46, mat_idx=mat_wood, tile_m=1.0)
    bd = d_c - face_dir * 0.22
    add_sd_box(bm, uv, s_c - 0.88, s_c + 0.88, bd - 0.04, bd + 0.04, 0.54, 0.88, mat_idx=mat_wood, tile_m=1.0)
    for s_leg in (s_c - 0.78, s_c + 0.78):
        add_sd_box(bm, uv, s_leg - 0.03, s_leg + 0.03, d_c - 0.26, d_c + 0.26, 0.02, 0.44, mat_idx=mat_iron, tile_m=0.5)
        add_sd_box(bm, uv, s_leg - 0.03, s_leg + 0.03, bd - 0.05, bd + 0.05, 0.44, 0.88, mat_idx=mat_iron, tile_m=0.5)
    # Cylindrical slatted trash bin adjacent south of bench
    sb = s_c - 1.25
    add_cylinder_uv(bm, uv, cf.sd_to_world(sb, d_c, 0.02), cf.sd_to_world(sb, d_c, 0.16), 0.035, 0.035, 6, mat_idx=mat_iron)
    add_cylinder_uv(bm, uv, cf.sd_to_world(sb, d_c, 0.16), cf.sd_to_world(sb, d_c, 0.68), 0.18, 0.19, 10, mat_idx=mat_bin)
    add_cylinder_uv(bm, uv, cf.sd_to_world(sb, d_c, 0.68), cf.sd_to_world(sb, d_c, 0.71), 0.20, 0.20, 10, mat_idx=mat_iron)


# ---------------------------------------------------------------------------
# S15-05: YARD-034 — Sports court 3.95m black 2-tier fence, black backboards, hedge, 3 grey bins, rules sign & curbs
# ---------------------------------------------------------------------------
def build_yard034(scene):
    # Archive old green dotted-pixel low fence meshes
    for old_name in ("House4 courtyard — Green utility", "YARD010B :: Court Green utility"):
        archive_object(scene, bpy.data.objects.get(old_name))

    col = clear_collection(scene, "YARD034 :: Sports Court Black 4m Fence, Hedge & North Lawn Props")
    mat_black = make_pbr_mat("YARD034 :: Court Black Steel Fence", (0.045, 0.048, 0.052), roughness=0.46, metallic=0.55)
    mat_board = make_pbr_mat("YARD034 :: Backboard Black Acrylic", (0.03, 0.03, 0.035), roughness=0.28, metallic=0.10)
    mat_white = make_pbr_mat("YARD034 :: Court White Trim & Rules Sign", (0.86, 0.86, 0.84), roughness=0.42, metallic=0.05)
    mat_rim = make_pbr_mat("YARD034 :: Basketball Rim Orange", (0.72, 0.18, 0.04), roughness=0.45, metallic=0.35)
    mat_bin_grey = make_pbr_mat("YARD034 :: Grey Slotted Cylindrical Bin", (0.42, 0.44, 0.46), roughness=0.62, metallic=0.35)
    mat_curb = bpy.data.materials.get("YARD012 :: Courtyard Curb Concrete") or make_pbr_mat("YARD034 :: Rubber Surface Curb", (0.44, 0.44, 0.42), roughness=0.88)
    mat_twig = make_pbr_mat("YARD034 :: Hedge Winter Bare Twigs", (0.12, 0.09, 0.07), roughness=0.92)
    mat_hedge_leaf = make_pbr_mat("YARD034 :: Hedge Summer Green Leaves", (0.10, 0.26, 0.07), roughness=0.85)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Rigid 2-tier BLACK sports court fence (S=[56.59, 74.68], D=[25.12, 35.22], Z=[0.0, 3.95])
    # Solid 24mm bars/frames so URP NEVER breaks them into dotted pixels!
    s0, s1, d0, d1 = 56.59, 74.68, 25.12, 35.22
    h_tot = 3.95
    # Perimeter posts every ~2.55m
    s_posts = [s0 + (s1 - s0) * (i / 7.0) for i in range(8)]
    d_posts = [d0 + (d1 - d0) * (i / 4.0) for i in range(5)]
    for sp in s_posts:
        for dp in (d0, d1):
            add_sd_box(bm, uv, sp - 0.045, sp + 0.045, dp - 0.045, dp + 0.045, 0.0, h_tot, mat_idx=0, tile_m=1.5)
    for dp in d_posts[1:-1]:
        for sp in (s0, s1):
            add_sd_box(bm, uv, sp - 0.045, sp + 0.045, dp - 0.045, dp + 0.045, 0.0, h_tot, mat_idx=0, tile_m=1.5)
    # 5 horizontal rails (bottom, mid-lower, tier divider 2.15m, mid-upper, top 3.95m)
    for zr in (0.12, 1.12, 2.15, 3.05, 3.92):
        add_sd_box(bm, uv, s0, s1, d0 - 0.025, d0 + 0.025, zr - 0.025, zr + 0.025, mat_idx=0, tile_m=2.0)
        add_sd_box(bm, uv, s0, s1, d1 - 0.025, d1 + 0.025, zr - 0.025, zr + 0.025, mat_idx=0, tile_m=2.0)
        add_sd_box(bm, uv, s0 - 0.025, s0 + 0.025, d0, d1, zr - 0.025, zr + 0.025, mat_idx=0, tile_m=2.0)
        add_sd_box(bm, uv, s1 - 0.025, s1 + 0.025, d0, d1, zr - 0.025, zr + 0.025, mat_idx=0, tile_m=2.0)
    # Rigid vertical pickets (22mm thick, 0.36m spacing lower tier + 0.72m spacing upper tier) — clean silhouette, low poly!
    for dp in (d0, d1):
        sc = s0 + 0.36
        idx = 0
        while sc < s1 - 0.25:
            z_top = h_tot if idx % 2 == 0 else 2.15
            add_sd_box(bm, uv, sc - 0.012, sc + 0.012, dp - 0.012, dp + 0.012, 0.12, z_top, mat_idx=0, tile_m=1.5)
            sc += 0.36
            idx += 1
    for sp in (s0, s1):
        dc = d0 + 0.36
        idx = 0
        while dc < d1 - 0.25:
            z_top = h_tot if idx % 2 == 0 else 2.15
            add_sd_box(bm, uv, sp - 0.012, sp + 0.012, dc - 0.012, dc + 0.012, 0.12, z_top, mat_idx=0, tile_m=1.5)
            dc += 0.36
            idx += 1

    # 2. Both Basketball Backboards: BLACK with WHITE rectangular outline & orange rim (202434/F0009, F0014)
    d_mid = 0.5 * (d0 + d1)
    for sb_pos, sign_s in ((s0 + 0.55, 1.0), (s1 - 0.55, -1.0)):
        # Support post + arm
        add_sd_box(bm, uv, sb_pos - sign_s * 0.45 - 0.06, sb_pos - sign_s * 0.45 + 0.06, d_mid - 0.06, d_mid + 0.06, 0.0, 3.35, mat_idx=0, tile_m=1.0)
        add_sd_box(bm, uv, min(sb_pos, sb_pos - sign_s * 0.45), max(sb_pos, sb_pos - sign_s * 0.45), d_mid - 0.05, d_mid + 0.05, 3.05, 3.17, mat_idx=0, tile_m=1.0)
        # Black backboard (1.60m x 1.05m) + white border frame + shooter's box
        add_sd_box(bm, uv, sb_pos - 0.03, sb_pos + 0.03, d_mid - 0.80, d_mid + 0.80, 2.75, 3.80, mat_idx=1, tile_m=1.0)
        fw = sb_pos + sign_s * 0.036
        add_sd_box(bm, uv, fw - 0.01, fw + 0.01, d_mid - 0.80, d_mid + 0.80, 2.75, 2.81, mat_idx=2, tile_m=1.0)
        add_sd_box(bm, uv, fw - 0.01, fw + 0.01, d_mid - 0.80, d_mid + 0.80, 3.74, 3.80, mat_idx=2, tile_m=1.0)
        add_sd_box(bm, uv, fw - 0.01, fw + 0.01, d_mid - 0.80, d_mid - 0.74, 2.75, 3.80, mat_idx=2, tile_m=1.0)
        add_sd_box(bm, uv, fw - 0.01, fw + 0.01, d_mid + 0.74, d_mid + 0.80, 2.75, 3.80, mat_idx=2, tile_m=1.0)
        # Inner white shooter's square + orange rim
        add_sd_box(bm, uv, fw - 0.01, fw + 0.01, d_mid - 0.28, d_mid + 0.28, 2.95, 3.00, mat_idx=2, tile_m=0.5)
        add_sd_box(bm, uv, fw - 0.01, fw + 0.01, d_mid - 0.28, d_mid + 0.28, 3.36, 3.41, mat_idx=2, tile_m=0.5)
        add_sd_box(bm, uv, min(fw, fw + sign_s * 0.44), max(fw, fw + sign_s * 0.44), d_mid - 0.22, d_mid + 0.22, 2.94, 2.99, mat_idx=3, tile_m=0.5)

    # 3. White rules sign on pole by 4s2 cabinet (S=52.6, D=27.5) + 3 grey cylindrical slotted bins (202434/F0008, F0009, F0014)
    add_cylinder_uv(bm, uv, cf.sd_to_world(52.80, 27.60, 0.0), cf.sd_to_world(52.80, 27.60, 1.55), 0.025, 0.025, 6, mat_idx=0)
    n_east = -cf.AXIS_OUT
    cf.add_solid_panel_slab(bm, uv, cf.sd_to_world(52.80, 27.55, 1.32), cf.right_for_outward_normal(n_east), n_east, 0.48, 0.64, 0.024, front_mat_idx=2, back_mat_idx=0)

    for s_bin, d_bin in ((55.20, 21.60), (65.40, 21.80), (75.60, 21.60)):
        add_cylinder_uv(bm, uv, cf.sd_to_world(s_bin, d_bin, 0.02), cf.sd_to_world(s_bin, d_bin, 0.88), 0.23, 0.23, 12, mat_idx=4)
        add_cylinder_uv(bm, uv, cf.sd_to_world(s_bin, d_bin, 0.88), cf.sd_to_world(s_bin, d_bin, 0.92), 0.245, 0.245, 12, mat_idx=0)
        # 3 dark upper trash slots around top band
        for ang_d in (0, 120, 240):
            rad = math.radians(ang_d)
            sc_s = s_bin + 0.22 * math.cos(rad)
            dc_s = d_bin + 0.22 * math.sin(rad)
            add_sd_box(bm, uv, sc_s - 0.06, sc_s + 0.06, dc_s - 0.06, dc_s + 0.06, 0.68, 0.80, mat_idx=0, tile_m=0.3)

    # 4. Concrete curbs around playground (S=[50.98, 69.48], D=[37.95, 53.50]) & workout (S=[77.2, 83.1], D=[28.5, 33.4])
    for cs0, cs1, cd0, cd1 in ((50.95, 69.50, 37.90, 53.52), (77.15, 83.15, 28.45, 33.45)):
        add_sd_box(bm, uv, cs0, cs1, cd0 - 0.08, cd0 + 0.04, 0.02, 0.14, mat_idx=5, tile_m=1.5)
        add_sd_box(bm, uv, cs0, cs1, cd1 - 0.04, cd1 + 0.08, 0.02, 0.14, mat_idx=5, tile_m=1.5)
        add_sd_box(bm, uv, cs0 - 0.08, cs0 + 0.04, cd0, cd1, 0.02, 0.14, mat_idx=5, tile_m=1.5)
        add_sd_box(bm, uv, cs1 - 0.04, cs1 + 0.08, cd0, cd1, 0.02, 0.14, mat_idx=5, tile_m=1.5)

    # Dense Swedish ladder rungs on workout (S=78.5, D=[29.6, 30.8], Z=[0.35..2.35])
    add_sd_box(bm, uv, 78.47, 78.53, 29.55, 29.61, 0.02, 2.45, mat_idx=0, tile_m=1.0)
    add_sd_box(bm, uv, 78.47, 78.53, 30.75, 30.81, 0.02, 2.45, mat_idx=0, tile_m=1.0)
    for k in range(9):
        zr = 0.35 + k * 0.23
        add_cylinder_uv(bm, uv, cf.sd_to_world(78.50, 29.58, zr), cf.sd_to_world(78.50, 30.78, zr), 0.018, 0.018, 6, mat_idx=0)

    # 5. Clipped east hedge along outside of court fence (S=[56.9, 74.3], D=[24.15, 24.95]):
    # STATIC bare winter twig core + separate Season_Summer_Foliage leaf shell!
    add_sd_box(bm, uv, 56.95, 74.25, 24.28, 24.85, 0.04, 0.92, mat_idx=6, tile_m=1.2)
    _, t_main = finalize_obj(
        "YARD034 :: Sports Court Black 4m Fence & North Lawn Props",
        bm, [mat_black, mat_board, mat_white, mat_rim, mat_bin_grey, mat_curb, mat_twig], col,
    )

    bm_hl = bmesh.new()
    uv_hl = bm_hl.loops.layers.uv.new("UVMap")
    add_sd_box(bm_hl, uv_hl, 56.85, 74.35, 24.16, 24.96, 0.08, 1.05, mat_idx=0, tile_m=1.2)
    _, t_hl = finalize_obj("Season_Summer_Foliage :: YARD034 :: Court East Hedge Leaves", bm_hl, [mat_hedge_leaf], col)
    print(f"YARD034_COMPLETE tris={t_main + t_hl} (main={t_main}, hedge_leaves={t_hl})")
    assert t_main + t_hl <= 10000


# ---------------------------------------------------------------------------
# S15-06: YARD-033 — Dog park completion & south gate clearance/keypad
# ---------------------------------------------------------------------------
def build_yard033(scene):
    # 1. Archive erroneous bright pink curvy 'snake' path inside dog park
    archive_object(scene, bpy.data.objects.get("YARD010A :: Approach from single entrance"))

    # 2. Tone down / darken the bright white base plinth of Square Gazebo if present & add dark rivets
    gz = bpy.data.objects.get("YARD031 :: DogPark Square Gazebo")
    if gz and gz.type == "MESH":
        mat_dark_wood = bpy.data.materials.get("YARD031 :: Gazebo Dark Brown Timber")
        # Reassign any bright white plinth face at Z < 0.16 to dark timber
        if mat_dark_wood and mat_dark_wood.name in [m.name for m in gz.data.materials if m]:
            dw_idx = [m.name for m in gz.data.materials].index(mat_dark_wood.name)
            mw = gz.matrix_world
            for p in gz.data.polygons:
                if (mw @ p.center).z < 0.18:
                    p.material_index = dw_idx
            gz.data.update()

    # 3. Adjust south sliding gate lower rail clearance (+0.08m upward) & keypad position on wicket post
    for o in list(scene.objects):
        if o.type == "MESH" and o.parent and o.parent.name == "Vehicle sliding gate root":
            if "rail" in o.name.lower() or "bottom" in o.name.lower():
                _, _, _, _, z0, z1 = cf.obj_sdz(o)
                if z0 < 0.08:
                    o.location.z += 0.08
                    print(f"YARD033_GATE_CLEARANCE_LIFTED obj='{o.name}'")

    col = clear_collection(scene, "YARD033 :: DogPark Ground, DoubleTree, 2nd Bench & Black Fence")
    mat_sand = make_pbr_mat("YARD033 :: DogPark Natural Sand Soil", (0.34, 0.30, 0.24), roughness=0.94)
    mat_curb = bpy.data.materials.get("YARD012 :: Courtyard Curb Concrete") or make_pbr_mat("YARD033 :: Curb Concrete", (0.44, 0.44, 0.42), roughness=0.88)
    mat_black_fence = make_pbr_mat("YARD033 :: Economika Black Metal Fence", (0.04, 0.042, 0.046), roughness=0.48, metallic=0.55)
    mat_bark = make_pbr_mat("YARD033 :: DoubleTree Mature Bark", (0.16, 0.14, 0.12), roughness=0.92)
    mat_leaves = make_pbr_mat("YARD033 :: DoubleTree Summer Leaves", (0.11, 0.25, 0.07), roughness=0.85)
    mat_iron = make_pbr_mat("YARD033 :: Bench Cast Iron", (0.05, 0.055, 0.06), roughness=0.50, metallic=0.60)
    mat_wood = make_pbr_mat("YARD033 :: Bench Timber Slats", (0.28, 0.17, 0.09), roughness=0.76)
    mat_bin = make_pbr_mat("YARD033 :: Cylindrical Bin Wood", (0.24, 0.15, 0.09), roughness=0.78)
    mat_rivet = make_pbr_mat("YARD033 :: Gazebo Rivet Dark", (0.06, 0.05, 0.04), roughness=0.55, metallic=0.45)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # Smooth sandy-earth interior floor covering entire dog park cleanly (replacing pink snake!)
    add_sd_box(bm, uv, -10.95, 2.75, 9.85, 44.70, 0.01, 0.055, mat_idx=0, tile_m=3.0)

    # Straight concrete driveway curb along east/north edge with exact ~1.1m gap at NE wicket (D=[10.08, 11.18], 210725/F0002)
    add_sd_box(bm, uv, 3.05, 3.20, 11.28, 22.00, 0.02, 0.16, mat_idx=1, tile_m=1.2)
    add_sd_box(bm, uv, -10.95, 3.15, 9.48, 9.63, 0.02, 0.16, mat_idx=1, tile_m=1.2)

    # 2nd park bench + cylindrical slatted trash bin left (south) of square gazebo (210725/F0006)
    add_park_bench_and_bin(bm, uv, s_c=-6.45, d_c=31.50, face_dir=-1.0, mat_iron=5, mat_wood=6, mat_bin=7)

    # Decorative dark rivets along square gazebo yellow clapboard (S=[-4.59, -1.27], D=[28.94, 32.26])
    for sr in (-4.25, -3.55, -2.85, -2.15, -1.55):
        for zr in (0.45, 0.92):
            add_sd_box(bm, uv, sr - 0.02, sr + 0.02, 28.90, 28.95, zr - 0.02, zr + 0.02, mat_idx=8, tile_m=0.2)

    # Black metallic west/south border fence along Economika with characteristic double top rail (210725/F0004, F0006)
    d_w = 44.88
    for zr in (0.14, 1.98, 2.20):
        add_sd_box(bm, uv, -11.07, 2.87, d_w - 0.025, d_w + 0.025, zr - 0.025, zr + 0.025, mat_idx=2, tile_m=2.0)
    sp = -11.00
    while sp <= 2.85:
        add_sd_box(bm, uv, sp - 0.014, sp + 0.014, d_w - 0.014, d_w + 0.014, 0.14, 2.20, mat_idx=2, tile_m=1.0)
        sp += 0.28

    # South gate housing box front roller-guide slot plates (D=9.18, S=-11.07)
    add_sd_box(bm, uv, -11.28, -11.18, 9.10, 9.20, 0.12, 2.12, mat_idx=2, tile_m=0.8)
    add_sd_box(bm, uv, -10.96, -10.86, 9.10, 9.20, 0.12, 2.12, mat_idx=2, tile_m=0.8)

    # Mature double-trunk tree right at north corner of curb gap next to NE wicket (S=3.85, D=11.65, 210725/F0002)
    t_base = cf.sd_to_world(3.85, 11.65, 0.02)
    t1_top = cf.sd_to_world(3.65, 11.25, 5.40)
    t2_top = cf.sd_to_world(4.25, 12.45, 5.80)
    add_cylinder_uv(bm, uv, t_base, t1_top, 0.28, 0.15, 10, mat_idx=3)
    add_cylinder_uv(bm, uv, t_base + cf.AXIS_OUT * 0.18, t2_top, 0.26, 0.14, 10, mat_idx=3)
    # Main limbs
    add_cylinder_uv(bm, uv, t1_top, cf.sd_to_world(2.8, 10.4, 7.6), 0.12, 0.05, 6, mat_idx=3)
    add_cylinder_uv(bm, uv, t1_top, cf.sd_to_world(4.5, 10.8, 7.8), 0.11, 0.05, 6, mat_idx=3)
    add_cylinder_uv(bm, uv, t2_top, cf.sd_to_world(5.2, 13.4, 8.0), 0.12, 0.05, 6, mat_idx=3)
    add_cylinder_uv(bm, uv, t2_top, cf.sd_to_world(3.6, 13.6, 7.9), 0.11, 0.05, 6, mat_idx=3)

    _, t_main = finalize_obj(
        "YARD033 :: DogPark Sand, Curb, Bench, Economika Border & DoubleTree Bark",
        bm, [mat_sand, mat_curb, mat_black_fence, mat_bark, mat_leaves, mat_iron, mat_wood, mat_bin, mat_rivet], col,
    )

    bm_l = bmesh.new()
    uv_l = bm_l.loops.layers.uv.new("UVMap")
    for cs, cd, cz, r in ((3.2, 10.6, 7.2, 1.9), (4.6, 12.8, 7.6, 2.1), (3.8, 11.8, 8.2, 1.8)):
        add_leaf_cluster(bm_l, uv_l, cf.sd_to_world(cs, cd, cz), r, r, r * 0.78, mat_idx=0)
    _, t_l = finalize_obj("Season_Summer_Foliage :: YARD033 :: DoubleTree Leaves", bm_l, [mat_leaves], col)
    print(f"YARD033_COMPLETE tris={t_main + t_l} (main={t_main}, leaves={t_l})")
    assert t_main + t_l <= 6000


# ---------------------------------------------------------------------------
# S15-07: YARD-036 — North alley A-08 cross-section, parking alignment, 2 vent columns, leaning tree, A-support & Thuja
# ---------------------------------------------------------------------------
def build_yard036(scene):
    # 1. Align parked cars strictly against east curb along House 4 (D=[3.10, 4.88], removing center-road car!)
    for cname in ("CC0 :: ParkedCar Courtyard 01", "CC0 :: ParkedCar Courtyard 02", "CC0 :: ParkedCar Courtyard 03"):
        car = bpy.data.objects.get(cname)
        if car:
            _, _, d0, d1, _, _ = cf.obj_sdz(car)
            cur_d = 0.5 * (d0 + d1)
            target_d = 4.05
            car.location += cf.AXIS_OUT * (target_d - cur_d)
            print(f"YARD036_CAR_ALIGNED '{cname}' D {cur_d:.2f} -> {target_d:.2f}")

    col = clear_collection(scene, "YARD036 :: North Alley A08, Vent Columns, Leaning Tree & Thuja")
    mat_paver = bpy.data.materials.get("YARD019 :: A08 Narrow Grey Footpath Tiles") or make_pbr_mat("YARD036 :: A08 Wide Footpath Paver", (0.48, 0.48, 0.46), roughness=0.84)
    mat_curb = bpy.data.materials.get("YARD012 :: Courtyard Curb Concrete") or make_pbr_mat("YARD036 :: Concrete", (0.44, 0.44, 0.42), roughness=0.88)
    mat_vent = make_pbr_mat("YARD036 :: Grey Vent Column Metal", (0.38, 0.40, 0.42), roughness=0.66, metallic=0.30)
    mat_manhole = bpy.data.materials.get("YARD031 :: Cast Iron Manhole") or make_pbr_mat("YARD036 :: Lawn Manhole", (0.14, 0.14, 0.15), roughness=0.68, metallic=0.55)
    mat_bark = bpy.data.materials.get("YARD033 :: DoubleTree Mature Bark") or make_pbr_mat("YARD036 :: Tree Bark", (0.16, 0.14, 0.12), roughness=0.92)
    mat_wood = bpy.data.materials.get("YARD033 :: Bench Timber Slats") or make_pbr_mat("YARD036 :: Wood", (0.28, 0.17, 0.09), roughness=0.78)
    mat_iron = bpy.data.materials.get("YARD033 :: Bench Cast Iron") or make_pbr_mat("YARD036 :: Iron", (0.05, 0.055, 0.06), roughness=0.50, metallic=0.60)
    mat_bin = bpy.data.materials.get("YARD033 :: Cylindrical Bin Wood") or make_pbr_mat("YARD036 :: Bin", (0.24, 0.15, 0.09), roughness=0.78)
    mat_sign = make_pbr_mat("YARD036 :: No Dogs A-Support Sign", (0.88, 0.88, 0.86), roughness=0.40)
    mat_thuja = bpy.data.materials.get("YARD017 :: Conical Thuja Foliage") or make_pbr_mat("YARD017 :: Conical Thuja Foliage", (0.06, 0.18, 0.05), roughness=0.86)
    mat_leaves = bpy.data.materials.get("YARD033 :: DoubleTree Summer Leaves") or make_pbr_mat("YARD036 :: Summer Leaves", (0.11, 0.25, 0.07), roughness=0.85)
    mat_twig = bpy.data.materials.get("YARD034 :: Hedge Winter Bare Twigs") or make_pbr_mat("YARD036 :: Hedge Twigs", (0.12, 0.09, 0.07), roughness=0.92)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Shifted wide walkway A-08 (1.90m wide, D=[10.20, 12.10], S=[52.0, 110.0]) flush beside narrow 0.8m hedge buffer (D=[9.2, 10.1])
    add_sd_box(bm, uv, 52.0, 110.0, 10.20, 12.10, 0.02, 0.065, mat_idx=0, tile_m=1.6)
    add_sd_box(bm, uv, 52.0, 110.0, 10.10, 10.22, 0.02, 0.12, mat_idx=1, tile_m=1.5)
    add_sd_box(bm, uv, 52.0, 110.0, 12.08, 12.20, 0.02, 0.12, mat_idx=1, tile_m=1.5)
    # Narrow hedge buffer bare twig core along D=[9.35, 9.95] (202434/F0012, F0015)
    add_sd_box(bm, uv, 54.0, 108.0, 9.40, 9.90, 0.04, 0.72, mat_idx=11, tile_m=1.5)

    # 2. Two park benches + cylindrical slatted bins on east side of A-08 facing west (+AXIS_OUT, backs to road!)
    add_park_bench_and_bin(bm, uv, s_c=68.0, d_c=9.88, face_dir=1.0, mat_iron=6, mat_wood=5, mat_bin=7)
    add_park_bench_and_bin(bm, uv, s_c=90.5, d_c=9.88, face_dir=1.0, mat_iron=6, mat_wood=5, mat_bin=7)

    # 3. Two vertical grey vent columns (h=0.96m, 0.28x0.28m) + round manhole flush between them on lawn (202434/F0010, F0012)
    for sv in (54.0, 56.1):
        add_sd_box(bm, uv, sv - 0.14, sv + 0.14, 17.85, 18.13, 0.02, 0.96, mat_idx=2, tile_m=0.8)
        add_sd_box(bm, uv, sv - 0.17, sv + 0.17, 17.82, 18.16, 0.96, 1.01, mat_idx=6, tile_m=0.5)
    add_cylinder_uv(bm, uv, cf.sd_to_world(55.05, 17.99, 0.02), cf.sd_to_world(55.05, 17.99, 0.075), 0.36, 0.35, 14, mat_idx=3)

    # 4. Characteristic leaning tree west of A-08 (S=85.0, D=14.4, 202434/F0012, F0015)
    add_cylinder_uv(bm, uv, cf.sd_to_world(85.0, 14.4, 0.02), cf.sd_to_world(87.2, 13.0, 5.8), 0.22, 0.11, 8, mat_idx=4)
    add_cylinder_uv(bm, uv, cf.sd_to_world(87.2, 13.0, 5.8), cf.sd_to_world(88.6, 11.8, 8.2), 0.10, 0.04, 6, mat_idx=4)
    add_cylinder_uv(bm, uv, cf.sd_to_world(87.2, 13.0, 5.8), cf.sd_to_world(86.4, 14.2, 8.1), 0.09, 0.04, 6, mat_idx=4)

    # 5. Young sapling on A-frame wooden tripod support with 'No Dog Walking' sign (S=78.5, D=13.2, 202434/F0012)
    add_cylinder_uv(bm, uv, cf.sd_to_world(78.5, 13.2, 0.02), cf.sd_to_world(78.5, 13.2, 3.2), 0.045, 0.022, 6, mat_idx=4)
    add_cylinder_uv(bm, uv, cf.sd_to_world(78.0, 12.7, 0.02), cf.sd_to_world(78.5, 13.2, 1.45), 0.032, 0.028, 6, mat_idx=5)
    add_cylinder_uv(bm, uv, cf.sd_to_world(79.0, 13.7, 0.02), cf.sd_to_world(78.5, 13.2, 1.45), 0.032, 0.028, 6, mat_idx=5)
    n_s = -cf.AXIS_ALONG
    cf.add_solid_panel_slab(bm, uv, cf.sd_to_world(78.32, 13.08, 1.08), cf.right_for_outward_normal(n_s), n_s, 0.26, 0.34, 0.018, front_mat_idx=8, back_mat_idx=5)

    # 6. Confirmed EVERGREEN Conical Thuja at north lawn beside road (S=51.8, D=12.4, 202434/F0010 — stays STATIC in Winter!)
    add_cylinder_uv(bm, uv, cf.sd_to_world(51.8, 12.4, 0.02), cf.sd_to_world(51.8, 12.4, 0.35), 0.09, 0.08, 8, mat_idx=4)
    add_cylinder_uv(bm, uv, cf.sd_to_world(51.8, 12.4, 0.30), cf.sd_to_world(51.8, 12.4, 2.55), 0.56, 0.06, 10, mat_idx=9)

    _, t_main = finalize_obj(
        "YARD036 :: North Alley A08, Vent Columns, Leaning Tree & Evergreen Thuja",
        bm, [mat_paver, mat_curb, mat_vent, mat_manhole, mat_bark, mat_wood, mat_iron, mat_bin, mat_sign, mat_thuja, mat_leaves, mat_twig], col,
    )

    # Separate Season_Summer_Foliage leaves for leaning tree, sapling & hedge buffer
    bm_l = bmesh.new()
    uv_l = bm_l.loops.layers.uv.new("UVMap")
    add_sd_box(bm_l, uv_l, 54.0, 108.0, 9.30, 10.00, 0.08, 0.84, mat_idx=0, tile_m=1.5)
    add_leaf_cluster(bm_l, uv_l, cf.sd_to_world(87.8, 12.8, 7.8), 2.1, 2.0, 1.6, mat_idx=0)
    add_leaf_cluster(bm_l, uv_l, cf.sd_to_world(78.5, 13.2, 2.8), 0.85, 0.85, 0.9, mat_idx=0)
    _, t_l = finalize_obj("Season_Summer_Foliage :: YARD036 :: A08 Hedge & Trees Leaves", bm_l, [mat_leaves], col)
    print(f"YARD036_COMPLETE tris={t_main + t_l} (main={t_main}, leaves={t_l})")
    assert t_main + t_l <= 9000


# ---------------------------------------------------------------------------
# S15-08: YARD-037 — NW workout sector at blue 2A fence (093639/F0001-F0002)
# ---------------------------------------------------------------------------
def build_yard037(scene):
    col = clear_collection(scene, "YARD037 :: NW Workout Sector, Lower Blue Fence Mesh & V-Tree")
    mat_black = bpy.data.materials.get("YARD034 :: Court Black Steel Fence") or make_pbr_mat("YARD037 :: Black Workout Steel", (0.045, 0.048, 0.052), roughness=0.46, metallic=0.55)
    mat_board = make_pbr_mat("YARD037 :: Sloped Workout Board Brown", (0.28, 0.14, 0.07), roughness=0.72)
    mat_pole = make_pbr_mat("YARD037 :: Grey Light Pole", (0.44, 0.46, 0.48), roughness=0.48, metallic=0.60)
    mat_wood = bpy.data.materials.get("YARD033 :: Bench Timber Slats") or make_pbr_mat("YARD037 :: Bench Wood", (0.28, 0.17, 0.09), roughness=0.78)
    mat_iron = bpy.data.materials.get("YARD033 :: Bench Cast Iron") or make_pbr_mat("YARD037 :: Iron", (0.05, 0.055, 0.06), roughness=0.50, metallic=0.60)
    mat_bin = bpy.data.materials.get("YARD033 :: Cylindrical Bin Wood") or make_pbr_mat("YARD037 :: Bin", (0.24, 0.15, 0.09), roughness=0.78)
    mat_bark = bpy.data.materials.get("YARD033 :: DoubleTree Mature Bark") or make_pbr_mat("YARD037 :: Bark", (0.16, 0.14, 0.12), roughness=0.92)
    mat_leaves = bpy.data.materials.get("YARD033 :: DoubleTree Summer Leaves") or make_pbr_mat("YARD037 :: Leaves", (0.11, 0.25, 0.07), roughness=0.85)
    mat_mesh = bpy.data.materials.get("YARD010A :: DogPark Wire Mesh") or make_pbr_mat(
        "YARD037 :: Lower Fence Wire Mesh", (1.0, 1.0, 1.0), roughness=0.58, metallic=0.40,
        alb_path=MAPS_DIR / "DogPark_WireMesh_RGBA.png", alpha_clip=True,
    )

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Black pull-up / monkey-bar complex + sloped brown exercise board (S=[98.0, 103.5], D=[31.0, 34.8], clear of YARD-017 S=[77.2,83.1]!)
    for sx in (98.5, 100.5, 102.5):
        for dx in (31.6, 33.8):
            add_sd_box(bm, uv, sx - 0.04, sx + 0.04, dx - 0.04, dx + 0.04, 0.02, 2.45, mat_idx=0, tile_m=1.0)
    # Top horizontal monkey bars + pull-up bars
    add_sd_box(bm, uv, 98.5, 102.5, 31.56, 31.64, 2.38, 2.46, mat_idx=0, tile_m=1.0)
    add_sd_box(bm, uv, 98.5, 102.5, 33.76, 33.84, 2.38, 2.46, mat_idx=0, tile_m=1.0)
    for k in range(7):
        sr = 98.75 + k * 0.58
        add_cylinder_uv(bm, uv, cf.sd_to_world(sr, 31.60, 2.40), cf.sd_to_world(sr, 33.80, 2.40), 0.02, 0.02, 6, mat_idx=0)
    # Sloped brown board/slide attached at south-west side (093639/F0001)
    p0 = cf.sd_to_world(102.5, 32.7, 0.95)
    p1 = cf.sd_to_world(104.3, 32.7, 0.08)
    sdir = (p1 - p0).normalized()
    ndir = sdir.cross(cf.AXIS_OUT).normalized()
    c_bd = 0.5 * (p0 + p1)
    # Build box along sloped axis
    hx, hy, hz = (p1 - p0).length * 0.5, 0.34, 0.04
    corners = [
        c_bd + sdir * (dx * hx) + cf.AXIS_OUT * (dy * hy) + ndir * (dz * hz)
        for dx, dy, dz in (
            (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
            (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1),
        )
    ]
    vs = [bm.verts.new(p) for p in corners]
    for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = 1
        for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv].uv = uvp

    # 2. Park bench near blue fence + grey light pole (093639/F0001)
    add_park_bench_and_bin(bm, uv, s_c=106.2, d_c=35.4, face_dir=-1.0, mat_iron=4, mat_wood=3, mat_bin=5)
    add_cylinder_uv(bm, uv, cf.sd_to_world(99.5, 29.6, 0.02), cf.sd_to_world(99.5, 29.6, 6.40), 0.08, 0.055, 8, mat_idx=2)

    # 3. Lower thin alpha-cutout mesh (h=0.60m) along northern blue 2A fence (S=124.72, D=[18.0, 36.8])
    add_sd_box(bm, uv, 124.71, 124.73, 18.0, 36.80, 0.05, 0.65, mat_idx=8, tile_m=0.60)

    # 4. Characteristic V-trunk tree right beside blue fence (S=114.0, D=34.8, 093639/F0001)
    vb = cf.sd_to_world(114.0, 34.8, 0.02)
    add_cylinder_uv(bm, uv, vb, cf.sd_to_world(112.4, 34.2, 5.6), 0.22, 0.10, 8, mat_idx=6)
    add_cylinder_uv(bm, uv, vb, cf.sd_to_world(115.4, 35.4, 5.9), 0.21, 0.10, 8, mat_idx=6)

    _, t_main = finalize_obj(
        "YARD037 :: NW Workout, Bench, Light Pole, Lower Mesh & V-Tree Bark",
        bm, [mat_black, mat_board, mat_pole, mat_wood, mat_iron, mat_bin, mat_bark, mat_leaves, mat_mesh], col,
    )

    bm_l = bmesh.new()
    uv_l = bm_l.loops.layers.uv.new("UVMap")
    add_leaf_cluster(bm_l, uv_l, cf.sd_to_world(112.2, 34.2, 6.8), 1.9, 1.8, 1.5, mat_idx=0)
    add_leaf_cluster(bm_l, uv_l, cf.sd_to_world(115.6, 35.4, 7.0), 2.0, 1.9, 1.6, mat_idx=0)
    _, t_l = finalize_obj("Season_Summer_Foliage :: YARD037 :: V-Tree Leaves", bm_l, [mat_leaves], col)
    print(f"YARD037_COMPLETE tris={t_main + t_l} (main={t_main}, leaves={t_l})")
    assert t_main + t_l <= 6000


def main():
    scene = bpy.context.scene
    build_yard034(scene)
    build_yard033(scene)
    build_yard036(scene)
    build_yard037(scene)
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
    print("WAVE3_BLENDER_SAVE_PASS")


if __name__ == "__main__":
    main()
