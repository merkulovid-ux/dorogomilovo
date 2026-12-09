"""Sprint 21 (QA-006): Surgical Blender polish for 3 minor remarks from Sprint 20 Review:
1) Delete orphan poly[270] / floating dark micro-fragment near E4 bench in YARD019.
2) Repaint blank white junction box right of 4s2 door to Grey Electrical Cabinet (mat_idx=4).
3) Seat 4s2 gable canopy snow cap flush onto canopy roof (dz = -0.015m) with symmetric ridge.
"""
import math
import bpy
import bmesh
from mathutils import Vector

# House 4 local coordinate system (same as build_sprint20_p0_remediation_blender.py)
ORIGIN = Vector((-25.561, -30.528, 0.0))
AXIS_ALONG = Vector((0.391068, 0.920362, 0.0)).normalized()
AXIS_OUT = Vector((-0.920362, 0.391068, 0.0)).normalized()


def to_sdz(w: Vector):
    rel = w - ORIGIN
    return rel.dot(AXIS_ALONG), rel.dot(AXIS_OUT), w.z


def clean_yard019_orphan_poly():
    obj = bpy.data.objects.get("YARD019 :: A08 Footpath, Bench, Parking 06, Hemispheres & Green Bin")
    if obj is None or obj.type != "MESH":
        print("QA006_WARN YARD019 object not found")
        return 0
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    mw = obj.matrix_world
    to_del = []
    for f in bm.faces:
        wc = mw @ f.calc_center_median()
        s, d, z = to_sdz(wc)
        area = f.calc_area()
        # Known orphan poly[270] (S=38.767, D=2.115, Z=0.950, area=0.0456)
        if 38.0 <= s <= 39.5 and 1.5 <= d <= 2.8 and 0.85 <= z <= 1.05 and area < 0.08:
            to_del.append(f)
    if to_del:
        bmesh.ops.delete(bm, geom=to_del, context="FACES")
        bm.to_mesh(obj.data)
        obj.data.update()
    bm.free()
    print(f"QA006_YARD019_ORPHAN_DELETED faces={len(to_del)}")
    return len(to_del)


def polish_4s2_electrical_box():
    obj = bpy.data.objects.get("YARD030 :: Boilerhouse 4s2 Polish & Radisson Drum")
    if obj is None or obj.type != "MESH":
        print("QA006_WARN YARD030 4s2 object not found")
        return 0
    # Ensure mat_idx=4 is Grey Electrical Cabinet
    mat_idx_cab = None
    for i, m in enumerate(obj.data.materials):
        if m and "Electrical Cabinet" in m.name:
            mat_idx_cab = i
            break
    if mat_idx_cab is None:
        mat = bpy.data.materials.get("YARD030 :: 4s2 Grey Electrical Cabinet")
        if mat is None:
            mat = bpy.data.materials.new("YARD030 :: 4s2 Grey Electrical Cabinet")
            mat.use_nodes = True
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.48, 0.50, 0.52, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.58
                bsdf.inputs["Metallic"].default_value = 0.32
        obj.data.materials.append(mat)
        mat_idx_cab = len(obj.data.materials) - 1

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    mw = obj.matrix_world
    reassigned = 0
    for f in bm.faces:
        wc = mw @ f.calc_center_median()
        s, d, z = to_sdz(wc)
        # Mounting box right of 4s2 door: S in [49.35, 49.75], D near east wall (~29.4..29.9), Z in [1.40, 1.88]
        if 49.32 <= s <= 49.78 and 28.8 <= d <= 30.2 and 1.40 <= z <= 1.88:
            f.material_index = mat_idx_cab
            reassigned += 1
    bm.to_mesh(obj.data)
    obj.data.update()
    bm.free()
    print(f"QA006_4S2_BOX_REPAINTED faces={reassigned} mat_idx={mat_idx_cab}")
    return reassigned


def seat_4s2_snow_cap():
    obj = bpy.data.objects.get("Season_Winter_Snow :: YARD030 :: 4s2 Gable Canopy Snow")
    if obj is None or obj.type != "MESH":
        print("QA006_WARN 4s2 snow cap not found")
        return 0
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    min_z = min((v.co.z for v in bm.verts), default=0.0)
    # Only shift down if still floating above canopy Z=2.235
    shifted = 0
    if min_z > 2.242:
        dz = 2.235 - min_z
        for v in bm.verts:
            v.co.z += dz
            shifted += 1
        bm.to_mesh(obj.data)
        obj.data.update()
    bm.free()
    print(f"QA006_4S2_SNOW_SEATED verts={shifted} prev_min_z={min_z:.4f}")
    return shifted


def main():
    clean_yard019_orphan_poly()
    polish_4s2_electrical_box()
    seat_4s2_snow_cap()
    # Validate finite coordinates on modified meshes
    for name in (
        "YARD019 :: A08 Footpath, Bench, Parking 06, Hemispheres & Green Bin",
        "YARD030 :: Boilerhouse 4s2 Polish & Radisson Drum",
        "Season_Winter_Snow :: YARD030 :: 4s2 Gable Canopy Snow",
    ):
        obj = bpy.data.objects.get(name)
        if obj and obj.type == "MESH":
            for v in obj.data.vertices:
                assert all(math.isfinite(c) for c in v.co), f"Non-finite vertex in {name}"
    bpy.ops.wm.save_mainfile()
    print("QA006_BLENDER_POLISH_PASS")


if __name__ == "__main__":
    main()
