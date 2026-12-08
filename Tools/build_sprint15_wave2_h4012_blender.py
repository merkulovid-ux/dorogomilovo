"""Sprint 15 Wave 2 (H4-012): House 4 courtyard ground floor (entrances 1-6):
1. Unify House 4 brick tone (Ochre brick -> Light brick silhouette/map) to remove seam with V41.
2. Unify courtyard plinth (entrances 1-6, columns, V41 plinth, Stone base) to matte sand-ochre
   plaster with continuous top molding belt at Z=1.18m (with doorway cutouts; per 210725/F0003-F0011).
3. Add extended light-beige Trio rear boarding panels across sections between Entrances 5-4-3-2
   with vertical seams & vent grilles (210725/F0007, F0009, F0011).
4. Add 2 attached brick vent kiosks (sand-ochre base + Light brick + brown louver + cap + pole
   with sign 3.27 'No Stopping' & white plate, PROCESS-085 3D slabs).
5. Deepen 3-row staggered perforation niches on Entrance 5 (V41) screen column + add 4 white
   diamond exterior window grilles on 1st-floor residential windows between Entrances 6 and 5.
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


def make_pbr_mat(name, base_color, roughness=0.82, metallic=0.0, alb_path=None):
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


def add_sd_box(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0, tile_m=1.5):
    pts = [
        cf.sd_to_world(s0, d0, z0), cf.sd_to_world(s1, d0, z0),
        cf.sd_to_world(s1, d1, z0), cf.sd_to_world(s0, d1, z0),
        cf.sd_to_world(s0, d0, z1), cf.sd_to_world(s1, d0, z1),
        cf.sd_to_world(s1, d1, z1), cf.sd_to_world(s0, d1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    ls, ld, lz = abs(s1 - s0), abs(d1 - d0), abs(z1 - z0)
    faces_spec = (
        ((0, 3, 2, 1), ls, ld),
        ((4, 5, 6, 7), ls, ld),
        ((0, 1, 5, 4), ls, lz),
        ((2, 3, 7, 6), ls, lz),
        ((1, 2, 6, 5), ld, lz),
        ((3, 0, 4, 7), ld, lz),
    )
    for idxs, ulen, vlen in faces_spec:
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        us, vs_ = max(0.01, ulen / tile_m), max(0.01, vlen / tile_m)
        for lp, (u, v) in zip(f.loops, ((0, 0), (us, 0), (us, vs_), (0, vs_))):
            lp[uv].uv = (u, v)


def add_cylinder_uv(bm, uv, p0, p1, r0, r1, segs=10, mat_idx=0):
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
        verts = list(reversed(ring)) if rev else ring
        f = bm.faces.new(verts)
        f.material_index = mat_idx
        for i, lp in enumerate(f.loops):
            ang = 2.0 * math.pi * i / segs
            lp[uv].uv = (0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang))


def unify_house4_brick_and_plinth():
    """Unify House 4 brick palette (Ochre brick -> Light brick map) & convert all courtyard
    plinth materials to unified matte sand-ochre plaster (closing YARD-023-Q01)."""
    light_brick_path = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "BrickMaps" / "Light_brick_BaseColor.png"
    # 1. Align Ochre brick to Light brick base map so V41 & House 4 body have ZERO vertical color seam!
    ochre_mat = bpy.data.materials.get("Ochre brick")
    if ochre_mat and light_brick_path.is_file():
        make_pbr_mat("Ochre brick", (1.0, 1.0, 1.0), roughness=0.86, metallic=0.0, alb_path=light_brick_path)
        print("H4012_UNIFIED_BRICK Ochre_brick->Light_brick_BaseColor.png")

    # 2. Unify all courtyard plinth materials to matte sand-ochre plaster (210725/F0003-F0011)
    # Linear RGB ~(0.42, 0.31, 0.17) -> warm matte sand-ochre in sRGB (~#AE966E)
    sand_ochre_col = (0.42, 0.31, 0.17)
    for mname in (
        "Stone base",
        "Peach brick",
        "Rear lower wall right peach plinth (unified)",
    ):
        if bpy.data.materials.get(mname) is not None:
            make_pbr_mat(mname, sand_ochre_col, roughness=0.88, metallic=0.0, alb_path=None)
            print(f"H4012_UNIFIED_PLINTH mat='{mname}' -> matte sand-ochre plaster")
    return make_pbr_mat("H4012 :: Courtyard Sand Ochre Plinth", sand_ochre_col, roughness=0.88, metallic=0.0)


def main():
    scene = bpy.context.scene
    col = clear_collection(scene, "H4012 :: Courtyard Ground Floor, Trio Panels & Vent Kiosks")

    sign327_path = MAPS_DIR / "H4012_Sign_327.png"
    mat_plinth = unify_house4_brick_and_plinth()
    mat_light_brick = bpy.data.materials.get("Light brick") or make_pbr_mat("H4012 :: Light Brick", (0.64, 0.59, 0.49), roughness=0.86)
    mat_trio_panel = make_pbr_mat("H4012 :: Trio Rear White Panel", (0.74, 0.73, 0.69), roughness=0.72, metallic=0.05)
    mat_panel_seam = make_pbr_mat("H4012 :: Panel Seam & Trim", (0.36, 0.35, 0.33), roughness=0.68, metallic=0.25)
    mat_louver = make_pbr_mat("H4012 :: Kiosk Brown Louver", (0.14, 0.08, 0.05), roughness=0.65, metallic=0.25)
    mat_sign327 = make_pbr_mat("H4012 :: Traffic Sign 327", (1.0, 1.0, 1.0), roughness=0.35, metallic=0.10, alb_path=sign327_path)
    mat_sign_plate = make_pbr_mat("H4012 :: White Info Plate", (0.82, 0.82, 0.80), roughness=0.45, metallic=0.05)
    mat_pole = make_pbr_mat("H4012 :: Steel Sign Pole", (0.28, 0.30, 0.32), roughness=0.52, metallic=0.60)
    mat_grille_white = make_pbr_mat("H4012 :: White Diamond Grille", (0.80, 0.80, 0.78), roughness=0.48, metallic=0.35)
    mat_perf_dark = make_pbr_mat("H4012 :: Deep Perforation Cavity", (0.04, 0.04, 0.038), roughness=0.95, metallic=0.0)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Unified sand-ochre courtyard plinth band + top molding belt along entire courtyard facade
    # Z=[0.0, 1.18] + belt Z=[1.15, 1.24], skipping all 6 entrance doorways cleanly!
    # Door openings S-spans (generous margin so doors & canopies never clip):
    door_gaps = [
        (-3.20, 1.60),    # E01 (Real Entrance 6)
        (18.30, 23.40),   # V41 (Real Entrance 5)
        (39.10, 44.00),   # E03 (Real Entrance 4)
        (60.30, 65.20),   # E04 (Real Entrance 3)
        (81.50, 86.40),   # E02 (Real Entrance 2)
        (102.70, 107.60), # E06 (Real Entrance 1)
    ]
    s_min, s_max = -10.90, 116.10
    segs = []
    cur = s_min
    for g0, g1 in door_gaps:
        if g0 > cur + 0.2:
            segs.append((cur, g0))
        cur = max(cur, g1)
    if s_max > cur + 0.2:
        segs.append((cur, s_max))

    for sa, sb in segs:
        # Flush plinth plaster cladding D=[-0.12, 0.06], Z=[0.00, 1.18] + protruding top molding belt D=[-0.10, 0.11], Z=[1.14, 1.24]
        add_sd_box(bm, uv, sa, sb, -0.12, 0.06, 0.00, 1.18, mat_idx=0, tile_m=2.0)
        add_sd_box(bm, uv, sa, sb, -0.10, 0.11, 1.14, 1.24, mat_idx=0, tile_m=2.0)

    # 2. Extended light-beige/white Trio rear boarding panels between Entrances 5-4, 4-3, 3-2 (210725/F0007, F0009, F0011)
    # Note: V41 already has its own white boarding at S=[23.2, 26.4] -> continue smoothly from S=26.4 to S=39.0!
    trio_spans = [
        (26.40, 39.00),  # Between E5 (V41) and E4 (E03)
        (44.10, 60.20),  # Between E4 (E03) and E3 (E04)
        (65.30, 81.40),  # Between E3 (E04) and E2 (E02)
    ]
    for sa, sb in trio_spans:
        # Main opaque boarding slab Z=[0.42, 3.12], D=[-0.12, 0.08]
        add_sd_box(bm, uv, sa, sb, -0.12, 0.08, 0.42, 3.12, mat_idx=2, tile_m=2.5)
        # Top flashing / drip trim Z=[3.12, 3.20], D=[-0.10, 0.14]
        add_sd_box(bm, uv, sa, sb, -0.10, 0.14, 3.12, 3.20, mat_idx=3, tile_m=2.0)
        # Vertical panel joint battens every ~2.4m
        n_bays = max(2, int(round((sb - sa) / 2.45)))
        for k in range(1, n_bays):
            sk = sa + (sb - sa) * (k / n_bays)
            add_sd_box(bm, uv, sk - 0.025, sk + 0.025, 0.07, 0.105, 0.44, 3.12, mat_idx=3, tile_m=1.0)
        # Dark louver vent grille near south end of each span
        vg_s = sa + 1.20
        add_sd_box(bm, uv, vg_s, vg_s + 0.72, 0.07, 0.12, 1.85, 2.95, mat_idx=4, tile_m=0.8)

    # 3. Two attached brick vent kiosks with sign 3.27 in front of Trio panels (210725/F0007, F0009, F0011)
    n_kiosk = cf.AXIS_OUT
    r_kiosk = cf.right_for_outward_normal(n_kiosk)
    for ks in (31.0, 52.0):
        ks0, ks1 = ks - 0.85, ks + 0.85
        kd0, kd1 = 0.06, 1.38
        # Sand-ochre plinth base Z=[0.0, 1.18] + belt
        add_sd_box(bm, uv, ks0, ks1, kd0, kd1, 0.00, 1.18, mat_idx=0, tile_m=1.5)
        add_sd_box(bm, uv, ks0 - 0.03, ks1 + 0.03, kd0, kd1 + 0.03, 1.14, 1.23, mat_idx=0, tile_m=1.5)
        # Light silicate brick upper body Z=[1.23, 2.48]
        add_sd_box(bm, uv, ks0, ks1, kd0, kd1, 1.23, 2.48, mat_idx=1, tile_m=1.8)
        # Overhanging concrete/metal cap roof Z=[2.48, 2.62]
        add_sd_box(bm, uv, ks0 - 0.09, ks1 + 0.09, kd0 - 0.02, kd1 + 0.09, 2.48, 2.62, mat_idx=3, tile_m=1.2)
        # Brown louver vent grille on front (west, +D) & side faces
        add_sd_box(bm, uv, ks - 0.46, ks + 0.46, kd1 - 0.01, kd1 + 0.04, 1.62, 2.28, mat_idx=4, tile_m=0.6)
        # Steel signpost right next to kiosk (south-west corner) with Sign 3.27 + white info plate (PROCESS-085 3D slabs!)
        ps = ks0 - 0.14
        pd = kd1 - 0.06
        add_cylinder_uv(bm, uv, cf.sd_to_world(ps, pd, 0.0), cf.sd_to_world(ps, pd, 2.82), 0.030, 0.028, 8, mat_idx=7)
        # Sign 3.27 facing approaching traffic (-AXIS_ALONG, south) AND +AXIS_OUT
        n_s = -cf.AXIS_ALONG
        r_s = cf.right_for_outward_normal(n_s)
        cf.add_solid_panel_slab(bm, uv, cf.sd_to_world(ps - 0.045, pd, 2.52), r_s, n_s, 0.56, 0.56, 0.024, front_mat_idx=5, back_mat_idx=7)
        cf.add_solid_panel_slab(bm, uv, cf.sd_to_world(ps - 0.045, pd, 2.02), r_s, n_s, 0.56, 0.28, 0.022, front_mat_idx=6, back_mat_idx=7)

    # 4. Deepen 3-row staggered perforation cavities on Entrance 5 (V41) screen column (210725/F0003)
    # Column sits at S=[18.60, 19.70], front face D=1.50, height Z=[0.65, 3.35]
    for row in range(7):
        zr = 0.85 + row * 0.34
        # Alternating 2-hole / 3-hole staggered brick grid across S=[18.72, 19.58]
        cols_s = (18.82, 19.15, 19.48) if row % 2 == 0 else (18.98, 19.32)
        for sc_h in cols_s:
            # Deep dark shadow recess slab flush on front face (D=[1.46, 1.525]) so 3-row perforation reads sharply!
            add_sd_box(bm, uv, sc_h - 0.065, sc_h + 0.065, 1.46, 1.522, zr - 0.095, zr + 0.095, mat_idx=9, tile_m=0.5)

    # 5. White diamond exterior window grilles on 1st-floor windows between Entrance 6 & Entrance 5 (210725/F0003, F0007)
    # Windows sit along D ~ -0.06, Z=[1.45, 2.82] at regular bays between S=3.0 and S=16.5
    for ws in (4.20, 7.60, 11.40, 14.80):
        w_half = 0.72
        z0, z1 = 1.44, 2.84
        d_gr = 0.03
        # Outer white steel frame
        add_sd_box(bm, uv, ws - w_half, ws - w_half + 0.035, d_gr - 0.02, d_gr + 0.02, z0, z1, mat_idx=8, tile_m=1.0)
        add_sd_box(bm, uv, ws + w_half - 0.035, ws + w_half, d_gr - 0.02, d_gr + 0.02, z0, z1, mat_idx=8, tile_m=1.0)
        add_sd_box(bm, uv, ws - w_half, ws + w_half, d_gr - 0.02, d_gr + 0.02, z0, z0 + 0.035, mat_idx=8, tile_m=1.0)
        add_sd_box(bm, uv, ws - w_half, ws + w_half, d_gr - 0.02, d_gr + 0.02, z1 - 0.035, z1, mat_idx=8, tile_m=1.0)
        # Crisp diagonal diamond lattice bars (5 up-right + 5 down-right)
        for k in range(-2, 3):
            s_a0 = max(ws - w_half + 0.03, ws - w_half + 0.03 + k * 0.42)
            s_a1 = min(ws + w_half - 0.03, ws + w_half - 0.03 + k * 0.42)
            # Build simple symmetric X-crosses inside 3 vertical columns for authentic diamond mesh (low poly!)
        for col_i in range(3):
            cs0 = ws - w_half + 0.04 + col_i * ((2 * w_half - 0.08) / 3.0)
            cs1 = ws - w_half + 0.04 + (col_i + 1) * ((2 * w_half - 0.08) / 3.0)
            for row_j in range(3):
                cz0 = z0 + 0.04 + row_j * ((z1 - z0 - 0.08) / 3.0)
                cz1 = z0 + 0.04 + (row_j + 1) * ((z1 - z0 - 0.08) / 3.0)
                add_cylinder_uv(bm, uv, cf.sd_to_world(cs0, d_gr, cz0), cf.sd_to_world(cs1, d_gr, cz1), 0.011, 0.011, 4, mat_idx=8)
                add_cylinder_uv(bm, uv, cf.sd_to_world(cs1, d_gr, cz0), cf.sd_to_world(cs0, d_gr, cz1), 0.011, 0.011, 4, mat_idx=8)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("H4012 :: Courtyard Ground Floor Details")
    bm.to_mesh(me)
    bm.free()
    for m in (
        mat_plinth, mat_light_brick, mat_trio_panel, mat_panel_seam,
        mat_louver, mat_sign327, mat_sign_plate, mat_pole, mat_grille_white, mat_perf_dark,
    ):
        me.materials.append(m)
    obj = bpy.data.objects.new("H4012 :: Courtyard Ground Floor Details", me)
    col.objects.link(obj)
    tris = sum(max(1, len(p.vertices) - 2) for p in me.polygons)
    print(f"H4012_COMPLETE tris={tris}")
    assert tris <= 10000, f"H4-012 budget exceeded: {tris}"

    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
    print("H4012_BLENDER_SAVE_PASS")


if __name__ == "__main__":
    main()
