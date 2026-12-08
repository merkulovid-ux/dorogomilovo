"""Sprint 15 Wave 1 (YARD-032) surgical courtyard polish in DorogomilovoUnified.blend:
1. Trim the false ~4.7m grey blank wall tail east of G-SW pole (S > 30.25 on east wing of G-SW
   in Garage connected provisional wall envelope & roofs) to open the real vehicle bay pocket (202434/F0006).
2. Add continuous curved concrete lawn curb + clean grass bed beneath entire A07 south wall
   from Ballerinas lawn right up to the SW hazard bumper (S=30.08, D=32.72), trimming Ballerinas
   Footpath overlap against east gable of green garage (202434/F0005-F0006).
3. Remove stray grey curb stub / seam artifact in the asphalt turn near FACE 2 if present.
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


def clear_collection(scene, name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return col


def add_uv_box(bm, uv_layer, center, dir_x, dir_y, dir_z, sx, sy, sz, mat_idx=0, tile_m=1.5):
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    corners = [
        center + dir_x * (dx * hx) + dir_y * (dy * hy) + dir_z * (dz * hz)
        for dx, dy, dz in (
            (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
            (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1),
        )
    ]
    vs = [bm.verts.new(p) for p in corners]
    faces_spec = (
        ((0, 3, 2, 1), sx, sy),
        ((4, 5, 6, 7), sx, sy),
        ((0, 1, 5, 4), sx, sz),
        ((2, 3, 7, 6), sx, sz),
        ((1, 2, 6, 5), sy, sz),
        ((3, 0, 4, 7), sy, sz),
    )
    for idxs, ulen, vlen in faces_spec:
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        u_s, v_s = ulen / tile_m, vlen / tile_m
        for lp, (u, v) in zip(f.loops, ((0, 0), (u_s, 0), (u_s, v_s), (0, v_s))):
            lp[uv_layer].uv = (u, v)


def trim_gsw_false_tail():
    """Slide north-east vertices of G-SW east wing back from S~34.90 to S=30.25 so the real
    parking pocket opens immediately right of the FACE 2 utility pole (per 202434/F0006)."""
    moved_total = 0
    for obj_name in (
        "Garage connected provisional wall envelope",
        "Garage connected roof",
        "YARD013 :: Garage Roofs & A01 Yellow Panel",
    ):
        obj = bpy.data.objects.get(obj_name)
        if obj is None or obj.type != "MESH":
            continue
        mw = obj.matrix_world
        mw_inv = mw.inverted()
        moved = 0
        for v in obj.data.vertices:
            wp = mw @ v.co
            s, d, z = cf.world_to_sdz(wp)
            # East end of G-SW north edge: S in [30.5, 35.4], D in [40.2, 46.5]
            if 30.50 <= s <= 35.40 and 40.20 <= d <= 46.50:
                new_wp = cf.sd_to_world(30.25, d, z)
                v.co = mw_inv @ new_wp
                moved += 1
        if moved:
            obj.data.update()
            moved_total += moved
            print(f"YARD032_GSW_TAIL_TRIMMED obj='{obj_name}' verts={moved}")
    return moved_total


def trim_footpath_at_green_garage():
    """Keep Ballerinas footpath clear of green garage east gable (D=26.70) so grass wraps cleanly."""
    fp = bpy.data.objects.get("YARD017 :: Footpath, Thuja, Birch Curb & South Backboard")
    if fp is None or fp.type != "MESH":
        return 0
    mw = fp.matrix_world
    mw_inv = mw.inverted()
    paver_idxs = {i for i, m in enumerate(fp.data.materials) if m and "footpath" in m.name.lower()}
    paver_verts = set()
    for p in fp.data.polygons:
        if p.material_index in paver_idxs:
            paver_verts.update(p.vertices)
    moved = 0
    for vi in paver_verts:
        wp = mw @ fp.data.vertices[vi].co
        s, d, z = cf.world_to_sdz(wp)
        if 29.20 <= s <= 33.80 and 25.90 <= d <= 29.50:
            fp.data.vertices[vi].co = mw_inv @ cf.sd_to_world(s, 25.85, z)
            moved += 1
    if moved:
        fp.data.update()
        print(f"YARD032_FOOTPATH_CLEARED_A07 verts={moved}")
    return moved


def build_a07_curved_curb_and_lawn(scene):
    """Build curved concrete lawn curb + grass patch under entire A07 south wall up to SW bumper."""
    col = clear_collection(scene, "YARD032 :: A07 Curved Curb & Lawn Polish")

    mat_grass = bpy.data.materials.get("Grass") or bpy.data.materials.get("District Grass")
    mat_curb = bpy.data.materials.get("YARD012 :: Courtyard Curb Concrete") or bpy.data.materials.get("Concrete")
    if mat_curb is None:
        mat_curb = bpy.data.materials.new("YARD032 :: A07 Curb Concrete")
        mat_curb.use_nodes = True
        bsdf = mat_curb.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.42, 0.42, 0.40, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.88

    # Smooth curve along south edge of lawn from Ballerinas border (S=27.25, D=20.0) to A07 SW corner (S=30.08, D=32.72)
    curve_sd = [
        (27.25, 20.50),
        (27.42, 23.00),
        (27.75, 25.30),
        (28.32, 27.60),
        (29.02, 29.75),
        (29.62, 31.45),
        (30.06, 32.72),
    ]

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Clean grass polygon sitting at Z=0.046 (6mm above Garage Apron Asphalt Z=0.04, zero z-fighting!)
    # Bounded on south by curve_sd and on north by S=33.35 (flush under green garage + east toward Ballerinas)
    back_sd = [(33.35, 32.68), (33.35, 26.65), (33.35, 20.50)]
    poly_sd = curve_sd + back_sd
    top_vs = [bm.verts.new(cf.sd_to_world(s, d, 0.062)) for s, d in poly_sd]
    bot_vs = [bm.verts.new(cf.sd_to_world(s, d, 0.010)) for s, d in poly_sd]
    f_top = bm.faces.new(top_vs)
    f_top.material_index = 0
    for lp, (s, d) in zip(f_top.loops, poly_sd):
        lp[uv].uv = (s * 0.25, d * 0.25)
    # Close side skirt so it's a watertight slab
    n_p = len(poly_sd)
    for i in range(n_p):
        j = (i + 1) % n_p
        fs = bm.faces.new([bot_vs[i], bot_vs[j], top_vs[j], top_vs[i]])
        fs.material_index = 0
        for lp, uvp in zip(fs.loops, ((0, 0), (1, 0), (1, 0.1), (0, 0.1))):
            lp[uv].uv = uvp

    # 2. Continuous concrete curb segments along curve_sd + short 0.45m return along SW corner
    curb_pts = list(curve_sd) + [(30.48, 32.78)]
    for i in range(len(curb_pts) - 1):
        p0 = cf.sd_to_world(curb_pts[i][0], curb_pts[i][1], 0.085)
        p1 = cf.sd_to_world(curb_pts[i + 1][0], curb_pts[i + 1][1], 0.085)
        seg = p1 - p0
        length = seg.length + 0.04  # slight overlap so miter joints never show gaps
        t_dir = seg.normalized()
        n_dir = cf.UP.cross(t_dir).normalized()
        c = 0.5 * (p0 + p1)
        add_uv_box(bm, uv, c, t_dir, n_dir, cf.UP, length, 0.14, 0.14, mat_idx=1, tile_m=1.2)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("YARD032 :: A07 Curved Curb & Lawn")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_grass)
    me.materials.append(mat_curb)
    obj = bpy.data.objects.new("YARD032 :: A07 Curved Curb & Lawn", me)
    col.objects.link(obj)
    tris = sum(max(1, len(p.vertices) - 2) for p in me.polygons)
    print(f"YARD032_A07_CURB_LAWN_BUILT tris={tris}")
    return tris


def check_and_clean_turn_stub(scene):
    """Audit and hide any stray small legacy curb stub sitting inside asphalt turn near FACE 2."""
    cleaned = []
    for o in list(scene.objects):
        if o.type != "MESH" or o.hide_viewport:
            continue
        if o.name.startswith(("YARD017", "YARD029", "YARD031", "YARD032", "District", "Garage", "Boilerhouse")):
            continue
        s0, s1, d0, d1, z0, z1 = cf.obj_sdz(o)
        # Small isolated concrete/curb stub in middle of driveway turn S=[18,28], D=[16,36], Z<0.35
        if 18.0 <= s0 and s1 <= 29.0 and 15.0 <= d0 and d1 <= 38.0 and z1 <= 0.35 and (s1 - s0) < 4.5 and (d1 - d0) < 4.5:
            if any(k in o.name.lower() for k in ("curb", "border", "concrete", "step", "slab")):
                o.hide_viewport = True
                o.hide_render = True
                cleaned.append(o.name)
    print(f"YARD032_TURN_STUB_CLEANED count={len(cleaned)} names={cleaned}")


def main():
    scene = bpy.context.scene
    trim_gsw_false_tail()
    trim_footpath_at_green_garage()
    build_a07_curved_curb_and_lawn(scene)
    check_and_clean_turn_stub(scene)
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
    print("YARD032_BLENDER_SAVE_PASS")


if __name__ == "__main__":
    main()
