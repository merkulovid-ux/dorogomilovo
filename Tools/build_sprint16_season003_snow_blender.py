"""Sprint 16 S16-01 (SEASON-003): Build Season_Winter_Snow 3D snow caps & drifts + SEASON-004 evening accent meshes
in DorogomilovoUnified.blend.
Strictly follows ADR-0002 (prefix 'Season_Winter_Snow :: ', Z clearance >= +0.02m, UV0 100%, <= 15k tris,
no gate/walkability obstruction) and Tools/courtyard_frame.py.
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


def make_pbr_mat(name, base_color, roughness=0.72, metallic=0.0):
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
    return mat


def clear_collection(scene, name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return col


def add_beveled_snow_cap(bm, uv, s0, s1, d0, d1, z_base, thickness=0.16, inset=0.12, mat_idx=0, slope_ds=0.0, slope_dd=0.0):
    """Organic beveled 3D snow pillow on a roof or bench (8 verts, 5 visible top/side faces, Z clearance >= +0.02m)."""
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


def add_snow_drift_mound(bm, uv, s0, s1, d0, d1, z_base=0.05, height=0.38, segs=4, mat_idx=0):
    """Low-poly sculpted wavy snow drift bank along a curb or wall."""
    step_s = (s1 - s0) / segs
    dm = 0.5 * (d0 + d1)
    half_d = 0.5 * abs(d1 - d0)
    rings = []
    for i in range(segs + 1):
        si = s0 + i * step_s
        t = i / segs
        # Smooth arch along length (tapers softly at ends) + subtle wave
        profile = math.sin(math.pi * t) ** 0.55
        h_i = max(0.06, height * profile * (0.88 + 0.12 * math.sin(i * 2.1)))
        w_i = max(0.18, half_d * (0.55 + 0.45 * profile))
        v_left = bm.verts.new(cf.sd_to_world(si, dm - w_i, z_base))
        v_top_l = bm.verts.new(cf.sd_to_world(si, dm - w_i * 0.42, z_base + h_i * 0.92))
        v_top_r = bm.verts.new(cf.sd_to_world(si, dm + w_i * 0.42, z_base + h_i))
        v_right = bm.verts.new(cf.sd_to_world(si, dm + w_i, z_base))
        rings.append((v_left, v_top_l, v_top_r, v_right))
    for i in range(segs):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(3):
            f = bm.faces.new([r0[k], r1[k], r1[k + 1], r0[k + 1]])
            f.material_index = mat_idx
            for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                lp[uv].uv = uvp
        # Bottom close
        fb = bm.faces.new([r0[3], r1[3], r1[0], r0[0]])
        fb.material_index = mat_idx
        for lp in fb.loops:
            lp[uv].uv = (0.5, 0.5)
    # End caps
    for r, rev in ((rings[0], True), (rings[-1], False)):
        pts = list(reversed(r)) if rev else list(r)
        f = bm.faces.new(pts)
        f.material_index = mat_idx
        for lp in f.loops:
            lp[uv].uv = (0.5, 0.5)


def add_pyramid_snow_cap(bm, uv, s0, s1, d0, d1, z_eaves, z_peak, thickness=0.14, mat_idx=0):
    """4-slope pyramidal snow blanket for Square DogPark Gazebo roof."""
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
        # Eave rim face
        f1 = bm.faces.new([b[k], b[kn], t[kn], t[k]])
        f1.material_index = mat_idx
        for lp, uvp in zip(f1.loops, ((0, 0), (1, 0), (1, 0.2), (0, 0.2))):
            lp[uv].uv = uvp
        # Roof slope triangle
        f2 = bm.faces.new([t[k], t[kn], apex])
        f2.material_index = mat_idx
        for lp, uvp in zip(f2.loops, ((0, 0), (1, 0), (0.5, 1))):
            lp[uv].uv = uvp


def add_sd_box(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0):
    pts = [
        cf.sd_to_world(s0, d0, z0), cf.sd_to_world(s1, d0, z0),
        cf.sd_to_world(s1, d1, z0), cf.sd_to_world(s0, d1, z0),
        cf.sd_to_world(s0, d0, z1), cf.sd_to_world(s1, d0, z1),
        cf.sd_to_world(s1, d1, z1), cf.sd_to_world(s0, d1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv].uv = uvp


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


def build_season003_snow(scene):
    col = clear_collection(scene, "Season_Winter_Snow")
    mat_snow = make_pbr_mat("SEASON003 :: Winter Fresh Snow", (0.90, 0.92, 0.96), roughness=0.78, metallic=0.0)
    mat_snow_packed = make_pbr_mat("SEASON003 :: Winter Packed Drift Snow", (0.82, 0.85, 0.90), roughness=0.84, metallic=0.0)

    # 1. Roof & Canopy Snow Caps
    bm_caps = bmesh.new()
    uv_caps = bm_caps.loops.layers.uv.new("UVMap")

    # Boilerhouse 4s2 roof (S=33.35..51.65, D=29.27..36.59, Z=3.40 -> +0.025m clearance)
    add_beveled_snow_cap(bm_caps, uv_caps, 33.45, 51.55, 29.37, 36.49, 3.43, thickness=0.18, inset=0.22, mat_idx=0)
    # Garage row roofs (G-N, G-SW, 3rd Row)
    add_beveled_snow_cap(bm_caps, uv_caps, 22.65, 50.55, 36.95, 65.80, 2.64, thickness=0.16, inset=0.28, mat_idx=0)
    add_beveled_snow_cap(bm_caps, uv_caps, 12.90, 22.55, 37.55, 45.35, 2.64, thickness=0.15, inset=0.20, mat_idx=0)
    # Green Garage A07 sloped roof (S=30.15..33.35, D=26.70..32.65, slopes west->east 2.54->2.20)
    add_beveled_snow_cap(bm_caps, uv_caps, 30.18, 33.32, 26.75, 32.60, 2.40, thickness=0.16, inset=0.14, mat_idx=0, slope_dd=-0.056)
    # Cat House canopy roof (094208/F0004 iconic thick snow pillow! S=32.5..34.25, D=26.7..27.95)
    add_beveled_snow_cap(bm_caps, uv_caps, 32.55, 34.22, 26.72, 27.92, 1.48, thickness=0.17, inset=0.10, mat_idx=0, slope_ds=-0.10)
    # Bike Shed near A06 (S=11.17..13.35, D=37.00..39.25, Z=2.21)
    add_beveled_snow_cap(bm_caps, uv_caps, 11.20, 13.32, 37.04, 39.20, 2.23, thickness=0.14, inset=0.10, mat_idx=0)
    # FACE 2 2nd bay canopy & South Sliding Gate Housing Box cap (S=-11.25..-10.90, D=9.14..13.48, Z=2.22)
    add_beveled_snow_cap(bm_caps, uv_caps, -11.26, -10.89, 9.16, 13.46, 2.24, thickness=0.12, inset=0.06, mat_idx=0)
    # Guard booth roof (south entry, S=-10.2..-8.0, D=18.2..20.4, Z=2.55)
    add_beveled_snow_cap(bm_caps, uv_caps, -10.15, -8.05, 18.25, 20.35, 2.60, thickness=0.15, inset=0.12, mat_idx=0)
    # DogPark Square Gazebo 4-slope pyramid snow roof (S=-4.59..-1.27, D=28.94..32.26)
    add_pyramid_snow_cap(bm_caps, uv_caps, -4.60, -1.26, 28.93, 32.27, z_eaves=2.34, z_peak=3.36, thickness=0.14, mat_idx=0)
    # All 6 House 4 entrance canopies (E01..E06, Z=3.71 -> +0.02m)
    for i in range(6):
        sc = -0.82 + i * 21.18
        add_beveled_snow_cap(bm_caps, uv_caps, sc - 2.20, sc + 2.20, -0.25, 1.50, 3.73, thickness=0.15, inset=0.14, mat_idx=0)
    # Riverfront frieze canopy top snow layer (H4-010E, S=-11.1..116.3, D=-16.0..-12.7, Z=3.96)
    add_beveled_snow_cap(bm_caps, uv_caps, -11.00, 116.20, -15.95, -12.75, 3.98, thickness=0.16, inset=0.20, mat_idx=0)
    # South gable muted-pink basement ramp snow blanket (182941/F0014, S=-13.45..-10.98, D=-3.02..-0.12)
    add_beveled_snow_cap(bm_caps, uv_caps, -13.42, -11.02, -2.98, -0.14, 1.28, thickness=0.13, inset=0.10, mat_idx=0, slope_ds=0.68)
    # Radisson main entrance port-cochere roof snow (S=150..168, D=-22.5..-15.0, Z=4.72)
    add_beveled_snow_cap(bm_caps, uv_caps, 150.15, 167.85, -22.35, -15.15, 4.75, thickness=0.18, inset=0.22, mat_idx=0)

    # Parked cars roof & hood snow pillows (CC0 :: ParkedCar Courtyard 01..03, 094208/F0006)
    for s0, s1 in ((8.07, 12.42), (29.25, 33.60), (71.62, 75.97)):
        sm = 0.5 * (s0 + s1)
        # Cabin roof pillow
        add_beveled_snow_cap(bm_caps, uv_caps, sm - 0.95, sm + 0.85, 3.42, 4.68, 1.43, thickness=0.13, inset=0.14, mat_idx=0)
        # Hood pillow
        add_beveled_snow_cap(bm_caps, uv_caps, sm + 1.05, sm + 1.98, 3.38, 4.72, 0.96, thickness=0.11, inset=0.12, mat_idx=0)

    # Open benches snow strips (A-08 benches + DogPark 2nd bench + NW workout bench, 202434/F0011)
    for bs, bd in ((64.0, 12.6), (82.0, 12.6), (-5.8, 31.8), (100.8, 34.0)):
        add_beveled_snow_cap(bm_caps, uv_caps, bs - 0.84, bs + 0.84, bd - 0.22, bd + 0.22, 0.47, thickness=0.09, inset=0.06, mat_idx=0)

    _, t_caps = finalize_obj("Season_Winter_Snow :: SEASON003 :: Roof, Canopy, Bench & Car Caps", bm_caps, [mat_snow], col)

    # 2. Curbside Snow Drift Banks (bрустверы вдоль бордюров, вне траектории ворот 4.18м и 15 точек walkability!)
    bm_drifts = bmesh.new()
    uv_drifts = bm_drifts.loops.layers.uv.new("UVMap")

    # Drift in front of Green Garage A07 & Ballerinas lawn edge (202434/F0006, 094208/F0004)
    add_snow_drift_mound(bm_drifts, uv_drifts, 24.5, 30.2, 24.8, 26.8, z_base=0.06, height=0.44, segs=5, mat_idx=0)
    add_snow_drift_mound(bm_drifts, uv_drifts, 30.5, 34.4, 24.4, 26.5, z_base=0.06, height=0.38, segs=4, mat_idx=0)
    # Drift along south entry curb west of guard booth (strictly clear of gate slide D=[9.1, 13.5]!)
    add_snow_drift_mound(bm_drifts, uv_drifts, -9.8, -4.5, 14.2, 15.8, z_base=0.05, height=0.36, segs=4, mat_idx=0)
    # Drifts along central courtyard alley A-08 lawn edge (D=9.6..11.2, clear of road & footpath!)
    add_snow_drift_mound(bm_drifts, uv_drifts, 52.0, 74.0, 9.6, 11.1, z_base=0.05, height=0.34, segs=6, mat_idx=0)
    add_snow_drift_mound(bm_drifts, uv_drifts, 78.0, 97.0, 9.6, 11.1, z_base=0.05, height=0.36, segs=6, mat_idx=0)
    # Drifts along north blue fence 2A & retaining wall (093639/F0005-F0006)
    add_snow_drift_mound(bm_drifts, uv_drifts, 123.3, 124.5, 14.0, 35.5, z_base=0.05, height=0.48, segs=6, mat_idx=0)
    add_snow_drift_mound(bm_drifts, uv_drifts, 125.5, 144.0, 35.4, 36.7, z_base=0.05, height=0.52, segs=6, mat_idx=0)
    # Drifts along embankment sidewalk edge by hemispheres (gaps at doors, 182941/F0008)
    for s0, s1 in ((-8.0, 6.0), (16.0, 48.0), (56.0, 79.0), (87.0, 114.0)):
        add_snow_drift_mound(bm_drifts, uv_drifts, s0, s1, -18.2, -17.3, z_base=0.03, height=0.28, segs=5, mat_idx=0)
    # Drift on DogPark interior edge along Economika fence (clear of NE wicket & gazebo!)
    add_snow_drift_mound(bm_drifts, uv_drifts, -8.5, 1.5, 36.5, 38.2, z_base=0.06, height=0.34, segs=4, mat_idx=0)

    _, t_drifts = finalize_obj("Season_Winter_Snow :: SEASON003 :: Curbside Snow Drifts", bm_drifts, [mat_snow_packed], col)
    print(f"SEASON003_COMPLETE tris={t_caps + t_drifts} (caps={t_caps}, drifts={t_drifts})")
    assert t_caps + t_drifts <= 15000


def build_season004_evening_accents(scene):
    """Add compact architectural evening accent meshes for SEASON-004 (Khmelnytsky Bridge green vault/roofline,
    Radisson purple arch + gold dome, Kievsky Station clock face). STATIC meshes, unlit by day, emissive on F10.
    """
    col = clear_collection(scene, "SEASON004 :: Evening Architectural Accents")
    mat_bridge_green = make_pbr_mat("SEASON004 :: Bridge Green Vault LED", (0.14, 0.36, 0.22), roughness=0.35)
    mat_bridge_white = make_pbr_mat("SEASON004 :: Bridge White Roofline LED", (0.78, 0.80, 0.82), roughness=0.35)
    mat_radisson_purple = make_pbr_mat("SEASON004 :: Radisson Purple Arch LED", (0.34, 0.20, 0.44), roughness=0.38)
    mat_radisson_gold = make_pbr_mat("SEASON004 :: Radisson Gold Dome LED", (0.68, 0.56, 0.24), roughness=0.34, metallic=0.35)
    mat_clock_face = make_pbr_mat("SEASON004 :: Kievsky Clock Face LED", (0.85, 0.82, 0.72), roughness=0.32)
    mats = [mat_bridge_green, mat_bridge_white, mat_radisson_purple, mat_radisson_gold, mat_clock_face]

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Bogdan Khmelnytsky Bridge green arched vault & crisp white upper roofline contour (202922/F0002-F0003)
    # Runs between WestBank pylons (S~159, D~-146) and EastBank pylons (S~334, D~-186)
    segs = 8
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        s0 = 158.0 + t0 * (332.0 - 158.0)
        s1 = 158.0 + t1 * (332.0 - 158.0)
        d0 = -146.0 + t0 * (-186.0 - -146.0)
        d1 = -146.0 + t1 * (-186.0 - -146.0)
        tm = 0.5 * (t0 + t1)
        z_arch = 11.5 + 7.5 * math.sin(math.pi * tm)
        # Green luminous glazed vault ribs
        add_sd_box(bm, uv, min(s0, s1), max(s0, s1), min(d0, d1) - 4.5, max(d0, d1) + 4.5, z_arch, z_arch + 3.6, mat_idx=0)
        # Crisp white roofline contour rail
        add_sd_box(bm, uv, min(s0, s1), max(s0, s1), min(d0, d1) - 4.8, max(d0, d1) + 4.8, z_arch + 3.65, z_arch + 4.15, mat_idx=1)

    # 2. Radisson Slavyanskaya violet-purple arch & warm gold crown dome visible above 2A from courtyard (202434/F0016-F0017)
    add_sd_box(bm, uv, 126.0, 148.0, 16.0, 18.0, 16.5, 18.2, mat_idx=2)
    add_sd_box(bm, uv, 126.0, 128.0, 16.0, 18.0, 7.5, 16.5, mat_idx=2)
    add_sd_box(bm, uv, 146.0, 148.0, 16.0, 18.0, 7.5, 16.5, mat_idx=2)
    # Radisson south-east roofline violet strip (202922/F0005)
    add_sd_box(bm, uv, 105.0, 236.0, -15.4, -14.8, 32.8, 33.5, mat_idx=2)
    # Gold dome cupola above Radisson atrium
    ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=6.8)
    verts = ret["verts"]
    center_dome = cf.sd_to_world(137.0, 28.0, 21.5)
    for v in verts:
        v.co = center_dome + Vector((v.co.x, v.co.y, max(0.0, v.co.z * 0.72)))
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = 3
            for lp in f.loops:
                lp[uv].uv = (0.5, 0.5)

    # 3. Kievsky Station Clock Tower luminous clock faces (all 4 sides, Z=37..43, 202922/F0004)
    add_sd_box(bm, uv, 272.1, 285.9, 102.0, 109.0, 37.5, 42.8, mat_idx=4)
    add_sd_box(bm, uv, 275.5, 282.5, 98.6, 112.4, 37.5, 42.8, mat_idx=4)

    _, t_acc = finalize_obj("SEASON004 :: Evening Bridge, Radisson & Clock Accents", bm, mats, col)
    print(f"SEASON004_ACCENTS_COMPLETE tris={t_acc}")
    assert t_acc <= 3000


def main():
    scene = bpy.context.scene
    build_season003_snow(scene)
    build_season004_evening_accents(scene)
    bpy.ops.wm.save_mainfile()
    print("SPRINT16_BLENDER_SAVE_PASS")


if __name__ == "__main__":
    main()
