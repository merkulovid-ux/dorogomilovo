"""Sprint 14 (YARD-029 & YARD-031): REF-066 4K-video verified courtyard geometry in DorogomilovoUnified.blend.

- YARD-029:
  1. Separate green metal garage flush with 4s2 south gable (S=[30.15,33.35], D=[26.70,32.65]),
     sloped corrugated roof (Z=2.58->2.22m), west grey garage doors, yellow-black hazard corner bumper,
     authentic A07 mural (no storks!) on south wall, olive+teal north wall, Birch.009 clearance,
     cat house under sloped canopy at 4s2 corner (Q3=A), bike shed left of A06 (Q3=A).
  2. FACE 2 (G-SW) 2nd adjacent beige-yellow diamond gate section with canopy + utility pole with wires.
  3. Ochre tint on G-N northern rear wall behind sports court (per 20261203_202434/F0014).

- YARD-031:
  1. Remove road-crossing rail from Entry sliding gate left rail (keep cantilever catch post + rear stop);
     add diagonal brace parented to Vehicle sliding gate root; upgrade Sliding Gate Housing Box with
     corrugated normal map & single-slope overhang roof; add 3 vertical catch-post signs & backlit keypad.
  2. Recolor dog park fence to muted dusty grey-beige; replace opaque 1.22m box mesh with thin 0.80m
     alpha-cutout welded wire mesh (DogPark_WireMesh_RGBA.png) flush with pickets; add solid dark-brown
     east inner screen; add NE wicket manhole, lock box & cleanup sign; rebuild square wooden gazebo
     (4-slope pyramid roof + spire, 4 carved posts + braces, light-yellow vertical clapboard, green dog sign).

Run:
  blender --background --factory-startup --python-exit-code 1 --python Tools/build_sprint14_ref066_courtyard_blender.py
"""
import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "Tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "Tools"))
import courtyard_frame as cf

BLEND_PATH = ROOT / "ArtSource" / "Blender" / "District" / "DorogomilovoUnified.blend"
MAPS_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"
SCENE_NAME = "01 District unified"
ARCHIVE_COL_NAME = "Archive — Replaced Legacy Meshes"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def get_or_create_collection(scene, name: str, hidden: bool = False):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    elif col.name not in [c.name for c in scene.collection.children]:
        scene.collection.children.link(col)
    col.hide_viewport = hidden
    col.hide_render = hidden
    return col


