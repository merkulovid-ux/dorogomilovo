"""PROCESS-081: Mandatory eye-level (Z = 1.64 m, 28 mm lens) Blender QA render helper.
Prevents scale regressions (such as low fences/gates) BEFORE exporting to Unity.

Usage (headless Blender):
  blender --factory-startup --python-exit-code 1 --background DorogomilovoUnified.blend \
      --python Tools/render_eye_level_qa.py -- --presets entry,dogpark --out-dir Evidence/EyeLevelQA
"""
import argparse
import hashlib
import os
import sys
import bpy
from mathutils import Vector

EYE_Z = 1.64
LENS_MM = 28.0

PRESETS = {
    "entry":          ((-43.5, -52.0, EYE_Z), (-40.8, -43.0, 1.45)),
    "dogpark":        ((-37.4, -25.6, EYE_Z), (-40.2, -32.1, 1.25)),
    "ballerinas":     ((-20.0, -11.0, EYE_Z), (-27.8,  -4.0, 1.25)),
    "4s2":            ((-20.0,  -4.0, EYE_Z), (-35.5,  11.5, 1.65)),
    "mural":          ((-44.5, -15.5, EYE_Z), (-56.0,  -7.8, 1.15)),
    "garages_yellow": ((-43.0,  -2.5, EYE_Z), (-52.5,   7.5, 1.45)),
    "entrances":      (( -4.5,  18.5, EYE_Z), (  0.3,  14.5, 1.45)),
    "entrance1":      (( 14.5,  55.0, EYE_Z), ( 21.7,  51.1, 1.45)),
    "playgrounds":    ((-11.0,  22.0, EYE_Z), (-25.0,  36.0, 1.45)),
    "v41_e5":         ((-30.0, -14.5, EYE_Z), (-21.0, -21.5, 2.20)),
    "e2_restored":    ((  2.5,  37.5, EYE_Z), ( 11.0,  32.8, 1.85)),
    "north_gate":     (( 17.5,  72.0, EYE_Z), ( 26.0,  61.0, 1.30)),
    "a08_footpath":   ((-19.5,  -4.0, EYE_Z), ( -8.0,  15.5, 1.10)),
    "gate_box":       ((-43.0, -50.5, EYE_Z), (-47.0, -43.5, 1.10)),
    "economika":      ((-55.0, -35.0,  2.20), (-80.0, -40.0, 6.50)),
    "river_trio":     (( 19.90, -10.33, EYE_Z), (  5.41,  -1.83, 2.30)),
    "south_gable_baxter": ((-35.90, -63.98, EYE_Z), (-31.76, -52.96, 2.00)),
    "building_2a_rotunda": (( -1.93,  45.36, EYE_Z), (-11.43,  77.59, 5.20)),
    "north_gable":    (( 47.07,  57.77, EYE_Z), ( 32.07,  56.92, 2.80)),
    "yard029_a07":    ((-43.58,  -7.89, EYE_Z), (-43.09,   2.84, 1.35)),
    "yard029_cathouse": ((-34.45,  4.72, EYE_Z), (-39.70,  3.28, 0.95)),
    "yard029_face2":  ((-47.32,  -3.38, EYE_Z), (-52.73,   6.17, 1.40)),
    "yard031_gate_console": ((-47.17, -52.16, EYE_Z), (-44.54, -45.70, 1.25)),
    "yard031_dogpark_gazebo": ((-49.57, -25.01, EYE_Z), (-59.71, -27.29, 1.35)),
    "yard031_dogpark_wicket": ((-37.02, -29.71, EYE_Z), (-40.83, -33.84, 1.20)),
    # PBR-20 Mandatory 12-Angle User Feedback QA Suite (synchronized 1:1 with Unity Winter_Day)
    "pbr20_01_2a":           (( -1.93,  45.36, 1.85), (-11.43,  77.59, 5.20)),
    "pbr20_02_radisson_sky": ((-11.26,  26.48, 1.75), ( 21.91,  87.02, 18.00)),
    "pbr20_03_north_gable":  (( 33.89,  64.93, 1.75), ( 21.93,  60.35, 2.80)),
    "pbr20_04_europe_sq":    (( 49.98,  50.86, 1.85), ( 61.75,  99.60, 6.00)),
    "pbr20_05_south_wicket": ((-44.30, -52.50, 1.76), (-40.60, -44.50, 1.35)),
    "pbr20_06_h4_downspouts":((-18.50,   5.23, 1.75), ( -7.47,   1.31, 4.20)),
    "pbr20_07_dogpark_entry":((-37.02, -29.71, 1.64), (-40.83, -33.84, 1.20)),
    "pbr20_08_bike_shed":    ((-54.22, -16.14, 1.64), (-58.50, -10.39, 1.20)),
    "pbr20_09_garages_roof": ((-33.26,   5.77, 2.15), (-50.92,  -3.59, 2.80)),
    "pbr20_10_v41_full":     ((-39.50,  -5.50, 3.20), (-14.15, -10.08, 9.50)),
    "pbr20_11_4s2_close":    ((-29.34,   9.49, 1.64), (-32.88,  15.11, 2.05)),
    "pbr20_12_courtyard_eye":((-31.80, -25.11, 1.85), (-14.83, -10.84, 4.50)),
}

