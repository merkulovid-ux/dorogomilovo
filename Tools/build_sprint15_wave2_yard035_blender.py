"""Sprint 15 Wave 2 (YARD-035): Geodesic relocation of north gates YARD-018 (~90 deg & ~15-20m)
from erroneous NW corner to the real EASTERN line flush with House 4 river facade (D = -12.80)
at the NE corner ('TRIO Interior'), per 202434/F0018-F0021 & 182941/00:15.5-00:38.0:
1. Archive misoriented legacy YARD018 object blocking NW corner.
2. Open 90-deg NW turn along north gable (S=116.16..124.80) with curved radius curb & asphalt exit.
3. Continuous dark-blue sectional fence along 2A boundary (S=124.80, D=[-12.80, 36.85]) with
   solid blue corrugated eastern section.
4. Eastern line (D=-12.80, north->south): outer low square tiled vent shaft (0.96m) + Sign 3.1 ->
   2-leaf swing gate with electric linear actuators + 2 inner photocell bollards (0.72m) ->
   south gate post (automation box + blue sign + Sign 3.27/tow-away) -> fence bay with 3 outer
   hemispheres N-S + inner divider grass island with curb -> pedestrian wicket with tall U-portal
   flush against House 4 NE corner (S=116.16).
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


def make_pbr_mat(name, base_color, roughness=0.60, metallic=0.30, alb_path=None):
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


def add_uv_box(bm, uv, center, dir_x, dir_y, dir_z, sx, sy, sz, mat_idx=0, tile_m=1.5):
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    corners = [
        center + dir_x * (dx * hx) + dir_y * (dy * hy) + dir_z * (dz * hz)
        for dx, dy, dz in (
            (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
            (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1),
        )
    ]
    vs = [bm.verts.new(p) for p in corners]
    for idxs, ulen, vlen in (
        ((0, 3, 2, 1), sx, sy), ((4, 5, 6, 7), sx, sy),
        ((0, 1, 5, 4), sx, sz), ((2, 3, 7, 6), sx, sz),
        ((1, 2, 6, 5), sy, sz), ((3, 0, 4, 7), sy, sz),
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


def add_hemisphere_uv(bm, uv, s_c, d_c, z_base=0.02, radius=0.26, mat_idx=4):
    """Low-poly concrete anti-parking hemisphere (8 segs x 3 rings)."""
    segs, rings = 8, 3
    center = cf.sd_to_world(s_c, d_c, z_base)
    ring_vs = []
    for r_i in range(rings):
        phi = (math.pi * 0.5) * (r_i / rings)
        rr = radius * math.cos(phi)
        zz = radius * math.sin(phi)
        row = []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            p = center + cf.AXIS_ALONG * (rr * math.cos(ang)) + cf.AXIS_OUT * (rr * math.sin(ang)) + cf.UP * zz
            row.append(bm.verts.new(p))
        ring_vs.append(row)
    top_v = bm.verts.new(center + cf.UP * radius)
    for r_i in range(rings - 1):
        for k in range(segs):
            kn = (k + 1) % segs
            f = bm.faces.new([ring_vs[r_i][k], ring_vs[r_i][kn], ring_vs[r_i + 1][kn], ring_vs[r_i + 1][k]])
            f.material_index = mat_idx
            for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                lp[uv].uv = uvp
    for k in range(segs):
        kn = (k + 1) % segs
        f = bm.faces.new([ring_vs[-1][k], ring_vs[-1][kn], top_v])
        f.material_index = mat_idx
        for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (0.5, 1))):
            lp[uv].uv = uvp


def main():
    scene = bpy.context.scene

    # 1. Archive misoriented legacy YARD018 north gate blocking NW corner!
    old_y18 = bpy.data.objects.get("YARD018 :: North Blue Fence, Gates, Vent Shaft, Hemispheres & Sign")
    if old_y18 is not None:
        archive_object(scene, old_y18)
        print("YARD035_ARCHIVED_LEGACY_YARD018")

    col = clear_collection(scene, "YARD035 :: NE Relocated North Gates, Fence & Vent Shaft")

    mat_blue = make_pbr_mat("YARD035 :: North Fence Dark Blue Metal", (0.045, 0.095, 0.21), roughness=0.48, metallic=0.45)
    mat_blue_sheet = make_pbr_mat("YARD035 :: North Fence Solid Blue Sheet", (0.040, 0.085, 0.19), roughness=0.52, metallic=0.40)
    mat_vent_tile = make_pbr_mat("YARD035 :: NE Vent Shaft Tile", (0.36, 0.35, 0.33), roughness=0.76, metallic=0.05)
    mat_dark_steel = make_pbr_mat("YARD035 :: Gate Automation & Grille Dark", (0.10, 0.11, 0.12), roughness=0.54, metallic=0.58)
    mat_concrete = bpy.data.materials.get("YARD012 :: Courtyard Curb Concrete") or make_pbr_mat("YARD035 :: Concrete Curb & Hemispheres", (0.44, 0.44, 0.42), roughness=0.88)
    mat_grass = bpy.data.materials.get("Grass") or make_pbr_mat("YARD035 :: Divider Island Grass", (0.14, 0.28, 0.08), roughness=0.92)
    mat_sign327 = bpy.data.materials.get("H4012 :: Traffic Sign 327") or make_pbr_mat(
        "H4012 :: Traffic Sign 327", (1.0, 1.0, 1.0), roughness=0.35, metallic=0.10,
        alb_path=MAPS_DIR / "H4012_Sign_327.png",
    )
    mat_sign31 = bpy.data.materials.get("YARD018 :: Sign No Entry Brick") or make_pbr_mat("YARD035 :: Sign 3.1 No Entry", (0.68, 0.08, 0.08), roughness=0.35, metallic=0.10)
    mat_blue_info = make_pbr_mat("YARD035 :: Gate Blue Info Sign", (0.07, 0.20, 0.52), roughness=0.40, metallic=0.10)
    mat_white_plate = make_pbr_mat("YARD035 :: Tow Away White Plate", (0.84, 0.84, 0.82), roughness=0.45, metallic=0.05)
    mat_asphalt = bpy.data.materials.get("Asphalt") or make_pbr_mat("YARD035 :: North Exit Asphalt", (0.14, 0.15, 0.16), roughness=0.88)

    # Separate static geometry (no MeshCollider needed on thin fence pickets -> put pickets in dedicated thin mesh!)
    bm_solid = bmesh.new()
    uv_s = bm_solid.loops.layers.uv.new("UVMap")
    bm_fence = bmesh.new()
    uv_f = bm_fence.loops.layers.uv.new("UVMap")

    s_north = 124.80     # Parallel to House 4 north gable S=116.16 (8.64m wide open exit lane!)
    d_east = -12.80      # Flush with House 4 river facade line (D=-12.70)
    d_west_end = 36.85   # Meets rotunda / western 2A perimeter

    # 1. North exit asphalt pad (open NW corner -> east to embankment)
    add_sd_box(bm_solid, uv_s, 116.20, s_north + 0.20, d_east - 2.60, 4.50, -0.06, 0.028, mat_idx=10, tile_m=3.0)

    # 2. Curved radius concrete curb around NW corner of House 4 (202434/F0018)
    nw_curve = [
        (113.40, 2.75), (114.90, 2.55), (116.15, 1.95),
        (117.10, 0.90), (117.55, -0.45), (117.60, -2.50),
    ]
    for i in range(len(nw_curve) - 1):
        p0 = cf.sd_to_world(nw_curve[i][0], nw_curve[i][1], 0.085)
        p1 = cf.sd_to_world(nw_curve[i + 1][0], nw_curve[i + 1][1], 0.085)
        seg = p1 - p0
        t_dir = seg.normalized()
        n_dir = cf.UP.cross(t_dir).normalized()
        add_uv_box(bm_solid, uv_s, 0.5 * (p0 + p1), t_dir, n_dir, cf.UP, seg.length + 0.03, 0.14, 0.14, mat_idx=4, tile_m=1.2)

    # 3. Continuous dark-blue sectional fence along 2A boundary (west -> east at S=124.80)
    # Posts every 2.75m, double top rail (Z=1.92 & Z=2.12), bottom rail (Z=0.14)
    n_bays = int(round((d_west_end - d_east) / 2.75))
    for i in range(n_bays + 1):
        di = d_east + (d_west_end - d_east) * (i / n_bays)
        add_sd_box(bm_fence, uv_f, s_north - 0.045, s_north + 0.045, di - 0.045, di + 0.045, 0.0, 2.22, mat_idx=0, tile_m=1.0)
    # Horizontal rails along entire northern line
    for zr in (0.14, 1.92, 2.12):
        add_sd_box(bm_fence, uv_f, s_north - 0.025, s_north + 0.025, d_east, d_west_end, zr - 0.025, zr + 0.025, mat_idx=0, tile_m=2.0)
    # Solid blue corrugated eastern privacy backing (D in [-6.0, 6.0], per 182941/F0001) + pickets elsewhere
    add_sd_box(bm_fence, uv_f, s_north + 0.025, s_north + 0.055, -6.00, 6.00, 0.12, 2.12, mat_idx=1, tile_m=2.0)
    # Pickets at 0.24m spacing along west->east line (clean low-poly budget!)
    d_p = d_east + 0.24
    while d_p < d_west_end - 0.15:
        add_sd_box(bm_fence, uv_f, s_north - 0.012, s_north + 0.012, d_p - 0.012, d_p + 0.012, 0.14, 2.12, mat_idx=0, tile_m=1.0)
        d_p += 0.24

    # 4. EASTERN LINE (D = -12.80, north S=124.80 -> south S=116.16, facing Berezhkovskaya nab.!)
    # 4a. Unified outer low square tiled vent shaft outside north gate post (S=[123.55, 124.85], D=[-14.25, -12.92], Z=[0, 0.96])
    add_sd_box(bm_solid, uv_s, 123.55, 124.85, -14.25, -12.92, 0.00, 0.92, mat_idx=2, tile_m=1.0)
    add_sd_box(bm_solid, uv_s, 123.50, 124.90, -14.30, -12.87, 0.92, 0.98, mat_idx=4, tile_m=1.0)  # coping rim
    add_sd_box(bm_solid, uv_s, 123.72, 124.68, -14.08, -13.08, 0.96, 1.00, mat_idx=3, tile_m=0.5)  # top louver grille

    # Sign 3.1 'No Entry' mounted outside facing Berezhkovskaya nab. (-AXIS_OUT) by vent shaft (182941/F0003)
    add_cylinder_uv(bm_solid, uv_s, cf.sd_to_world(124.75, -13.05, 0.0), cf.sd_to_world(124.75, -13.05, 2.75), 0.032, 0.028, 8, mat_idx=3)
    n_east = -cf.AXIS_OUT
    r_east = cf.right_for_outward_normal(n_east)
    cf.add_solid_panel_slab(bm_solid, uv_s, cf.sd_to_world(124.75, -13.10, 2.48), r_east, n_east, 0.56, 0.56, 0.024, front_mat_idx=7, back_mat_idx=3)

    # 4b. Heavy gate posts along eastern line D=-12.80:
    # North gate post S=123.50, South gate post S=119.30, Wicket north post S=117.35, Wicket south post S=116.22
    for sp in (123.50, 119.30, 117.35, 116.22):
        h_p = 2.42 if sp <= 117.4 else 2.26
        add_sd_box(bm_solid, uv_s, sp - 0.06, sp + 0.06, d_east - 0.06, d_east + 0.06, 0.0, h_p, mat_idx=0, tile_m=1.0)

    # Short north connector bay S=[123.50, 124.80]
    for zr in (0.14, 1.92, 2.12):
        add_sd_box(bm_fence, uv_f, 123.50, s_north, d_east - 0.025, d_east + 0.025, zr - 0.025, zr + 0.025, mat_idx=0, tile_m=1.5)
    for k in range(1, 5):
        sk = 123.50 + k * 0.26
        add_sd_box(bm_fence, uv_f, sk - 0.012, sk + 0.012, d_east - 0.012, d_east + 0.012, 0.14, 2.12, mat_idx=0, tile_m=1.0)

    # 4c. 2-leaf swing vehicle gates S=[119.30, 123.50] + 2 horizontal electric actuators (202434/F0021)
    for s_a, s_b in ((119.36, 121.38), (121.42, 123.44)):
        for zr in (0.18, 1.08, 2.08):
            add_sd_box(bm_fence, uv_f, s_a, s_b, d_east - 0.025, d_east + 0.025, zr - 0.028, zr + 0.028, mat_idx=0, tile_m=1.5)
        add_sd_box(bm_fence, uv_f, s_a, s_a + 0.045, d_east - 0.025, d_east + 0.025, 0.18, 2.08, mat_idx=0, tile_m=1.0)
        add_sd_box(bm_fence, uv_f, s_b - 0.045, s_b, d_east - 0.025, d_east + 0.025, 0.18, 2.08, mat_idx=0, tile_m=1.0)
        sp_k = s_a + 0.22
        while sp_k < s_b - 0.12:
            add_sd_box(bm_fence, uv_f, sp_k - 0.012, sp_k + 0.012, d_east - 0.012, d_east + 0.012, 0.18, 2.08, mat_idx=0, tile_m=1.0)
            sp_k += 0.20
    # 2 horizontal linear electric actuator arms mounted on inside (+D) of both leaves at Z=0.78m
    add_cylinder_uv(bm_solid, uv_s, cf.sd_to_world(119.32, d_east + 0.14, 0.78), cf.sd_to_world(120.22, d_east + 0.08, 0.78), 0.042, 0.026, 8, mat_idx=3)
    add_cylinder_uv(bm_solid, uv_s, cf.sd_to_world(123.48, d_east + 0.14, 0.78), cf.sd_to_world(122.58, d_east + 0.08, 0.78), 0.042, 0.026, 8, mat_idx=3)

    # 4d. 2 protective photocell bollards INSIDE courtyard before gates (D = -11.95, h = 0.72m, 202434/F0021)
    for sp_ph in (119.32, 123.48):
        add_sd_box(bm_fence, uv_f, sp_ph - 0.035, sp_ph + 0.035, -11.98, -11.91, 0.02, 0.74, mat_idx=3, tile_m=0.5)

    # 4e. South gate post details: automation box (Z=[0.40, 0.90]), blue sign (Z=[1.48, 1.92]), Sign 3.27 + tow-away
    add_sd_box(bm_solid, uv_s, 118.92, 119.26, d_east - 0.04, d_east + 0.18, 0.40, 0.90, mat_idx=3, tile_m=0.5)
    n_west = cf.AXIS_OUT
    r_west = cf.right_for_outward_normal(n_west)
    cf.add_solid_panel_slab(bm_solid, uv_s, cf.sd_to_world(119.12, d_east + 0.08, 1.70), r_west, n_west, 0.36, 0.48, 0.020, front_mat_idx=8, back_mat_idx=3)
    # Sign 3.27 + tow-away plate facing exiting courtyard cars (+AXIS_OUT) on pole at S=118.40
    add_cylinder_uv(bm_solid, uv_s, cf.sd_to_world(118.40, d_east + 0.12, 0.0), cf.sd_to_world(118.40, d_east + 0.12, 2.75), 0.028, 0.026, 8, mat_idx=3)
    cf.add_solid_panel_slab(bm_solid, uv_s, cf.sd_to_world(118.40, d_east + 0.17, 2.48), r_west, n_west, 0.54, 0.54, 0.024, front_mat_idx=6, back_mat_idx=3)
    cf.add_solid_panel_slab(bm_solid, uv_s, cf.sd_to_world(118.40, d_east + 0.17, 1.98), r_west, n_west, 0.54, 0.26, 0.022, front_mat_idx=9, back_mat_idx=3)

    # 4f. Fixed fence bay S=[117.35, 119.30] + 3 outer hemispheres N-S + inner divider grass island with curb!
    for zr in (0.14, 1.92, 2.12):
        add_sd_box(bm_fence, uv_f, 117.35, 119.30, d_east - 0.025, d_east + 0.025, zr - 0.025, zr + 0.025, mat_idx=0, tile_m=1.5)
    sp_b = 117.55
    while sp_b < 119.20:
        add_sd_box(bm_fence, uv_f, sp_b - 0.012, sp_b + 0.012, d_east - 0.012, d_east + 0.012, 0.14, 2.12, mat_idx=0, tile_m=1.0)
        sp_b += 0.20
    # 3 concrete hemispheres OUTSIDE fence in N-S line (D = -13.62, per 202434/F0021)
    for sh in (117.65, 118.30, 118.95):
        add_hemisphere_uv(bm_solid, uv_s, sh, -13.62, z_base=0.025, radius=0.26, mat_idx=4)
    # Inner divider grass island with concrete curb separating vehicle lane from wicket approach
    add_sd_box(bm_solid, uv_s, 117.50, 119.15, d_east + 0.12, -8.80, 0.02, 0.09, mat_idx=5, tile_m=2.0)
    add_sd_box(bm_solid, uv_s, 117.38, 117.52, d_east + 0.08, -8.68, 0.02, 0.15, mat_idx=4, tile_m=1.2)
    add_sd_box(bm_solid, uv_s, 119.13, 119.27, d_east + 0.08, -8.68, 0.02, 0.15, mat_idx=4, tile_m=1.2)
    add_sd_box(bm_solid, uv_s, 117.38, 119.27, -8.82, -8.68, 0.02, 0.15, mat_idx=4, tile_m=1.2)

    # 4g. Pedestrian wicket with tall U-portal overhead crossbar flush against House 4 NE corner (S=[116.22, 117.35], 202434/F0020)
    add_sd_box(bm_solid, uv_s, 116.18, 117.40, d_east - 0.06, d_east + 0.06, 2.34, 2.44, mat_idx=0, tile_m=1.2)  # overhead U-portal beam
    # Slightly ajar open wicket leaf (or closed leaf frame with thin bars)
    for zr in (0.16, 1.12, 2.10):
        add_sd_box(bm_fence, uv_f, 116.30, 117.28, d_east - 0.02, d_east + 0.02, zr - 0.022, zr + 0.022, mat_idx=0, tile_m=1.0)
    for k in range(1, 5):
        sw = 116.30 + k * 0.20
        add_sd_box(bm_fence, uv_f, sw - 0.011, sw + 0.011, d_east - 0.011, d_east + 0.011, 0.16, 2.10, mat_idx=0, tile_m=1.0)

    mats = [
        mat_blue, mat_blue_sheet, mat_vent_tile, mat_dark_steel, mat_concrete,
        mat_grass, mat_sign327, mat_sign31, mat_blue_info, mat_white_plate, mat_asphalt,
    ]
    total_tris = 0
    for name, bm_cur in (
        ("YARD035 :: NE Gate Structure, Vent Shaft, Island & Hemispheres", bm_solid),
        ("YARD035 :: NE Blue Fence & Gate Bars", bm_fence),
    ):
        bmesh.ops.recalc_face_normals(bm_cur, faces=bm_cur.faces)
        me = bpy.data.meshes.new(name)
        bm_cur.to_mesh(me)
        bm_cur.free()
        for m in mats:
            me.materials.append(m)
        obj = bpy.data.objects.new(name, me)
        col.objects.link(obj)
        t = sum(max(1, len(p.vertices) - 2) for p in me.polygons)
        total_tris += t
        print(f"YARD035_BUILT obj='{name}' tris={t}")

    print(f"YARD035_COMPLETE total_tris={total_tris}")
    assert total_tris <= 8000, f"YARD-035 budget exceeded: {total_tris}"

    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
    print("YARD035_BLENDER_SAVE_PASS")


if __name__ == "__main__":
    main()