def clear_collection(scene, name: str):
    col = get_or_create_collection(scene, name, hidden=False)
    for o in list(col.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
    return col


def archive_object(scene, obj):
    if obj is None:
        return False
    arch = get_or_create_collection(scene, ARCHIVE_COL_NAME, hidden=True)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    if obj.name not in arch.objects:
        arch.objects.link(obj)
    obj.hide_viewport = True
    obj.hide_render = True
    return True


def load_image_fresh(path: Path, colorspace: str = "sRGB"):
    assert path.is_file(), f"Missing texture map: {path}"
    for im in list(bpy.data.images):
        if Path(bpy.path.abspath(im.filepath)).resolve() == path.resolve():
            im.reload()
            im.colorspace_settings.name = colorspace
            return im
    im = bpy.data.images.load(str(path), check_existing=False)
    im.colorspace_settings.name = colorspace
    return im


def make_pbr_mat(
    name: str,
    color_lin,
    roughness: float = 0.72,
    metallic: float = 0.0,
    alb_path: Path = None,
    nrm_path: Path = None,
    bump_scale: float = 0.75,
    alpha_clip: bool = False,
):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color_lin[:3], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if alb_path is not None:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = load_image_fresh(alb_path, "sRGB")
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if alpha_clip:
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
            if hasattr(mat, "blend_method"):
                mat.blend_method = "CLIP"
            if hasattr(mat, "alpha_threshold"):
                mat.alpha_threshold = 0.5

    if nrm_path is not None:
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = load_image_fresh(nrm_path, "Non-Color")
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = bump_scale
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    mat.diffuse_color = (*color_lin[:3], 1.0)
    return mat


def add_box_uv(bm, uv_layer, center: Vector, u_dir: Vector, v_dir: Vector, w_dir: Vector,
               sx: float, sy: float, sz: float, mat_idx: int = 0, tile_m: float = 1.0):
    hx, hy, hz = 0.5 * sx, 0.5 * sy, 0.5 * sz
    u, v, w = u_dir.normalized(), v_dir.normalized(), w_dir.normalized()
    corners = [
        center + u * (ix * hx) + v * (iy * hy) + w * (iz * hz)
        for ix, iy, iz in (
            (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
            (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1),
        )
    ]
    verts = [bm.verts.new(p) for p in corners]
    faces_spec = [
        ((0, 3, 2, 1), sx, sy),  # bottom
        ((4, 5, 6, 7), sx, sy),  # top
        ((0, 1, 5, 4), sx, sz),  # -v
        ((2, 3, 7, 6), sx, sz),  # +v
        ((1, 2, 6, 5), sy, sz),  # +u
        ((3, 0, 4, 7), sy, sz),  # -u
    ]
    for idxs, fw, fh in faces_spec:
        f = bm.faces.new([verts[i] for i in idxs])
        f.material_index = mat_idx
        uvs = [(0.0, 0.0), (fw / tile_m, 0.0), (fw / tile_m, fh / tile_m), (0.0, fh / tile_m)]
        for lp, uv in zip(f.loops, uvs):
            lp[uv_layer].uv = uv


def add_sd_box(bm, uv_layer, s0, s1, d0, d1, z0, z1, mat_idx=0, tile_m=1.0):
    c = cf.sd_to_world(0.5 * (s0 + s1), 0.5 * (d0 + d1), 0.5 * (z0 + z1))
    add_box_uv(bm, uv_layer, c, cf.AXIS_ALONG, cf.AXIS_OUT, cf.UP,
               abs(s1 - s0), abs(d1 - d0), abs(z1 - z0), mat_idx=mat_idx, tile_m=tile_m)


def add_sloped_prism_sd(bm, uv_layer, s0, s1, d0, d1, z_bot_e, z_bot_w, z_top_e, z_top_w, mat_idx=0, tile_m=1.0):
    """Box in SDZ whose Z varies linearly from D=d0 (east) to D=d1 (west)."""
    pts = [
        cf.sd_to_world(s0, d0, z_bot_e), cf.sd_to_world(s1, d0, z_bot_e),
        cf.sd_to_world(s1, d1, z_bot_w), cf.sd_to_world(s0, d1, z_bot_w),
        cf.sd_to_world(s0, d0, z_top_e), cf.sd_to_world(s1, d0, z_top_e),
        cf.sd_to_world(s1, d1, z_top_w), cf.sd_to_world(s0, d1, z_top_w),
    ]
    vs = [bm.verts.new(p) for p in pts]
    ds, dd = abs(s1 - s0), abs(d1 - d0)
    dz = max(0.05, abs(z_top_e - z_bot_e))
    for idxs, fw, fh in (
        ((0, 3, 2, 1), ds, dd), ((4, 5, 6, 7), ds, dd),
        ((0, 1, 5, 4), ds, dz), ((2, 3, 7, 6), ds, dz),
        ((1, 2, 6, 5), dd, dz), ((3, 0, 4, 7), dd, dz),
    ):
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        for lp, uv in zip(f.loops, ((0, 0), (fw / tile_m, 0), (fw / tile_m, fh / tile_m), (0, fh / tile_m))):
            lp[uv_layer].uv = uv


def add_cylinder_uv(bm, uv_layer, p_bot: Vector, p_top: Vector, r_bot: float, r_top: float, segs: int = 12, mat_idx: int = 0):
    axis = p_top - p_bot
    h = axis.length
    if h < 1e-4:
        return
    w = axis.normalized()
    ref = Vector((1, 0, 0)) if abs(w.x) < 0.8 else Vector((0, 1, 0))
    u = w.cross(ref).normalized()
    v = w.cross(u).normalized()
    ring_b, ring_t = [], []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        ring_b.append(bm.verts.new(p_bot + (u * ca + v * sa) * r_bot))
        ring_t.append(bm.verts.new(p_top + (u * ca + v * sa) * r_top))
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new([ring_b[i], ring_b[j], ring_t[j], ring_t[i]])
        f.material_index = mat_idx
        u0, u1 = i / segs, (i + 1) / segs
        for lp, uv in zip(f.loops, ((u0, 0), (u1, 0), (u1, h), (u0, h))):
            lp[uv_layer].uv = uv
    fb = bm.faces.new(list(reversed(ring_b)))
    fb.material_index = mat_idx
    ft = bm.faces.new(ring_t)
    ft.material_index = mat_idx
    for f in (fb, ft):
        for lp in f.loops:
            lp[uv_layer].uv = (0.5, 0.5)


def replace_mesh_data(obj, bm, mats):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    old_me = obj.data
    new_me = bpy.data.meshes.new(obj.name + "_s14")
    bm.to_mesh(new_me)
    bm.free()
    for m in mats:
        new_me.materials.append(m)
    obj.matrix_world.identity()
    obj.data = new_me
    obj.data.update()
    if old_me and old_me.users == 0:
        bpy.data.meshes.remove(old_me)
    return sum(max(1, len(p.vertices) - 2) for p in new_me.polygons)


def finalize_bmesh_object(name: str, bm, mats, col):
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
# PART 1: YARD-029 — Green Garage A07 at 4s2, Cat House, Bike Shed, Face2 2nd Bay & G-N Ochre
# ---------------------------------------------------------------------------
def build_yard029(scene):
    col = clear_collection(scene, "YARD029 :: Green Garage A07, Cat House & Face2")

    mat_olive = make_pbr_mat("YARD029 :: Green Garage Olive Metal", (0.14, 0.24, 0.08), roughness=0.58, metallic=0.22)
    mat_a07 = make_pbr_mat(
        "YARD029 :: Garage Mural A07 South", (1.0, 1.0, 1.0), roughness=0.54, metallic=0.12,
        alb_path=MAPS_DIR / "Courtyard_Garage_TurquoiseBridge_A07.png",
    )
    mat_north = make_pbr_mat(
        "YARD029 :: Green Garage North Wall", (1.0, 1.0, 1.0), roughness=0.56, metallic=0.16,
        alb_path=MAPS_DIR / "Yard029_GreenGarage_NorthWall.png",
    )
    mat_roof = make_pbr_mat("YARD029 :: Green Garage Corrugated Roof", (0.40, 0.42, 0.43), roughness=0.56, metallic=0.38)
    mat_door = make_pbr_mat("YARD029 :: Green Garage West Doors", (0.68, 0.70, 0.71), roughness=0.50, metallic=0.35)
    mat_dark = make_pbr_mat("YARD029 :: Dark Steel Trim", (0.14, 0.15, 0.16), roughness=0.48, metallic=0.55)
    mat_hazard = make_pbr_mat(
        "YARD029 :: Hazard Corner Bumper", (1.0, 1.0, 1.0), roughness=0.44, metallic=0.10,
        alb_path=MAPS_DIR / "Yard029_HazardBumper_Stripe.png",
    )
    mat_cat_wood = make_pbr_mat("YARD029 :: Cat House Wood", (0.28, 0.19, 0.10), roughness=0.78)
    mat_cat_carpet = make_pbr_mat("YARD029 :: Cat House Green Carpet", (0.16, 0.24, 0.10), roughness=0.92)
    mat_cat_roof = make_pbr_mat("YARD029 :: Cat House Canopy Roof", (0.18, 0.14, 0.12), roughness=0.70, metallic=0.20)
    mat_shed_roof = make_pbr_mat("YARD029 :: Bike Shed Polycarbonate", (0.34, 0.38, 0.36), roughness=0.42, metallic=0.25)
    mat_yellow = bpy.data.materials.get("YARD013 :: Garage Yellow Diamond Panel") or make_pbr_mat(
        "YARD013 :: Garage Yellow Diamond Panel", (1.0, 1.0, 1.0), roughness=0.74, metallic=0.14,
        alb_path=MAPS_DIR / "Courtyard_Garage_YellowDiamond.png",
        nrm_path=MAPS_DIR / "Courtyard_Garage_YellowDiamond_Normal.png",
        bump_scale=0.42,
    )
    # YARD-032: enforce matte painted metal roughness & gentle normal bump on existing material
    make_pbr_mat(
        "YARD013 :: Garage Yellow Diamond Panel", (1.0, 1.0, 1.0), roughness=0.74, metallic=0.14,
        alb_path=MAPS_DIR / "Courtyard_Garage_YellowDiamond.png",
        nrm_path=MAPS_DIR / "Courtyard_Garage_YellowDiamond_Normal.png",
        bump_scale=0.42,
    )
    mat_pole = make_pbr_mat("YARD029 :: Utility Pole Galvanized", (0.48, 0.50, 0.52), roughness=0.45, metallic=0.65)

    # 1. Green Garage A07 flush with Boilerhouse4s2 south gable (S=33.35)
    # S=[30.15, 33.35], D=[26.70, 32.65] -> projects 2.57m east of 4s2 east wall (D=29.27)
    s0, s1 = 30.15, 33.35
    d_east, d_west = 26.70, 32.65
    z_e, z_w = 2.54, 2.20

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # Main closed garage body (sloped top from z_e to z_w)
    add_sloped_prism_sd(bm, uv, s0, s1, d_east, d_west, 0.0, 0.0, z_e, z_w, mat_idx=0, tile_m=2.0)

    # Sloped corrugated roof slab + overhang + 14 transverse ribs
    add_sloped_prism_sd(bm, uv, s0 - 0.10, s1 + 0.06, d_east - 0.10, d_west + 0.12,
                        z_e, z_w, z_e + 0.08, z_w + 0.08, mat_idx=3, tile_m=1.5)
    n_ribs = 14
    for k in range(n_ribs):
        t = (k + 0.5) / n_ribs
        dk = d_east + (d_west - d_east) * t
        zk = z_e + (z_w - z_e) * t + 0.095
        c = cf.sd_to_world(0.5 * (s0 + s1), dk, zk)
        add_box_uv(bm, uv, c, cf.AXIS_ALONG, cf.AXIS_OUT, cf.UP, (s1 - s0) + 0.14, 0.09, 0.045, mat_idx=3, tile_m=1.0)

    # South wall A07 mural slab (normal = -AXIS_ALONG, looking toward House 4 & driveway)
    # Right vector for outward normal -AXIS_ALONG: viewer facing garage sees WEST (D=32.65) on LEFT, EAST (D=26.70) on RIGHT!
    n_south = -cf.AXIS_ALONG
    r_south = cf.right_for_outward_normal(n_south)  # = -AXIS_OUT (points from west D=32.65 to east D=26.70!)
    mural_w = (d_west - d_east) - 0.08
    mural_h = z_w - 0.06
    mural_c = cf.sd_to_world(s0 - 0.024, 0.5 * (d_east + d_west), 0.04 + 0.5 * mural_h)
    cf.add_solid_panel_slab(bm, uv, mural_c, r_south, n_south, mural_w, mural_h, 0.030, front_mat_idx=1, back_mat_idx=0)

    # North projecting wall slab (S=33.35, D=[26.70, 29.27], normal=+AXIS_ALONG, visible in daytime 094208/F0004)
    n_north = cf.AXIS_ALONG
    r_north = cf.right_for_outward_normal(n_north)  # = +AXIS_OUT (east on LEFT, 4s2 on RIGHT!)
    nw_w = 29.27 - d_east - 0.04
    nw_h = z_e - 0.08
    nw_c = cf.sd_to_world(s1 + 0.020, 0.5 * (d_east + 29.27), 0.04 + 0.5 * nw_h)
    cf.add_solid_panel_slab(bm, uv, nw_c, r_north, n_north, nw_w, nw_h, 0.026, front_mat_idx=2, back_mat_idx=0)

    # West light-grey double garage doors (D=32.65, normal=+AXIS_OUT)
    add_sd_box(bm, uv, s0 + 0.14, s1 - 0.14, d_west, d_west + 0.04, 0.04, z_w - 0.12, mat_idx=4, tile_m=1.5)
    # Door frame & center vertical seam
    add_sd_box(bm, uv, s0 + 0.08, s0 + 0.14, d_west, d_west + 0.06, 0.02, z_w - 0.06, mat_idx=5, tile_m=1.0)
    add_sd_box(bm, uv, s1 - 0.14, s1 - 0.08, d_west, d_west + 0.06, 0.02, z_w - 0.06, mat_idx=5, tile_m=1.0)
    add_sd_box(bm, uv, 0.5 * (s0 + s1) - 0.02, 0.5 * (s0 + s1) + 0.02, d_west + 0.01, d_west + 0.055, 0.04, z_w - 0.12, mat_idx=5, tile_m=1.0)

    # YARD-032: 3 subtle vertical metal sheet seams on east gable of green garage (D=26.70)
    for s_seam in (s0 + 0.80, s0 + 1.60, s0 + 2.40):
        add_sd_box(bm, uv, s_seam - 0.012, s_seam + 0.012, d_east - 0.018, d_east + 0.005, 0.04, z_e - 0.04, mat_idx=5, tile_m=1.0)

    # Yellow-black diagonal hazard corner bumper flush against SW corner (S=30.15, D=32.65, Z=[0.12, 1.08])
    hb_c = cf.sd_to_world(s0 - 0.025, d_west + 0.025, 0.60)
    add_box_uv(bm, uv, hb_c, cf.AXIS_ALONG, cf.AXIS_OUT, cf.UP, 0.13, 0.13, 0.96, mat_idx=6, tile_m=0.45)

    # Cat house under sloped canopy in north corner against 4s2 (Q3=A + YARD-032 per 20261204_094208/F0004)
    # Left: 2-tier green carpeted cat tree; Right: standalone wooden feeding box flush against 4s2 with bowl on top!
    cs0, cs1 = 33.38, 34.26
    cd0, cd1 = 28.05, 29.24
    # Sloped canopy roof (higher against garage S=33.38 Z=1.34 -> slopes down toward north S=34.34 Z=1.08)
    p_cr = [
        cf.sd_to_world(cs0 - 0.02, cd0 - 0.06, 1.28), cf.sd_to_world(cs1 + 0.08, cd0 - 0.06, 1.06),
        cf.sd_to_world(cs1 + 0.08, cd1 + 0.02, 1.06), cf.sd_to_world(cs0 - 0.02, cd1 + 0.02, 1.28),
        cf.sd_to_world(cs0 - 0.02, cd0 - 0.06, 1.34), cf.sd_to_world(cs1 + 0.08, cd0 - 0.06, 1.12),
        cf.sd_to_world(cs1 + 0.08, cd1 + 0.02, 1.12), cf.sd_to_world(cs0 - 0.02, cd1 + 0.02, 1.34),
    ]
    vcr = [bm.verts.new(p) for p in p_cr]
    for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
        f = bm.faces.new([vcr[i] for i in idxs])
        f.material_index = 9
        for lp, uv_p in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv].uv = uv_p
    # Back enclosure panel flush with green garage + thin left support post (leaving feeding box fully unobstructed!)
    add_sd_box(bm, uv, cs0, cs0 + 0.04, cd0, cd1, 0.04, 1.28, mat_idx=7, tile_m=1.0)
    add_sd_box(bm, uv, cs1 - 0.04, cs1, cd0, cd0 + 0.04, 0.04, 1.08, mat_idx=7, tile_m=1.0)
    # 2-tier green carpeted cat tree/beds on left side (D=[28.14, 28.68])
    add_sd_box(bm, uv, cs0 + 0.12, cs0 + 0.68, 28.16, 28.66, 0.04, 0.36, mat_idx=7, tile_m=0.5)
    add_sd_box(bm, uv, cs0 + 0.10, cs0 + 0.70, 28.14, 28.68, 0.36, 0.43, mat_idx=8, tile_m=0.5)
    add_sd_box(bm, uv, cs0 + 0.10, cs0 + 0.70, 28.14, 28.68, 0.78, 0.85, mat_idx=8, tile_m=0.5)
    for sx_p in (cs0 + 0.16, cs0 + 0.64):
        for dx_p in (28.20, 28.62):
            add_cylinder_uv(bm, uv, cf.sd_to_world(sx_p, dx_p, 0.43), cf.sd_to_world(sx_p, dx_p, 0.78), 0.035, 0.035, 8, mat_idx=7)
    # YARD-032: Standalone wooden feeding box clearly separated right of cat tree, flush against 4s2 wall (D=[28.80, 29.24]) + bowl on top!
    add_sd_box(bm, uv, cs0 + 0.12, cs0 + 0.66, 28.80, 29.24, 0.04, 0.43, mat_idx=7, tile_m=0.6)
    add_sd_box(bm, uv, cs0 + 0.10, cs0 + 0.68, 28.78, 29.25, 0.43, 0.46, mat_idx=4, tile_m=0.5)  # flat light lid
    add_cylinder_uv(bm, uv, cf.sd_to_world(cs0 + 0.39, 29.02, 0.46), cf.sd_to_world(cs0 + 0.39, 29.02, 0.51), 0.10, 0.085, 12, mat_idx=4)  # feeding bowl on top

    obj_gar, tris_gar = finalize_bmesh_object(
        "YARD029 :: Green Garage A07 & Cat House",
        bm,
        [mat_olive, mat_a07, mat_north, mat_roof, mat_door, mat_dark, mat_hazard, mat_cat_wood, mat_cat_carpet, mat_cat_roof],
        col,
    )

    # 2. Small Bike Shed left (south) of A06 3rd white garage (Q3=A, per 20261203_202434/F0001)
    # 3rd garage A06 wall is S=[13.37, 18.45], D=[36.83, 37.13]; shed sits S=[11.20, 13.30], D=[37.05, 39.20]
    bm_b = bmesh.new()
    uv_b = bm_b.loops.layers.uv.new("UVMap")
    bs0, bs1, bd0, bd1 = 11.25, 13.30, 37.10, 39.15
    for sx_p in (bs0 + 0.05, bs1 - 0.05):
        for dx_p in (bd0 + 0.05, bd1 - 0.05):
            h_p = 2.15 if dx_p < 38.0 else 1.98
            add_sd_box(bm_b, uv_b, sx_p - 0.03, sx_p + 0.03, dx_p - 0.03, dx_p + 0.03, 0.02, h_p, mat_idx=0, tile_m=1.0)
    # Sloped shed roof + back & south side panel
    add_sloped_prism_sd(bm_b, uv_b, bs0 - 0.08, bs1 + 0.05, bd0 - 0.10, bd1 + 0.10, 2.15, 1.98, 2.21, 2.04, mat_idx=1, tile_m=1.5)
    add_sd_box(bm_b, uv_b, bs0, bs0 + 0.03, bd0 + 0.04, bd1 - 0.04, 0.15, 1.95, mat_idx=1, tile_m=1.5)
    add_sd_box(bm_b, uv_b, bs0 + 0.04, bs1 - 0.04, bd1 - 0.03, bd1, 0.15, 1.95, mat_idx=1, tile_m=1.5)
    # Simple bike rack U-bars inside
    for sr in (11.75, 12.25, 12.75):
        add_sd_box(bm_b, uv_b, sr - 0.02, sr + 0.02, 38.20, 38.80, 0.02, 0.06, mat_idx=0, tile_m=1.0)
        add_sd_box(bm_b, uv_b, sr - 0.02, sr + 0.02, 38.55, 38.60, 0.02, 0.65, mat_idx=0, tile_m=1.0)
    _, tris_shed = finalize_bmesh_object("YARD029 :: Bike Shed near A06", bm_b, [mat_dark, mat_shed_roof], col)

    # 3. FACE 2 (G-SW) 2nd adjacent beige-yellow diamond gate bay with canopy + utility pole with wires
    g_wall = bpy.data.objects.get("Garage connected provisional wall envelope")
    wn = -cf.AXIS_OUT
    wall_p_south = cf.sd_to_world(23.89, 41.28, 0.0)
    wall_p_north = cf.sd_to_world(34.90, 41.97, 0.0)
    if g_wall and g_wall.type == "MESH":
        mw = g_wall.matrix_world
        for p in g_wall.data.polygons:
            n = (mw.to_3x3() @ p.normal).normalized()
            if abs(n.z) > 0.25 or p.area < 10.0:
                continue
            pts = [mw @ g_wall.data.vertices[vi].co for vi in p.vertices]
            fc = sum(pts, Vector()) / len(pts)
            s_c, d_c, _ = cf.world_to_sdz(fc)
            if 24.0 <= s_c <= 35.0 and 40.0 <= d_c <= 43.0 and n.dot(-cf.AXIS_OUT) > 0.6:
                wn = n
                low_pts = sorted([Vector((pt.x, pt.y, 0.0)) for pt in pts if pt.z < 0.5], key=lambda v: cf.world_to_sdz(v)[0])
                if len(low_pts) >= 2:
                    wall_p_south, wall_p_north = low_pts[0], low_pts[-1]
                break
    wall_dir = (wall_p_north - wall_p_south).normalized()

    bm_f2 = bmesh.new()
    uv_f2 = bm_f2.loops.layers.uv.new("UVMap")
    # 2nd yellow diamond panel adjacent right (north) of 1st A-01 panel (which is at t=1.65, w=2.75 -> ends at 3.025)
    y2_center = wall_p_south + wall_dir * 4.55 + wn * 0.048 + cf.UP * 1.18
    cf.add_solid_panel_slab(bm_f2, uv_f2, y2_center, cf.right_for_outward_normal(wn), wn, 2.75, 2.20, 0.045, front_mat_idx=0, back_mat_idx=1)
    # Canopy/visor over the 2nd bay (per 20261203_202434/F0006!) — VIS-004 dedicated roof mat for safe winter swap
    mat_f2_canopy = make_pbr_mat("YARD029 :: Face2 Canopy Roof", (0.12, 0.13, 0.14), roughness=0.52, metallic=0.58)
    can_c = wall_p_south + wall_dir * 4.55 + wn * 0.26 + cf.UP * 2.28
    add_box_uv(bm_f2, uv_f2, can_c, wall_dir, wn, cf.UP, 2.86, 0.46, 0.14, mat_idx=3, tile_m=1.5)
    # Utility pole at right corner of 2nd bay (t=6.30, offset +0.55m toward driveway)
    pole_base = wall_p_south + wall_dir * 6.30 + wn * 0.55
    add_cylinder_uv(bm_f2, uv_f2, pole_base, pole_base + cf.UP * 7.20, 0.10, 0.065, 10, mat_idx=2)
    # Lamp bracket & fixture top
    arm_c = pole_base + cf.UP * 6.95 + wn * 0.45
    add_box_uv(bm_f2, uv_f2, arm_c, wall_dir, wn, cf.UP, 0.07, 0.90, 0.07, mat_idx=1, tile_m=1.0)
    add_box_uv(bm_f2, uv_f2, pole_base + cf.UP * 6.88 + wn * 0.85, wall_dir, wn, cf.UP, 0.24, 0.48, 0.12, mat_idx=2, tile_m=1.0)
    # YARD-032: Connected overhead utility wires (NO mid-air termination! Steel mast bracket on 4s2 roof + west span)
    mast_base = cf.sd_to_world(34.10, 35.95, 3.25)
    mast_top = cf.sd_to_world(34.10, 35.95, 4.35)
    add_cylinder_uv(bm_f2, uv_f2, mast_base, mast_top, 0.04, 0.035, 8, mat_idx=2)
    wire_start = pole_base + cf.UP * 6.60
    # Catenary span 1: pole top -> 4s2 roof mast bracket (4 segments, slight sag)
    for seg in range(4):
        t0, t1 = seg / 4.0, (seg + 1) / 4.0
        p0 = wire_start.lerp(mast_top, t0) - cf.UP * (0.28 * 4.0 * t0 * (1.0 - t0))
        p1 = wire_start.lerp(mast_top, t1) - cf.UP * (0.28 * 4.0 * t1 * (1.0 - t1))
        add_cylinder_uv(bm_f2, uv_f2, p0, p1, 0.014, 0.014, 6, mat_idx=1)
    # Catenary span 2: pole top -> west garage fascia anchor (S=23.2, D=50.5, Z=2.55)
    west_anchor = cf.sd_to_world(23.20, 50.50, 2.55)
    for seg in range(4):
        t0, t1 = seg / 4.0, (seg + 1) / 4.0
        p0 = wire_start.lerp(west_anchor, t0) - cf.UP * (0.35 * 4.0 * t0 * (1.0 - t0))
        p1 = wire_start.lerp(west_anchor, t1) - cf.UP * (0.35 * 4.0 * t1 * (1.0 - t1))
        add_cylinder_uv(bm_f2, uv_f2, p0, p1, 0.014, 0.014, 6, mat_idx=1)

    _, tris_f2 = finalize_bmesh_object("YARD029 :: Face2 Second Bay & Utility Pole", bm_f2, [mat_yellow, mat_dark, mat_pole, mat_f2_canopy], col)

    # 4. Repaint ALL outer northern/NW rear walls of G-N behind playgrounds/sports court to light ochre matching 4s2 (YARD-032 + 202434/F0014)
    gn_painted = 0
    if g_wall and g_wall.type == "MESH":
        mat_gn_ochre = make_pbr_mat("YARD029 :: GN Rear Ochre Wall", (0.58, 0.37, 0.17), roughness=0.82)
        if mat_gn_ochre.name not in [m.name for m in g_wall.data.materials if m]:
            g_wall.data.materials.append(mat_gn_ochre)
        ochre_idx = [m.name for m in g_wall.data.materials].index(mat_gn_ochre.name)
        mw = g_wall.matrix_world
        for p in g_wall.data.polygons:
            n = (mw.to_3x3() @ p.normal).normalized()
            fc = mw @ p.center
            sc, dc, _ = cf.world_to_sdz(fc)
            if abs(n.z) < 0.25 and n.dot(cf.AXIS_ALONG) > 0.48 and (sc > 46.0 or dc > 50.0):
                p.material_index = ochre_idx
                gn_painted += 1
        g_wall.data.update()

    # 5. Verify House4 Birch.009 clearance from new green garage south wall (S=30.15)
    # Keep trunk cleanly ~1.35 m in front of A07 mural wall (S=28.80, D=28.10) per F0006!
    birch9 = bpy.data.objects.get("House4 Birch.009")
    if birch9:
        bs0, bs1, bd0, bd1, _, _ = cf.obj_sdz(birch9)
        cur_s, cur_d = 0.5 * (bs0 + bs1), 0.5 * (bd0 + bd1)
        target_s, target_d = 28.45, 28.20
        birch9.location += cf.AXIS_ALONG * (target_s - cur_s) + cf.AXIS_OUT * (target_d - cur_d)
        bpy.context.view_layer.update()
        print(f"YARD029_BIRCH009_POSITIONED from=({cur_s:.2f},{cur_d:.2f}) to=({target_s:.2f},{target_d:.2f})")

    total_tris = tris_gar + tris_shed + tris_f2
    print(f"YARD029_COMPLETE tris={total_tris} (gar={tris_gar}, shed={tris_shed}, face2={tris_f2}) gn_ochre_faces={gn_painted}")
    assert total_tris <= 15000, f"YARD-029 triangle budget exceeded: {total_tris}"


# ---------------------------------------------------------------------------
# PART 2: YARD-031 — Cantilever South Gate/Box & Clean DogPark (0.80m Alpha Mesh, East Screen, Square Gazebo)
# ---------------------------------------------------------------------------
def build_yard031(scene):
    col = clear_collection(scene, "YARD031 :: Cantilever Gate, DogPark Screen & Square Gazebo")

    # Measure sliding gate axis
    gate_rail = bpy.data.objects.get("Sliding vehicle gate rail")
    assert gate_rail is not None, "Missing Sliding vehicle gate rail"
    gs0, gs1, gd0, gd1, _, _ = cf.obj_sdz(gate_rail)
    s_gate = 0.5 * (gs0 + gs1)  # ~ -11.072
    d_port = gd1 + 0.030        # ~ 9.178
    d_back = d_port + 4.260     # ~ 13.438

    mat_green_corr = make_pbr_mat(
        "YARD010A :: Gate Housing Dark Green", (0.045, 0.145, 0.075), roughness=0.52, metallic=0.38,
        nrm_path=MAPS_DIR / "Yard031_GateBox_Corrugated_Normal.png", bump_scale=0.85,
    )
    mat_frame = bpy.data.materials.get("YARD010A :: Gate Housing Frame") or make_pbr_mat(
        "YARD010A :: Gate Housing Frame", (0.14, 0.16, 0.15), roughness=0.48, metallic=0.55,
    )
    mat_gate_metal = bpy.data.materials.get("YARD010A :: Gate and fence metal") or make_pbr_mat(
        "YARD010A :: Gate and fence metal", (0.34, 0.35, 0.34), roughness=0.48, metallic=0.50,
    )
    mat_signs = make_pbr_mat(
        "YARD031 :: Gate Catch Post Signs", (1.0, 1.0, 1.0), roughness=0.36, metallic=0.08,
        alb_path=MAPS_DIR / "Yard031_GateSigns_Triple.png",
    )
    mat_keypad = make_pbr_mat(
        "YARD031 :: Wicket Backlit Keypad", (1.0, 1.0, 1.0), roughness=0.30, metallic=0.15,
        alb_path=MAPS_DIR / "Yard031_Keypad_Backlit.png",
    )
    mat_dark = bpy.data.materials.get("YARD029 :: Dark Steel Trim") or make_pbr_mat(
        "YARD031 :: Dark Hardware Metal", (0.12, 0.13, 0.14), roughness=0.48, metallic=0.55,
    )

    # 1. Remove road-crossing rail from Entry sliding gate left rail (CANTILEVER gate per 184609/F0004!)
    # Keep ONLY the right catch post at D=[5.01, 5.08] and rear buffer stop inside housing box D=[d_back-0.09, d_back-0.05]
    lrail = bpy.data.objects.get("Entry sliding gate left rail")
    if lrail is not None:
        rail_mats = list(lrail.data.materials) or [mat_frame]
        bm_r = bmesh.new()
        uv_r = bm_r.loops.layers.uv.new("UVMap")
        # Catch post at wicket edge (NO road rail!)
        add_sd_box(bm_r, uv_r, s_gate - 0.05, s_gate + 0.05, 5.01, 5.08, 0.02, 2.16, mat_idx=0, tile_m=1.5)
        # Rear bumper stop inside housing box
        add_sd_box(bm_r, uv_r, s_gate - 0.05, s_gate + 0.05, d_back - 0.09, d_back - 0.05, 0.04, 0.88, mat_idx=0, tile_m=1.0)
        # Cantilever guide roller carriage inside housing box entrance (NOT on road!)
        add_sd_box(bm_r, uv_r, s_gate - 0.07, s_gate + 0.07, d_port + 0.06, d_port + 0.55, 0.02, 0.16, mat_idx=0, tile_m=1.0)
        tris_rail = replace_mesh_data(lrail, bm_r, [rail_mats[0]])
        print(f"YARD031_CANTILEVER_RAIL_CLEANED tris_rail={tris_rail}")

    # 2. Add single diagonal brace parented to Vehicle sliding gate root (top-left at D=9.13, Z=2.03 -> bottom-right D=5.07, Z=0.22)
    gate_root = bpy.data.objects.get("Vehicle sliding gate root")
    old_brace = bpy.data.objects.get("YARD031 :: Sliding Gate Diagonal Brace")
    if old_brace:
        bpy.data.objects.remove(old_brace, do_unlink=True)
    if gate_root is not None:
        p_tl = cf.sd_to_world(s_gate, gd1 - 0.02, 2.02)
        p_br = cf.sd_to_world(s_gate, gd0 + 0.02, 0.22)
        inv_root = gate_root.matrix_world.inverted()
        l_tl, l_br = inv_root @ p_tl, inv_root @ p_br
        dvec = l_br - l_tl
        blen = dvec.length
        u_b = dvec.normalized()
        n_s = (inv_root.to_3x3() @ cf.AXIS_ALONG).normalized()
        w_b = n_s.cross(u_b).normalized()
        # Scale thickness inversely to parent scale (in case root has non-unit scale, usually 1.0)
        sx_scale = gate_root.matrix_world.to_scale()
        thick_n = 0.048 / max(0.001, sx_scale.x)
        thick_w = 0.055 / max(0.001, sx_scale.z)
        bm_db = bmesh.new()
        uv_db = bm_db.loops.layers.uv.new("UVMap")
        add_box_uv(bm_db, uv_db, 0.5 * (l_tl + l_br), u_b, n_s, w_b, blen, thick_n, thick_w, mat_idx=0, tile_m=1.0)
        bmesh.ops.recalc_face_normals(bm_db, faces=bm_db.faces)
        me_db = bpy.data.meshes.new("YARD031 :: Sliding Gate Diagonal Brace")
        bm_db.to_mesh(me_db)
        bm_db.free()
        me_db.materials.append(mat_gate_metal)
        obj_db = bpy.data.objects.new("YARD031 :: Sliding Gate Diagonal Brace", me_db)
        col.objects.link(obj_db)
        obj_db.parent = gate_root
        print(f"YARD031_DIAGONAL_BRACE_ADDED parent={gate_root.name} len={blen:.3f}")

    # 3. Upgrade YARD010A :: Sliding Gate Housing Box with corrugated steel + single-slope roof cap + outer ribs
    hbox = bpy.data.objects.get("YARD010A :: Sliding Gate Housing Box")
    if hbox is not None:
        half_in = 0.095
        wall_t = 0.040
        z_bot = 0.00  # flush to asphalt curb (no gap!)
        z_ceil = 2.135
        bm_hb = bmesh.new()
        uv_hb = bm_hb.loops.layers.uv.new("UVMap")
        # South outer panel & North inner panel (corrugated green)
        add_sd_box(bm_hb, uv_hb, s_gate - half_in - wall_t, s_gate - half_in, d_port, d_back, z_bot, z_ceil, mat_idx=0, tile_m=1.2)
        add_sd_box(bm_hb, uv_hb, s_gate + half_in, s_gate + half_in + wall_t, d_port, d_back, z_bot, z_ceil, mat_idx=0, tile_m=1.2)
        # Rear closed wall
        add_sd_box(bm_hb, uv_hb, s_gate - half_in - wall_t, s_gate + half_in + wall_t, d_back - wall_t, d_back, z_bot, z_ceil, mat_idx=0, tile_m=1.2)
        # Single-slope metal cap roof (higher on north +S side Z=2.24, slopes down to south -S side Z=2.14)
        p_cap = [
            cf.sd_to_world(s_gate - half_in - wall_t - 0.04, d_port - 0.04, z_ceil - 0.01),
            cf.sd_to_world(s_gate + half_in + wall_t + 0.04, d_port - 0.04, z_ceil + 0.05),
            cf.sd_to_world(s_gate + half_in + wall_t + 0.04, d_back + 0.04, z_ceil + 0.05),
            cf.sd_to_world(s_gate - half_in - wall_t - 0.04, d_back + 0.04, z_ceil - 0.01),
            cf.sd_to_world(s_gate - half_in - wall_t - 0.04, d_port - 0.04, z_ceil + 0.03),
            cf.sd_to_world(s_gate + half_in + wall_t + 0.04, d_port - 0.04, z_ceil + 0.09),
            cf.sd_to_world(s_gate + half_in + wall_t + 0.04, d_back + 0.04, z_ceil + 0.09),
            cf.sd_to_world(s_gate - half_in - wall_t - 0.04, d_back + 0.04, z_ceil + 0.03),
        ]
        mat_hbox_cap = make_pbr_mat("YARD031 :: Gate Housing Cap Roof", (0.14, 0.16, 0.15), roughness=0.48, metallic=0.55)
        vc = [bm_hb.verts.new(p) for p in p_cap]
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
            f = bm_hb.faces.new([vc[i] for i in idxs])
            f.material_index = 2
            for lp, uv_p in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                lp[uv_hb].uv = uv_p
        # Front portal guide posts (LEFT OPEN between s_gate - half_in and s_gate + half_in!)
        add_sd_box(bm_hb, uv_hb, s_gate - half_in - wall_t - 0.012, s_gate - half_in, d_port - 0.01, d_port + 0.05, z_bot, z_ceil, mat_idx=1, tile_m=1.0)
        add_sd_box(bm_hb, uv_hb, s_gate + half_in, s_gate + half_in + wall_t + 0.012, d_port - 0.01, d_port + 0.05, z_bot, z_ceil, mat_idx=1, tile_m=1.0)
        # External vertical frame ribs along south face (visible on 184609/F0004)
        for d_rib in (d_port + 1.10, d_port + 2.15, d_port + 3.20):
            add_sd_box(bm_hb, uv_hb, s_gate - half_in - wall_t - 0.025, s_gate - half_in - wall_t, d_rib - 0.02, d_rib + 0.02, z_bot, z_ceil, mat_idx=1, tile_m=1.0)
        tris_hb = replace_mesh_data(hbox, bm_hb, [mat_green_corr, mat_frame, mat_hbox_cap])
        print(f"YARD031_HOUSING_BOX_CORRUGATED tris_hb={tris_hb}")

    # 4. 3 Vertical signs on right catch post + Backlit keypad with hood (PROCESS-085 3D slabs!)
    bm_sg = bmesh.new()
    uv_sg = bm_sg.loops.layers.uv.new("UVMap")
    n_ext = -cf.AXIS_ALONG
    r_ext = cf.right_for_outward_normal(n_ext)
    # 3 vertical signs mounted on right catch post (D=5.04, S=s_gate-0.065, Z=[1.14, 2.00])
    sign_c = cf.sd_to_world(s_gate - 0.065, 5.04, 1.57)
    cf.add_solid_panel_slab(bm_sg, uv_sg, sign_c, r_ext, n_ext, 0.36, 0.86, 0.024, front_mat_idx=0, back_mat_idx=2)
    # Backlit keypad with protective rain hood at wicket post (D=4.74 — clear of triple signs at D=5.04!)
    kp_c = cf.sd_to_world(s_gate - 0.085, 4.74, 1.27)
    cf.add_solid_panel_slab(bm_sg, uv_sg, kp_c, r_ext, n_ext, 0.11, 0.18, 0.032, front_mat_idx=1, back_mat_idx=2)
    # Rain hood over keypad
    add_sd_box(bm_sg, uv_sg, s_gate - 0.14, s_gate - 0.06, 4.67, 4.81, 1.36, 1.39, mat_idx=2, tile_m=0.5)
    add_sd_box(bm_sg, uv_sg, s_gate - 0.14, s_gate - 0.06, 4.67, 4.69, 1.16, 1.38, mat_idx=2, tile_m=0.5)
    add_sd_box(bm_sg, uv_sg, s_gate - 0.14, s_gate - 0.06, 4.79, 4.81, 1.16, 1.38, mat_idx=2, tile_m=0.5)
    _, tris_signs = finalize_bmesh_object("YARD031 :: Gate Catch Post Signs & Keypad", bm_sg, [mat_signs, mat_keypad, mat_dark], col)
    # Archive old coarse keypad proxy if present
    archive_object(scene, bpy.data.objects.get("Wicket keypad proxy"))

    # 5. Dog Park Fence color calibration (muted dusty grey-beige instead of bright pink!)
    mat_fence = bpy.data.materials.get("YARD010A :: DogPark Pink Metal")
    if mat_fence:
        make_pbr_mat("YARD010A :: DogPark Pink Metal", (0.42, 0.36, 0.37), roughness=0.54, metallic=0.32)

    # 6. Replace opaque 1.22m Extended fence wire mesh with THIN 0.80m ALPHA-CUTOUT welded wire mesh (NO stacking!)
    s_south = s_gate      # -11.072
    s_north = 2.870
    d_east = 9.750
    d_west = 44.800
    wick_d0, wick_d1 = 10.08, 11.18

    mat_wire_alpha = make_pbr_mat(
        "YARD010A :: DogPark Wire Mesh", (1.0, 1.0, 1.0), roughness=0.58, metallic=0.40,
        alb_path=MAPS_DIR / "DogPark_WireMesh_RGBA.png", alpha_clip=True,
    )
    wire_obj = bpy.data.objects.get("YARD010A :: Extended fence wire mesh")
    if wire_obj is not None:
        bm_w = bmesh.new()
        uv_w = bm_w.loops.layers.uv.new("UVMap")
        # Thin 8mm alpha-cutout welded mesh strictly flush with pickets (offset 1.2cm), height Z=[0.06, 0.86] (0.80m!)
        z_w0, z_w1 = 0.06, 0.86
        # South inner (D=[d_back, d_west])
        add_sd_box(bm_w, uv_w, s_south + 0.010, s_south + 0.018, d_back + 0.04, d_west - 0.04, z_w0, z_w1, mat_idx=0, tile_m=0.55)
        # East inner (S=[s_south+0.20, s_north-0.04])
        add_sd_box(bm_w, uv_w, s_south + 0.20, s_north - 0.04, d_east + 0.010, d_east + 0.018, z_w0, z_w1, mat_idx=0, tile_m=0.55)
        # North segment A (east corner to wicket) & segment B (wicket to west corner)
        add_sd_box(bm_w, uv_w, s_north - 0.018, s_north - 0.010, d_east + 0.04, wick_d0 - 0.02, z_w0, z_w1, mat_idx=0, tile_m=0.55)
        add_sd_box(bm_w, uv_w, s_north - 0.018, s_north - 0.010, wick_d1 + 0.04, d_west - 0.04, z_w0, z_w1, mat_idx=0, tile_m=0.55)
        # West inner
        add_sd_box(bm_w, uv_w, s_south + 0.04, s_north - 0.04, d_west - 0.018, d_west - 0.010, z_w0, z_w1, mat_idx=0, tile_m=0.55)
        tris_wire = replace_mesh_data(wire_obj, bm_w, [mat_wire_alpha])
        print(f"YARD031_ALPHA_WIRE_MESH_080M tris_wire={tris_wire}")

    # Trim dog-park wicket wire bars above Z=0.86m (both horizontal AND vertical!) so wicket matches 0.80m mesh cleanly
    trimmed_wicket_wires = 0
    clamped_vert_wires = 0
    for o in list(scene.objects):
        if o.type == "MESH" and o.parent and o.parent.name == "Wicket hinge pivot.003":
            if o.name.startswith("Wicket wire horizontal"):
                _, _, _, _, wz0, wz1 = cf.obj_sdz(o)
                if wz0 > 0.87:
                    archive_object(scene, o)
                    trimmed_wicket_wires += 1
            elif o.name.startswith("Wicket wire vertical"):
                mw = o.matrix_world
                mw_inv = mw.inverted()
                changed = False
                for v in o.data.vertices:
                    wp = mw @ v.co
                    if wp.z > 0.865:
                        wp.z = 0.860
                        v.co = mw_inv @ wp
                        changed = True
                if changed:
                    o.data.update()
                    clamped_vert_wires += 1
    print(f"YARD031_WICKET_UPPER_WIRES_TRIMMED horiz={trimmed_wicket_wires} vert_clamped={clamped_vert_wires}")

    # 7. Solid dark-brown east screen inside dog park + NE wicket details (manhole, lock box, cleanup sign)
    mat_brown_screen = make_pbr_mat(
        "YARD031 :: DogPark East Solid Brown Screen", (0.17, 0.085, 0.075), roughness=0.56, metallic=0.30,
        nrm_path=MAPS_DIR / "Yard031_GateBox_Corrugated_Normal.png", bump_scale=0.65,
    )
    mat_manhole = make_pbr_mat("YARD031 :: Cast Iron Manhole", (0.14, 0.14, 0.15), roughness=0.68, metallic=0.55)
    mat_lock_box = make_pbr_mat("YARD031 :: Wicket Lock Box", (0.12, 0.12, 0.13), roughness=0.58, metallic=0.50)
    mat_cleanup = make_pbr_mat(
        "YARD031 :: DogPark Cleanup Sign", (1.0, 1.0, 1.0), roughness=0.38, metallic=0.06,
        alb_path=MAPS_DIR / "Yard031_DogPark_Sign_CleanUp.png",
    )

    bm_dp = bmesh.new()
    uv_dp = bm_dp.loops.layers.uv.new("UVMap")
    # Solid dark-brown sheet inside eastern fence from housing box (s_south + 0.24) almost to NE corner (s_north - 0.16)
    add_sd_box(bm_dp, uv_dp, s_south + 0.24, s_north - 0.16, d_east + 0.032, d_east + 0.056, 0.06, 2.16, mat_idx=0, tile_m=1.2)
    # YARD-032: Round cast-iron manhole raised +22mm above paving with bevelled rim (ZERO Z-fighting!)
    add_cylinder_uv(bm_dp, uv_dp, cf.sd_to_world(3.45, 10.62, 0.042), cf.sd_to_world(3.45, 10.62, 0.076), 0.39, 0.38, 18, mat_idx=1)
    add_cylinder_uv(bm_dp, uv_dp, cf.sd_to_world(3.45, 10.62, 0.076), cf.sd_to_world(3.45, 10.62, 0.086), 0.35, 0.34, 18, mat_idx=1)
    # Black lock housing box on latch post right of NE wicket (S=2.87, D=11.24, Z=[1.06, 1.26]) — VIS-004 dedicated mat!
    add_sd_box(bm_dp, uv_dp, s_north - 0.05, s_north + 0.05, wick_d1 + 0.02, wick_d1 + 0.12, 1.06, 1.26, mat_idx=3, tile_m=0.5)
    # White cleanup sign mounted on north fence right of wicket (facing north +AXIS_ALONG toward approaching pedestrians)
    n_wick = cf.AXIS_ALONG
    r_wick = cf.right_for_outward_normal(n_wick)
    cs_c = cf.sd_to_world(s_north + 0.042, wick_d1 + 0.56, 1.66)
    cf.add_solid_panel_slab(bm_dp, uv_dp, cs_c, r_wick, n_wick, 0.44, 0.34, 0.020, front_mat_idx=2, back_mat_idx=3)

    _, tris_dp_det = finalize_bmesh_object(
        "YARD031 :: DogPark East Screen & NE Wicket Details",
        bm_dp, [mat_brown_screen, mat_manhole, mat_cleanup, mat_lock_box], col,
    )

    # 8. Rebuild Square Wooden Gazebo inside Dog Park (per 20261203_210725/F0006!)
    # First archive old legacy gazebo meshes in box S=[-6.8, -0.5], D=[29.0, 34.5] (keep Gazebo entrance step, ground, lawn, benches!)
    protected_gazebo_keep = {
        "Gazebo entrance step", "District Ground", "District Asphalt", "District Grass", "District Paving",
        "YARD010A :: DogPark Bench Wood", "YARD010A :: DogPark Bench Iron",
    }
    archived_gz = []
    for o in list(scene.objects):
        if o.type != "MESH" or o.hide_viewport or o.name in protected_gazebo_keep:
            continue
        if any(c.name == ARCHIVE_COL_NAME or c.hide_viewport for c in o.users_collection):
            continue
        if any(k in o.name for k in ("Lawn", "lawn", "Paver", "paver", "Fence", "fence", "Birch", "Maple", "Lamp", "StreetLamp", "TrashCan")):
            continue
        os0, os1, od0, od1, oz0, oz1 = cf.obj_sdz(o)
        if os0 >= -7.2 and os1 <= 0.2 and od0 >= 28.8 and od1 <= 34.8 and oz1 > 0.15:
            archive_object(scene, o)
            archived_gz.append(o.name)
    print(f"YARD031_ARCHIVED_LEGACY_GAZEBO count={len(archived_gz)} names={archived_gz[:12]}")

    # Center of square gazebo right behind Gazebo entrance step (step is S=[-3.55,-2.31], D=[28.71,29.14])
    gz_s, gz_d = -2.93, 30.60
    half_g = 1.40  # 2.80 x 2.80 m square
    z_fl0, z_fl1 = 0.04, 0.14
    z_rail = 1.06
    z_eave = 2.24
    z_peak = 3.16

    mat_gz_brown = make_pbr_mat("YARD031 :: Gazebo Dark Brown Timber", (0.14, 0.075, 0.042), roughness=0.76)
    mat_gz_yellow = make_pbr_mat(
        "YARD031 :: Gazebo Yellow Clapboard", (1.0, 1.0, 1.0), roughness=0.72,
        alb_path=MAPS_DIR / "Yard031_Gazebo_YellowClapboard.png",
    )
    mat_gz_roof = make_pbr_mat("YARD031 :: Gazebo Dark Roof Shingles", (0.11, 0.10, 0.10), roughness=0.78, metallic=0.12)
    mat_gz_bench = make_pbr_mat("YARD031 :: Gazebo Interior Bench", (0.32, 0.19, 0.09), roughness=0.74)
    mat_gz_sign = make_pbr_mat(
        "YARD031 :: Gazebo Green Dog Sign", (1.0, 1.0, 1.0), roughness=0.38,
        alb_path=MAPS_DIR / "Yard031_Gazebo_GreenDogSign.png",
    )

    bm_g = bmesh.new()
    uv_g = bm_g.loops.layers.uv.new("UVMap")

    # Floor deck
    add_sd_box(bm_g, uv_g, gz_s - half_g, gz_s + half_g, gz_d - half_g, gz_d + half_g, z_fl0, z_fl1, mat_idx=0, tile_m=1.0)

    # 4 carved corner posts + top perimeter tie beams + 8 diagonal corner braces under eaves
    post_r = 0.068
    post_coords = [
        (gz_s - half_g + post_r, gz_d - half_g + post_r),
        (gz_s + half_g - post_r, gz_d - half_g + post_r),
        (gz_s + half_g - post_r, gz_d + half_g - post_r),
        (gz_s - half_g + post_r, gz_d + half_g - post_r),
    ]
    for ps, pd in post_coords:
        add_sd_box(bm_g, uv_g, ps - post_r, ps + post_r, pd - post_r, pd + post_r, z_fl1, z_eave, mat_idx=0, tile_m=1.0)
        # Decorative carved capital & base collar
        add_sd_box(bm_g, uv_g, ps - post_r - 0.02, ps + post_r + 0.02, pd - post_r - 0.02, pd + post_r + 0.02, z_rail - 0.03, z_rail + 0.05, mat_idx=0, tile_m=0.5)
        add_sd_box(bm_g, uv_g, ps - post_r - 0.02, ps + post_r + 0.02, pd - post_r - 0.02, pd + post_r + 0.02, z_eave - 0.14, z_eave, mat_idx=0, tile_m=0.5)

    # Top frieze beams around all 4 sides
    add_sd_box(bm_g, uv_g, gz_s - half_g, gz_s + half_g, gz_d - half_g, gz_d - half_g + 0.12, z_eave - 0.14, z_eave, mat_idx=0, tile_m=1.0)
    add_sd_box(bm_g, uv_g, gz_s - half_g, gz_s + half_g, gz_d + half_g - 0.12, gz_d + half_g, z_eave - 0.14, z_eave, mat_idx=0, tile_m=1.0)
    add_sd_box(bm_g, uv_g, gz_s - half_g, gz_s - half_g + 0.12, gz_d - half_g, gz_d + half_g, z_eave - 0.14, z_eave, mat_idx=0, tile_m=1.0)
    add_sd_box(bm_g, uv_g, gz_s + half_g - 0.12, gz_s + half_g, gz_d - half_g, gz_d + half_g, z_eave - 0.14, z_eave, mat_idx=0, tile_m=1.0)

    # 8 diagonal corner knee braces under eaves (visible on F0006!)
    def add_knee_brace(p0: Vector, p1: Vector):
        dv = p1 - p0
        u = dv.normalized()
        n = Vector((-u.y, u.x, 0.0))
        if n.length < 1e-4:
            n = Vector((1, 0, 0))
        else:
            n.normalize()
        w = u.cross(n).normalized()
        add_box_uv(bm_g, uv_g, 0.5 * (p0 + p1), u, n, w, dv.length, 0.065, 0.075, mat_idx=0, tile_m=0.5)

    for ps, pd in post_coords:
        dir_s = 1.0 if ps < gz_s else -1.0
        dir_d = 1.0 if pd < gz_d else -1.0
        add_knee_brace(cf.sd_to_world(ps, pd, z_eave - 0.48), cf.sd_to_world(ps + dir_s * 0.44, pd, z_eave - 0.10))
        add_knee_brace(cf.sd_to_world(ps, pd, z_eave - 0.48), cf.sd_to_world(ps, pd + dir_d * 0.44, z_eave - 0.10))

    # Lower parapet walls (Z=[0.18, 1.02]) clad in light-yellow vertical clapboard + dark brown top/bottom rails
    # West (back), South, North full walls + East short entrance wings (1.24 m clear doorway facing Gazebo entrance step!)
    parapet_segs = [
        (gz_s - half_g + 0.12, gz_s + half_g - 0.12, gz_d + half_g - 0.10, gz_d + half_g - 0.03),  # West
        (gz_s - half_g + 0.03, gz_s - half_g + 0.10, gz_d - half_g + 0.12, gz_d + half_g - 0.12),  # South
        (gz_s + half_g - 0.10, gz_s + half_g - 0.03, gz_d - half_g + 0.12, gz_d + half_g - 0.12),  # North
        (gz_s - half_g + 0.12, gz_s - 0.62, gz_d - half_g + 0.03, gz_d - half_g + 0.10),           # East South wing
        (gz_s + 0.62, gz_s + half_g - 0.12, gz_d - half_g + 0.03, gz_d - half_g + 0.10),           # East North wing
    ]
    for ps0, ps1, pd0, pd1 in parapet_segs:
        add_sd_box(bm_g, uv_g, ps0, ps1, pd0, pd1, z_fl1 + 0.04, z_rail - 0.04, mat_idx=1, tile_m=0.85)
        add_sd_box(bm_g, uv_g, ps0 - 0.02, ps1 + 0.02, pd0 - 0.02, pd1 + 0.02, z_rail - 0.04, z_rail + 0.03, mat_idx=0, tile_m=1.0)
        add_sd_box(bm_g, uv_g, ps0 - 0.01, ps1 + 0.01, pd0 - 0.01, pd1 + 0.01, z_fl1, z_fl1 + 0.05, mat_idx=0, tile_m=1.0)

    # Interior wooden bench along West, South, North walls (Z=0.48)
    add_sd_box(bm_g, uv_g, gz_s - half_g + 0.14, gz_s + half_g - 0.14, gz_d + half_g - 0.52, gz_d + half_g - 0.12, 0.44, 0.50, mat_idx=3, tile_m=1.0)
    add_sd_box(bm_g, uv_g, gz_s - half_g + 0.12, gz_s - half_g + 0.52, gz_d - half_g + 0.14, gz_d + half_g - 0.52, 0.44, 0.50, mat_idx=3, tile_m=1.0)
    add_sd_box(bm_g, uv_g, gz_s + half_g - 0.52, gz_s + half_g - 0.12, gz_d - half_g + 0.14, gz_d + half_g - 0.52, 0.44, 0.50, mat_idx=3, tile_m=1.0)

    # 4-slope pyramidal roof with +0.26 m eaves overhang + spire finial (Z=3.16..3.52)
    ro = half_g + 0.26
    v_eaves = [
        bm_g.verts.new(cf.sd_to_world(gz_s - ro, gz_d - ro, z_eave)),
        bm_g.verts.new(cf.sd_to_world(gz_s + ro, gz_d - ro, z_eave)),
        bm_g.verts.new(cf.sd_to_world(gz_s + ro, gz_d + ro, z_eave)),
        bm_g.verts.new(cf.sd_to_world(gz_s - ro, gz_d + ro, z_eave)),
    ]
    v_eaves_bot = [
        bm_g.verts.new(cf.sd_to_world(gz_s - ro, gz_d - ro, z_eave - 0.07)),
        bm_g.verts.new(cf.sd_to_world(gz_s + ro, gz_d - ro, z_eave - 0.07)),
        bm_g.verts.new(cf.sd_to_world(gz_s + ro, gz_d + ro, z_eave - 0.07)),
        bm_g.verts.new(cf.sd_to_world(gz_s - ro, gz_d + ro, z_eave - 0.07)),
    ]
    v_apex = bm_g.verts.new(cf.sd_to_world(gz_s, gz_d, z_peak))
    for i in range(4):
        j = (i + 1) % 4
        ft = bm_g.faces.new([v_eaves[i], v_eaves[j], v_apex])
        ft.material_index = 2
        for lp, uv_p in zip(ft.loops, ((0, 0), (2, 0), (1, 1.8))):
            lp[uv_g].uv = uv_p
        ff = bm_g.faces.new([v_eaves_bot[i], v_eaves_bot[j], v_eaves[j], v_eaves[i]])
        ff.material_index = 0
        for lp, uv_p in zip(ff.loops, ((0, 0), (2, 0), (2, 0.2), (0, 0.2))):
            lp[uv_g].uv = uv_p
    f_ceil = bm_g.faces.new(list(reversed(v_eaves_bot)))
    f_ceil.material_index = 0
    for lp, uv_p in zip(f_ceil.loops, ((0, 0), (2, 0), (2, 2), (0, 2))):
        lp[uv_g].uv = uv_p
    # Roof decorative spire finial
    add_cylinder_uv(bm_g, uv_g, cf.sd_to_world(gz_s, gz_d, z_peak - 0.04), cf.sd_to_world(gz_s, gz_d, z_peak + 0.34), 0.045, 0.012, 8, mat_idx=0)

    # Dark-green person+dog sign on front NE post facing east (-AXIS_OUT)
    n_gz_east = -cf.AXIS_OUT
    r_gz_east = cf.right_for_outward_normal(n_gz_east)
    gsign_c = cf.sd_to_world(gz_s + half_g - post_r, gz_d - half_g - 0.016, 1.56)
    cf.add_solid_panel_slab(bm_g, uv_g, gsign_c, r_gz_east, n_gz_east, 0.24, 0.30, 0.018, front_mat_idx=4, back_mat_idx=0)

    _, tris_gz = finalize_bmesh_object(
        "YARD031 :: DogPark Square Gazebo",
        bm_g, [mat_gz_brown, mat_gz_yellow, mat_gz_roof, mat_gz_bench, mat_gz_sign], col,
    )

    total_31 = tris_signs + tris_dp_det + tris_gz
    print(f"YARD031_COMPLETE tris={total_31} (signs={tris_signs}, dp_det={tris_dp_det}, gazebo={tris_gz})")
    assert total_31 <= 12000, f"YARD-031 triangle budget exceeded: {total_31}"


def main():
    assert BLEND_PATH.is_file(), f"Missing {BLEND_PATH}"
    before_sha = sha256_file(BLEND_PATH)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.data.scenes[SCENE_NAME]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()

    build_yard029(scene)
    build_yard031(scene)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    after_sha = sha256_file(BLEND_PATH)
    print(f"SPRINT14_BLENDER_SAVE_PASS before={before_sha[:16]} after={after_sha[:16]}")


if __name__ == "__main__":
    main()
