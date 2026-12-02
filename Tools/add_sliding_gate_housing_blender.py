"""Add the dark-green corrugated sliding-gate housing box inside the dog park (per P001 2025 & P005-fence-zoom)
to DorogomilovoUnified.blend, verify budget <= 15 000 across the 4 YARD-010A collections,
and render closed + open-test Blender QA views (saving the gate in closed rest position).
"""
from pathlib import Path
import hashlib
import json
import math
import bpy
import bmesh
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
MASTER_BLEND = ROOT / "ArtSource" / "Blender" / "District" / "DorogomilovoUnified.blend"
EVIDENCE_DIR = ROOT / "Evidence" / "Sprint7CourtyardYard010A"

SCENE_NAME = "01 District unified"
ENTRY_COLL_NAME = "YARD010A R15 - entrance layout study"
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


def ensure_color_mat(name: str, rgb_linear, roughness=0.52, metallic=0.45):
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


def build_gate_housing(scene):
    """Build dark-green protective metal housing box extending into the dog park along the left-slide axis."""
    entry_coll = bpy.data.collections[ENTRY_COLL_NAME]
    old = bpy.data.objects.get("YARD010A :: Sliding Gate Housing Box")
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)

    # Gate runs from right (-43.703, -50.574) to left (-47.286, -48.445); slides left along axis into dog park
    p_right = Vector((-43.703, -50.574, 0.0))
    p_left = Vector((-47.286, -48.445, 0.0))
    axis = (p_left - p_right).normalized()
    yaw = math.atan2(axis.y, axis.x)

    box_len = 4.25      # accommodates full 4.17 m sliding gate leaf inside dog park
    box_w = 0.38        # outer width (clear inner channel ~0.30 m for 0.06 m gate leaf)
    box_h = 1.76        # top Z ~ 1.80 m (above 1.663 m gate top, matches P001 & P005-fence-zoom)
    wall_t = 0.04
    z_bottom = 0.04

    mat_green = ensure_color_mat("YARD010A :: Gate Housing Dark Green", (0.018, 0.095, 0.042), roughness=0.50, metallic=0.45)
    mat_frame = ensure_color_mat("YARD010A :: Gate Housing Frame", (0.08, 0.11, 0.09), roughness=0.45, metallic=0.65)

    bm = bmesh.new()
    # Local X in [0, box_len] goes deeper into dog park; X=0 is open entrance slot facing roadway
    # Two longitudinal side panels (protecting dogs from sliding leaf)
    add_box(bm, (box_len * 0.5, -(box_w - wall_t) * 0.5, z_bottom + box_h * 0.5), (box_len, wall_t, box_h), 0)
    add_box(bm, (box_len * 0.5, +(box_w - wall_t) * 0.5, z_bottom + box_h * 0.5), (box_len, wall_t, box_h), 0)
    # Closed back end cap inside dog park (at X = box_len)
    add_box(bm, (box_len - wall_t * 0.5, 0.0, z_bottom + box_h * 0.5), (wall_t, box_w, box_h), 0)
    # Top sloped/overhanging cap (keeps rain out & matches dark-green roof silhouette in P001)
    add_box(bm, (box_len * 0.5, 0.0, z_bottom + box_h + 0.025), (box_len + 0.06, box_w + 0.08, 0.05), 1)
    # Front portal frame posts flanking the open slot at X = 0
    add_box(bm, (0.03, -(box_w * 0.5 - 0.03), z_bottom + box_h * 0.5), (0.06, 0.06, box_h), 1)
    add_box(bm, (0.03, +(box_w * 0.5 - 0.03), z_bottom + box_h * 0.5), (0.06, 0.06, box_h), 1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("YARD010A :: Sliding Gate Housing Box")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_green)
    me.materials.append(mat_frame)
    assign_box_uv0(me, scale=1.0)

    obj = bpy.data.objects.new("YARD010A :: Sliding Gate Housing Box", me)
    # Start right at the left edge of the closed sliding gate, extending into the dog park
    start_pt = p_left - axis * 0.05
    obj.matrix_world = Matrix.Translation((start_pt.x, start_pt.y, 0.0)) @ Matrix.Rotation(yaw, 4, "Z")
    entry_coll.objects.link(obj)

    # Update gate root metadata with exact slide vector
    gate_root = scene.objects.get("Vehicle sliding gate root")
    if gate_root is not None:
        gate_root["slide_direction"] = "left_into_dogpark_housing"
        gate_root["slide_distance_m"] = 3.85
        gate_root["slide_axis_xy"] = [round(axis.x, 5), round(axis.y, 5)]
    return axis


