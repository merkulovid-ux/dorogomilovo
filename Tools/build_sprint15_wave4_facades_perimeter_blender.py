"""Sprint 15 Wave 4 (H4-010E, H4-010F, ENV-003G, ENV-003H) in DorogomilovoUnified.blend.
Strictly uses Tools/courtyard_frame.py, UV0 100%, PROCESS-085 3D slabs, ADR-0002 seasonal prefixes
(Season_Winter_Snow for Kievsky Christmas Tree, STATIC for Evergreen Thuja), and triangle budgets.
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


def make_pbr_mat(name, base_color, roughness=0.65, metallic=0.10, alb_path=None, emission_color=None, emission_strength=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission_color is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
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


def add_sd_box(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0, tile_m=1.5, full_uv_face=None):
    """Add oriented box in (S, D, Z).
    full_uv_face: optional 'D-', 'D+', 'S-', 'S+', 'Z+' to map exact 0..1 upright UV on that face for signage.
    """
    pts = [
        cf.sd_to_world(s0, d0, z0), cf.sd_to_world(s1, d0, z0),
        cf.sd_to_world(s1, d1, z0), cf.sd_to_world(s0, d1, z0),
        cf.sd_to_world(s0, d0, z1), cf.sd_to_world(s1, d0, z1),
        cf.sd_to_world(s1, d1, z1), cf.sd_to_world(s0, d1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    ls, ld, lz = abs(s1 - s0), abs(d1 - d0), abs(z1 - z0)
    faces_spec = (
        ("Z-", (0, 3, 2, 1), ls, ld),
        ("Z+", (4, 5, 6, 7), ls, ld),
        ("D-", (0, 1, 5, 4), ls, lz),
        ("D+", (2, 3, 7, 6), ls, lz),
        ("S+", (1, 2, 6, 5), ld, lz),
        ("S-", (3, 0, 4, 7), ld, lz),
    )
    for tag, idxs, ulen, vlen in faces_spec:
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        if full_uv_face == tag:
            # Facing D- (from river looking west at House 4), +S goes left->right, +Z goes bottom->top
            uv_coords = ((0, 0), (1, 0), (1, 1), (0, 1))
            for lp, uvp in zip(f.loops, uv_coords):
                lp[uv].uv = uvp
        else:
            us, vs_ = max(0.01, ulen / tile_m), max(0.01, vlen / tile_m)
            for lp, uvp in zip(f.loops, ((0, 0), (us, 0), (us, vs_), (0, vs_))):
                lp[uv].uv = uvp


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


def add_hemisphere_uv(bm, uv, s_c, d_c, z_base=0.0, radius=0.23, rings=3, segs=10, mat_idx=0):
    center = cf.sd_to_world(s_c, d_c, z_base)
    ring_verts = []
    for r in range(rings):
        phi = (0.5 * math.pi) * (r / rings)
        rr = radius * math.cos(phi)
        zz = radius * math.sin(phi)
        rv = []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            p = center + cf.AXIS_ALONG * (rr * math.cos(ang)) + cf.AXIS_OUT * (rr * math.sin(ang)) + cf.UP * zz
            rv.append(bm.verts.new(p))
        ring_verts.append(rv)
    top = bm.verts.new(center + cf.UP * radius)
    for r in range(rings - 1):
        for k in range(segs):
            kn = (k + 1) % segs
            f = bm.faces.new([ring_verts[r][k], ring_verts[r][kn], ring_verts[r + 1][kn], ring_verts[r + 1][k]])
            f.material_index = mat_idx
            for lp in f.loops:
                lp[uv].uv = (0.5, 0.5)
    for k in range(segs):
        kn = (k + 1) % segs
        f = bm.faces.new([ring_verts[-1][k], ring_verts[-1][kn], top])
        f.material_index = mat_idx
        for lp in f.loops:
            lp[uv].uv = (0.5, 0.5)


def add_sphere_uv(bm, uv, center, radius, mat_idx=0, subdivs=2):
    ret = bmesh.ops.create_icosphere(bm, subdivisions=subdivs, radius=radius)
    verts = ret["verts"]
    for v in verts:
        v.co = v.co + center
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            for lp in f.loops:
                lp[uv].uv = (0.5, 0.5)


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


# ---------------------------------------------------------------------------
# S15-09: H4-010E — River facade ground floor (Dec 2026)
# ---------------------------------------------------------------------------
def build_h4010e(scene):
    for old in ("H4010A :: River Storefront Base", "H4010A :: Sign Trio-Interior & Portals"):
        archive_object(scene, bpy.data.objects.get(old))

    col = clear_collection(scene, "H4010E :: River Storefront Dec2026 & Baxter")
    mat_anth = make_pbr_mat("H4010E :: Anthracite Frieze Metal", (0.045, 0.048, 0.055), roughness=0.42, metallic=0.55)
    mat_soffit = make_pbr_mat("H4010E :: Canopy Metal Soffit", (0.14, 0.145, 0.155), roughness=0.36, metallic=0.65)
    mat_glass = make_pbr_mat("H4010E :: Storefront Glass", (0.06, 0.075, 0.085), roughness=0.08, metallic=0.25)
    mat_portal = make_pbr_mat("H4010E :: Narrow Grey Portal", (0.52, 0.53, 0.52), roughness=0.68, metallic=0.05)
    mat_granite = make_pbr_mat("H4010E :: Granite Steps", (0.28, 0.28, 0.29), roughness=0.62, metallic=0.08)
    mat_frieze_sign = make_pbr_mat(
        "H4010E :: Frieze Interier Salon", (0.95, 0.96, 0.98), roughness=0.35, metallic=0.10,
        alb_path=MAPS_DIR / "H4010E_Frieze_InterierSalon.png",
    )
    mat_baxter_panel = make_pbr_mat(
        "H4010E :: Baxter Dark Panel", (0.95, 0.95, 0.95), roughness=0.38, metallic=0.15,
        alb_path=MAPS_DIR / "H4010E_Baxter_Panel.png",
    )
    mat_baxter_pilaster = make_pbr_mat(
        "H4010E :: Baxter Grey Pilaster", (0.95, 0.95, 0.95), roughness=0.65, metallic=0.05,
        alb_path=MAPS_DIR / "H4010E_Baxter_Pilaster.png",
    )
    mat_lightbox = make_pbr_mat(
        "H4010E :: Corner Lightbox", (0.95, 0.95, 0.98), roughness=0.28, metallic=0.08,
        alb_path=MAPS_DIR / "H4010E_Address_Lightbox_4.png",
    )
    mat_hemi = bpy.data.materials.get("YARD012 :: Courtyard Curb Concrete") or make_pbr_mat(
        "H4010E :: Concrete Hemisphere", (0.48, 0.48, 0.46), roughness=0.88
    )
    mat_roof_led = make_pbr_mat("H4010E :: Roofline LED", (0.86, 0.80, 0.68), roughness=0.35, metallic=0.15)

    mats = [
        mat_anth, mat_soffit, mat_glass, mat_portal, mat_granite,
        mat_frieze_sign, mat_baxter_panel, mat_baxter_pilaster, mat_lightbox, mat_hemi, mat_roof_led,
    ]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Continuous dark base plinth (Z=0..0.24) & storefront volume (S=-11.05..116.25, D=-14.80..-12.68)
    add_sd_box(bm, uv, -11.05, 116.25, -14.88, -12.68, 0.0, 0.24, mat_idx=0, tile_m=2.0)
    # Continuous reflective dark storefront glass gallery (no 3D interiors; emissive-ready for SEASON-005)
    add_sd_box(bm, uv, -10.95, 116.15, -14.78, -12.70, 0.24, 3.28, mat_idx=2, tile_m=3.0)
    # Side dark returns at NE and SE ends
    add_sd_box(bm, uv, 116.05, 116.25, -14.88, -12.68, 0.24, 3.28, mat_idx=0, tile_m=1.5)
    add_sd_box(bm, uv, -11.05, -10.85, -14.88, -12.68, 0.24, 3.28, mat_idx=0, tile_m=1.5)

    # 2. Frequent vertical anthracite mullions (every ~1.50m) + transom bar (Z=2.68)
    s_cur = -10.60
    while s_cur <= 115.80:
        # Leave clean space inside Baxter door & narrow grey portals
        in_portal = (7.2 <= s_cur <= 13.8) or (49.8 <= s_cur <= 54.2) or (80.8 <= s_cur <= 85.2)
        if not in_portal:
            add_sd_box(bm, uv, s_cur - 0.035, s_cur + 0.035, -14.88, -14.74, 0.24, 3.28, mat_idx=0, tile_m=1.0)
        s_cur += 1.50
    add_sd_box(bm, uv, -10.95, 116.15, -14.86, -14.74, 2.66, 2.74, mat_idx=0, tile_m=2.0)

    # 3. Projecting dark-anthracite canopy-frieze with metallic soffit & NE/SE gable returns (D=-16.08..-12.68)
    add_sd_box(bm, uv, -11.20, 116.40, -16.08, -12.68, 3.36, 3.96, mat_idx=0, tile_m=2.5)
    add_sd_box(bm, uv, -11.16, 116.36, -16.04, -14.76, 3.28, 3.37, mat_idx=1, tile_m=2.0)
    # 2 groups of 3D slab 'ИНТЕРЬЕРНЫЙ САЛОН' on front of frieze (south-center & north-center, 182941/F0008)
    for s0, s1 in ((22.0, 44.0), (88.0, 110.0)):
        add_sd_box(bm, uv, s0, s1, -16.15, -16.07, 3.40, 3.92, mat_idx=5, full_uv_face="D-")

    # 4. Two corner blue address lightboxes 'БЕРЕЖКОВСКАЯ НАБЕРЕЖНАЯ | 4' (NE & SE corners)
    for s0, s1 in ((-10.70, -9.20), (114.60, 116.10)):
        add_sd_box(bm, uv, s0, s1, -16.22, -16.07, 3.40, 3.92, mat_idx=8, full_uv_face="D-")

    # 5. Two narrow light-grey portals strictly under frieze with 2-step granite landings (182941/F0006, F0008)
    for sc in (52.0, 83.0):
        # Left & right narrow grey pilasters + lintel
        add_sd_box(bm, uv, sc - 2.1, sc - 1.2, -15.05, -14.65, 0.24, 3.28, mat_idx=3, tile_m=1.2)
        add_sd_box(bm, uv, sc + 1.2, sc + 2.1, -15.05, -14.65, 0.24, 3.28, mat_idx=3, tile_m=1.2)
        add_sd_box(bm, uv, sc - 2.1, sc + 2.1, -15.05, -14.65, 2.75, 3.28, mat_idx=3, tile_m=1.2)
        # Black double door frame
        add_sd_box(bm, uv, sc - 0.04, sc + 0.04, -14.88, -14.74, 0.24, 2.75, mat_idx=0, tile_m=1.0)
        # 2-step granite landing
        add_sd_box(bm, uv, sc - 2.1, sc + 2.1, -15.95, -14.85, 0.0, 0.14, mat_idx=4, tile_m=1.2)
        add_sd_box(bm, uv, sc - 1.8, sc + 1.8, -15.65, -14.85, 0.14, 0.26, mat_idx=4, tile_m=1.2)

    # 6. Authentic Riverfront Baxter Entrance near south end (S=7.0..14.0, 182941/F0012)
    # Left light-grey pilaster ('BAXTER GALLERY MOSCOW', north side when facing facade from river = higher S)
    add_sd_box(bm, uv, 12.10, 13.70, -15.10, -14.65, 0.24, 3.28, mat_idx=7, full_uv_face="D-")
    # Glass door bay (S=9.70..12.10) with central vertical black mullions
    add_sd_box(bm, uv, 9.70, 9.80, -14.92, -14.74, 0.24, 3.28, mat_idx=0, tile_m=1.0)
    add_sd_box(bm, uv, 10.86, 10.94, -14.92, -14.74, 0.24, 3.28, mat_idx=0, tile_m=1.0)
    add_sd_box(bm, uv, 12.00, 12.10, -14.92, -14.74, 0.24, 3.28, mat_idx=0, tile_m=1.0)
    # Right dark anthracite panel ('baxter / MADE IN ITALY', south side = lower S=7.00..9.70)
    add_sd_box(bm, uv, 7.00, 9.70, -15.12, -14.65, 0.24, 3.28, mat_idx=6, full_uv_face="D-")
    # 2-step granite landing in front of Baxter door
    add_sd_box(bm, uv, 9.40, 13.90, -16.10, -14.85, 0.0, 0.14, mat_idx=4, tile_m=1.2)
    add_sd_box(bm, uv, 9.60, 13.70, -15.75, -14.85, 0.14, 0.26, mat_idx=4, tile_m=1.2)

    # 7. Concrete hemispheres along riverfront sidewalk (D=-17.30, gaps at doors)
    s_h = -9.5
    while s_h <= 115.0:
        near_door = (8.8 <= s_h <= 14.5) or (49.5 <= s_h <= 54.5) or (80.5 <= s_h <= 85.5)
        if not near_door:
            add_hemisphere_uv(bm, uv, s_h, -17.30, z_base=0.0, radius=0.22, rings=3, segs=8, mat_idx=9)
        s_h += 2.60

    # 8. Roofline LED cornice strip on river top edge (Z=30.18, for SEASON-005 evening glow, 182941/F0002, F0009)
    add_sd_box(bm, uv, -10.90, 116.10, -12.84, -12.70, 30.14, 30.26, mat_idx=10, tile_m=4.0)

    _, tris = finalize_obj("H4010E :: River Storefront Gallery, Frieze & Baxter", bm, mats, col)
    print(f"H4010E_COMPLETE tris={tris}")
    assert tris <= 12000


# ---------------------------------------------------------------------------
# S15-10: H4-010F — South gable (plinth, shifted pink ramp, lifted ACs, gas, 4-bay white balcony, 2 window axes)
# ---------------------------------------------------------------------------
def build_h4010f(scene):
    for o in list(bpy.data.objects):
        if o.name in ("H4010A :: South Orange Slope", "H4010A :: South Gable Gas & Windows") or o.name.startswith("House4 facade south enclosure"):
            archive_object(scene, o)

    col = clear_collection(scene, "H4010F :: South Gable Plinth, Ramp, Gas & White Balcony")
    mat_plinth = bpy.data.materials.get("H4012 :: Sand Ochre Plinth") or make_pbr_mat(
        "H4010F :: Sand Ochre Plinth", (0.58, 0.45, 0.28), roughness=0.88
    )
    mat_pink = make_pbr_mat("H4010F :: Muted Pink Ramp Wall", (0.52, 0.35, 0.34), roughness=0.86)
    mat_cover = make_pbr_mat("H4010F :: Ramp Concrete Cover", (0.56, 0.56, 0.54), roughness=0.85)
    mat_gas = make_pbr_mat("H4010F :: Gas Pipe Yellow", (0.76, 0.62, 0.08), roughness=0.48, metallic=0.35)
    mat_black = make_pbr_mat("H4010F :: Dark Metal Trim", (0.045, 0.048, 0.052), roughness=0.45, metallic=0.60)
    mat_white = make_pbr_mat("H4010F :: White Frame & Balcony", (0.84, 0.85, 0.84), roughness=0.52, metallic=0.05)
    mat_glass = bpy.data.materials.get("Glass") or make_pbr_mat("H4010F :: Window Glass", (0.09, 0.12, 0.16), roughness=0.10, metallic=0.15)
    mat_ac = make_pbr_mat("H4010F :: IGC AC Unit", (0.80, 0.81, 0.80), roughness=0.50, metallic=0.12)
    mat_box = make_pbr_mat("H4010F :: Grey Electrical Box", (0.44, 0.46, 0.48), roughness=0.60, metallic=0.30)
    mat_hemi = bpy.data.materials.get("YARD012 :: Courtyard Curb Concrete") or make_pbr_mat(
        "H4010F :: Hemisphere Concrete", (0.48, 0.48, 0.46), roughness=0.88
    )
    mats = [mat_plinth, mat_pink, mat_cover, mat_gas, mat_black, mat_white, mat_glass, mat_ac, mat_box, mat_hemi]

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    s_wall = -10.94

    # 1. Sand-ochre matte plinth (Z=0..1.38) + 2 yellow gas plaques right of riser (D=-8.1, -9.2, 182941/F0014)
    add_sd_box(bm, uv, s_wall - 0.08, s_wall + 0.02, -12.70, -0.11, 0.0, 1.38, mat_idx=0, tile_m=2.0)
    add_sd_box(bm, uv, s_wall - 0.10, s_wall - 0.06, -12.72, -0.10, 1.34, 1.40, mat_idx=0, tile_m=2.0)
    for d_pl in (-8.10, -9.25):
        add_sd_box(bm, uv, s_wall - 0.11, s_wall - 0.07, d_pl - 0.11, d_pl + 0.11, 1.02, 1.24, mat_idx=3, tile_m=0.5)

    # 2. Muted-pink stepped basement ramp shifted to SW corner (D=-2.95..-0.15, S=-13.35..-10.96 -> CLEAR of left window!)
    # Stepped 5-course wedge profile along S (slope rises toward wall S=-10.96, drops toward S=-13.35)
    # Build 5 horizontal stepped courses on east side (kept cleanly below sloped cover) + smooth sloped top slab with overhang
    for step in range(5):
        z0 = step * 0.30
        z1 = z0 + 0.30
        s_front = -13.30 + step * 0.45
        add_sd_box(bm, uv, s_front, s_wall - 0.04, -2.95, -0.15, z0, z1, mat_idx=1, tile_m=1.2)
    # Overhanging sloped cover slab (raised cleanly above stepped masonry courses)
    c_pts = [
        cf.sd_to_world(-13.48, -3.05, 0.32), cf.sd_to_world(s_wall - 0.02, -3.05, 1.98),
        cf.sd_to_world(s_wall - 0.02, -0.08, 1.98), cf.sd_to_world(-13.48, -0.08, 0.32),
        cf.sd_to_world(-13.48, -3.05, 0.43), cf.sd_to_world(s_wall - 0.02, -3.05, 2.09),
        cf.sd_to_world(s_wall - 0.02, -0.08, 2.09), cf.sd_to_world(-13.48, -0.08, 0.43),
    ]
    cvs = [bm.verts.new(p) for p in c_pts]
    for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
        f = bm.faces.new([cvs[i] for i in idxs])
        f.material_index = 2
        for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv].uv = uvp

    # 3. Ground floor windows (left D=-4.95..-3.55 FULLY CLEAR, right D=-9.85..-8.35 with dark grille bars)
    for d0, d1, has_grille in ((-4.95, -3.55, False), (-9.85, -8.35, True)):
        add_sd_box(bm, uv, s_wall - 0.08, s_wall + 0.01, d0, d1, 1.46, 2.70, mat_idx=6, tile_m=1.2)
        add_sd_box(bm, uv, s_wall - 0.12, s_wall - 0.06, d0 - 0.06, d0 + 0.04, 1.44, 2.74, mat_idx=5, tile_m=1.0)
        add_sd_box(bm, uv, s_wall - 0.12, s_wall - 0.06, d1 - 0.04, d1 + 0.06, 1.44, 2.74, mat_idx=5, tile_m=1.0)
        add_sd_box(bm, uv, s_wall - 0.12, s_wall - 0.06, d0 - 0.06, d1 + 0.06, 1.42, 1.48, mat_idx=5, tile_m=1.0)
        add_sd_box(bm, uv, s_wall - 0.12, s_wall - 0.06, d0 - 0.06, d1 + 0.06, 2.68, 2.76, mat_idx=5, tile_m=1.0)
        mid = 0.5 * (d0 + d1)
        add_sd_box(bm, uv, s_wall - 0.11, s_wall - 0.06, mid - 0.03, mid + 0.03, 1.46, 2.70, mat_idx=5, tile_m=1.0)
        if has_grille:
            for k in range(5):
                dg = d0 + 0.22 + k * 0.26
                add_sd_box(bm, uv, s_wall - 0.14, s_wall - 0.11, dg - 0.012, dg + 0.012, 1.48, 2.68, mat_idx=4, tile_m=0.5)

    # 4. Lifted IGC AC units strictly ABOVE right window (Z=2.84..3.52, ZERO window overlap!) + 3rd AC & grey electrical box
    for d_ac, z_ac in ((-10.15, 2.86), (-8.80, 2.86), (-6.10, 2.70)):
        add_sd_box(bm, uv, s_wall - 0.44, s_wall - 0.08, d_ac - 0.42, d_ac + 0.42, z_ac, z_ac + 0.62, mat_idx=7, tile_m=0.8)
        # Fan grille disc on front face
        add_cylinder_uv(bm, uv, cf.sd_to_world(s_wall - 0.45, d_ac - 0.12, z_ac + 0.31),
                        cf.sd_to_world(s_wall - 0.43, d_ac - 0.12, z_ac + 0.31), 0.21, 0.21, 10, mat_idx=4)
    # Grey electrical box left of gas riser
    add_sd_box(bm, uv, s_wall - 0.26, s_wall - 0.06, -6.28, -5.82, 1.56, 2.12, mat_idx=8, tile_m=0.6)

    # 5. Straight horizontal yellow gas pipe + black ground sleeve, elbow & valve (182941/F0014)
    add_cylinder_uv(bm, uv, cf.sd_to_world(s_wall - 0.18, -7.25, 0.0), cf.sd_to_world(s_wall - 0.18, -7.25, 0.44), 0.065, 0.065, 8, mat_idx=4)
    add_cylinder_uv(bm, uv, cf.sd_to_world(s_wall - 0.18, -7.25, 0.44), cf.sd_to_world(s_wall - 0.18, -7.25, 0.72), 0.048, 0.048, 8, mat_idx=3)
    add_cylinder_uv(bm, uv, cf.sd_to_world(s_wall - 0.18, -7.25, 0.72), cf.sd_to_world(s_wall - 0.18, -6.78, 0.72), 0.048, 0.048, 8, mat_idx=3)
    add_cylinder_uv(bm, uv, cf.sd_to_world(s_wall - 0.18, -6.78, 0.72), cf.sd_to_world(s_wall - 0.18, -6.78, 3.74), 0.048, 0.048, 8, mat_idx=3)
    # Valve wheel at Z=1.22
    add_cylinder_uv(bm, uv, cf.sd_to_world(s_wall - 0.28, -6.78, 1.22), cf.sd_to_world(s_wall - 0.22, -6.78, 1.22), 0.09, 0.09, 8, mat_idx=3)
    # Straight upper horizontal distribution pipe (ZERO fake right step!)
    add_cylinder_uv(bm, uv, cf.sd_to_world(s_wall - 0.18, -12.65, 3.74), cf.sd_to_world(s_wall - 0.18, -0.15, 3.74), 0.045, 0.045, 8, mat_idx=3)

    # 6. Four concrete hemispheres along SW corner curve (182941/F0014)
    for hs, hd in ((-14.35, -3.10), (-14.10, -1.65), (-13.30, -0.35), (-12.05, 0.70)):
        add_hemisphere_uv(bm, uv, hs, hd, z_base=0.0, radius=0.23, rings=3, segs=8, mat_idx=9)

    # 7. Wide 4-bay WHITE glazed balcony on 2nd floor (D=-10.35..-4.65, Z=3.86..6.76, 182941/F0015)
    b_d0, b_d1 = -10.35, -4.65
    # Concrete base slab + corrugated white parapet (Z=3.86..4.92) + slanted canopy roof (Z=6.64..6.78)
    add_sd_box(bm, uv, s_wall - 1.15, s_wall, b_d0, b_d1, 3.86, 4.02, mat_idx=5, tile_m=1.5)
    add_sd_box(bm, uv, s_wall - 1.16, s_wall - 1.06, b_d0, b_d1, 4.02, 4.92, mat_idx=5, tile_m=1.0)
    add_sd_box(bm, uv, s_wall - 1.16, s_wall, b_d0, b_d0 + 0.10, 4.02, 4.92, mat_idx=5, tile_m=1.0)
    add_sd_box(bm, uv, s_wall - 1.16, s_wall, b_d1 - 0.10, b_d1, 4.02, 4.92, mat_idx=5, tile_m=1.0)
    # Glazing & 4-bay white mullions
    add_sd_box(bm, uv, s_wall - 1.10, s_wall - 1.06, b_d0 + 0.06, b_d1 - 0.06, 4.92, 6.64, mat_idx=6, tile_m=1.5)
    add_sd_box(bm, uv, s_wall - 1.10, s_wall - 0.04, b_d0 + 0.02, b_d0 + 0.06, 4.92, 6.64, mat_idx=6, tile_m=1.5)
    add_sd_box(bm, uv, s_wall - 1.10, s_wall - 0.04, b_d1 - 0.06, b_d1 - 0.02, 4.92, 6.64, mat_idx=6, tile_m=1.5)
    for k in range(5):
        dm = b_d0 + k * (b_d1 - b_d0) / 4.0
        add_sd_box(bm, uv, s_wall - 1.18, s_wall - 1.06, dm - 0.045, dm + 0.045, 4.90, 6.66, mat_idx=5, tile_m=1.0)
    add_sd_box(bm, uv, s_wall - 1.24, s_wall, b_d0 - 0.08, b_d1 + 0.08, 6.64, 6.78, mat_idx=5, tile_m=1.5)

    # 8. Side returns of riverfront balconies on SE corner (floors 3..8; native House 4 windows on 3..8F stay unobstructed!)
    for fl in range(6):  # floors 3..8
        zf = 7.45 + fl * 3.25
        add_sd_box(bm, uv, s_wall + 0.02, s_wall + 2.20, -13.85, -12.68, zf - 0.35, zf - 0.18, mat_idx=5, tile_m=1.2)
        add_sd_box(bm, uv, s_wall + 0.02, s_wall + 2.20, -13.85, -13.75, zf - 0.18, zf + 0.75, mat_idx=4, tile_m=1.2)
        add_sd_box(bm, uv, s_wall + 0.02, s_wall + 0.12, -13.85, -12.68, zf - 0.18, zf + 0.75, mat_idx=4, tile_m=1.2)

    # Vertical thin white pipe left of right window axis (D=-5.80, Z=3.8..28.5, 182941/F0015)
    add_cylinder_uv(bm, uv, cf.sd_to_world(s_wall - 0.14, -5.80, 3.80), cf.sd_to_world(s_wall - 0.14, -5.80, 28.60), 0.035, 0.035, 6, mat_idx=5)

    _, tris = finalize_obj("H4010F :: South Gable Plinth, Ramp, Gas & White Balcony", bm, mats, col)
    print(f"H4010F_COMPLETE tris={tris}")
    assert tris <= 6000


# ---------------------------------------------------------------------------
# S15-11: ENV-003G — North 2A/Radisson junction, retaining wall, fire-exit parking, double hemispheres & bollards
# ---------------------------------------------------------------------------
def build_env003g(scene):
    # Clear legacy OSM boundary wall faces blocking the relocated NE gate corridor (YARD-035 / ENV-003G)
    osm_wall = bpy.data.objects.get("YARD010B :: OSM boundary walls")
    if osm_wall and osm_wall.type == "MESH":
        bm_osm = bmesh.new()
        bm_osm.from_mesh(osm_wall.data)
        mw = osm_wall.matrix_world
        del_faces = []
        for f in bm_osm.faces:
            c = mw @ f.calc_center_median()
            s, d, _ = cf.world_to_sdz(c)
            if 112.0 <= s <= 128.0 and -20.0 <= d <= 8.0:
                del_faces.append(f)
        if del_faces:
            bmesh.ops.delete(bm_osm, geom=del_faces, context="FACES")
            bm_osm.to_mesh(osm_wall.data)
            osm_wall.data.update()
            print(f"ENV003G_CLEARED_OSM_NE_GATE_WALL faces_deleted={len(del_faces)}")
        bm_osm.free()

    col = clear_collection(scene, "ENV003G :: North Retaining Wall, Fire Exit & Trio Drive")
    mat_retaining = make_pbr_mat("ENV003G :: Retaining Wall Concrete", (0.46, 0.46, 0.44), roughness=0.90)
    mat_asphalt = bpy.data.materials.get("YARD035 :: Asphalt") or make_pbr_mat("ENV003G :: Parking Asphalt", (0.14, 0.145, 0.155), roughness=0.88)
    mat_blue = bpy.data.materials.get("YARD035 :: Dark Blue Fence") or make_pbr_mat("ENV003G :: Dark Blue Fence", (0.04, 0.11, 0.28), roughness=0.48, metallic=0.45)
    mat_black = make_pbr_mat("ENV003G :: Black Bollard & Iron", (0.04, 0.042, 0.046), roughness=0.44, metallic=0.60)
    mat_red = make_pbr_mat("ENV003G :: Red Reflective Ring", (0.76, 0.10, 0.08), roughness=0.35, metallic=0.10)
    mat_white = make_pbr_mat("ENV003G :: White Downspout", (0.84, 0.85, 0.85), roughness=0.48, metallic=0.25)
    mat_fire_sign = make_pbr_mat(
        "ENV003G :: Fire Exit Sign", (0.95, 0.95, 0.95), roughness=0.45,
        alb_path=MAPS_DIR / "ENV003G_Sign_FireExit.png",
    )
    mat_thuja = make_pbr_mat("ENV003G :: Evergreen Thuja", (0.055, 0.15, 0.055), roughness=0.86)
    mats = [mat_retaining, mat_asphalt, mat_blue, mat_black, mat_red, mat_white, mat_fire_sign, mat_thuja]

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Monolithic concrete retaining wall (h=1.40m) closing grade step at 2A/Radisson podium (093639/F0005)
    add_sd_box(bm, uv, 124.80, 146.50, 36.85, 37.65, 0.0, 1.40, mat_idx=0, tile_m=2.0)
    add_sd_box(bm, uv, 145.70, 146.50, 13.50, 37.65, 0.0, 1.40, mat_idx=0, tile_m=2.0)
    # Concrete top coping cap on retaining wall
    add_sd_box(bm, uv, 124.75, 146.55, 36.78, 37.72, 1.38, 1.46, mat_idx=0, tile_m=2.0)
    # Blue metal railing mounted cleanly ON TOP of retaining wall (no floating!)
    s_r = 125.2
    while s_r <= 145.6:
        add_sd_box(bm, uv, s_r - 0.03, s_r + 0.03, 37.18, 37.24, 1.42, 2.62, mat_idx=2, tile_m=1.0)
        s_r += 2.2
    add_sd_box(bm, uv, 125.0, 145.8, 37.19, 37.23, 2.55, 2.61, mat_idx=2, tile_m=2.0)
    add_sd_box(bm, uv, 125.0, 145.8, 37.19, 37.23, 1.56, 1.62, mat_idx=2, tile_m=2.0)

    # 2. North parking pocket (S=125.0..145.5, D=14.0..36.6) with curved curb & fire-exit swing gates (093639/F0006)
    add_sd_box(bm, uv, 125.20, 145.40, 14.00, 36.60, 0.0, 0.055, mat_idx=1, tile_m=4.0)
    # Rounded lawn curb along east edge of parking pocket
    add_sd_box(bm, uv, 125.20, 144.80, 13.60, 14.05, 0.0, 0.16, mat_idx=0, tile_m=1.5)
    # Blue perimeter fence along S=145.3 (D=14.0..36.6) with closed 2-leaf fire-exit gate (D=22.0..28.5)
    for d_p in (14.2, 17.5, 20.5, 22.0, 28.5, 31.8, 35.0):
        add_sd_box(bm, uv, 145.25, 145.35, d_p - 0.04, d_p + 0.04, 0.02, 2.15, mat_idx=2, tile_m=1.0)
    add_sd_box(bm, uv, 145.28, 145.32, 14.2, 36.6, 2.04, 2.10, mat_idx=2, tile_m=2.0)
    add_sd_box(bm, uv, 145.28, 145.32, 14.2, 36.6, 0.22, 0.28, mat_idx=2, tile_m=2.0)
    # Gate pickets inside D=22.0..28.5
    d_pk = 22.3
    while d_pk <= 28.3:
        add_sd_box(bm, uv, 145.28, 145.32, d_pk - 0.014, d_pk + 0.014, 0.22, 2.08, mat_idx=2, tile_m=1.0)
        d_pk += 0.28
    # 3D slab white sign 'ПОЖАРНЫЙ ВЫЕЗД — ПАРКОВКА ЗАПРЕЩЕНА!' mounted on fire gate (PROCESS-085)
    add_sd_box(bm, uv, 145.14, 145.24, 24.40, 25.30, 1.25, 1.92, mat_idx=6, full_uv_face="S-")

    # 3. Ornate wrought-iron decorative post near retaining wall (093639/F0005 foreground)
    add_cylinder_uv(bm, uv, cf.sd_to_world(128.5, 34.0, 0.0), cf.sd_to_world(128.5, 34.0, 2.05), 0.018, 0.016, 6, mat_idx=3)
    add_sd_box(bm, uv, 128.48, 128.52, 33.45, 34.55, 1.92, 1.98, mat_idx=3, tile_m=0.5)

    # 4. North driveway by NE corner of 'Trio-Interior' (182941/F0001):
    # Double symmetrical row of concrete hemispheres on BOTH sides of driveway (S=117.7 and S=123.7, D=-16.5..6.5)
    d_h = -15.8
    while d_h <= 6.2:
        add_hemisphere_uv(bm, uv, 117.70, d_h, z_base=0.0, radius=0.22, rings=3, segs=8, mat_idx=0)
        add_hemisphere_uv(bm, uv, 123.70, d_h, z_base=0.0, radius=0.22, rings=3, segs=8, mat_idx=0)
        d_h += 2.40
    # Two black bollards with double red reflective rings at embankment mouth (D=-17.2)
    for sb in (118.20, 122.60):
        add_cylinder_uv(bm, uv, cf.sd_to_world(sb, -17.20, 0.0), cf.sd_to_world(sb, -17.20, 0.92), 0.055, 0.052, 10, mat_idx=3)
        add_cylinder_uv(bm, uv, cf.sd_to_world(sb, -17.20, 0.68), cf.sd_to_world(sb, -17.20, 0.74), 0.058, 0.058, 10, mat_idx=4)
        add_cylinder_uv(bm, uv, cf.sd_to_world(sb, -17.20, 0.79), cf.sd_to_world(sb, -17.20, 0.85), 0.058, 0.058, 10, mat_idx=4)
    # Massive trapezoidal concrete bollard at NE Trio corner (S=116.7, D=-16.3, h=0.86m, 182941/F0001)
    add_cylinder_uv(bm, uv, cf.sd_to_world(116.70, -16.30, 0.0), cf.sd_to_world(116.70, -16.30, 0.86), 0.24, 0.17, 4, mat_idx=0)
    # White corner downspout pipe on NE corner of House 4 (S=116.22, D=-14.70, Z=0..30.0)
    add_cylinder_uv(bm, uv, cf.sd_to_world(116.22, -14.70, 0.12), cf.sd_to_world(116.22, -14.70, 30.10), 0.06, 0.06, 8, mat_idx=5)
    # Solitary evergreen conical thuja (h=1.45m, STATIC in Winter!) by retaining wall under 2A (182941/F0001)
    add_cylinder_uv(bm, uv, cf.sd_to_world(125.8, 35.6, 0.0), cf.sd_to_world(125.8, 35.6, 1.48), 0.44, 0.04, 10, mat_idx=7)

    _, tris = finalize_obj("ENV003G :: North Retaining Wall, Fire Exit & Trio Drive", bm, mats, col)
    print(f"ENV003G_COMPLETE tris={tris}")
    assert tris <= 10000


# ---------------------------------------------------------------------------
# S15-12: ENV-003H — Europe Square approach, 4/5-globe lamps, Radisson canopy, green bridge LEDs & Winter Christmas Tree
# ---------------------------------------------------------------------------
def build_env003h(scene):
    col = clear_collection(scene, "ENV003H :: Europe Square Esplanade, Radisson & Winter Tree")
    mat_dark_metal = make_pbr_mat("ENV003H :: Lamp & Canopy Dark Metal", (0.07, 0.075, 0.082), roughness=0.42, metallic=0.65)
    mat_globe = make_pbr_mat("ENV003H :: Park Lamp Globes", (0.96, 0.94, 0.86), roughness=0.22, metallic=0.05)
    mat_green_led = make_pbr_mat("ENV003H :: Bridge Hedge Green LED", (0.18, 0.85, 0.34), roughness=0.25, metallic=0.10)
    mat_stone = make_pbr_mat("ENV003H :: Radisson Portal Stone", (0.52, 0.50, 0.47), roughness=0.78)
    mat_canopy_trim = make_pbr_mat("ENV003H :: Radisson Canopy Light", (0.94, 0.88, 0.72), roughness=0.28, metallic=0.15)
    mat_portal_sign = make_pbr_mat(
        "ENV003H :: Radisson Portal Sign", (0.95, 0.96, 0.98), roughness=0.32,
        alb_path=MAPS_DIR / "ENV003H_Radisson_PortalSign.png",
    )
    mat_hedge_twig = make_pbr_mat("ENV003H :: Bridge Hedge Twigs", (0.14, 0.12, 0.10), roughness=0.92)
    mat_tree_pine = make_pbr_mat("ENV003H :: Christmas Tree Pine", (0.05, 0.16, 0.06), roughness=0.84)
    mat_tree_gold = make_pbr_mat("ENV003H :: Christmas Tree Gold Lights", (0.98, 0.84, 0.32), roughness=0.25, metallic=0.35)

    mats_static = [mat_dark_metal, mat_globe, mat_green_led, mat_stone, mat_canopy_trim, mat_portal_sign, mat_hedge_twig]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Row of 8 low tilted linear green LED fixtures along bridge approach hedge (S=128..156, D=-24.5, 202922/F0001)
    add_sd_box(bm, uv, 127.0, 157.0, -24.1, -22.8, 0.0, 1.55, mat_idx=6, tile_m=1.5)  # winter twig hedge core
    for k in range(8):
        sl = 128.5 + k * 3.8
        # Two short legs + tilted linear light housing + green glowing lens
        add_sd_box(bm, uv, sl - 0.35, sl - 0.28, -24.62, -24.52, 0.0, 0.24, mat_idx=0, tile_m=0.5)
        add_sd_box(bm, uv, sl + 0.28, sl + 0.35, -24.62, -24.52, 0.0, 0.24, mat_idx=0, tile_m=0.5)
        add_sd_box(bm, uv, sl - 0.42, sl + 0.42, -24.68, -24.48, 0.22, 0.34, mat_idx=0, tile_m=0.5)
        add_sd_box(bm, uv, sl - 0.38, sl + 0.38, -24.52, -24.44, 0.26, 0.35, mat_idx=2, tile_m=0.5)

    # 2. Multi-globe (5-globe) park lamps along Europe Square esplanade (202922/F0001, F0004-F0005)
    lamp_coords = (
        (132.0, -21.0), (146.0, -21.0), (160.0, -21.0), (174.0, -21.0),
        (142.0, -34.0), (156.0, -34.0), (176.0, -6.0), (192.0, 6.0),
    )
    for sl, dl in lamp_coords:
        # Tapered pole (h=4.6m)
        add_cylinder_uv(bm, uv, cf.sd_to_world(sl, dl, 0.0), cf.sd_to_world(sl, dl, 4.65), 0.11, 0.06, 8, mat_idx=0)
        # Central top globe + 4 radial arms with white globes
        add_sphere_uv(bm, uv, cf.sd_to_world(sl, dl, 4.92), 0.24, mat_idx=1, subdivs=1)
        for ang_deg in (0, 90, 180, 270):
            ang = math.radians(ang_deg)
            off = cf.AXIS_ALONG * (0.58 * math.cos(ang)) + cf.AXIS_OUT * (0.58 * math.sin(ang))
            p_arm0 = cf.sd_to_world(sl, dl, 4.30)
            p_arm1 = cf.sd_to_world(sl, dl, 4.55) + off
            add_cylinder_uv(bm, uv, p_arm0, p_arm1, 0.025, 0.022, 5, mat_idx=0)
            add_sphere_uv(bm, uv, p_arm1 + cf.UP * 0.22, 0.21, mat_idx=1, subdivs=1)

    # 3. Radisson main entrance port-cochere canopy (S=150..168, D=-22.5..-15.0, Z=3.85..4.75, 202922/F0005)
    add_sd_box(bm, uv, 150.0, 168.0, -22.5, -15.0, 3.88, 4.72, mat_idx=0, tile_m=3.0)
    # Warm luminous trim band around canopy perimeter
    add_sd_box(bm, uv, 149.9, 168.1, -22.6, -22.42, 4.02, 4.58, mat_idx=4, tile_m=2.0)
    add_sd_box(bm, uv, 149.9, 150.1, -22.6, -15.0, 4.02, 4.58, mat_idx=4, tile_m=2.0)
    add_sd_box(bm, uv, 167.9, 168.1, -22.6, -15.0, 4.02, 4.58, mat_idx=4, tile_m=2.0)
    # 4 support columns
    for sc in (151.0, 156.5, 161.5, 167.0):
        add_cylinder_uv(bm, uv, cf.sd_to_world(sc, -21.8, 0.0), cf.sd_to_world(sc, -21.8, 3.90), 0.22, 0.22, 8, mat_idx=3)

    # 4. Stone corner portal-column with blue address sign & round sconce globe (S=125.5..128.5, D=-17.2..-15.2, 202922/F0005)
    add_sd_box(bm, uv, 125.6, 126.5, -17.2, -16.3, 0.0, 5.10, mat_idx=3, tile_m=1.5)
    add_sd_box(bm, uv, 125.5, 128.8, -17.3, -15.2, 4.30, 5.15, mat_idx=3, tile_m=1.5)
    # Blue address sign on portal fascia
    add_sd_box(bm, uv, 125.6, 127.6, -17.38, -17.28, 4.46, 4.98, mat_idx=5, full_uv_face="D-")
    # Round wall sconce globe on stone column
    add_sphere_uv(bm, uv, cf.sd_to_world(126.05, -17.38, 3.85), 0.18, mat_idx=1, subdivs=1)

    _, t_st = finalize_obj("ENV003H :: Europe Square Lamps, Radisson Canopy & Bridge LEDs", bm, mats_static, col)

    # 5. Seasonal Winter Christmas Tree with Star at Kievsky Station Square (Season_Winter_Snow, 202922/F0004)
    bm_tree = bmesh.new()
    uv_tree = bm_tree.loops.layers.uv.new("UVMap")
    tx, ty = 248.0, 78.0
    # 6 tiered pine cones (h=17.6m, base radius 4.8m)
    tiers = (
        (0.6, 4.8, 4.8, 3.4), (4.0, 8.2, 4.1, 2.7), (7.4, 11.2, 3.3, 2.0),
        (10.4, 13.8, 2.5, 1.3), (13.0, 16.0, 1.7, 0.65), (15.4, 17.8, 1.0, 0.08),
    )
    for z0, z1, r0, r1 in tiers:
        add_cylinder_uv(bm_tree, uv_tree, cf.sd_to_world(tx, ty, z0), cf.sd_to_world(tx, ty, z1), r0, r1, 10, mat_idx=0)
        # Warm golden garland ring at tier bottom
        add_cylinder_uv(bm_tree, uv_tree, cf.sd_to_world(tx, ty, z0 + 0.15), cf.sd_to_world(tx, ty, z0 + 0.45), r0 + 0.08, r0 + 0.02, 10, mat_idx=1)
    # 8-point golden star crown on top (Z=17.8..19.8)
    star_c = cf.sd_to_world(tx, ty, 18.8)
    add_sphere_uv(bm_tree, uv_tree, star_c, 0.72, mat_idx=1, subdivs=1)
    add_cylinder_uv(bm_tree, uv_tree, star_c - cf.UP * 1.15, star_c + cf.UP * 1.15, 0.16, 0.04, 6, mat_idx=1)
    add_cylinder_uv(bm_tree, uv_tree, star_c - cf.AXIS_ALONG * 1.10, star_c + cf.AXIS_ALONG * 1.10, 0.14, 0.14, 6, mat_idx=1)
    add_cylinder_uv(bm_tree, uv_tree, star_c - cf.AXIS_OUT * 1.10, star_c + cf.AXIS_OUT * 1.10, 0.14, 0.14, 6, mat_idx=1)

    _, t_tr = finalize_obj("Season_Winter_Snow :: ENV003H :: Kievsky Christmas Tree", bm_tree, [mat_tree_pine, mat_tree_gold], col)
    print(f"ENV003H_COMPLETE tris={t_st + t_tr} (static={t_st}, winter_tree={t_tr})")
    assert t_st + t_tr <= 8000


def main():
    scene = bpy.context.scene
    build_h4010e(scene)
    build_h4010f(scene)
    build_env003g(scene)
    build_env003h(scene)
    bpy.ops.wm.save_mainfile()
    print("WAVE4_BLENDER_SAVE_PASS")


if __name__ == "__main__":
    main()
