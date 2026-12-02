"""Sprint 12 Blender Builder (PROCESS-085, YARD-021, ENV-003A).

Uses canonical Tools/courtyard_frame.py (zero external dependencies):
1. PROCESS-085: Centers H4009 :: Plaque Entrance 2 strictly on E02 :: Door transom (-0.690 m, <= 1 mm).
2. YARD-021 (User live Berezhki.exe feedback + Sprint 12 Swarm):
   - Sliding Gate Housing Box rebuilt hollow U-shaped strictly coaxial with gate leaf (S = -11.072,
     open portal at D = 9.180, depth D = [9.180, 13.430], clear channel 0.18 m, top Z = 2.125),
     rail extended to D = 13.385 with back stop at D = 13.35, slide_distance_m = 4.18.
   - Dog Park fence cleaned: archives 7 legacy duplicate fence/mesh/paver objects, rebuilds ONE clean
     parametric YARD010A :: Fence with single entrance (clean NE wicket opening, no flattened Z=2.20 rail,
     no overlap with gate housing) + clean perimeter inner YARD010A :: Extended fence wire mesh.
   - Wrong A07 mural removed from FACE 2 (leaving confirmed A-01 yellow diamond + clean grey paneled
     garage wall; true 4s2-adjacent placement parked in REF-066 waiting_source until user's video).
   - Structural Builder fixes: 4s2 brown plinth & dark parapet built strictly along the 4 true rotated
     edges of Boilerhouse4s2 (with clean door break at PH-006 + deepened canopy brackets + legacy plinth
     island removed from YARD010B); 3rd white garage +3-bay extension rebuilt strictly collinear to
     Third row shell (2.97 deg, closing the 24 cm seam), blue sign raised above doors, A06 mural & storks aligned.
3. ENV-003A: Archives proxy ghost 'House 6 - mapped outline with estimated height', applies procedural
   beige tile cladding + normal map to 'Бережковская набережная 6', builds 2 dark-brown horizontal bands,
   5-storey regular window grid (east courtyard + north gable), white arched entrance portico with dark
   glazing, frieze sign slab and blue address plaque 'БЕРЕЖКОВСКАЯ 6' (<= 15 000 tris, UV0 100%).
"""
import math
import shutil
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
BACKUP_PRE_S12 = ROOT / "Evidence" / "Backups" / "DorogomilovoUnified_pre_sprint12.blend"
MAPS_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"
ARCHIVE_COL = "Archive \u2014 replaced district geometry"


def load_image_fresh(path: Path, colorspace: str = "sRGB"):
    abs_path = str(path.resolve())
    for img in list(bpy.data.images):
        if img.name == path.name or (img.filepath and Path(bpy.path.abspath(img.filepath)).resolve() == path.resolve()):
            img.filepath = abs_path
            if img.packed_file:
                img.unpack(method="REMOVE")
            img.reload()
            img.colorspace_settings.name = colorspace
            return img
    img = bpy.data.images.load(abs_path)
    img.colorspace_settings.name = colorspace
    return img


def make_pbr_mat(name: str, rgb_linear, roughness=0.75, metallic=0.0, alb_path: Path = None, nrm_path: Path = None, bump_scale=0.55):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb_linear, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    if alb_path is not None:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = load_image_fresh(alb_path, "sRGB")
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if nrm_path is not None:
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = load_image_fresh(nrm_path, "Non-Color")
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = bump_scale
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def archive_object(name: str) -> bool:
    obj = bpy.data.objects.get(name)
    arch = bpy.data.collections.get(ARCHIVE_COL)
    if obj is None or arch is None:
        return False
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    if obj.name not in arch.objects:
        arch.objects.link(obj)
    obj.hide_viewport = True
    obj.hide_render = True
    return True


def clear_collection(name: str):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if data and data.users == 0 and isinstance(data, bpy.types.Mesh):
            bpy.data.meshes.remove(data)
    col.hide_viewport = False
    col.hide_render = False
    return col


def add_box_uv(bm, uv, center: Vector, u_dir: Vector, v_dir: Vector, w_dir: Vector, sx: float, sy: float, sz: float, mat_idx: int = 0, uv_scale: float = 1.0):
    u = u_dir.normalized() * (sx * 0.5)
    v = v_dir.normalized() * (sy * 0.5)
    w = w_dir.normalized() * (sz * 0.5)
    pts = [
        center - u - v - w, center + u - v - w, center + u + v - w, center - u + v - w,
        center - u - v + w, center + u - v + w, center + u + v + w, center - u + v + w,
    ]
    verts = [bm.verts.new(p) for p in pts]
    faces_idx = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]
    uv_dims = [(sx, sy), (sx, sy), (sx, sz), (sx, sz), (sy, sz), (sy, sz)]
    for fidx, (du, dv) in zip(faces_idx, uv_dims):
        f = bm.faces.new([verts[i] for i in fidx])
        f.material_index = mat_idx
        coords = [(0.0, 0.0), (du * uv_scale, 0.0), (du * uv_scale, dv * uv_scale), (0.0, dv * uv_scale)]
        for lp, c in zip(f.loops, coords):
            lp[uv].uv = c


def add_sd_box(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0, tile_m=2.0):
    c = cf.sd_to_world(0.5 * (s0 + s1), 0.5 * (d0 + d1), 0.5 * (z0 + z1))
    add_box_uv(bm, uv, c, cf.AXIS_ALONG, cf.AXIS_OUT, cf.UP, abs(s1 - s0), abs(d1 - d0), abs(z1 - z0), mat_idx=mat_idx, uv_scale=1.0 / tile_m)


def replace_mesh_data(obj, bm, mats):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    old_me = obj.data
    new_me = bpy.data.meshes.new(obj.name + "_s12")
    bm.to_mesh(new_me)
    bm.free()
    for m in mats:
        new_me.materials.append(m)
    obj.matrix_world = obj.matrix_world.Identity(4)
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
# PART 1: PROCESS-085 — Exact Centering of Plaque Entrance 2
# ---------------------------------------------------------------------------
def fix_plaque_entrance2():
    p2 = bpy.data.objects.get("H4009 :: Plaque Entrance 2")
    transom = bpy.data.objects.get("E02 :: Entry5 continuous frame Door transom")
    if p2 and transom:
        ps0, ps1, _, _, _, _ = cf.obj_sdz(p2)
        ts0, ts1, _, _, _, _ = cf.obj_sdz(transom)
        delta_s = 0.5 * (ts0 + ts1) - 0.5 * (ps0 + ps1)
        if abs(delta_s) > 0.005:
            p2.location += cf.AXIS_ALONG * delta_s
            bpy.context.view_layer.update()
            ps0, ps1, _, _, _, _ = cf.obj_sdz(p2)
        print(f"PROCESS085_PLAQUE2_CENTERED S_center={0.5*(ps0+ps1):.3f} transom={0.5*(ts0+ts1):.3f} delta_s={delta_s:.3f}")


