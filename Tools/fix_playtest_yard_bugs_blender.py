"""Fix playtest bugs #2 and #3 in DorogomilovoUnified.blend (02.12.2026):
2. Mural & storks: remove standalone detached garage box (-41.5, -0.53); mount the 1:1 mural decal
   directly onto the real east-facing wall of the left garage section (GAR_F 2, ctr (-52.89, 6.14),
   facing House 4, left of boilerhouse 4s2) and place the two storks + rockery directly in front of it.
3. Ballerinas: move pedestal + footpath to the lawn directly opposite House 4 Entrance 05 V41
   (E5 = (10.78, 32.56) -> (-0.8, 38.8), facing Entrance 5), and replace the old blocky cylinder
   sculpture with a smooth, sculpted bronze ballerina pair matching PH-003 & ballerinas-location-user.jpg.
Also verifies 4-collection budget <= 15 000 and UV0 on 100% of visible meshes, and renders 2 QA views.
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
YARD_COLL_NAME = "Courtyard \u2014 YARD-010A (Ballerinas, Dog Park, Palisadnik)"
BUDGET_LIMIT = 15000
BUDGET_COLLECTIONS = [
    YARD_COLL_NAME,
    "Dog park gazebo P005 - provisional",
    "YARD010A :: Extended dog park fence candidate",
    "YARD010A R15 - entrance layout study",
]


def sha256_file(path: Path) -> str:
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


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


def add_tapered_limb(bm, p0, p1, r0, r1, segs=10, rings=4, cap=True):
    """Add a smooth tapered organic limb/torso segment between 3D points p0 and p1."""
    v0, v1 = Vector(p0), Vector(p1)
    axis = v1 - v0
    length = axis.length
    if length < 1e-4:
        return
    z_dir = axis.normalized()
    ref = Vector((0, 0, 1)) if abs(z_dir.z) < 0.9 else Vector((1, 0, 0))
    x_dir = z_dir.cross(ref).normalized()
    y_dir = z_dir.cross(x_dir).normalized()

    ring_verts = []
    for i in range(rings + 1):
        t = i / rings
        # Subtle organic bulge in the middle of limbs
        bulge = 1.0 + 0.08 * math.sin(math.pi * t)
        r = (r0 * (1.0 - t) + r1 * t) * bulge
        center = v0.lerp(v1, t)
        rv = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            pt = center + (x_dir * math.cos(ang) + y_dir * math.sin(ang)) * r
            rv.append(bm.verts.new(pt))
        ring_verts.append(rv)

    for i in range(rings):
        rA, rB = ring_verts[i], ring_verts[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((rA[s], rA[sn], rB[sn], rB[s]))
            f.smooth = True

    if cap:
        c0 = bm.verts.new(v0 - z_dir * (r0 * 0.35))
        c1 = bm.verts.new(v1 + z_dir * (r1 * 0.35))
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((ring_verts[0][sn], ring_verts[0][s], c0)).smooth = True
            bm.faces.new((ring_verts[-1][s], ring_verts[-1][sn], c1)).smooth = True


def add_sculpted_tutu(bm, center, axis_dir, r_inner, r_outer, segs=22, waves=14, amp=0.028):
    """Add a graceful ruffled multi-ring classical ballet tutu."""
    c = Vector(center)
    z_dir = Vector(axis_dir).normalized()
    ref = Vector((0, 0, 1)) if abs(z_dir.z) < 0.9 else Vector((1, 0, 0))
    x_dir = z_dir.cross(ref).normalized()
    y_dir = z_dir.cross(x_dir).normalized()

    radii = [r_inner, r_inner + (r_outer - r_inner) * 0.45, r_outer, r_outer * 0.97]
    z_offs = [0.02, 0.015, -0.025, -0.055]
    rings = []
    for ri, (rad, zoff) in enumerate(zip(radii, z_offs)):
        rv = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            ruffle = amp * math.sin(waves * ang) * (ri / 3.0)
            rad_mod = rad * (1.0 + 0.05 * math.cos(waves * ang) * (ri / 3.0))
            pt = c + (x_dir * math.cos(ang) + y_dir * math.sin(ang)) * rad_mod + z_dir * (zoff + ruffle)
            rv.append(bm.verts.new(pt))
        rings.append(rv)

    for ri in range(len(rings) - 1):
        rA, rB = rings[ri], rings[ri + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rA[s], rA[sn], rB[sn], rB[s])).smooth = True
    # Close underside back to waist
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((rings[-1][s], rings[-1][sn], rings[0][sn], rings[0][s])).smooth = True


def add_head_with_bun(bm, center, tilt_dir):
    """Smooth sculpted head with classic ballet chignon bun."""
    c = Vector(center)
    z_dir = Vector(tilt_dir).normalized()
    # Smooth ellipsoid head
    ret = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.078,
                                    matrix=Matrix.Translation(c) @ Matrix.Diagonal((0.88, 0.95, 1.12, 1.0)))
    for v in ret["verts"]:
        for f in v.link_faces:
            f.smooth = True
    # Ballet bun at back-top of head
    bun_c = c - Vector((0, 0.065, -0.055))
    ret2 = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.036,
                                     matrix=Matrix.Translation(bun_c))
    for v in ret2["verts"]:
        for f in v.link_faces:
            f.smooth = True


def build_smooth_ballerinas_mesh(mat):
    """Build graceful bronze ballerina pair matching PH-003 & ballerinas-location-user.jpg
    (one upright with hand on hip / adjusting, one bowing gracefully toward her pointe shoe)."""
    bm = bmesh.new()

    # Figure 1 (Standing upright ballerina, left side of pedestal, Z base = 0.0 on plate)
    # Standing leg (left) + slightly crossed pointe leg (right)
    add_tapered_limb(bm, (-0.28, 0.02, 0.00), (-0.27, 0.03, 0.36), 0.030, 0.044, segs=9, rings=3)  # calf L
    add_tapered_limb(bm, (-0.27, 0.03, 0.36), (-0.25, 0.02, 0.72), 0.044, 0.064, segs=9, rings=3)  # thigh L
    add_tapered_limb(bm, (-0.15, -0.06, 0.00), (-0.19, -0.03, 0.35), 0.028, 0.042, segs=9, rings=3) # calf R (pointe)
    add_tapered_limb(bm, (-0.19, -0.03, 0.35), (-0.20, 0.00, 0.72), 0.042, 0.062, segs=9, rings=3)  # thigh R
    # Pelvis, waist, torso, neck
    add_tapered_limb(bm, (-0.23, 0.01, 0.68), (-0.23, 0.01, 0.86), 0.088, 0.064, segs=10, rings=3)
    add_tapered_limb(bm, (-0.23, 0.01, 0.85), (-0.24, 0.00, 1.12), 0.064, 0.095, segs=10, rings=3)
    add_tapered_limb(bm, (-0.24, 0.00, 1.11), (-0.24, -0.02, 1.21), 0.040, 0.034, segs=8, rings=2)
    add_head_with_bun(bm, (-0.24, -0.04, 1.29), (0, -0.2, 1))
    # Graceful arms (curved toward waist/tutu, matching PH-003)
    add_tapered_limb(bm, (-0.33, 0.00, 1.09), (-0.39, -0.06, 0.92), 0.030, 0.024, segs=8, rings=2)
    add_tapered_limb(bm, (-0.39, -0.06, 0.92), (-0.30, -0.10, 0.80), 0.024, 0.018, segs=8, rings=2)
    add_tapered_limb(bm, (-0.15, 0.00, 1.09), (-0.10, -0.07, 0.93), 0.030, 0.024, segs=8, rings=2)
    add_tapered_limb(bm, (-0.10, -0.07, 0.93), (-0.17, -0.11, 0.80), 0.024, 0.018, segs=8, rings=2)
    # Ruffled tutu 1
    add_sculpted_tutu(bm, (-0.23, 0.01, 0.78), (0.04, -0.06, 1.0), 0.07, 0.34, segs=22, waves=14, amp=0.025)

    # Figure 2 (Bowing ballerina, right side of pedestal, bending forward toward her ankle)
    # Legs planted wide in graceful plie/stretch
    add_tapered_limb(bm, (0.08, -0.10, 0.00), (0.14, -0.04, 0.36), 0.028, 0.042, segs=9, rings=3)
    add_tapered_limb(bm, (0.14, -0.04, 0.36), (0.24, 0.04, 0.70), 0.042, 0.064, segs=9, rings=3)
    add_tapered_limb(bm, (0.34, 0.08, 0.00), (0.32, 0.07, 0.36), 0.030, 0.044, segs=9, rings=3)
    add_tapered_limb(bm, (0.32, 0.07, 0.36), (0.28, 0.06, 0.72), 0.044, 0.064, segs=9, rings=3)
    # Bent torso arching forward-left toward standing ballerina (matching ballerinas-location-user.jpg)
    add_tapered_limb(bm, (0.26, 0.05, 0.70), (0.13, -0.02, 0.80), 0.085, 0.064, segs=10, rings=3)
    add_tapered_limb(bm, (0.13, -0.02, 0.80), (-0.02, -0.08, 0.76), 0.064, 0.088, segs=10, rings=3)
    add_tapered_limb(bm, (-0.02, -0.08, 0.76), (-0.09, -0.10, 0.72), 0.038, 0.034, segs=8, rings=2)
    add_head_with_bun(bm, (-0.15, -0.11, 0.68), (-1, -0.2, -0.3))
    # Arms reaching down gracefully toward her pointe shoe
    add_tapered_limb(bm, (0.00, -0.12, 0.74), (0.04, -0.14, 0.50), 0.028, 0.022, segs=8, rings=2)
    add_tapered_limb(bm, (0.04, -0.14, 0.50), (0.09, -0.11, 0.28), 0.022, 0.017, segs=8, rings=2)
    add_tapered_limb(bm, (0.01, -0.03, 0.74), (0.08, -0.04, 0.48), 0.028, 0.022, segs=8, rings=2)
    add_tapered_limb(bm, (0.08, -0.04, 0.48), (0.12, -0.06, 0.28), 0.022, 0.017, segs=8, rings=2)
    # Tilted dramatic upturned tutu on bowing ballerina (signature silhouette on PH-003!)
    add_sculpted_tutu(bm, (0.25, 0.05, 0.76), (0.72, 0.22, 0.66), 0.07, 0.38, segs=22, waves=14, amp=0.030)

    # Circular dark bronze base plate resting on top of the pink granite pedestal (PH-003)
    ret_plate = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28,
                                      radius1=0.58, radius2=0.55, depth=0.045,
                                      matrix=Matrix.Translation((0.0, 0.0, 0.022)))
    for v in ret_plate["verts"]:
        for f in v.link_faces:
            f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("YARD010A :: Ballerinas Sculpture Smooth")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    assign_box_uv0(me, scale=1.5)
    return me


def fix_mural_and_storks(scene):
    """Remove detached standalone mural garage box (-41.5, -0.53); mount 1:1 mural directly on
    the east-facing wall of the left garage section (GAR_F 2, ctr (-52.89, 6.14), facing House 4)
    and move storks + rockery right in front of that real garage wall."""
    yard_coll = bpy.data.collections[YARD_COLL_NAME]

    # Remove old standalone detached garage wall & roof
    for old_nm in ("YARD010A :: Mural Garage Wall", "YARD010A :: Mural Garage Roof", "YARD010A :: Mural Wall Decal"):
        o = bpy.data.objects.get(old_nm)
        if o is not None:
            bpy.data.objects.remove(o, do_unlink=True)

    # Real left garage section east-facing wall (GAR_F 2):
    # ctr = (-52.89, 6.14), outward normal toward House 4 = (+0.8944, -0.4472, 0)
    wall_n = Vector((0.8944, -0.4472, 0.0)).normalized()
    wall_t = Vector((wall_n.y, -wall_n.x, 0.0)).normalized()  # along the wall (rightward when facing wall)
    # Place mural on the right/north portion of this 11m garage wall, right next to 4s2
    wall_ctr = Vector((-52.89, 6.14, 0.0)) + wall_n * 0.04  # 4 cm proud of garage wall (no z-fighting)

    mural_mat = bpy.data.materials["YARD010A :: Palisadnik Mural Wall"]
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    w_half = 2.75   # 5.5 m wide mural panel on the garage wall
    z0, z1 = 0.05, 2.28
    v0 = bm.verts.new(wall_ctr - wall_t * w_half + Vector((0, 0, z0)))
    v1 = bm.verts.new(wall_ctr + wall_t * w_half + Vector((0, 0, z0)))
    v2 = bm.verts.new(wall_ctr + wall_t * w_half + Vector((0, 0, z1)))
    v3 = bm.verts.new(wall_ctr - wall_t * w_half + Vector((0, 0, z1)))
    f = bm.faces.new((v0, v1, v2, v3))
    for loop, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
        loop[uv_layer].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("YARD010A :: Mural Wall Decal")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mural_mat)
    mural_obj = bpy.data.objects.new("YARD010A :: Mural Wall Decal", me)
    yard_coll.objects.link(mural_obj)

    # Relocate existing storks & rockery directly in front of the new mural (idempotent!)
    new_stork_ctr = wall_ctr + wall_n * 0.72
    storks_ref = bpy.data.objects.get("YARD010A :: Storks White Body")
    if storks_ref is not None:
        spts = [storks_ref.matrix_world @ Vector(c) for c in storks_ref.bound_box]
        cur_ctr = Vector((0.5 * (min(p.x for p in spts) + max(p.x for p in spts)),
                          0.5 * (min(p.y for p in spts) + max(p.y for p in spts)), 0.0))
        if (cur_ctr - new_stork_ctr).xy.length > 1.5:
            new_yaw = math.atan2(wall_n.y, wall_n.x)
            rot_delta = Matrix.Rotation(new_yaw - (-0.52), 4, "Z")
            for snm in ("YARD010A :: Storks White Body", "YARD010A :: Storks Black Wings",
                        "YARD010A :: Storks Red Legs Beaks", "YARD010A :: Palisadnik Rockery"):
                so = bpy.data.objects.get(snm)
                if so is None:
                    continue
                old_z = so.matrix_world.translation.z
                shift = Matrix.Translation((new_stork_ctr.x, new_stork_ctr.y, 0.0)) @ rot_delta @ Matrix.Translation((-cur_ctr.x, -cur_ctr.y, 0.0))
                so.matrix_world = shift @ so.matrix_world
                so.matrix_world.translation.z = old_z


def fix_ballerinas_at_entrance5(scene):
    """Move Ballerinas pedestal + footpath to the lawn directly opposite House 4 Entrance 05 V41,
    and replace the old blocky sculpture with the new smooth sculpted ballerina pair."""
    # Entrance 05 V41 is at (10.78, 32.56); outward into courtyard = (-0.863, +0.506)
    # Lawn opposite Entrance 5 (across the ~8m drive, right of exit): (-1.2, 38.6)
    target_xy = Vector((-1.2, 38.6, 0.0))
    old_ped = bpy.data.objects["YARD010A :: Ballerinas Pedestal"]
    old_pts = [old_ped.matrix_world @ Vector(c) for c in old_ped.bound_box]
    old_ctr = Vector((
        0.5 * (min(p.x for p in old_pts) + max(p.x for p in old_pts)),
        0.5 * (min(p.y for p in old_pts) + max(p.y for p in old_pts)),
        0.0,
    ))
    delta = target_xy - old_ctr

    for nm in ("YARD010A :: Ballerinas Pedestal", "YARD010A :: Ballerinas Footpath"):
        o = bpy.data.objects.get(nm)
        if o is not None:
            o.matrix_world = Matrix.Translation(delta) @ o.matrix_world

    # Replace blocky sculpture with new smooth sculpted mesh positioned right on top of the granite pedestal
    sculp = bpy.data.objects["YARD010A :: Ballerinas Sculpture"]
    bronze_mat = sculp.data.materials[0] if sculp.data.materials else bpy.data.materials["YARD010A :: Dark Bronze Patina"]
    new_me = build_smooth_ballerinas_mesh(bronze_mat)
    sculp.data = new_me
    # Pedestal top Z is 0.76 m; face toward Entrance 5 (+0.863, -0.506)
    face_yaw = math.atan2(-0.506, 0.863) + math.pi * 0.5
    sculp.matrix_world = Matrix.Translation((target_xy.x, target_xy.y, 0.76)) @ Matrix.Rotation(face_yaw, 4, "Z")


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


def render_qa(scene):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.image_settings.file_format = "PNG"

    toggled = []
    for o in scene.objects:
        if o.name in ("District Ground", "District Asphalt", "District Paving", "District Grass") and o.hide_render:
            o.hide_render = False
            toggled.append(o)

    sun_data = bpy.data.lights.new("_FIX_QA_SUN", type="SUN")
    sun_data.energy = 3.0
    sun_obj = bpy.data.objects.new("_FIX_QA_SUN", sun_data)
    sun_obj.rotation_euler = (math.radians(52), math.radians(15), math.radians(-35))
    scene.collection.objects.link(sun_obj)

    cam_data = bpy.data.cameras.new("_FIX_QA_CAM")
    cam_data.lens = 35.0
    cam_obj = bpy.data.objects.new("_FIX_QA_CAM", cam_data)
    scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    views = {
        "fix-ballerinas-e5": (Vector((3.2, 35.8, 1.75)), Vector((-1.2, 38.6, 1.25)), 38.0),
        "fix-mural-garage-storks": (Vector((-46.8, 3.0, 1.65)), Vector((-52.8, 6.1, 1.15)), 35.0),
    }
    renders = []
    for name, (pos, look, lens) in views.items():
        cam_data.lens = lens
        cam_obj.location = pos
        cam_obj.rotation_euler = (look - pos).to_track_quat("-Z", "Y").to_euler()
        out = EVIDENCE_DIR / f"{name}.png"
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        renders.append(str(out))

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)
    bpy.data.objects.remove(sun_obj, do_unlink=True)
    bpy.data.lights.remove(sun_data, do_unlink=True)
    for o in toggled:
        o.hide_render = True
    return renders


def main():
    assert MASTER_BLEND.is_file(), f"Missing {MASTER_BLEND}"
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(MASTER_BLEND))
    scene = bpy.data.scenes[SCENE_NAME]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()

    fix_mural_and_storks(scene)
    fix_ballerinas_at_entrance5(scene)
    bpy.context.view_layer.update()

    by_coll, total, uv_missing = measure_budget(scene)
    assert total <= BUDGET_LIMIT, f"Budget exceeded: {total} > {BUDGET_LIMIT}"
    assert len(uv_missing) == 0, f"UV0 missing: {uv_missing}"

    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER_BLEND))
    new_sha = sha256_file(MASTER_BLEND)
    renders = render_qa(scene)
    print("PLAYTEST_FIX_BLENDER_PASS", json.dumps({
        "master_sha256": new_sha, "total_tris": total, "budget": BUDGET_LIMIT,
        "by_collection": by_coll, "uv0_missing": uv_missing, "renders": renders
    }, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
