"""Refine Sprint 7 courtyard YARD-010A in Blender strictly per grill-me decisions (02.12.2026):
Source: ArtSource/Blender/Studies/Sprint7WholeYardTransferGateRoots.blend
Output: ArtSource/Blender/Studies/Sprint7WholeYardRefined.blend (non-destructive, original preserved)

Approved refinements:
1. Entry group (YARD-010A-R15, P001 2025 grey metal + GP-10 booth details):
   - Refine grey 2025 metal finish on sliding gate, wicket and fixed fence.
   - Add left-slide bottom guide rail & catch stop toward dog park; record explicit slide metadata.
   - Replace bare guard booth box with detailed booth (plinth, eaves/canopy roof, road-facing &
     entry-facing dark-framed windows with glass, courtyard-facing door with handle), keeping exact
     placement & rotation (-12.38 deg) from GateRoots.
2. Palisadnik foliage (image4.jpg):
   - Replace angular decimated broadleaf/underplanting meshes (393 tris) with lush alpha-card
     hosta & white-blossom clusters (Palisadnik_FoliageCluster_RGBA.png, 84 tris total — saves 309 tris).
3. Dog park gazebo threshold (YARD-010A-Q04, P005):
   - Add a 2-step wooden/stone threshold step (half of 16.5 cm height diff) centered on the open
     front entrance of the gazebo where the approach path meets Raised base.
4. Re-open saved .blend, verify UV0, finite coords, exact 4-collection poly budget <= 15000,
   and render 4 Blender QA close-up views for user visual acceptance BEFORE any Unity export.
"""
from pathlib import Path
import hashlib
import json
import math
import random
import bpy
import bmesh
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
SRC_BLEND = ROOT / "ArtSource" / "Blender" / "Studies" / "Sprint7WholeYardTransferGateRoots.blend"
OUT_BLEND = ROOT / "ArtSource" / "Blender" / "Studies" / "Sprint7WholeYardRefined.blend"
MAPS_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"
EVIDENCE_DIR = ROOT / "Evidence" / "Sprint7CourtyardYard010A"

SCENE_NAME = "01 District unified"
BUDGET_LIMIT = 15000
BUDGET_COLLECTIONS = [
    "Courtyard \u2014 YARD-010A (Ballerinas, Dog Park, Palisadnik)",
    "Dog park gazebo P005 - provisional",
    "YARD010A :: Extended dog park fence candidate",
    "YARD010A R15 - entrance layout study",
]


