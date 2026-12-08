"""Sprint 17 S17-01 (YARD-030): Boilerhouse 4s2 architectural polish (094208/F0001-0004, 202434/F0007-0009, F0014)
+ Sprint 16 follow-up: structural drum under Radisson Slavyanskaya golden dome (S=137, D=28, Z=[7.0, 21.65]).
Strictly uses Tools/courtyard_frame.py, UV0 100%, <= 5000 tris, ADR-0002 seasonal prefixes.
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


def make_pbr_mat(name, base_color, roughness=0.78, metallic=0.05):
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


def add_sd_box(bm, uv, s0, s1, d0, d1, z0, z1, mat_idx=0, tile_m=1.2):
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
        us, vs_ = max(0.02, ulen / tile_m), max(0.02, vlen / tile_m)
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


def add_leaf_cluster(bm, uv, center, rx, ry, rz, mat_idx=0):
    ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    verts = ret["verts"]
    for v in verts:
        v.co = center + cf.AXIS_ALONG * (v.co.x * rx) + cf.AXIS_OUT * (v.co.y * ry) + cf.UP * (v.co.z * rz)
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


def main():
    scene = bpy.context.scene

    # 1. Recalibrate 4s2 terracotta wall material -> warm light apricot-ochre plaster (094208/F0001-0004)
    for m in bpy.data.materials:
        ml = m.name.lower()
        if "4s2" in ml and ("terracotta" in ml or "plaster" in ml or "wall" in ml):
            if m.use_nodes and m.node_tree:
                for n in m.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED":
                        n.inputs["Base Color"].default_value = (0.62, 0.39, 0.20, 1.0)
                        n.inputs["Roughness"].default_value = 0.86
                        print(f"YARD030_RECALIBRATED_MAT {m.name}")

    # Archive legacy dark-glass window & old icosphere bushes near 4s2 east wall
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.hide_viewport:
            continue
        nl = o.name.lower()
        if o.name == "YARD010B :: 4s2 Plinth & Barred Window":
            archive_object(scene, o)
            print(f"YARD030_ARCHIVED {o.name}")
        elif "icosphere" in nl or "shrub" in nl or "bush" in nl:
            s0, s1, d0, d1, _, _ = cf.obj_sdz(o)
            if 33.0 <= 0.5 * (s0 + s1) <= 46.0 and 24.0 <= 0.5 * (d0 + d1) <= 30.5:
                archive_object(scene, o)
                print(f"YARD030_ARCHIVED_BUSH {o.name}")

    col = clear_collection(scene, "YARD030 :: Boilerhouse 4s2 Polish & Radisson Drum")
    mat_plinth = make_pbr_mat("YARD030 :: 4s2 Chocolate Plinth", (0.24, 0.16, 0.11), roughness=0.88)
    mat_block = make_pbr_mat("YARD030 :: 4s2 Frosted Glass Blocks", (0.80, 0.82, 0.83), roughness=0.38, metallic=0.05)
    mat_vent_dark = make_pbr_mat("YARD030 :: 4s2 Window Dark Vent", (0.08, 0.06, 0.05), roughness=0.85)
    mat_white = make_pbr_mat("YARD030 :: 4s2 White Grille & Trim", (0.86, 0.87, 0.86), roughness=0.52, metallic=0.18)
    mat_cabinet = make_pbr_mat("YARD030 :: 4s2 Grey Electrical Cabinet", (0.48, 0.50, 0.52), roughness=0.58, metallic=0.32)
    mat_metal_dark = make_pbr_mat("YARD030 :: 4s2 Canopy & Deflector Dark", (0.14, 0.15, 0.16), roughness=0.48, metallic=0.55)
    mat_concrete = bpy.data.materials.get("YARD012 :: Courtyard Curb Concrete") or make_pbr_mat(
        "YARD030 :: 4s2 Concrete Pit", (0.46, 0.46, 0.44), roughness=0.90
    )
    mat_bark = make_pbr_mat("YARD030 :: 4s2 Multistem Tree Bark", (0.16, 0.14, 0.11), roughness=0.92)
    mat_leaves = make_pbr_mat("YARD030 :: 4s2 Multistem Summer Leaves", (0.12, 0.28, 0.08), roughness=0.84)
    mat_drum = make_pbr_mat("YARD030 :: Radisson Dome Support Drum", (0.48, 0.47, 0.45), roughness=0.68, metallic=0.12)
    mat_drum_glass = make_pbr_mat("YARD030 :: Radisson Drum Rib Glass", (0.16, 0.20, 0.25), roughness=0.18, metallic=0.25)

    mats = [mat_plinth, mat_block, mat_vent_dark, mat_white, mat_cabinet, mat_metal_dark, mat_concrete, mat_bark, mat_drum, mat_drum_glass]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 2. 4s2 Chocolate-brown plinth Z=0..0.60m flush with window sill (East D=29.22, North S=51.68, South S=33.32)
    # Gap on east wall for PH-006 door at S=[46.5, 48.0]
    add_sd_box(bm, uv, 33.32, 46.50, 29.18, 29.32, 0.0, 0.60, mat_idx=0, tile_m=2.0)
    add_sd_box(bm, uv, 48.00, 51.68, 29.18, 29.32, 0.0, 0.60, mat_idx=0, tile_m=2.0)
    add_sd_box(bm, uv, 51.62, 51.72, 29.18, 36.64, 0.0, 0.60, mat_idx=0, tile_m=2.0)
    add_sd_box(bm, uv, 33.28, 33.38, 29.18, 36.64, 0.0, 0.60, mat_idx=0, tile_m=2.0)

    # 3. East wall frosted white glass-block window (S=41.8..43.6, Z=0.60..2.12, 094208/F0001-0002)
    # Flush white sill right on top of Z=0.60 plinth
    add_sd_box(bm, uv, 41.76, 43.64, 29.10, 29.32, 0.58, 0.64, mat_idx=3, tile_m=1.0)
    add_sd_box(bm, uv, 41.82, 43.58, 29.20, 29.34, 0.64, 2.08, mat_idx=1, tile_m=0.4)
    # Small dark vent opening in upper-left corner (south-top = lower S, 094208/F0001)
    add_sd_box(bm, uv, 41.88, 42.45, 29.18, 29.22, 1.88, 2.06, mat_idx=2, tile_m=0.5)
    # White outer frame + 9 vertical bars x 5 horizontal flat bars (094208/F0001)
    add_sd_box(bm, uv, 41.78, 41.84, 29.12, 29.22, 0.62, 2.12, mat_idx=3, tile_m=0.5)
    add_sd_box(bm, uv, 43.56, 43.62, 29.12, 29.22, 0.62, 2.12, mat_idx=3, tile_m=0.5)
    add_sd_box(bm, uv, 41.78, 43.62, 29.12, 29.22, 2.06, 2.13, mat_idx=3, tile_m=0.5)
    for k in range(9):
        sv = 41.94 + k * (43.46 - 41.94) / 8.0
        add_sd_box(bm, uv, sv - 0.012, sv + 0.012, 29.11, 29.15, 0.64, 2.08, mat_idx=3, tile_m=0.5)
    for k in range(5):
        zh = 0.84 + k * (1.92 - 0.84) / 4.0
        add_sd_box(bm, uv, 41.82, 43.58, 29.12, 29.16, zh - 0.022, zh + 0.022, mat_idx=3, tile_m=0.5)

    # 4. Gable (2-slope) canopy over PH-006 entrance door (S=46.4..48.1, D=28.0..29.28, Z=2.35..2.78) + door plaque
    add_sd_box(bm, uv, 46.90, 47.55, 29.16, 29.20, 1.50, 1.78, mat_idx=3, tile_m=0.5)  # door info plaque
    # 2 angled gable roof slopes built via custom prism
    g_pts = [
        cf.sd_to_world(46.25, 28.05, 2.34), cf.sd_to_world(47.25, 28.05, 2.76), cf.sd_to_world(48.25, 28.05, 2.34),
        cf.sd_to_world(46.25, 29.28, 2.34), cf.sd_to_world(47.25, 29.28, 2.76), cf.sd_to_world(48.25, 29.28, 2.34),
        cf.sd_to_world(46.25, 28.05, 2.42), cf.sd_to_world(47.25, 28.05, 2.84), cf.sd_to_world(48.25, 28.05, 2.42),
        cf.sd_to_world(46.25, 29.28, 2.42), cf.sd_to_world(47.25, 29.28, 2.84), cf.sd_to_world(48.25, 29.28, 2.42),
    ]
    gvs = [bm.verts.new(p) for p in g_pts]
    for idxs in (
        (6, 7, 10, 9), (7, 8, 11, 10), (0, 3, 4, 1), (1, 4, 5, 2),
        (0, 1, 7, 6), (1, 2, 8, 7), (0, 6, 9, 3), (2, 5, 11, 8),
    ):
        f = bm.faces.new([gvs[i] for i in idxs])
        f.material_index = 5
        for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv].uv = uvp
    # Two diagonal wall brackets under canopy
    for sb in (46.38, 48.12):
        add_cylinder_uv(bm, uv, cf.sd_to_world(sb, 29.25, 1.95), cf.sd_to_world(sb, 28.25, 2.36), 0.022, 0.022, 6, mat_idx=5)

    # 5. Freestanding grey double-door electrical cabinet near NE corner of 4s2 (S=50.35..51.40, D=28.55..29.12, Z=0.0..1.75)
    add_sd_box(bm, uv, 50.35, 51.40, 28.55, 29.12, 0.0, 1.75, mat_idx=4, tile_m=1.0)
    add_sd_box(bm, uv, 50.30, 51.45, 28.50, 29.14, 1.74, 1.82, mat_idx=5, tile_m=1.0)  # cabinet cap
    add_sd_box(bm, uv, 50.86, 50.90, 28.52, 28.56, 0.12, 1.66, mat_idx=5, tile_m=0.5)  # center door seam
    # White junction box + vertical conduit right of cabinet
    add_sd_box(bm, uv, 49.45, 49.75, 29.06, 29.24, 1.45, 1.82, mat_idx=3, tile_m=0.5)
    add_cylinder_uv(bm, uv, cf.sd_to_world(49.60, 29.16, 0.0), cf.sd_to_world(49.60, 29.16, 1.45), 0.02, 0.02, 6, mat_idx=5)

    # 6. Low concrete basement pit / curb beside east wall (094208/F0002, S=35.0..37.2, D=27.6..29.1, Z=0.0..0.34)
    add_sd_box(bm, uv, 35.00, 37.20, 27.60, 27.76, 0.0, 0.34, mat_idx=6, tile_m=1.0)
    add_sd_box(bm, uv, 35.00, 35.16, 27.60, 29.16, 0.0, 0.34, mat_idx=6, tile_m=1.0)
    add_sd_box(bm, uv, 37.04, 37.20, 27.60, 29.16, 0.0, 0.34, mat_idx=6, tile_m=1.0)

    # 7. Roofline exhaust vent pipes & rotary deflectors emerging cleanly ABOVE snow cap (Z=3.40..4.55 > 3.61m!)
    for sv, dv, h_top, r in ((36.5, 32.5, 4.55, 0.18), (42.5, 32.8, 4.35, 0.14), (48.0, 33.2, 4.65, 0.20)):
        add_cylinder_uv(bm, uv, cf.sd_to_world(sv, dv, 3.35), cf.sd_to_world(sv, dv, h_top), r, r, 10, mat_idx=5)
        add_cylinder_uv(bm, uv, cf.sd_to_world(sv, dv, h_top), cf.sd_to_world(sv, dv, h_top + 0.18), r * 1.65, r * 0.45, 10, mat_idx=5)

    # 8. Authentic multi-stem slender tree near east wall between cat house & window (S=38.6, D=28.2, 094208/F0002)
    base_t = cf.sd_to_world(38.6, 28.2, 0.02)
    stems = (
        (38.2, 27.9, 4.10), (38.7, 28.0, 4.55), (39.1, 28.3, 4.25), (38.4, 28.5, 3.85),
    )
    for st_s, st_d, st_z in stems:
        add_cylinder_uv(bm, uv, base_t, cf.sd_to_world(st_s, st_d, st_z), 0.07, 0.025, 6, mat_idx=7)

    # 9. Sprint 16 follow-up: Structural support drum under Radisson golden dome (S=137.0, D=28.0, Z=[7.0, 21.65])
    add_cylinder_uv(bm, uv, cf.sd_to_world(137.0, 28.0, 6.8), cf.sd_to_world(137.0, 28.0, 21.65), 6.75, 6.75, 16, mat_idx=8)
    add_cylinder_uv(bm, uv, cf.sd_to_world(137.0, 28.0, 12.0), cf.sd_to_world(137.0, 28.0, 20.60), 6.86, 6.86, 16, mat_idx=9)
    add_cylinder_uv(bm, uv, cf.sd_to_world(137.0, 28.0, 21.10), cf.sd_to_world(137.0, 28.0, 21.75), 7.05, 7.05, 16, mat_idx=8)

    _, t_main = finalize_obj("YARD030 :: Boilerhouse 4s2 Polish & Radisson Drum", bm, mats, col)

    # Multi-stem tree summer leaves (Season_Summer_Foliage)
    bm_l = bmesh.new()
    uv_l = bm_l.loops.layers.uv.new("UVMap")
    for cs, cd, cz, r in ((38.4, 28.0, 4.3, 1.15), (39.0, 28.3, 4.5, 1.05)):
        add_leaf_cluster(bm_l, uv_l, cf.sd_to_world(cs, cd, cz), r, r, r * 0.78, mat_idx=0)
    _, t_l = finalize_obj("Season_Summer_Foliage :: YARD030 :: 4s2 Multistem Leaves", bm_l, [mat_leaves], col)

    # Winter snow blanket for the new PH-006 gable canopy (added cleanly to Season_Winter_Snow)
    snow_col = bpy.data.collections.get("Season_Winter_Snow") or col
    mat_snow = bpy.data.materials.get("SEASON003 :: Winter Fresh Snow") or make_pbr_mat("YARD030 :: Canopy Snow", (0.90, 0.92, 0.96), roughness=0.78)
    bm_sn = bmesh.new()
    uv_sn = bm_sn.loops.layers.uv.new("UVMap")
    s_pts = [
        cf.sd_to_world(46.25, 28.06, 2.44), cf.sd_to_world(47.25, 28.06, 2.86), cf.sd_to_world(48.25, 28.06, 2.44),
        cf.sd_to_world(46.25, 29.26, 2.44), cf.sd_to_world(47.25, 29.26, 2.86), cf.sd_to_world(48.25, 29.26, 2.44),
        cf.sd_to_world(46.30, 28.10, 2.58), cf.sd_to_world(47.25, 28.10, 3.00), cf.sd_to_world(48.20, 28.10, 2.58),
        cf.sd_to_world(46.30, 29.22, 2.58), cf.sd_to_world(47.25, 29.22, 3.00), cf.sd_to_world(48.20, 29.22, 2.58),
    ]
    svs = [bm_sn.verts.new(p) for p in s_pts]
    for idxs in ((6, 7, 10, 9), (7, 8, 11, 10), (0, 1, 7, 6), (1, 2, 8, 7), (0, 6, 9, 3), (2, 5, 11, 8)):
        f = bm_sn.faces.new([svs[i] for i in idxs])
        f.material_index = 0
        for lp, uvp in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv_sn].uv = uvp
    old_sn = bpy.data.objects.get("Season_Winter_Snow :: YARD030 :: 4s2 Gable Canopy Snow")
    if old_sn:
        bpy.data.objects.remove(old_sn, do_unlink=True)
    _, t_sn = finalize_obj("Season_Winter_Snow :: YARD030 :: 4s2 Gable Canopy Snow", bm_sn, [mat_snow], snow_col)

    total = t_main + t_l + t_sn
    print(f"YARD030_COMPLETE total_tris={total} (main={t_main}, leaves={t_l}, snow={t_sn})")
    assert total <= 5000
    bpy.ops.wm.save_mainfile()
    print("SPRINT17_YARD030_BLENDER_SAVE_PASS")


if __name__ == "__main__":
    main()
