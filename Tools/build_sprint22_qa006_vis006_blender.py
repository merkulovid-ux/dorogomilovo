"""Sprint 22 (VIS-006 / QA-006): Surgical Blender fixes for the 2 exact root causes found in PBR-22:
1) Delete orphan poly[270..273] in YARD019 using canonical Tools/courtyard_frame.py (cf.world_to_sdz).
2) Lower coplanar cast-iron backrest top vertices on benches in YARD036 & YARD019 from Z=0.88 to Z=0.855 (-25mm).
3) Close 2 open rear end-caps on 'Season_Winter_Snow :: YARD030 :: 4s2 Gable Canopy Snow', fix inverted normals
   (assert all top slopes n.z > 0.5), and seat cleanly at Z=2.245..2.605 (+15mm above metal canopy).
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "Tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "Tools"))
import courtyard_frame as cf


def fix_yard019_and_benches():
    # 1) YARD019: delete orphan hanging bin lid faces S in [38.0, 39.5], D in [2.0, 2.9], Z in [0.90, 1.00]
    obj19 = bpy.data.objects.get("YARD019 :: A08 Footpath, Bench, Parking 06, Hemispheres & Green Bin")
    del_cnt = 0
    lowered_19 = 0
    if obj19 and obj19.type == "MESH":
        bm = bmesh.new()
        bm.from_mesh(obj19.data)
        mw = obj19.matrix_world
        to_del = []
        for f in bm.faces:
            wc = mw @ f.calc_center_median()
            s, d, z = cf.world_to_sdz(wc)
            if 38.0 <= s <= 39.6 and 1.95 <= d <= 2.95 and 0.89 <= z <= 1.02 and f.calc_area() < 0.08:
                to_del.append(f)
        if to_del:
            del_cnt = len(to_del)
            bmesh.ops.delete(bm, geom=to_del, context="FACES")

        # Lower coplanar cast-iron bench legs top Z=0.88 -> 0.855
        iron_idxs = {i for i, m in enumerate(obj19.data.materials) if m and "Cast Iron" in m.name}
        seen_v = set()
        for f in bm.faces:
            if f.material_index not in iron_idxs:
                continue
            for v in f.verts:
                if v in seen_v:
                    continue
                wv = mw @ v.co
                s, d, z = cf.world_to_sdz(wv)
                if 53.5 <= s <= 56.2 and 11.5 <= d <= 13.5 and 0.865 <= z <= 0.895:
                    v.co.z -= (z - 0.855)
                    seen_v.add(v)
                    lowered_19 += 1

        bm.to_mesh(obj19.data)
        obj19.data.update()
        bm.free()

    # 2) YARD036: lower coplanar cast-iron backrest leg tops on benches E4 & E5 (Z=0.88 -> 0.855)
    obj36 = bpy.data.objects.get("YARD036 :: North Alley A08, Vent Columns, Leaning Tree & Evergreen Thuja")
    lowered_36 = 0
    if obj36 and obj36.type == "MESH":
        bm = bmesh.new()
        bm.from_mesh(obj36.data)
        mw = obj36.matrix_world
        iron_idxs = {i for i, m in enumerate(obj36.data.materials) if m and "Cast Iron" in m.name}
        seen_v = set()
        for f in bm.faces:
            if f.material_index not in iron_idxs:
                continue
            for v in f.verts:
                if v in seen_v:
                    continue
                wv = mw @ v.co
                s, d, z = cf.world_to_sdz(wv)
                if ((66.5 <= s <= 69.5) or (89.0 <= s <= 92.0)) and 8.5 <= d <= 10.8 and 0.865 <= z <= 0.895:
                    v.co.z -= (z - 0.855)
                    seen_v.add(v)
                    lowered_36 += 1
        bm.to_mesh(obj36.data)
        obj36.data.update()
        bm.free()

    print(f"VIS006_BENCH_POLISH_PASS yard019_orphan_del={del_cnt} yard019_verts={lowered_19} yard036_verts={lowered_36}")


def fix_4s2_snow_cap_normals():
    obj = bpy.data.objects.get("Season_Winter_Snow :: YARD030 :: 4s2 Gable Canopy Snow")
    if not obj or obj.type != "MESH":
        print("VIS006_WARN 4s2 snow cap missing")
        return

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    # Close open boundary loops (rear wall end-caps) if mesh is open
    boundary_edges = [e for e in bm.edges if e.is_boundary]
    if boundary_edges:
        bmesh.ops.holes_fill(bm, edges=boundary_edges, sides=0)

    # Recalculate normals outward and verify top slopes point strictly UP (n.z > 0.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()

    max_z = max(v.co.z for v in bm.verts)
    min_z = min(v.co.z for v in bm.verts)
    mid_z = 0.5 * (min_z + max_z)

    # Check top faces (those with center Z > mid_z and near-horizontal/sloped)
    top_faces = [f for f in bm.faces if f.calc_center_median().z > mid_z and abs(f.normal.z) > 0.45]
    if top_faces and sum(f.normal.z for f in top_faces) < 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)

    # Seat cleanly at Z_min = 2.245 (+15mm above metal canopy at 2.23)
    if min_z < 2.243 or min_z > 2.255:
        dz = 2.245 - min_z
        for v in bm.verts:
            v.co.z += dz

    bm.normal_update()
    top_faces = [f for f in bm.faces if f.calc_center_median().z > (0.5 * (min(v.co.z for v in bm.verts) + max(v.co.z for v in bm.verts))) and abs(f.normal.z) > 0.45]
    assert top_faces and all(f.normal.z > 0.5 for f in top_faces), f"4s2 snow cap top normals still inverted: {[round(f.normal.z, 3) for f in top_faces]}"

    bm.to_mesh(obj.data)
    obj.data.update()
    bm.free()
    print(f"VIS006_4S2_SNOW_NORMALS_PASS top_faces={len(top_faces)} min_z={min(v.co.z for v in obj.data.vertices):.4f}")


def main():
    fix_yard019_and_benches()
    fix_4s2_snow_cap_normals()
    for name in (
        "YARD019 :: A08 Footpath, Bench, Parking 06, Hemispheres & Green Bin",
        "YARD036 :: North Alley A08, Vent Columns, Leaning Tree & Evergreen Thuja",
        "Season_Winter_Snow :: YARD030 :: 4s2 Gable Canopy Snow",
    ):
        o = bpy.data.objects.get(name)
        if o and o.type == "MESH":
            for v in o.data.vertices:
                assert all(math.isfinite(c) for c in v.co), f"Non-finite vertex in {name}"
    bpy.ops.wm.save_mainfile()
    print("SPRINT22_QA006_VIS006_BLENDER_PASS")


if __name__ == "__main__":
    main()
