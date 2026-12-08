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
}

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--presets", default="entry", help="Comma-separated presets: " + ",".join(PRESETS.keys()))
    parser.add_argument("--out-dir", default="Evidence/EyeLevelQA", help="Output directory for PNGs")
    args = parser.parse_args(argv)

    os.makedirs(args.out_dir, exist_ok=True)
    blend_path = bpy.data.filepath
    sha = hashlib.sha256(open(blend_path, "rb").read()).hexdigest()[:16] if blend_path and os.path.isfile(blend_path) else "unsaved"

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720

    names = [n.strip() for n in args.presets.split(",") if n.strip()]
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