def measure_budget(scene):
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
                if len(o.data.uv_layers) < 1:
                    uv_missing.append(o.name)
                o.data.calc_loop_triangles()
                ctris += len(o.data.loop_triangles)
        by_coll[cname] = ctris
        total += ctris
    return by_coll, total, uv_missing


def render_qa(scene, axis):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.image_settings.file_format = "PNG"

    toggled = []
    for o in scene.objects:
        if o.name in ("District Ground", "District Asphalt", "District Paving", "District Grass") and o.hide_render:
            o.hide_render = False
            toggled.append(o)

    sun_data = bpy.data.lights.new("_HOUSING_QA_SUN", type="SUN")
    sun_data.energy = 3.0
    sun_obj = bpy.data.objects.new("_HOUSING_QA_SUN", sun_data)
    sun_obj.rotation_euler = (math.radians(52), math.radians(15), math.radians(-35))
    scene.collection.objects.link(sun_obj)

    cam_data = bpy.data.cameras.new("_HOUSING_QA_CAM")
    cam_data.lens = 28.0
    cam_obj = bpy.data.objects.new("_HOUSING_QA_CAM", cam_data)
    scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    pos = Vector((-45.5, -56.5, 2.2))
    look = Vector((-47.8, -47.5, 1.1))
    cam_obj.location = pos
    cam_obj.rotation_euler = (look - pos).to_track_quat("-Z", "Y").to_euler()

    # 1. Closed view
    out_closed = EVIDENCE_DIR / "gate-housing-closed.png"
    scene.render.filepath = str(out_closed)
    bpy.ops.render.render(write_still=True)

    # 2. Temporarily slide gate 3.7 m into housing box + swing dog-park wicket inward -90 deg to verify motion
    gate_root = scene.objects["Vehicle sliding gate root"]
    dog_wicket = scene.objects.get("Wicket hinge pivot.003")
    orig_gate_loc = gate_root.location.copy()
    gate_root.location = orig_gate_loc + axis * 3.70
    if dog_wicket:
        orig_w_rot = dog_wicket.rotation_euler.copy()
        dog_wicket.rotation_euler.z -= math.radians(90.0)
    bpy.context.view_layer.update()

    out_open = EVIDENCE_DIR / "gate-housing-open-check.png"
    scene.render.filepath = str(out_open)
    bpy.ops.render.render(write_still=True)

    # Restore exact closed state
    gate_root.location = orig_gate_loc
    if dog_wicket:
        dog_wicket.rotation_euler = orig_w_rot
    bpy.context.view_layer.update()

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)
    bpy.data.objects.remove(sun_obj, do_unlink=True)
    bpy.data.lights.remove(sun_data, do_unlink=True)
    for o in toggled:
        o.hide_render = True
    return [str(out_closed), str(out_open)]


def main():
    assert MASTER_BLEND.is_file(), f"Missing master blend: {MASTER_BLEND}"
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(MASTER_BLEND))
    scene = bpy.data.scenes[SCENE_NAME]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()

    axis = build_gate_housing(scene)
    bpy.context.view_layer.update()

    by_coll, total, uv_missing = measure_budget(scene)
    assert total <= BUDGET_LIMIT, f"Budget exceeded: {total} > {BUDGET_LIMIT}"
    assert len(uv_missing) == 0, f"UV0 missing: {uv_missing}"

    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER_BLEND))
    new_sha = sha256_file(MASTER_BLEND)

    renders = render_qa(scene, axis)
    report = {
        "master_sha256": new_sha,
        "total_tris": total,
        "budget": BUDGET_LIMIT,
        "by_collection": by_coll,
        "uv0_missing": uv_missing,
        "renders": renders,
    }
    print("GATE_HOUSING_PASS", json.dumps(report, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