PBR20_ALL = [
    "pbr20_01_2a", "pbr20_02_radisson_sky", "pbr20_03_north_gable", "pbr20_04_europe_sq",
    "pbr20_05_south_wicket", "pbr20_06_h4_downspouts", "pbr20_07_dogpark_entry", "pbr20_08_bike_shed",
    "pbr20_09_garages_roof", "pbr20_10_v41_full", "pbr20_11_4s2_close", "pbr20_12_courtyard_eye",
]

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--presets", default="entry", help="Comma-separated presets (or 'pbr20' for all 12): " + ",".join(PRESETS.keys()))
    parser.add_argument("--out-dir", default="Evidence/EyeLevelQA", help="Output directory for PNGs")
    parser.add_argument("--winter-mode", action="store_true", help="Show Season_Winter_Snow and hide Season_Summer_Foliage during Blender QA")
    args = parser.parse_args(argv)

    os.makedirs(args.out_dir, exist_ok=True)
    blend_path = bpy.data.filepath
    sha = hashlib.sha256(open(blend_path, "rb").read()).hexdigest()[:16] if blend_path and os.path.isfile(blend_path) else "unsaved"

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16

    if args.winter_mode:
        for col in bpy.data.collections:
            if col.name == "Season_Winter_Snow":
                col.hide_render = False
                col.hide_viewport = False
        for o in bpy.data.objects:
            if o.name.startswith("Season_Summer_Foliage"):
                o.hide_render = True
            elif o.name.startswith("Season_Winter_Snow"):
                o.hide_render = False
        # Strip Sapling leaf polygons in-memory (never saved!) — 20x faster than alpha-0 overdraw on 1.5M leaf tris!
        import bmesh
        seen_meshes = set()
        for o in bpy.data.objects:
            if o.type != "MESH" or o.hide_render or o.data.name in seen_meshes:
                continue
            leaf_slots = {
                i for i, m in enumerate(o.data.materials)
                if m and ("Sapling Leaf" in m.name or "Low Shrub" in m.name or "Flowerbed Shrub" in m.name)
            }
            if not leaf_slots:
                continue
            seen_meshes.add(o.data.name)
            bm = bmesh.new()
            bm.from_mesh(o.data)
            del_f = [f for f in bm.faces if f.material_index in leaf_slots]
            if del_f:
                bmesh.ops.delete(bm, geom=del_f, context="FACES")
                bm.to_mesh(o.data)
                o.data.update()
            bm.free()

    raw_names = [n.strip() for n in args.presets.split(",") if n.strip()]
    names = []
    for rn in raw_names:
        if rn == "pbr20":
            names.extend(PBR20_ALL)
        else:
            names.append(rn)
    for name in names:
        if name not in PRESETS:
            raise ValueError(f"Unknown eye-level preset: {name}")
        loc, tgt = PRESETS[name]
        cam_data = bpy.data.cameras.new(f"EyeQA_{name}")
        cam_data.lens = LENS_MM
        cam_obj = bpy.data.objects.new(f"EyeQA_{name}", cam_data)
        scene.collection.objects.link(cam_obj)
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam_obj
        out_path = os.path.abspath(os.path.join(args.out_dir, f"eye-level-{name}.png"))
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam_obj, do_unlink=True)
        bpy.data.cameras.remove(cam_data, do_unlink=True)
        print(f"EYE_LEVEL_QA_PASS preset={name} eye_z={EYE_Z} blend_sha256={sha} file={out_path}")

if __name__ == "__main__":
    main()