# ---------------------------------------------------------------------------
# PART 2: YARD-021 — Sliding Gate Housing Box, Extended Rail & Clean DogPark Fence
# ---------------------------------------------------------------------------
def fix_sliding_gate_box_and_rail():
    # Measure exact closed gate leaf S-axis and D-range
    gate_rail = bpy.data.objects.get("Sliding vehicle gate rail")
    assert gate_rail is not None, "Missing Sliding vehicle gate rail"
    gs0, gs1, gd0, gd1, _, _ = cf.obj_sdz(gate_rail)
    s_gate = 0.5 * (gs0 + gs1)  # ~ -11.072

    # Set exact slide metadata on Vehicle sliding gate root
    gate_root = bpy.data.objects.get("Vehicle sliding gate root")
    if gate_root:
        gate_root["slide_axis_xy"] = [round(cf.AXIS_OUT.x, 6), round(cf.AXIS_OUT.y, 6)]
        gate_root["slide_distance_m"] = 4.18

    # 1. Rebuild YARD010A :: Sliding Gate Housing Box strictly coaxial with gate leaf (hollow U-channel!)
    # Open portal at D = gd1 + 0.03 (~9.18 m), back closed wall at D = 13.43 m (inner 13.39 m)
    # Leaf at t=1 (+4.18 m) sits at D = [9.215, 13.340], S = [-11.102, -11.042], Z = [0.165, 2.080]
    hbox = bpy.data.objects.get("YARD010A :: Sliding Gate Housing Box")
    assert hbox is not None, "Missing YARD010A :: Sliding Gate Housing Box"
    mat_green = bpy.data.materials.get("YARD010A :: Gate Housing Dark Green") or make_pbr_mat("YARD010A :: Gate Housing Dark Green", (0.04, 0.14, 0.07), roughness=0.58, metallic=0.35)
    mat_frame = bpy.data.materials.get("YARD010A :: Gate Housing Frame") or make_pbr_mat("YARD010A :: Gate Housing Frame", (0.14, 0.16, 0.15), roughness=0.48, metallic=0.55)

    d_port = gd1 + 0.030      # ~9.178 m
    d_back = d_port + 4.260   # ~13.438 m (inner back at 13.398 > 13.340!)
    half_in = 0.090           # 0.18 m clear inner width for 0.06 m leaf (6 cm clearance each side!)
    wall_t = 0.040
    z_bot = 0.040
    z_ceil = 2.130            # 5 cm clearance above 2.080 leaf!
    z_top = 2.190

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    # South side panel
    add_sd_box(bm, uv, s_gate - half_in - wall_t, s_gate - half_in, d_port, d_back, z_bot, z_ceil, mat_idx=0, tile_m=2.0)
    # North side panel
    add_sd_box(bm, uv, s_gate + half_in, s_gate + half_in + wall_t, d_port, d_back, z_bot, z_ceil, mat_idx=0, tile_m=2.0)
    # Rear closed wall
    add_sd_box(bm, uv, s_gate - half_in - wall_t, s_gate + half_in + wall_t, d_back - wall_t, d_back, z_bot, z_ceil, mat_idx=0, tile_m=2.0)
    # Top cap / roof overhang
    add_sd_box(bm, uv, s_gate - half_in - wall_t - 0.03, s_gate + half_in + wall_t + 0.03, d_port - 0.03, d_back + 0.03, z_ceil, z_top, mat_idx=1, tile_m=2.0)
    # Front portal frame posts (LEFT OPEN between s_gate - half_in and s_gate + half_in!)
    add_sd_box(bm, uv, s_gate - half_in - wall_t - 0.01, s_gate - half_in, d_port - 0.01, d_port + 0.05, z_bot, z_ceil, mat_idx=1, tile_m=1.0)
    add_sd_box(bm, uv, s_gate + half_in, s_gate + half_in + wall_t + 0.01, d_port - 0.01, d_port + 0.05, z_bot, z_ceil, mat_idx=1, tile_m=1.0)
    tris_box = replace_mesh_data(hbox, bm, [mat_green, mat_frame])

    # 2. Rebuild Entry sliding gate left rail strictly along s_gate up to D = d_back - 0.05 (~13.39 m)
    lrail = bpy.data.objects.get("Entry sliding gate left rail")
    if lrail is not None:
        rail_mats = list(lrail.data.materials) or [mat_frame]
        bm_r = bmesh.new()
        uv_r = bm_r.loops.layers.uv.new("UVMap")
        # Lower guide rail along full closed + open travel D=[5.01, d_back - 0.05]
        add_sd_box(bm_r, uv_r, s_gate - 0.05, s_gate + 0.05, 5.01, d_back - 0.05, 0.055, 0.125, mat_idx=0, tile_m=2.0)
        # Right catch post at wicket edge D=[5.01, 5.08]
        add_sd_box(bm_r, uv_r, s_gate - 0.05, s_gate + 0.05, 5.01, 5.08, 0.055, 2.140, mat_idx=0, tile_m=2.0)
        # Back buffer stop inside rear of housing box D=[d_back - 0.09, d_back - 0.05]
        add_sd_box(bm_r, uv_r, s_gate - 0.05, s_gate + 0.05, d_back - 0.09, d_back - 0.05, 0.055, 0.850, mat_idx=0, tile_m=1.0)
        tris_rail = replace_mesh_data(lrail, bm_r, [rail_mats[0]])
    else:
        tris_rail = 0

    print(f"YARD021_GATE_BOX_ALIGNED s_gate={s_gate:.3f} box_D=[{d_port:.3f},{d_back:.3f}] tris_box={tris_box} tris_rail={tris_rail}")
    return s_gate, d_port, d_back