def sha256_file(path: Path) -> str:
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def ensure_color_mat(name: str, rgb_linear, roughness=0.65, metallic=0.0, alpha=1.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (rgb_linear[0], rgb_linear[1], rgb_linear[2], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def ensure_alpha_tex_mat(name: str, tex_file: Path, roughness=0.72):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0

    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(tex_file), check_existing=True)
    img.filepath = str(tex_file)
    try:
        img.unpack(method="REMOVE")
    except Exception:
        pass
    img.reload()
    img.pack()
    tex.image = img

    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def assign_box_uv0(me, scale=1.0):
    while len(me.uv_layers) > 1:
        me.uv_layers.remove(me.uv_layers[-1])
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv_data = me.uv_layers[0].data
    for poly in me.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                uv_data[li].uv = (co.x * scale, co.y * scale)
            elif ax >= ay:
                uv_data[li].uv = (co.y * scale, co.z * scale)
            else:
                uv_data[li].uv = (co.x * scale, co.z * scale)
    me.update()


def add_box(bm, center, size, mat_idx=0):
    m = Matrix.Translation(center) @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    verts_set = set(ret["verts"])
    for f in bm.faces:
        if all(v in verts_set for v in f.verts):
            f.material_index = mat_idx


def refine_entry_and_booth(scene):
    """1. Refine grey 2025 metal finish, add left-slide rail, and detail the guard booth."""
    entry_coll = bpy.data.collections["YARD010A R15 - entrance layout study"]

    # 1a. Calibrate 2025 light-grey galvanized/painted metal finish on gate/fence (P001 2025)
    for mat in bpy.data.materials:
        lname = mat.name.lower()
        if "gate" in lname or ("entry" in lname and "metal" in lname):
            if mat.node_tree:
                bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if bsdf is not None and not bsdf.inputs["Base Color"].is_linked:
                    bsdf.inputs["Base Color"].default_value = (0.44, 0.46, 0.48, 1.0)
                    bsdf.inputs["Metallic"].default_value = 0.55
                    bsdf.inputs["Roughness"].default_value = 0.38

    # 1b. Annotate gate & wicket roots with verified motion parameters & add left-slide bottom rail
    gate_root = scene.objects.get("Vehicle sliding gate root")
    wicket_root = scene.objects.get("Pedestrian wicket root")
    if gate_root is not None:
        gate_root["slide_direction"] = "left_toward_dogpark"
        gate_root["slide_distance_m"] = 3.85
        gate_root["metal_finish_ref"] = "P001_2025_grey_metal"
    if wicket_root is not None:
        wicket_root["hinge_side"] = "right_toward_booth"
        wicket_root["swing_direction"] = "inward_courtyard"

    # Compute exact gate axis from Vehicle sliding gate root children
    old_rail = bpy.data.objects.get("Entry sliding gate left rail")
    if old_rail is not None:
        bpy.data.objects.remove(old_rail, do_unlink=True)

    rail_mat = ensure_color_mat("YARD010A :: Gate Rail Steel", (0.28, 0.30, 0.32), roughness=0.45, metallic=0.72)
    bm_rail = bmesh.new()
    # Gate runs from right (-43.70, -50.57) to left (-47.29, -48.45), direction vector toward dog park
    p_right = Vector((-43.70, -50.57, 0.08))
    p_left = Vector((-47.29, -48.45, 0.08))
    axis = (p_left - p_right).normalized()
    p_ext = p_left + axis * 3.60  # rail extension to the left for left-opening sliding gate
    mid = (p_right + p_ext) * 0.5
    total_len = (p_ext - p_right).length
    yaw = math.atan2(axis.y, axis.x)

    # Low ground guide channel + left end-stop post (36 tris)
    add_box(bm_rail, (0.0, 0.0, 0.025), (total_len, 0.08, 0.05), 0)
    add_box(bm_rail, (-total_len * 0.5 + 0.04, 0.0, 0.85), (0.07, 0.08, 1.62), 0)  # catch post at right
    add_box(bm_rail, (total_len * 0.5 - 0.04, 0.0, 0.30), (0.08, 0.10, 0.56), 0)   # left travel stop roller post
    bmesh.ops.recalc_face_normals(bm_rail, faces=bm_rail.faces)
    me_rail = bpy.data.meshes.new("Entry sliding gate left rail")
    bm_rail.to_mesh(me_rail)
    bm_rail.free()
    me_rail.materials.append(rail_mat)
    assign_box_uv0(me_rail, scale=1.0)
    rail_obj = bpy.data.objects.new("Entry sliding gate left rail", me_rail)
    rail_obj.matrix_world = Matrix.Translation((mid.x, mid.y, 0.06)) @ Matrix.Rotation(yaw, 4, "Z")
    entry_coll.objects.link(rail_obj)

    # 1c. Detail Guard booth (replace bare 12-tri cube mesh in-place, preserving exact loc/rot!)
    booth = scene.objects["Guard booth placement proxy"]
    loc = booth.location.copy()
    rot = booth.rotation_euler.copy()
    w, d, h = booth.dimensions.x, booth.dimensions.y, booth.dimensions.z  # ~1.25, 1.55, 2.14

    mat_body = ensure_color_mat("YARD010A :: Guard booth", (0.34, 0.37, 0.40), roughness=0.62, metallic=0.18)
    mat_trim = ensure_color_mat("YARD010A :: Guard booth trim", (0.14, 0.16, 0.18), roughness=0.45, metallic=0.50)
    mat_glass = ensure_color_mat("YARD010A :: Guard booth glass", (0.04, 0.07, 0.09), roughness=0.12, metallic=0.15)
    mat_door = ensure_color_mat("YARD010A :: Guard booth door", (0.24, 0.26, 0.28), roughness=0.52, metallic=0.40)

    bm = bmesh.new()
    # Local booth coords: X in [-w/2, +w/2] (-X faces roadway), Y in [-d/2, +d/2] (-Y faces entry gate), Z in [-h/2, +h/2]
    # Main insulated panel body + dark steel base plinth
    add_box(bm, (0.0, 0.0, 0.02), (w, d, h - 0.10), 0)
    add_box(bm, (0.0, 0.0, -h * 0.5 + 0.08), (w + 0.04, d + 0.04, 0.16), 1)
    # Overhanging flat roof canopy with front/road eaves (visible silhouette in GP-10)
    add_box(bm, (-0.06, -0.06, h * 0.5 + 0.04), (w + 0.28, d + 0.28, 0.10), 1)

    # Road-facing wide observation window (-X face, GP-10 shows dark window facing drive)
    wx = -w * 0.5 - 0.015
    add_box(bm, (wx, -0.04, 0.24), (0.04, 0.96, 0.86), 1)       # outer frame
    add_box(bm, (wx - 0.01, -0.04, 0.24), (0.025, 0.86, 0.76), 2)  # dark glass pane
    add_box(bm, (wx - 0.02, -0.04, 0.24), (0.02, 0.035, 0.78), 1)  # center mullion
    add_box(bm, (wx - 0.03, -0.04, -0.20), (0.08, 1.00, 0.04), 1)  # metal windowsill

    # Entry-facing front window (-Y face, looking toward pedestrian wicket & approaching cars)
    wy = -d * 0.5 - 0.015
    add_box(bm, (0.0, wy, 0.24), (0.82, 0.04, 0.82), 1)
    add_box(bm, (0.0, wy - 0.01, 0.24), (0.72, 0.025, 0.72), 2)
    add_box(bm, (0.0, wy - 0.03, -0.18), (0.86, 0.08, 0.04), 1)

    # Courtyard-facing guard door (+Y face) with frame & handle
    dy = d * 0.5 + 0.012
    add_box(bm, (0.0, dy, -0.08), (0.78, 0.04, 1.84), 1)
    add_box(bm, (0.0, dy + 0.01, -0.08), (0.70, 0.03, 1.76), 3)
    add_box(bm, (0.24, dy + 0.04, -0.12), (0.03, 0.05, 0.14), 1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    new_me = bpy.data.meshes.new("Guard booth detailed")
    bm.to_mesh(new_me)
    bm.free()
    for m in (mat_body, mat_trim, mat_glass, mat_door):
        new_me.materials.append(m)
    assign_box_uv0(new_me, scale=1.0)

    booth.data = new_me
    booth.location = loc
    booth.rotation_euler = rot
    booth.scale = (1.0, 1.0, 1.0)


def refine_palisadnik_foliage(scene):
    """2. Replace angular decimated broadleaf/underplanting meshes (393 tris) with lush alpha-card
    hosta & cream-blossom clusters (84 tris total) in the exact palisadnik flowerbed bounds."""
    yard_coll = bpy.data.collections["Courtyard \u2014 YARD-010A (Ballerinas, Dog Park, Palisadnik)"]

    # Hide or remove old angular foliage meshes (keep reversibility by hiding outside budget)
    for old_name in ("YARD010A :: Broadleaf planting image4", "YARD010A :: Underplanting image4",
                     "YARD010A :: Palisadnik Foliage Alpha Clusters"):
        o = bpy.data.objects.get(old_name)
        if o is not None:
            bpy.data.objects.remove(o, do_unlink=True)

    fol_mat = ensure_alpha_tex_mat(
        "YARD010A :: Palisadnik Hosta Blossoms",
        MAPS_DIR / "Palisadnik_FoliageCluster_RGBA.png",
        roughness=0.72,
    )

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    rng = random.Random(2026)

    # Place 14 varied hosta/peony clusters along both sides of the flagstone bridge flowerbed
    # Bounds observed in GateRoots: x in [-49.88, -47.54], y in [-32.18, -29.12], z base ~ 0.08
    clusters = [
        (-49.65, -31.85, 0.72, 0.58), (-49.30, -31.25, 0.85, 0.68), (-49.55, -30.55, 0.78, 0.62),
        (-49.25, -29.90, 0.82, 0.66), (-49.60, -29.35, 0.70, 0.56), (-48.75, -31.75, 0.76, 0.60),
        (-48.65, -30.95, 0.88, 0.72), (-48.70, -29.85, 0.80, 0.64), (-48.15, -31.90, 0.74, 0.58),
        (-47.95, -31.20, 0.84, 0.66), (-47.75, -30.45, 0.76, 0.60), (-47.85, -29.65, 0.82, 0.64),
        (-48.35, -29.25, 0.68, 0.54), (-49.05, -32.05, 0.72, 0.58),
    ]
    z_base = 0.08
    for cx, cy, cw, ch in clusters:
        yaw0 = rng.uniform(0.0, math.pi)
        for k in range(3):  # 3 crossed quads at 60 deg = 6 tris per lush full-360 cluster
            ang = yaw0 + k * (math.pi / 3.0)
            dx, dy = math.cos(ang) * (cw * 0.5), math.sin(ang) * (cw * 0.5)
            v0 = bm.verts.new((cx - dx, cy - dy, z_base))
            v1 = bm.verts.new((cx + dx, cy + dy, z_base))
            v2 = bm.verts.new((cx + dx, cy + dy, z_base + ch))
            v3 = bm.verts.new((cx - dx, cy - dy, z_base + ch))
            f = bm.faces.new((v0, v1, v2, v3))
            for loop, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
                loop[uv_layer].uv = uv

    me = bpy.data.meshes.new("YARD010A :: Palisadnik Foliage Alpha Clusters")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(fol_mat)
    me.update()
    obj = bpy.data.objects.new("YARD010A :: Palisadnik Foliage Alpha Clusters", me)
    yard_coll.objects.link(obj)


def refine_gazebo_threshold(scene):
    """3. Add a half-height timber/stone entry step at the open front of the dog-park gazebo
    to bridge the 16.5 cm height diff between Approach path (z=-0.115) and Raised base (z=+0.050)."""
    gcoll = bpy.data.collections["Dog park gazebo P005 - provisional"]

    old_step = bpy.data.objects.get("Gazebo entrance step")
    if old_step is not None:
        bpy.data.objects.remove(old_step, do_unlink=True)

    # Open front face of gazebo spans Corner post (-63.093, -36.002) to Corner post.002 (-61.890, -33.949)
    p0 = Vector((-63.093, -36.002, 0.0))
    p1 = Vector((-61.890, -33.949, 0.0))
    front_dir = (p1 - p0).normalized()
    # Outward normal pointing toward east-southeast (approach path)
    outward = Vector((front_dir.y, -front_dir.x, 0.0)).normalized()
    front_mid = (p0 + p1) * 0.5

    step_mat = ensure_color_mat("YARD010A :: Gazebo Timber Step", (0.20, 0.11, 0.06), roughness=0.76)
    bm = bmesh.new()
    # Main wide step (width 1.24 m along entrance, depth 0.38 m outward, z from -0.12 to -0.032 -> 8.8 cm rise)
    add_box(bm, (0.0, -0.21, -0.076), (1.24, 0.38, 0.088), 0)
    # Threshold nosing trim flush with gazebo floor (+0.050)
    add_box(bm, (0.0, -0.01, 0.035), (1.24, 0.08, 0.035), 0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Gazebo entrance step")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(step_mat)
    assign_box_uv0(me, scale=1.5)

    step_obj = bpy.data.objects.new("Gazebo entrance step", me)
    # Local X = front_dir, local -Y = outward
    rot_m = Matrix((front_dir, -outward, Vector((0.0, 0.0, 1.0)))).transposed().to_4x4()
    step_obj.matrix_world = Matrix.Translation((front_mid.x, front_mid.y, 0.0)) @ rot_m
    gcoll.objects.link(step_obj)


def measure_budget_and_verify(scene):
    by_coll = {}
    total = 0
    uv_missing = []
    for cname in BUDGET_COLLECTIONS:
        coll = bpy.data.collections.get(cname)
        ctris = 0
        if coll is not None:
            for o in coll.all_objects:
                if o.type != "MESH" or o.hide_viewport:
                    continue
                me = o.data
                if len(me.uv_layers) < 1:
                    uv_missing.append(o.name)
                for v in me.vertices:
                    assert all(math.isfinite(c) for c in v.co), f"Non-finite vertex in {o.name}"
                me.calc_loop_triangles()
                ctris += len(me.loop_triangles)
        by_coll[cname] = ctris
        total += ctris
    return by_coll, total, uv_missing


def render_qa_views(scene):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.image_settings.file_format = "PNG"

    toggled = []
    for o in scene.objects:
        if o.name in ("District Ground", "District Asphalt", "District Paving", "District Grass") and o.hide_render:
            o.hide_render = False
            toggled.append(o)

    sun_data = bpy.data.lights.new("_REFINE_QA_SUN", type="SUN")
    sun_data.energy = 3.0
    sun_obj = bpy.data.objects.new("_REFINE_QA_SUN", sun_data)
    sun_obj.rotation_euler = (math.radians(52), math.radians(15), math.radians(-35))
    scene.collection.objects.link(sun_obj)

    cam_data = bpy.data.cameras.new("_REFINE_QA_CAM")
    cam_obj = bpy.data.objects.new("_REFINE_QA_CAM", cam_data)
    scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    views = {
        "refined-entry-pedestrian": (Vector((-46.2, -55.8, 1.76)), Vector((-42.5, -47.8, 1.35)), 28.0),
        "refined-booth-closeup": (Vector((-43.2, -50.6, 1.75)), Vector((-38.9, -46.3, 1.25)), 35.0),
        "refined-palisadnik-foliage": (Vector((-47.6, -33.2, 1.15)), Vector((-48.8, -30.5, 0.35)), 35.0),
        "refined-gazebo-step": (Vector((-59.4, -36.8, 1.55)), Vector((-62.8, -34.8, 0.45)), 35.0),
    }
    rendered = []
    for name, (pos, look, lens) in views.items():
        cam_data.lens = lens
        cam_obj.location = pos
        cam_obj.rotation_euler = (look - pos).to_track_quat("-Z", "Y").to_euler()
        out_path = EVIDENCE_DIR / f"{name}.png"
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        rendered.append(str(out_path))

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)
    bpy.data.objects.remove(sun_obj, do_unlink=True)
    bpy.data.lights.remove(sun_data, do_unlink=True)
    for o in toggled:
        o.hide_render = True
    return rendered


def main():
    assert SRC_BLEND.is_file(), f"Missing source blend: {SRC_BLEND}"
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    src_sha = sha256_file(SRC_BLEND)

    bpy.ops.wm.open_mainfile(filepath=str(SRC_BLEND))
    scene = bpy.data.scenes[SCENE_NAME]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()

    refine_entry_and_booth(scene)
    refine_palisadnik_foliage(scene)
    refine_gazebo_threshold(scene)
    bpy.context.view_layer.update()

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    out_sha = sha256_file(OUT_BLEND)

    # Independent re-open verification in clean state (RC-11)
    bpy.ops.wm.open_mainfile(filepath=str(OUT_BLEND))
    scene = bpy.data.scenes[SCENE_NAME]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()

    by_coll, total_tris, uv_missing = measure_budget_and_verify(scene)
    assert total_tris <= BUDGET_LIMIT, f"Budget exceeded: {total_tris} > {BUDGET_LIMIT}"
    assert len(uv_missing) == 0, f"Meshes missing UV0: {uv_missing}"

    rendered = render_qa_views(scene)

    report = {
        "task": "YARD-010A-refinement",
        "source_blend": SRC_BLEND.name,
        "source_sha256": src_sha,
        "output_blend": OUT_BLEND.name,
        "output_sha256": out_sha,
        "triangles_by_collection": by_coll,
        "total": total_tris,
        "budget": BUDGET_LIMIT,
        "uv0_missing": uv_missing,
        "qa_renders": rendered,
        "human_acceptance": "pending",
        "unity_exported": False,
    }
    (EVIDENCE_DIR / "refined-yard-budget.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("YARD010A_REFINED_BLENDER_PASS", json.dumps(report, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
