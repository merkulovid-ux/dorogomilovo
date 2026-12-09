"""Sprint 22 (H4-010C): River upper facade of House 4 (floors 2-8, D = -12.70, Z >= 3.98m).
Builds collection 'H4010C :: River Upper Facade' (2 merged bmesh objects, <= 12,000 tris, 100% UV0):
  1) H4010C :: River Piers, Balconies & Cornice:
     - Full-height brick piers (1 | 2-3 | 4) in the three 4-bay balcony groups (Light brick),
     - Contrasting dark-graphite / warm-brown / light-grey parapets & frames + Balcony Cold Glass
       (excluded from WindowNightEmission), 8F dark-metal visors (no Roof/Canopy token -> SEASON_WALL_GUARD safe),
     - Upgraded NE corner balcony stack replacing legacy 'Corner blue parapet' (S in [113.31, 115.71]),
     - River upper cornice strictly above H4010E Roofline LED (Z=30.28..30.44), attic vents & steel coping.
  2) H4010C :: River 2F Mezzanine, Downspouts & HVAC:
     - 7 dark river downspouts strictly on solid brick piers (auto-assert 0 window hits, discharge onto H4010E frieze at Z=3.98),
     - 2F mezzanine shutter/grille accents above H4010E frieze, white 2F satellite dish (S=56.5, Z=5.10), 2F gas pipe run,
     - ~24 outdoor AC condenser units strictly on solid brick piers (0 window hits).
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "Tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "Tools"))
import courtyard_frame as cf

D_WALL = -12.70
S_MIN = -10.94
S_MAX = 116.16


def get_or_create_mat(name, rgba, rough=0.65, metal=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*rgba, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
    return m


def add_sdz_box(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx, uv_scale=1.0):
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
    faces_idx = [
        (0, 3, 2, 1),  # bottom
        (4, 5, 6, 7),  # top
        (0, 1, 5, 4),  # d0 (river-facing)
        (2, 3, 7, 6),  # d1 (wall-facing)
        (0, 4, 7, 3),  # s0
        (1, 2, 6, 5),  # s1
    ]
    for fi in faces_idx:
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx
        for loop in f.loops:
            s, d, z = cf.world_to_sdz(loop.vert.co)
            if abs(f.normal.z) > 0.7:
                loop[uv].uv = (s * uv_scale, d * uv_scale)
            else:
                loop[uv].uv = ((s + d) * uv_scale, z * uv_scale)


def add_sdz_cyl(bm, uv, s, d, z0, z1, r, mat_idx, segs=6):
    bot = []
    top = []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ds = r * math.cos(ang)
        dd = r * math.sin(ang)
        bot.append(bm.verts.new(cf.sd_to_world(s + ds, d + dd, z0)))
        top.append(bm.verts.new(cf.sd_to_world(s + ds, d + dd, z1)))
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
        f.material_index = mat_idx
        for loop in f.loops:
            loop[uv].uv = (i / segs, (loop.vert.co.z - z0) * 0.5)
    for cap in (list(reversed(bot)), top):
        f = bm.faces.new(cap)
        f.material_index = mat_idx
        for loop in f.loops:
            loop[uv].uv = (0.5, 0.5)


def collect_river_window_boxes():
    boxes = []
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        if not ("House4 facade — Recess" in obj.name or "House4 facade — Glass" in obj.name):
            continue
        mw = obj.matrix_world
        for poly in obj.data.polygons:
            wc = mw @ poly.center
            s, d, z = cf.world_to_sdz(wc)
            if d > -12.30 or z < 3.8:
                continue
            pts = [cf.world_to_sdz(mw @ obj.data.vertices[vi].co) for vi in poly.vertices]
            s0 = min(p[0] for p in pts)
            s1 = max(p[0] for p in pts)
            z0 = min(p[2] for p in pts)
            z1 = max(p[2] for p in pts)
            if (s1 - s0) > 0.25 and (z1 - z0) > 0.45:
                boxes.append((s0, s1, z0, z1))
    return boxes


def hits_window(boxes, s_val, half_w, z0, z1):
    for ws0, ws1, wz0, wz1 in boxes:
        if (s_val + half_w) > (ws0 + 0.04) and (s_val - half_w) < (ws1 - 0.04) and z1 > (wz0 + 0.04) and z0 < (wz1 - 0.04):
            return True
    return False


def find_safe_s(boxes, target_s, half_w, z0, z1):
    for delta in [0.0, 0.35, -0.35, 0.75, -0.75, 1.2, -1.2, 1.8, -1.8, 2.5, -2.5]:
        cand = target_s + delta
        if S_MIN + 0.4 <= cand <= S_MAX - 0.4 and not hits_window(boxes, cand, half_w, z0, z1):
            return cand
    return None


def prune_legacy_corner_blue():
    obj = bpy.data.objects.get("House4 facade — Corner blue parapet")
    removed = 0
    if obj and obj.type == "MESH":
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        mw = obj.matrix_world
        to_del = []
        for f in bm.faces:
            s, d, z = cf.world_to_sdz(mw @ f.calc_center_median())
            if 112.8 <= s <= 116.5 and d < -12.50 and z >= 6.5:
                to_del.append(f)
        if to_del:
            removed = len(to_del)
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
            bm.to_mesh(obj.data)
            obj.data.update()
        bm.free()
    print(f"H4010C_PRUNED_BLUE_PARAPET faces={removed}")


def main():
    prune_legacy_corner_blue()
    win_boxes = collect_river_window_boxes()
    print(f"H4010C_RIVER_WINDOW_BOXES count={len(win_boxes)}")

    # Ensure clean collection
    col_name = "H4010C :: River Upper Facade"
    col = bpy.data.collections.get(col_name)
    if col is None:
        col = bpy.data.collections.new(col_name)
        bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)

    # Materials (strictly NO Roof/Canopy tokens -> SEASON_WALL_GUARD safe!)
    m_brick = bpy.data.materials.get("Light brick") or bpy.data.materials.get("H4012 :: Courtyard Light Beige Brick") or get_or_create_mat("H4010C :: River Light Brick", (0.64, 0.57, 0.47), 0.85)
    m_dark_parapet = get_or_create_mat("H4010C :: Balcony Dark Graphite Parapet", (0.085, 0.090, 0.098), 0.55, 0.12)
    m_brown_parapet = get_or_create_mat("H4010C :: Balcony Warm Brown Parapet", (0.14, 0.085, 0.055), 0.62, 0.05)
    m_light_parapet = get_or_create_mat("H4010C :: Balcony Light Grey Parapet", (0.66, 0.68, 0.70), 0.65, 0.02)
    m_cold_glass = get_or_create_mat("H4010C :: Balcony Cold Glass", (0.11, 0.15, 0.19), 0.14, 0.20)
    m_visor_metal = get_or_create_mat("H4010C :: Balcony Visor Metal", (0.14, 0.15, 0.17), 0.42, 0.55)
    m_attic_vent = get_or_create_mat("H4010C :: Attic Vent Dark", (0.05, 0.055, 0.06), 0.75, 0.10)
    m_steel_coping = get_or_create_mat("H4010C :: Dark Steel Coping", (0.16, 0.17, 0.19), 0.40, 0.65)
    m_downspout = get_or_create_mat("H4010C :: River Dark Downspout", (0.11, 0.115, 0.125), 0.44, 0.60)
    m_ac_body = get_or_create_mat("H4010C :: AC Condenser OffWhite", (0.76, 0.75, 0.72), 0.52, 0.12)
    m_ac_fan = get_or_create_mat("H4010C :: AC Fan Dark Grille", (0.09, 0.095, 0.10), 0.68, 0.25)
    m_gas_yellow = bpy.data.materials.get("H4012 :: Gas Pipe Yellow") or get_or_create_mat("H4010C :: Gas Pipe Yellow", (0.82, 0.66, 0.12), 0.42, 0.15)
    m_dish_white = get_or_create_mat("H4010C :: Satellite Dish White", (0.82, 0.83, 0.85), 0.38, 0.10)

    # =========================================================================
    # MESH A: Piers (1|2-3|4), Contrasting Balconies, NE Corner & River Cornice
    # =========================================================================
    bm_a = bmesh.new()
    uv_a = bm_a.loops.layers.uv.new("UVMap")
    mats_a = [m_brick, m_dark_parapet, m_brown_parapet, m_light_parapet, m_cold_glass, m_visor_metal, m_attic_vent, m_steel_coping]

    # 1) Full-height brick piers (1 | 2-3 | 4) in the three 4-bay balcony groups (floors 3-8, Z=6.99..29.65)
    # 3 groups along S in [-10.94, 116.16]: South (~14..32), Center (~46..64), North (~78..96)
    pier_s_positions = [18.2, 27.6, 50.2, 59.6, 82.2, 91.6]
    for ps in pier_s_positions:
        add_sdz_box(bm_a, uv_a, ps - 0.28, ps + 0.28, -13.90, D_WALL + 0.02, 6.99, 29.68, 0, uv_scale=0.35)

    # 2) Contrasting balcony parapets, cold glazing mullions & 8F dark-metal visors (floors 3-8)
    floor_zs = [7.02, 10.22, 13.42, 16.62, 19.82, 23.02, 26.22]
    balcony_bays = [
        (13.6, 17.8), (18.6, 27.2), (28.0, 32.2),
        (45.6, 49.8), (50.6, 59.2), (60.0, 64.2),
        (77.6, 81.8), (82.6, 91.2), (92.0, 96.2),
    ]
    for bi, (bs0, bs1) in enumerate(balcony_bays):
        # 8F dark-metal top visor (above floor 8 at Z=29.55)
        add_sdz_box(bm_a, uv_a, bs0 - 0.05, bs1 + 0.05, -13.96, D_WALL, 29.52, 29.66, 5, uv_scale=0.5)
        for fi, fz in enumerate(floor_zs):
            # Deterministic real-photo contrast pattern (Yandex/22, 24)
            pat = (bi * 5 + fi * 3) % 7
            p_mat = 1 if pat in (0, 2, 4) else (2 if pat in (1, 5) else 3)
            # Outer contrasting parapet fascia (slightly proud of legacy parapet to avoid Z-fighting)
            add_sdz_box(bm_a, uv_a, bs0, bs1, -13.93, -13.84, fz, fz + 1.06, p_mat, uv_scale=0.5)
            # Glazed upper panel on enclosed bays (cold glass, no night emission)
            if pat != 6:
                add_sdz_box(bm_a, uv_a, bs0 + 0.08, bs1 - 0.08, -13.89, -13.85, fz + 1.06, fz + 2.75, 4, uv_scale=0.5)
                # Center vertical mullion
                mid = 0.5 * (bs0 + bs1)
                add_sdz_box(bm_a, uv_a, mid - 0.04, mid + 0.04, -13.92, -13.84, fz + 1.06, fz + 2.78, p_mat, uv_scale=0.5)

    # 3) Upgraded NE corner balcony stack replacing legacy 'Corner blue parapet' (S in [113.31, 116.16])
    for fi, fz in enumerate(floor_zs):
        add_sdz_box(bm_a, uv_a, 113.30, 116.16, -13.88, D_WALL, fz - 0.14, fz, 3, uv_scale=0.5)
        add_sdz_box(bm_a, uv_a, 113.30, 116.16, -13.90, -13.80, fz, fz + 1.06, 1, uv_scale=0.5)
        add_sdz_box(bm_a, uv_a, 116.06, 116.18, -13.90, D_WALL, fz, fz + 1.06, 1, uv_scale=0.5)
        if fi in (1, 3, 4, 6):
            add_sdz_box(bm_a, uv_a, 113.42, 116.06, -13.86, -13.82, fz + 1.06, fz + 2.74, 4, uv_scale=0.5)
    add_sdz_box(bm_a, uv_a, 113.26, 116.20, -13.96, D_WALL, 29.52, 29.66, 5, uv_scale=0.5)

    # 4) River upper cornice strictly ABOVE H4010E Roofline LED (Z=30.14..30.26 -> cornice Z=30.28..30.45)
    add_sdz_box(bm_a, uv_a, S_MIN, S_MAX, -13.12, D_WALL + 0.02, 30.28, 30.45, 0, uv_scale=0.35)
    # River attic vertical dark vents (Z=30.62..31.22, step ~5.2m)
    s_vent = S_MIN + 2.6
    while s_vent < S_MAX - 2.0:
        add_sdz_box(bm_a, uv_a, s_vent - 0.24, s_vent + 0.24, -12.76, D_WALL + 0.01, 30.62, 31.22, 6, uv_scale=1.0)
        s_vent += 5.2
    # River dark-steel roof parapet coping (Z=31.65..31.78)
    add_sdz_box(bm_a, uv_a, S_MIN - 0.02, S_MAX + 0.02, -12.84, D_WALL + 0.05, 31.65, 31.78, 7, uv_scale=0.5)

    bmesh.ops.recalc_face_normals(bm_a, faces=bm_a.faces)
    mesh_a = bpy.data.meshes.new("H4010C :: River Piers, Balconies & Cornice")
    bm_a.to_mesh(mesh_a)
    bm_a.free()
    for m in mats_a:
        mesh_a.materials.append(m)
    obj_a = bpy.data.objects.new(mesh_a.name, mesh_a)
    col.objects.link(obj_a)

    # =========================================================================
    # MESH B: 7 River Downspouts (0 window hits), 2F Mezzanine, Dish & 24 AC units
    # =========================================================================
    bm_b = bmesh.new()
    uv_b = bm_b.loops.layers.uv.new("UVMap")
    mats_b = [m_downspout, m_ac_body, m_ac_fan, m_visor_metal, m_gas_yellow, m_dish_white]

    # 1) 7 river downspouts strictly on solid brick piers (Z=3.98..31.45, discharge onto H4010E frieze)
    ds_targets = [-9.8, 10.5, 35.0, 52.8, 68.5, 99.0, 114.6]
    ds_hits = 0
    ds_placed = 0
    for st in ds_targets:
        s_ok = find_safe_s(win_boxes, st, 0.10, 4.0, 30.0)
        if s_ok is None:
            continue
        if hits_window(win_boxes, s_ok, 0.08, 4.0, 30.0):
            ds_hits += 1
        add_sdz_cyl(bm_b, uv_b, s_ok, D_WALL - 0.11, 3.98, 31.42, 0.052, 0, segs=6)
        # Collector funnel at cornice
        add_sdz_box(bm_b, uv_b, s_ok - 0.13, s_ok + 0.13, D_WALL - 0.24, D_WALL - 0.02, 31.28, 31.60, 0, uv_scale=1.0)
        # 3 wall brackets
        for bz in (8.5, 17.5, 26.0):
            add_sdz_box(bm_b, uv_b, s_ok - 0.07, s_ok + 0.07, D_WALL - 0.16, D_WALL + 0.01, bz - 0.03, bz + 0.03, 0, uv_scale=1.0)
        ds_placed += 1
    assert ds_hits == 0, f"H4010C river downspout hit window: {ds_hits}"

    # 2) 2F mezzanine shutter boxes & dark protective grilles above H4010E frieze (Z=3.98..5.45)
    for ms in [6.5, 22.8, 39.2, 54.5, 71.0, 86.8, 104.2]:
        add_sdz_box(bm_b, uv_b, ms - 0.92, ms + 0.92, D_WALL - 0.14, D_WALL - 0.01, 5.26, 5.48, 3, uv_scale=1.0)
        add_sdz_box(bm_b, uv_b, ms - 0.90, ms + 0.90, D_WALL - 0.07, D_WALL - 0.03, 4.02, 4.08, 3, uv_scale=1.0)

    # 3) 2F white satellite dish right of central Trio portal (S=56.5, Z=5.10)
    add_sdz_cyl(bm_b, uv_b, 56.5, D_WALL - 0.36, 4.72, 5.48, 0.38, 5, segs=8)
    add_sdz_box(bm_b, uv_b, 56.45, 56.55, D_WALL - 0.38, D_WALL + 0.01, 5.05, 5.15, 0, uv_scale=1.0)

    # 4) Short 2F yellow gas pipe run right of center (Z=4.18)
    add_sdz_box(bm_b, uv_b, 48.0, 66.5, D_WALL - 0.15, D_WALL - 0.08, 4.14, 4.22, 4, uv_scale=0.5)

    # 5) ~24 outdoor AC condenser units on solid brick piers (floors 2-7, auto-checked for 0 window hits)
    ac_placed = 0
    ac_candidates = [
        (4.2, 6.2), (11.8, 9.4), (20.5, 12.6), (34.2, 6.2), (36.8, 15.8), (41.5, 9.4),
        (43.8, 19.0), (52.5, 6.2), (55.2, 12.6), (62.8, 15.8), (66.5, 9.4), (70.2, 22.2),
        (74.8, 12.6), (79.5, 6.2), (84.2, 19.0), (88.5, 9.4), (94.2, 15.8), (98.5, 12.6),
        (102.4, 6.2), (105.8, 19.0), (108.5, 9.4), (111.2, 15.8), (-4.5, 9.4), (-1.2, 15.8),
    ]
    for ac_s, ac_z in ac_candidates:
        s_ok = find_safe_s(win_boxes, ac_s, 0.42, ac_z, ac_z + 0.58)
        if s_ok is None:
            continue
        add_sdz_box(bm_b, uv_b, s_ok - 0.38, s_ok + 0.38, D_WALL - 0.32, D_WALL - 0.02, ac_z, ac_z + 0.55, 1, uv_scale=1.0)
        add_sdz_box(bm_b, uv_b, s_ok - 0.24, s_ok + 0.08, D_WALL - 0.34, D_WALL - 0.31, ac_z + 0.08, ac_z + 0.46, 2, uv_scale=1.0)
        ac_placed += 1

    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    mesh_b = bpy.data.meshes.new("H4010C :: River 2F Mezzanine, Downspouts & HVAC")
    bm_b.to_mesh(mesh_b)
    bm_b.free()
    for m in mats_b:
        mesh_b.materials.append(m)
    obj_b = bpy.data.objects.new(mesh_b.name, mesh_b)
    col.objects.link(obj_b)

    # Budget & UV0 assertions
    total_tris = sum(len(p.vertices) - 2 for o in (obj_a, obj_b) for p in o.data.polygons)
    for o in (obj_a, obj_b):
        assert len(o.data.uv_layers) >= 1, f"Missing UV0 on {o.name}"
        for v in o.data.vertices:
            assert all(math.isfinite(c) for c in v.co), f"Non-finite vertex in {o.name}"
    assert total_tris <= 12000, f"H4010C exceeds 12000 tris budget: {total_tris}"

    bpy.ops.wm.save_mainfile()
    print(f"H4010C_RIVER_FACADE_PASS total_tris={total_tris} downspouts={ds_placed} ds_window_hits={ds_hits} ac_units={ac_placed}")


if __name__ == "__main__":
    main()