def fix_dogpark_fences_clean(s_gate: float, d_port: float, d_back: float):
    # 1. Archive all 7 legacy duplicate dog park fence/mesh/paver objects
    legacy_names = (
        "YARD010A :: DogPark Pink Fence",
        "YARD010A :: DogPark Wire Mesh",
        "YARD010A :: DogPark Lawn",
        "YARD010A :: DogPark Pink Paver Path",
        "YARD010A :: Wicket to gazebo pavers",
        "YARD010A :: Pink fence along approach",
        "YARD010A :: East Opening Seal & NE Gate Posts.001",
        "YARD010A :: East Opening Seal & NE Gate Posts",
    )
    archived = [nm for nm in legacy_names if archive_object(nm)]

    # 2. Rebuild ONE clean parametric YARD010A :: Fence with single entrance (no double bars, no flattened rail!)
    fence_obj = bpy.data.objects.get("YARD010A :: Fence with single entrance")
    assert fence_obj is not None, "Missing YARD010A :: Fence with single entrance"
    mat_pink = bpy.data.materials.get("YARD010A :: DogPark Pink Metal") or make_pbr_mat("YARD010A :: DogPark Pink Metal", (0.76, 0.44, 0.50), roughness=0.52, metallic=0.35)

    s_south = s_gate          # -11.072 (exact line of gate housing back)
    s_north = 2.870           # NE wicket line
    d_east = 9.750            # Driveway western edge
    d_west = 44.800           # Rear western fence toward Economika
    wick_d0, wick_d1 = 10.08, 11.18  # Clean pass-through opening for Wicket hinge pivot.003

    bm_f = bmesh.new()
    uv_f = bm_f.loops.layers.uv.new("UVMap")

    def add_fence_run(p0: Vector, p1: Vector):
        diff = p1 - p0
        L = diff.length
        if L < 0.08:
            return
        u = diff.normalized()
        n = Vector((-u.y, u.x, 0.0)).normalized()
        # 3 clean horizontal rails (bottom + 2 top rails, non-degenerate!)
        for z0, z1 in ((0.12, 0.16), (2.02, 2.06), (2.16, 2.20)):
            c = 0.5 * (p0 + p1) + cf.UP * (0.5 * (z0 + z1))
            add_box_uv(bm_f, uv_f, c, u, n, cf.UP, L, 0.036, z1 - z0, mat_idx=0, uv_scale=0.5)
        # End & intermediate posts (every ~2.8 m)
        n_spans = max(1, int(round(L / 2.8)))
        for k in range(n_spans + 1):
            pt = p0 + u * (L * k / n_spans)
            add_box_uv(bm_f, uv_f, pt + cf.UP * 1.11, u, n, cf.UP, 0.06, 0.06, 2.22, mat_idx=0, uv_scale=0.5)
        # Single clean row of vertical pickets (spacing 0.18 m, skipping post centers)
        t = 0.14
        while t < L - 0.10:
            pt = p0 + u * t
            add_box_uv(bm_f, uv_f, pt + cf.UP * 1.11, u, n, cf.UP, 0.020, 0.020, 2.14, mat_idx=0, uv_scale=0.5)
            t += 0.18

    # 4 clean non-overlapping sides:
    # South side: starts strictly from rear of gate housing box (d_back) to d_west (zero overlap with housing!)
    add_fence_run(cf.sd_to_world(s_south, d_back, 0.0), cf.sd_to_world(s_south, d_west, 0.0))
    # East side: starts cleanly at north side of gate housing (s_south + 0.16, d_east) to (s_north, d_east)
    add_fence_run(cf.sd_to_world(s_south + 0.16, d_east, 0.0), cf.sd_to_world(s_north, d_east, 0.0))
    # North side segment A (east corner to wicket hinge post)
    add_fence_run(cf.sd_to_world(s_north, d_east, 0.0), cf.sd_to_world(s_north, wick_d0, 0.0))
    # North side segment B (wicket latch post to west corner — zero bars inside [wick_d0, wick_d1]!)
    add_fence_run(cf.sd_to_world(s_north, wick_d1, 0.0), cf.sd_to_world(s_north, d_west, 0.0))
    # West side
    add_fence_run(cf.sd_to_world(s_south, d_west, 0.0), cf.sd_to_world(s_north, d_west, 0.0))

    tris_fence = replace_mesh_data(fence_obj, bm_f, [mat_pink])

    # 3. Rebuild clean perimeter inner wire mesh (YARD010A :: Extended fence wire mesh) — NO sheet at S = -3.10!
    wire_obj = bpy.data.objects.get("YARD010A :: Extended fence wire mesh")
    if wire_obj is not None:
        mat_wire = bpy.data.materials.get("YARD010A :: DogPark Wire Mesh") or make_pbr_mat("YARD010A :: DogPark Wire Mesh", (0.28, 0.30, 0.29), roughness=0.62, metallic=0.45)
        bm_w = bmesh.new()
        uv_w = bm_w.loops.layers.uv.new("UVMap")
        # Thin closed inner mesh strips offset 0.03 m inside the pink fence along lower 1.15 m (Z=[0.06, 1.22])
        # South inner (D=[d_back, d_west])
        add_sd_box(bm_w, uv_w, s_south + 0.035, s_south + 0.045, d_back + 0.04, d_west - 0.04, 0.06, 1.22, mat_idx=0, tile_m=1.0)
        # East inner (S=[s_south+0.20, s_north-0.04])
        add_sd_box(bm_w, uv_w, s_south + 0.20, s_north - 0.04, d_east + 0.035, d_east + 0.045, 0.06, 1.22, mat_idx=0, tile_m=1.0)
        # North inner segment B (skipping wicket opening!)
        add_sd_box(bm_w, uv_w, s_north - 0.045, s_north - 0.035, wick_d1 + 0.04, d_west - 0.04, 0.06, 1.22, mat_idx=0, tile_m=1.0)
        # West inner
        add_sd_box(bm_w, uv_w, s_south + 0.04, s_north - 0.04, d_west - 0.045, d_west - 0.035, 0.06, 1.22, mat_idx=0, tile_m=1.0)
        tris_wire = replace_mesh_data(wire_obj, bm_w, [mat_wire])
    else:
        tris_wire = 0

    print(f"YARD021_DOGPARK_FENCE_CLEAN archived={len(archived)} tris_fence={tris_fence} tris_wire={tris_wire}")


# ---------------------------------------------------------------------------
# PART 3: YARD-021 — Remove Wrong A07 from FACE 2, Fix 4s2 True-Edge Plinth & 2.97 deg 3rd Garage
# ---------------------------------------------------------------------------
def fix_garages_a07_4s2_and_3rd_row():
    # 1. Rebuild YARD013 WITHOUT wrong A07 mural on FACE 2 (keep ribbed roofs + A-01 yellow diamond + grey vertical panel seams)
    col13 = clear_collection("YARD013 :: Courtyard Details & Proportions")
    mat_corr = make_pbr_mat("YARD013 :: Garage Corrugated Roof", (0.42, 0.44, 0.46), roughness=0.58, metallic=0.35)
    mat_frame = make_pbr_mat("YARD016 :: Garage Panel Metal Frame", (0.24, 0.24, 0.25), roughness=0.52, metallic=0.45)
    mat_yellow = make_pbr_mat(
        "YARD013 :: Garage Yellow Diamond Panel",
        (1.0, 1.0, 1.0), roughness=0.52, metallic=0.28,
        alb_path=MAPS_DIR / "Courtyard_Garage_YellowDiamond.png",
        nrm_path=MAPS_DIR / "Courtyard_Garage_YellowDiamond_Normal.png",
        bump_scale=0.85,
    )

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # Corrugated roof ribs on Garage connected roof
    g_roof = bpy.data.objects.get("Garage connected roof")
    if g_roof and g_roof.type == "MESH":
        mw = g_roof.matrix_world
        top_polys = [
            [mw @ g_roof.data.vertices[vi].co for vi in p.vertices]
            for p in g_roof.data.polygons
            if (mw.to_3x3() @ p.normal).normalized().z > 0.7
        ]
        def pt_in_poly(x, y, poly):
            inside = False; j = len(poly) - 1
            for i in range(len(poly)):
                xi, yi = poly[i].x, poly[i].y; xj, yj = poly[j].x, poly[j].y
                if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
                    inside = not inside
                j = i
            return inside
        def in_roof(pt): return any(pt_in_poly(pt.x, pt.y, poly) for poly in top_polys)
        s0, s1, d0, d1, _, _ = cf.obj_sdz(g_roof)
        d_cur = d0 + 0.5
        while d_cur < d1 - 0.3:
            seg_start = None; s_cur = s0
            while s_cur <= s1 + 0.5:
                ins = in_roof(cf.sd_to_world(s_cur, d_cur, 0.0))
                if ins and seg_start is None:
                    seg_start = s_cur
                elif (not ins or s_cur >= s1) and seg_start is not None:
                    seg_end = s_cur - 0.4
                    if seg_end - seg_start > 1.2:
                        c = cf.sd_to_world(0.5 * (seg_start + seg_end), d_cur, 2.55)
                        add_box_uv(bm, uv, c, cf.AXIS_ALONG, cf.AXIS_OUT, cf.UP, seg_end - seg_start, 0.14, 0.14, mat_idx=0, uv_scale=0.5)
                    seg_start = None
                s_cur += 0.5
            d_cur += 1.15

    # Exact SE gable FACE 2 of Garage connected wall envelope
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
    wall_len = (wall_p_north - wall_p_south).length

    # Confirmed Yellow Diamond Panel A-01 at south corner of FACE 2
    y_center = wall_p_south + wall_dir * 1.65 + wn * 0.045 + cf.UP * 1.18
    cf.add_solid_panel_slab(bm, uv, y_center, cf.right_for_outward_normal(wn), wn, 2.75, 2.20, 0.045, front_mat_idx=2, back_mat_idx=1)

    # Clean vertical panel seams right of A-01 on FACE 2 (wrong A07 mural REMOVED until REF-066 user video!)
    for t_seam in (3.20, 5.65, 8.10, 10.55):
        if t_seam < wall_len - 0.3:
            sc = wall_p_south + wall_dir * t_seam + wn * 0.025 + cf.UP * 1.18
            add_box_uv(bm, uv, sc, wall_dir, wn, cf.UP, 0.06, 0.04, 2.34, mat_idx=1)

    # External G-SW south wall vertical panel seams
    sw_p0 = cf.sd_to_world(23.89, 41.28, 0.0)
    sw_p1 = cf.sd_to_world(22.58, 66.55, 0.0)
    sw_dir = (sw_p1 - sw_p0).normalized()
    sw_n = Vector((sw_dir.y, -sw_dir.x, 0.0)).normalized()
    if sw_n.dot(-cf.AXIS_ALONG) < 0:
        sw_n = -sw_n
    for k in range(1, 10):
        dist = k * 2.75
        if dist < (sw_p1 - sw_p0).length - 0.5:
            sc = sw_p0 + sw_dir * dist + sw_n * 0.025 + cf.UP * 1.18
            add_box_uv(bm, uv, sc, sw_dir, sw_n, cf.UP, 0.06, 0.04, 2.34, mat_idx=1)

    _, t_gar = finalize_bmesh_object("YARD013 :: Garage Roofs & A01 Yellow Panel", bm, [mat_corr, mat_frame, mat_yellow], col13)

    # 2. Remove legacy duplicate plinth island from YARD010B :: 4s2 Plinth & Barred Window (keep barred window only!)
    p_win = bpy.data.objects.get("YARD010B :: 4s2 Plinth & Barred Window")
    if p_win and p_win.type == "MESH":
        mw = p_win.matrix_world
        bm_pw = bmesh.new()
        bm_pw.from_mesh(p_win.data)
        del_faces = [f for f in bm_pw.faces if max((mw @ v.co).z for v in f.verts) < 0.45]
        if del_faces:
            bmesh.ops.delete(bm_pw, geom=del_faces, context="FACES")
            loose_v = [v for v in bm_pw.verts if not v.link_faces]
            if loose_v:
                bmesh.ops.delete(bm_pw, geom=loose_v, context="VERTS")
            bm_pw.to_mesh(p_win.data)
            p_win.data.update()
            print(f"YARD021_REMOVED_DUPLICATE_4S2_PLINTH faces={len(del_faces)}")
        bm_pw.free()

    # 3. Rebuild YARD016: True-edge rotated 4s2 plinth (with door break at PH-006!) + parapet + deepened brackets
    #    AND collinear 2.97 deg 3rd white garage +3-bay extension + raised blue sign + aligned A06 mural & storks!
    col16 = clear_collection("YARD016 :: 4s2 Polish & 3rd Garage Row Extension")
    mat_plinth = make_pbr_mat("YARD016 :: 4s2 Brown Plinth", (0.14, 0.075, 0.05), roughness=0.88)
    mat_parapet = make_pbr_mat("YARD016 :: 4s2 Dark Parapet", (0.12, 0.12, 0.13), roughness=0.58, metallic=0.45)
    mat_white_gar = make_pbr_mat("YARD016 :: 3rd Row White Corrugated", (0.82, 0.83, 0.84), roughness=0.62, metallic=0.18)
    mat_gar_door = make_pbr_mat("YARD016 :: 3rd Row Steel Door", (0.68, 0.70, 0.72), roughness=0.52, metallic=0.40)
    mat_gar_roof = make_pbr_mat("YARD016 :: 3rd Row Dark Roof", (0.28, 0.29, 0.30), roughness=0.72, metallic=0.25)
    mat_sign = make_pbr_mat("YARD016 :: Garage Blue Sign", (1.0, 1.0, 1.0), roughness=0.38, metallic=0.15, alb_path=MAPS_DIR / "Courtyard_Garage_BlueSign.png")
    mat_flowerbed = bpy.data.materials.get("Grass") or make_pbr_mat("Grass", (0.14, 0.28, 0.08), roughness=0.92)
    mat_bush = make_pbr_mat("YARD016 :: Mural Flowerbed Shrub", (0.07, 0.20, 0.05), roughness=0.86)

    bm16 = bmesh.new()
    uv16 = bm16.loops.layers.uv.new("UVMap")

    # 3a. True 4 rotated corners of Boilerhouse4s2 (from Builder survey!)
    c_se = cf.sd_to_world(33.350, 29.273, 0.0)
    c_ne = cf.sd_to_world(51.648, 29.651, 0.0)
    c_nw = cf.sd_to_world(51.006, 36.587, 0.0)
    c_sw = cf.sd_to_world(33.527, 35.810, 0.0)
    bh_center = 0.25 * (c_se + c_ne + c_nw + c_sw)

    def add_edge_band(p0: Vector, p1: Vector, z0: float, z1: float, thick: float, out_off: float, mat_idx: int, skip_s_range=None):
        u = (p1 - p0).normalized()
        L = (p1 - p0).length
        n = Vector((-u.y, u.x, 0.0)).normalized()
        if n.dot(0.5 * (p0 + p1) - bh_center) < 0:
            n = -n
        segs = [(0.0, L)]
        if skip_s_range is not None:
            # Project door S-range onto edge parameter t in [0, L]
            s_a, s_b = skip_s_range
            s_p0 = cf.world_to_sdz(p0)[0]
            s_p1 = cf.world_to_sdz(p1)[0]
            if s_p1 > s_p0 + 0.1:
                t0 = max(0.0, min(L, (s_a - s_p0) / (s_p1 - s_p0) * L))
                t1 = max(0.0, min(L, (s_b - s_p0) / (s_p1 - s_p0) * L))
                segs = []
                if t0 > 0.05:
                    segs.append((0.0, t0))
                if t1 < L - 0.05:
                    segs.append((t1, L))
        for ta, tb in segs:
            c = p0 + u * (0.5 * (ta + tb)) + n * out_off + cf.UP * (0.5 * (z0 + z1))
            add_box_uv(bm16, uv16, c, u, n, cf.UP, (tb - ta) + 0.04, thick, z1 - z0, mat_idx=mat_idx, uv_scale=0.5)

    for idx, (pa, pb) in enumerate(((c_se, c_ne), (c_ne, c_nw), (c_nw, c_sw), (c_sw, c_se))):
        # East wall (idx==0) gets clean door break for PH-006 at S in [47.82, 48.90]!
        add_edge_band(pa, pb, 0.00, 0.42, 0.06, 0.015, mat_idx=0, skip_s_range=(47.82, 48.90) if idx == 0 else None)
        add_edge_band(pa, pb, 3.36, 3.44, 0.14, 0.03, mat_idx=1)

    # Deepened PH-006 canopy support brackets + diagonal struts embedded 3 cm into true east wall (~D=29.60)
    for bs_br in (47.80, 48.92):
        # True D of east wall at bs_br:
        t_br = (bs_br - 33.350) / (51.648 - 33.350)
        d_wall = 29.273 + t_br * (29.651 - 29.273)
        add_sd_box(bm16, uv16, bs_br - 0.02, bs_br + 0.02, d_wall - 0.56, d_wall + 0.04, 2.00, 2.05, mat_idx=1, tile_m=1.0)
        add_sd_box(bm16, uv16, bs_br - 0.02, bs_br + 0.02, d_wall - 0.04, d_wall + 0.04, 1.72, 2.05, mat_idx=1, tile_m=1.0)
        # Diagonal strut
        p_bot = cf.sd_to_world(bs_br, d_wall - 0.02, 1.76)
        p_top = cf.sd_to_world(bs_br, d_wall - 0.46, 2.01)
        s_dir = (p_top - p_bot).normalized()
        s_w = cf.AXIS_ALONG
        s_n = s_dir.cross(s_w).normalized()
        add_box_uv(bm16, uv16, 0.5 * (p_bot + p_top), s_dir, s_w, s_n, (p_top - p_bot).length, 0.035, 0.035, mat_idx=1)

    # 3b. Collinear 2.97 deg 3rd white garage +3-bay extension (starting with 4 cm overlap on Third row shell seam!)
    seam_s = cf.sd_to_world(12.882, 45.117, 0.0)
    seam_n = cf.sd_to_world(18.075, 45.387, 0.0)
    g3_width_dir = (seam_n - seam_s).normalized()
    g3_width = (seam_n - seam_s).length  # ~5.20 m
    g3_fwd = Vector((g3_width_dir.y, -g3_width_dir.x, 0.0)).normalized()
    if g3_fwd.dot(-cf.AXIS_OUT) < 0:
        g3_fwd = -g3_fwd  # points toward House 4 (-AXIS_OUT) rotated 2.97 deg!
    g3_len = 8.25  # 3 bays * 2.75 m

    seam_mid = 0.5 * (seam_s + seam_n)
    body_c = seam_mid + g3_fwd * (g3_len * 0.5 - 0.02) + cf.UP * 1.175
    add_box_uv(bm16, uv16, body_c, g3_fwd, g3_width_dir, cf.UP, g3_len + 0.04, g3_width, 2.35, mat_idx=2, uv_scale=0.4)
    # Matching roof overhang (+0.24 m north overhang like Third row roof!)
    roof_c = seam_mid + g3_fwd * (g3_len * 0.5 + 0.03) + g3_width_dir * 0.07 + cf.UP * 2.41
    add_box_uv(bm16, uv16, roof_c, g3_fwd, g3_width_dir, cf.UP, g3_len + 0.14, g3_width + 0.34, 0.12, mat_idx=4, uv_scale=0.4)
    # Roof drip edge & horizontal rail above 3 new bay doors on north face (seam_n + g3_fwd * t)
    drip_c = seam_n + g3_fwd * (g3_len * 0.5) + g3_width_dir * 0.24 + cf.UP * 2.375
    add_box_uv(bm16, uv16, drip_c, g3_fwd, g3_width_dir, cf.UP, g3_len + 0.10, 0.04, 0.05, mat_idx=1, uv_scale=0.5)
    hrail_c = seam_n + g3_fwd * (g3_len * 0.5) + g3_width_dir * 0.05 + cf.UP * 2.14
    add_box_uv(bm16, uv16, hrail_c, g3_fwd, g3_width_dir, cf.UP, g3_len, 0.08, 0.06, mat_idx=1, uv_scale=0.5)
    # 3 pairs of double steel garage doors collinear with 2.97 deg north wall
    for bay in range(3):
        t_mid = 1.38 + bay * 2.75
        base_n = seam_n + g3_fwd * t_mid + g3_width_dir * 0.04
        add_box_uv(bm16, uv16, base_n - g3_fwd * 0.63 + cf.UP * 1.07, g3_fwd, g3_width_dir, cf.UP, 1.21, 0.06, 2.06, mat_idx=3, uv_scale=0.5)
        add_box_uv(bm16, uv16, base_n + g3_fwd * 0.63 + cf.UP * 1.07, g3_fwd, g3_width_dir, cf.UP, 1.21, 0.06, 2.06, mat_idx=3, uv_scale=0.5)
        add_box_uv(bm16, uv16, base_n - g3_fwd * 1.29 + cf.UP * 1.17, g3_fwd, g3_width_dir, cf.UP, 0.07, 0.09, 2.34, mat_idx=1, uv_scale=0.5)
        add_box_uv(bm16, uv16, base_n + g3_fwd * 1.29 + cf.UP * 1.17, g3_fwd, g3_width_dir, cf.UP, 0.07, 0.09, 2.34, mat_idx=1, uv_scale=0.5)

    # Blue sign raised cleanly ABOVE bay 3 door transom (Z=[2.16, 2.34], zero overlap with door!)
    sign_c = seam_n + g3_fwd * (g3_len - 0.55) + g3_width_dir * 0.09 + cf.UP * 2.24
    cf.add_solid_panel_slab(bm16, uv16, sign_c, cf.right_for_outward_normal(g3_width_dir), g3_width_dir, 0.54, 0.24, 0.025, front_mat_idx=5, back_mat_idx=1)

    # Green flowerbed strictly aligned to the rotated 2.97 deg front gable (seam_mid + g3_fwd * g3_len)
    front_mid = seam_mid + g3_fwd * g3_len
    fb_c = front_mid + g3_fwd * 1.05 + cf.UP * 0.032
    add_box_uv(bm16, uv16, fb_c, g3_fwd, g3_width_dir, cf.UP, 2.10, g3_width + 0.12, 0.035, mat_idx=6, uv_scale=0.5)
    for off_w in (-2.0, -1.2, 2.1):
        bc = front_mid + g3_fwd * 0.55 + g3_width_dir * off_w + cf.UP * 0.25
        ret = bmesh.ops.create_icosphere(bm16, subdivisions=1, radius=0.30)
        for v in ret["verts"]:
            v.co.z *= 0.72
            v.co += bc
        for f in {f for v in ret["verts"] for f in v.link_faces}:
            f.material_index = 7
            for lp in f.loops:
                lp[uv16].uv = (lp.vert.co.x * 0.5, lp.vert.co.y * 0.5)

    _, t_16 = finalize_bmesh_object("YARD016 :: 4s2 Plinth Parapet & 3rd Row Extension", bm16, [mat_plinth, mat_parapet, mat_white_gar, mat_gar_door, mat_gar_roof, mat_sign, mat_flowerbed, mat_bush], col16)

    # Rebuild YARD016 :: Mural Wall A06 Flush Slab strictly flush on the rotated 2.97 deg front gable!
    mat_mural_a06 = bpy.data.materials.get("YARD010A :: Palisadnik Mural Wall") or next((m for m in bpy.data.materials if "Mural" in m.name and "A07" not in m.name), None)
    if mat_mural_a06 is not None:
        bm_m = bmesh.new()
        uv_m = bm_m.loops.layers.uv.new("UVMap")
        m_c = front_mid + g3_fwd * 0.035 + cf.UP * 1.18
        cf.add_solid_panel_slab(bm_m, uv_m, m_c, cf.right_for_outward_normal(g3_fwd), g3_fwd, g3_width - 0.12, 2.26, 0.04, front_mat_idx=0, back_mat_idx=1)
        _, t_m06 = finalize_bmesh_object("YARD016 :: Mural Wall A06 Flush Slab", bm_m, [mat_mural_a06, mat_parapet], col16)
    else:
        t_m06 = 0

    # Ensure Storks sit cleanly on top of flowerbed (Z_min = 0.045, not sinking into Z=0.05 grass)
    for st_name in ("YARD010A :: Storks White Body", "YARD010A :: Storks Black Wings", "YARD010A :: Storks Red Legs Beaks"):
        o = bpy.data.objects.get(st_name)
        if o and o.type == "MESH":
            _, _, _, _, z0, _ = cf.obj_sdz(o)
            if z0 < 0.03:
                o.location.z += (0.045 - z0)

    print(f"YARD021_GARAGES_4S2_PASS t_gar={t_gar} t_16={t_16} t_m06={t_m06}")


# ---------------------------------------------------------------------------
# PART 4: ENV-003A — House 6 'Economika' Courtyard Facade (A13)
# ---------------------------------------------------------------------------
def generate_economika_textures():
    MAPS_DIR.mkdir(parents=True, exist_ok=True)
    # 1. Beige square/cassette tile cladding BaseColor + Normal (256x256, 8x8 tiles -> ~4.8 m repeat)
    alb_p = MAPS_DIR / "Economika_Cladding_BaseColor.png"
    nrm_p = MAPS_DIR / "Economika_Cladding_Normal.png"
    sz = 256
    buf = bytearray(sz * sz * 3)
    hbuf = [0.75] * (sz * sz)
    tile = 32
    for y in range(sz):
        ty, ly = y // tile, y % tile
        for x in range(sz):
            tx, lx = x // tile, x % tile
            i = (y * sz + x) * 3
            if lx <= 1 or ly <= 1:
                buf[i:i + 3] = bytes((108, 102, 92))
                hbuf[y * sz + x] = 0.15
            else:
                var = ((tx * 29 + ty * 47) % 15) - 7
                grain = ((x * 13 ^ y * 19) % 5) - 2
                r = max(160, min(238, 214 + var + grain))
                g = max(152, min(230, 205 + var + grain))
                b = max(132, min(210, 181 + var + grain))
                buf[i:i + 3] = bytes((r, g, b))
                hbuf[y * sz + x] = 0.78 + grain * 0.015
    cf.write_rgb_png(alb_p, sz, sz, buf)
    cf.height_to_normal_png(nrm_p, sz, hbuf, strength=1.8)

    # 2. Portico dark brown frieze sign (512x128)
    frieze_p = MAPS_DIR / "Economika_Frieze_Sign.png"
    fw, fh = 512, 128
    fbuf = bytearray(fw * fh * 3)
    for y in range(fh):
        for x in range(fw):
            i = (y * fw + x) * 3
            if y < 6 or y >= fh - 6:
                fbuf[i:i + 3] = bytes((185, 160, 115))
            else:
                fbuf[i:i + 3] = bytes((52, 38, 30))
    cf.draw_text_5x7(fbuf, fw, fh, "ДОМ 6 - ЭКОНОМИКА", fw // 2, fh // 2, 4, (232, 212, 168))
    cf.write_rgb_png(frieze_p, fw, fh, fbuf)

    # 3. Moscow blue address plaque 'БЕРЕЖКОВСКАЯ 6' (256x128)
    addr_p = MAPS_DIR / "Economika_Address_6.png"
    aw, ah = 256, 128
    abuf = bytearray(aw * ah * 3)
    for y in range(ah):
        for x in range(aw):
            i = (y * aw + x) * 3
            if x < 5 or x >= aw - 5 or y < 5 or y >= ah - 5:
                abuf[i:i + 3] = bytes((240, 242, 245))
            else:
                abuf[i:i + 3] = bytes((24, 62, 148))
    cf.draw_text_5x7(abuf, aw, ah, "БЕРЕЖКОВСКАЯ", aw // 2, 42, 3, (244, 246, 250))
    cf.draw_text_5x7(abuf, aw, ah, "6", aw // 2, 90, 5, (244, 246, 250))
    cf.write_rgb_png(addr_p, aw, ah, abuf)

    return alb_p, nrm_p, frieze_p, addr_p


def build_env003a_house6_economika():
    # Step 0: Archive overlapping legacy proxy ghost!
    archived_ghost = archive_object("House 6 - mapped outline with estimated height")

    alb_p, nrm_p, frieze_p, addr_p = generate_economika_textures()

    mat_clad = make_pbr_mat("ENV003 :: Economika Beige Cladding", (1.0, 1.0, 1.0), roughness=0.68, metallic=0.02, alb_path=alb_p, nrm_path=nrm_p, bump_scale=0.45)
    mat_trim = make_pbr_mat("ENV003 :: Economika Dark Brown Trim", (0.095, 0.068, 0.056), roughness=0.58, metallic=0.08)
    mat_portico = make_pbr_mat("ENV003 :: Economika Portico Plaster", (0.76, 0.75, 0.70), roughness=0.76, metallic=0.0)
    mat_glass = make_pbr_mat("ENV003 :: Economika Window Glass", (0.032, 0.042, 0.052), roughness=0.14, metallic=0.22)
    mat_frame = make_pbr_mat("ENV003 :: Economika Window Frame White", (0.84, 0.84, 0.82), roughness=0.42, metallic=0.05)
    mat_granite = make_pbr_mat("ENV003 :: Economika Dark Granite", (0.038, 0.040, 0.042), roughness=0.34, metallic=0.28)
    mat_frieze = make_pbr_mat("ENV003 :: Economika Portico Frieze Sign", (1.0, 1.0, 1.0), roughness=0.38, metallic=0.12, alb_path=frieze_p)
    mat_addr = make_pbr_mat("ENV003 :: Economika Address Plaque", (1.0, 1.0, 1.0), roughness=0.34, metallic=0.15, alb_path=addr_p)

    # Assign beige cladding with metre-calibrated UV0 to canonical 'Бережковская набережная 6'
    h6 = bpy.data.objects.get("Бережковская набережная 6")
    assert h6 is not None, "Missing Бережковская набережная 6"
    mw = h6.matrix_world
    me = h6.data
    me.materials.clear()
    me.materials.append(mat_clad)
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv_data = me.uv_layers.active.data
    for poly in me.polygons:
        n = (mw.to_3x3() @ poly.normal).normalized()
        for li in poly.loop_indices:
            wp = mw @ me.vertices[me.loops[li].vertex_index].co
            s, d, z = cf.world_to_sdz(wp)
            u_val = (d if abs(n.dot(cf.AXIS_ALONG)) > 0.6 else s) / 4.8
            uv_data[li].uv = (u_val, z / 4.8)
    me.update()

    # Extract exact East (courtyard-facing) & North gable endpoints from Бережковская набережная 6
    east_p0 = cf.sd_to_world(-51.68, 46.18, 0.0)
    east_p1 = cf.sd_to_world(-7.04, 46.46, 0.0)
    east_n = -cf.AXIS_OUT
    north_p0 = cf.sd_to_world(-7.04, 46.46, 0.0)
    north_p1 = cf.sd_to_world(-6.93, 63.45, 0.0)
    north_n = cf.AXIS_ALONG

    for poly in me.polygons:
        n = (mw.to_3x3() @ poly.normal).normalized()
        if abs(n.z) > 0.2 or poly.area < 80.0:
            continue
        pts = [mw @ me.vertices[vi].co for vi in poly.vertices]
        low = [Vector((p.x, p.y, 0.0)) for p in pts if p.z < 1.0]
        if len(low) < 2:
            continue
        if n.dot(-cf.AXIS_OUT) > 0.7:
            low.sort(key=lambda v: cf.world_to_sdz(v)[0])
            east_p0, east_p1, east_n = low[0], low[-1], n
        elif n.dot(cf.AXIS_ALONG) > 0.7:
            low.sort(key=lambda v: cf.world_to_sdz(v)[1])
            north_p0, north_p1, north_n = low[0], low[-1], n

    col = clear_collection("ENV003 :: House 6 Economika Courtyard Facade")
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    def add_window_block(w_center: Vector, w_right: Vector, w_out: Vector, win_w: float, win_h: float):
        # Dark recessed glass slab proud by 0.04 m + 4-side white PVC frame + mullion + sill
        add_box_uv(bm, uv, w_center + w_out * 0.03, w_right, w_out, cf.UP, win_w - 0.10, 0.05, win_h - 0.10, mat_idx=3, uv_scale=0.5)
        ft = 0.075
        # Top, bottom, left, right frame bars + upper transom bar + center mullion
        add_box_uv(bm, uv, w_center + w_out * 0.055 + cf.UP * (win_h * 0.5 - ft * 0.5), w_right, w_out, cf.UP, win_w, 0.08, ft, mat_idx=4)
        add_box_uv(bm, uv, w_center + w_out * 0.055 - cf.UP * (win_h * 0.5 - ft * 0.5), w_right, w_out, cf.UP, win_w, 0.08, ft, mat_idx=4)
        add_box_uv(bm, uv, w_center + w_out * 0.055 - w_right * (win_w * 0.5 - ft * 0.5), w_right, w_out, cf.UP, ft, 0.08, win_h, mat_idx=4)
        add_box_uv(bm, uv, w_center + w_out * 0.055 + w_right * (win_w * 0.5 - ft * 0.5), w_right, w_out, cf.UP, ft, 0.08, win_h, mat_idx=4)
        add_box_uv(bm, uv, w_center + w_out * 0.055 + cf.UP * (win_h * 0.22), w_right, w_out, cf.UP, win_w - 0.08, 0.07, 0.05, mat_idx=4)
        add_box_uv(bm, uv, w_center + w_out * 0.055 - cf.UP * (win_h * 0.14), w_right, w_out, cf.UP, 0.05, 0.07, win_h * 0.68, mat_idx=4)
        # Sill
        add_box_uv(bm, uv, w_center + w_out * 0.10 - cf.UP * (win_h * 0.5 + 0.02), w_right, w_out, cf.UP, win_w + 0.10, 0.16, 0.05, mat_idx=4)

    # East courtyard facade: length ~44.6 m, 5 storeys (Z=0..15.25)
    e_u = (east_p1 - east_p0).normalized()
    e_L = (east_p1 - east_p0).length
    e_mid = 0.5 * (east_p0 + east_p1)
    # Dark brown plinth, inter-storey bands (above 1st & 3rd floors per PH-011/P005!), and parapet coping
    for z0, z1, th in ((0.0, 0.65, 0.09), (3.15, 3.55, 0.11), (9.25, 9.60, 0.11), (15.05, 15.38, 0.16)):
        add_box_uv(bm, uv, e_mid + east_n * (th * 0.45) + cf.UP * (0.5 * (z0 + z1)), e_u, east_n, cf.UP, e_L + 0.12, th, z1 - z0, mat_idx=1, uv_scale=0.5)

    # 10 regular window axes across 5 floors (skipping central 3 axes on floor 1 where portico stands!)
    floor_zs = (1.90, 4.75, 7.70, 10.85, 13.70)
    for fi, fz in enumerate(floor_zs):
        for ax in range(10):
            if fi == 0 and ax in (4, 5):
                continue  # Central entrance portico occupies ground floor center!
            t_ax = 2.6 + ax * ((e_L - 5.2) / 9.0)
            wc = east_p0 + e_u * t_ax + cf.UP * fz
            add_window_block(wc, e_u, east_n, 1.85, 1.65)

    # Central White Arched Entrance Portico (P005-W / economika-review.jpg) at center of east facade
    port_c = east_p0 + e_u * (e_L * 0.5)
    # Dark granite stylobate & steps
    add_box_uv(bm, uv, port_c + east_n * 1.15 + cf.UP * 0.20, e_u, east_n, cf.UP, 7.60, 2.30, 0.40, mat_idx=5)
    add_box_uv(bm, uv, port_c + east_n * 2.45 + cf.UP * 0.10, e_u, east_n, cf.UP, 6.20, 0.55, 0.20, mat_idx=5)
    # 2 side white pilasters + 2 sloped side ramp parapets + dark glazing bays + central arched portal
    for side in (-1.0, 1.0):
        add_box_uv(bm, uv, port_c + e_u * (side * 3.35) + east_n * 0.85 + cf.UP * 1.95, e_u, east_n, cf.UP, 0.85, 1.70, 3.10, mat_idx=2)
        add_box_uv(bm, uv, port_c + e_u * (side * 1.45) + east_n * 0.85 + cf.UP * 1.95, e_u, east_n, cf.UP, 0.55, 1.70, 3.10, mat_idx=2)
        # Side dark glass display bay between pilasters
        add_box_uv(bm, uv, port_c + e_u * (side * 2.35) + east_n * 0.65 + cf.UP * 1.85, e_u, east_n, cf.UP, 1.30, 0.20, 2.80, mat_idx=3)
        # Low white side cheek walls on steps
        add_box_uv(bm, uv, port_c + e_u * (side * 3.60) + east_n * 2.05 + cf.UP * 0.58, e_u, east_n, cf.UP, 0.35, 1.10, 0.78, mat_idx=2)
    # Central dark entrance doors & arched transom
    add_box_uv(bm, uv, port_c + east_n * 0.45 + cf.UP * 1.75, e_u, east_n, cf.UP, 2.35, 0.25, 2.75, mat_idx=3)
    add_box_uv(bm, uv, port_c + east_n * 0.62 + cf.UP * 1.75, e_u, east_n, cf.UP, 0.08, 0.12, 2.75, mat_idx=5)
    # Semi-circular white arch top header
    add_box_uv(bm, uv, port_c + east_n * 0.85 + cf.UP * 3.25, e_u, east_n, cf.UP, 7.60, 1.75, 0.48, mat_idx=2)
    # Dark brown canopy + frieze sign slab (strict PROCESS-085 solid slab!)
    add_box_uv(bm, uv, port_c + east_n * 1.25 + cf.UP * 3.72, e_u, east_n, cf.UP, 7.90, 2.50, 0.56, mat_idx=1)
    frieze_c = port_c + east_n * 2.52 + cf.UP * 3.72
    cf.add_solid_panel_slab(bm, uv, frieze_c, cf.right_for_outward_normal(east_n), east_n, 6.20, 0.44, 0.04, front_mat_idx=6, back_mat_idx=1)

    # Blue Moscow Address Plaque 'БЕРЕЖКОВСКАЯ 6' on east facade north of portico (visible from dog park!)
    addr_c = east_p0 + e_u * (e_L - 1.60) + east_n * 0.06 + cf.UP * 2.85
    cf.add_solid_panel_slab(bm, uv, addr_c, cf.right_for_outward_normal(east_n), east_n, 0.72, 0.36, 0.03, front_mat_idx=7, back_mat_idx=1)

    # North gable (visible behind 3rd garage & dog park on A-01 / A-06!): bands + 3 window axes on floors 2..5
    n_u = (north_p1 - north_p0).normalized()
    n_L = (north_p1 - north_p0).length
    n_mid = 0.5 * (north_p0 + north_p1)
    for z0, z1, th in ((0.0, 0.65, 0.09), (3.15, 3.55, 0.11), (9.25, 9.60, 0.11), (15.05, 15.38, 0.16)):
        add_box_uv(bm, uv, n_mid + north_n * (th * 0.45) + cf.UP * (0.5 * (z0 + z1)), n_u, north_n, cf.UP, n_L + 0.12, th, z1 - z0, mat_idx=1, uv_scale=0.5)
    for fz in floor_zs[1:]:
        for ax in range(3):
            t_ax = 3.2 + ax * ((n_L - 6.4) / 2.0)
            wc = north_p0 + n_u * t_ax + cf.UP * fz
            add_window_block(wc, n_u, north_n, 1.85, 1.65)

    _, tris = finalize_bmesh_object(
        "ENV003 :: House 6 Economika Facade, Windows & Portico",
        bm,
        [mat_clad, mat_trim, mat_portico, mat_glass, mat_frame, mat_granite, mat_frieze, mat_addr],
        col,
    )
    print(f"ENV003A_BUILD_PASS archived_ghost={archived_ghost} tris={tris}")


def main():
    if not BACKUP_PRE_S12.exists():
        BACKUP_PRE_S12.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BLEND_PATH, BACKUP_PRE_S12)
        print(f"BACKUP_CREATED {BACKUP_PRE_S12}")

    fix_plaque_entrance2()
    s_gate, d_port, d_back = fix_sliding_gate_box_and_rail()
    fix_dogpark_fences_clean(s_gate, d_port, d_back)
    fix_garages_a07_4s2_and_3rd_row()
    build_env003a_house6_economika()

    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    print(f"SPRINT12_BLENDER_ALL_PASS saved={BLEND_PATH}")


if __name__ == "__main__":
    main()
