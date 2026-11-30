"""Mount scene '02 Facade 5 V41' into '01 District unified' cleanly and reproducibly.

Fixes all three defects of the prior intermediate candidate:
1. Evaluates scene '02 Facade 5 V41' view layer before reading object world matrices
   so all 894 meshes (883 with non-identity transforms) keep their exact world poses.
2. Cuts the main house rear wall ('Бережковская набережная 4', face index 1) strictly
   within the confirmed section span x in [-5.25, 12.50], z in [0.0, 30.35], and splits
   continuous rear plinth/pipe/cornice/grass strips cleanly at the section boundaries.
3. Removes overlapping procedural rear-wall window assemblies as whole 3D clusters
   (zero half-sliced crossing faces, zero blocked apertures, zero duplicate Entrance 5).
"""
from pathlib import Path
import hashlib
import json
import os
import shutil
import bpy
import bmesh
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
DISTRICT_DIR = ROOT / "ArtSource" / "Blender" / "District"
EVIDENCE_DIR = ROOT / "Evidence" / "Sprint4UnifiedV41Mount20261130"
BACKUP_DIR = EVIDENCE_DIR / "before"

CANONICAL_UNIFIED = DISTRICT_DIR / "DorogomilovoUnified.blend"
CANONICAL_REPORT = ROOT / "Evidence" / "DorogomilovoUnified.json"
BACKUP_BLEND = BACKUP_DIR / "DorogomilovoUnified.before-v41-mount.blend"
BACKUP_REPORT = BACKUP_DIR / "DorogomilovoUnified.before-v41-mount.json"
EXPECTED_BASELINE_SHA256 = "838cfe07e06e6227167f53f7cbcffac436bb0b232a68cddbb6c8cc225daaf22a"

SECTION_X_LEFT = -5.25
SECTION_X_RIGHT = 12.50
SECTION_Z_BOTTOM = 0.0
SECTION_Z_TOP = 30.35

APRON_X_LEFT = -4.20
APRON_X_RIGHT = 2.80
APRON_Y_FRONT = -2.74
APRON_Y_BACK = 0.0
APRON_Z_TOP = 0.145917594
PASSAGE_HALF_WIDTH = 0.925
PASSAGE_RAMP_Y_FRONT = -3.20
PASSAGE_RAMP_Z_FRONT = 0.045

LAWN_X_LEFT = -4.20
LAWN_X_RIGHT = -3.195
LAWN_Y_FRONT = -1.18
LAWN_Y_BACK = -0.42

HOUSE_OSM_ID = "way/35815252"
SCENE_DISTRICT = "01 District unified"
SCENE_V41 = "02 Facade 5 V41"
ARCHIVE_COLLECTION_NAME = "Archive \u2014 replaced district geometry"
OLD_E5_COLLECTION_NAME = "Entrance 5 \u2014 V14"
OLD_E5_PAVING_NAME = "House4 entrance 05 \u2014 Paving"
MOUNT_COLLECTION_NAME = "Facade 5 \u2014 V41 mounted"

PROCEDURAL_WINDOW_OBJECTS = (
    "House4 facade \u2014 Recess",
    "House4 facade \u2014 Glass pale",
    "House4 facade \u2014 Curtain",
    "House4 facade \u2014 Brown frame",
    "House4 facade \u2014 Frame",
    "House4 facade \u2014 Glass dark",
    "House4 facade \u2014 Frame white",
    "House4 facade \u2014 Glass",
    "House4 facade \u2014 Metal",
)

BRICK_WORLD_X_MATERIALS = (
    "Rear06 single buff brick palette \u2014 lighting uncalibrated",
    "Rear lower wall right peach plinth",
)


def sha256_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def ensure_baseline_backup() -> str:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    if not BACKUP_BLEND.exists():
        assert CANONICAL_UNIFIED.exists(), "Missing DorogomilovoUnified.blend"
        shutil.copy2(CANONICAL_UNIFIED, BACKUP_BLEND)
    if not BACKUP_REPORT.exists() and CANONICAL_REPORT.exists():
        shutil.copy2(CANONICAL_REPORT, BACKUP_REPORT)
    digest = sha256_file(BACKUP_BLEND)
    assert digest == EXPECTED_BASELINE_SHA256, (
        "Baseline backup SHA-256 mismatch: got {0}, expected {1}".format(
            digest, EXPECTED_BASELINE_SHA256
        )
    )
    return digest


def bbox_center_world(obj) -> Vector:
    pts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    return sum(pts, Vector((0.0, 0.0, 0.0))) / 8.0


def compute_mount_frame(scene):
    house = next(o for o in scene.objects if o.get("osm_id") == HOUSE_OSM_ID)
    doors = {
        idx: bpy.data.objects["House4 entrance {0:02d} \u2014 Door".format(idx)]
        for idx in range(1, 7)
    }
    axis = bbox_center_world(doors[6]) - bbox_center_world(doors[1])
    axis.z = 0.0
    axis.normalize()

    rear = Vector((-axis.y, axis.x, 0.0))
    if rear.dot(bbox_center_world(doors[5]) - bbox_center_world(house)) < 0.0:
        rear = -rear
    right = Vector((-rear.y, rear.x, 0.0))

    rear_face = None
    for poly in house.data.polygons:
        world_normal = (house.matrix_world.to_3x3() @ poly.normal).normalized()
        if world_normal.dot(rear) > 0.999:
            rear_face = poly
            break
    assert rear_face is not None, "Could not locate rear wall face on House 4"

    d5_center = bbox_center_world(doors[5])
    sample_vert = house.matrix_world @ house.data.vertices[rear_face.vertices[0]].co
    wall_offset = (sample_vert - d5_center).dot(rear)

    origin = Vector((d5_center.x, d5_center.y, 0.0)) + rear * wall_offset
    origin.z = 0.0
    rot = Matrix((right, -rear, Vector((0.0, 0.0, 1.0)))).transposed().to_4x4()
    mount_matrix = Matrix.Translation(origin) @ rot
    return house, rear_face.index, mount_matrix, origin, right, rear


def archive_object(obj, archive_coll):
    for coll in list(obj.users_collection):
        coll.objects.unlink(obj)
    if obj.name not in archive_coll.objects:
        archive_coll.objects.link(obj)


def archive_superseded_entrance5(scene, archive_coll) -> dict:
    archived_counts = {"entrance5_v14_meshes": 0, "paving_archived": False}
    old_e5 = bpy.data.collections.get(OLD_E5_COLLECTION_NAME)
    if old_e5 is not None:
        objs = list(old_e5.all_objects)
        for obj in objs:
            archive_object(obj, archive_coll)
            if obj.type == "MESH":
                archived_counts["entrance5_v14_meshes"] += 1
        if old_e5.name in scene.collection.children:
            scene.collection.children.unlink(old_e5)

    paving = scene.objects.get(OLD_E5_PAVING_NAME)
    if paving is not None:
        archive_object(paving, archive_coll)
        archived_counts["paving_archived"] = True

    archive_coll.hide_viewport = True
    archive_coll.hide_render = True
    return archived_counts


def make_rotated_brick_materials(origin: Vector, right: Vector, u0_wall: float) -> dict:
    """Create unified-scene copies of V41 brick materials aligned to House 4 'Light brick'
    palette (RC-05 single House 4 brick base) and phase-locked to wall UV u(x), v(z),
    leaving review scene '02 Facade 5 V41' materials completely untouched.
    """
    light_brick = bpy.data.materials.get("Light brick")
    lb_tex = None
    lb_bump = None
    lb_bsdf = None
    if light_brick and light_brick.node_tree:
        lb_tex = next((n for n in light_brick.node_tree.nodes if n.type == "TEX_BRICK"), None)
        lb_bump = next((n for n in light_brick.node_tree.nodes if n.type == "BUMP"), None)
        lb_bsdf = next((n for n in light_brick.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)

    remapped = {}
    for mat_name in BRICK_WORLD_X_MATERIALS:
        src_mat = bpy.data.materials.get(mat_name)
        if src_mat is None or not src_mat.node_tree:
            continue
        dst_mat = src_mat.copy()
        dst_mat.name = mat_name + " (unified)"
        nt = dst_mat.node_tree
        nodes = nt.nodes
        links = nt.links

        if lb_tex is not None:
            dst_tex = next((n for n in nodes if n.type == "TEX_BRICK"), None)
            if dst_tex is not None:
                for sock_name in ("Color1", "Color2", "Mortar", "Scale", "Mortar Size", "Mortar Smooth", "Bias", "Brick Width", "Row Height"):
                    dst_tex.inputs[sock_name].default_value = lb_tex.inputs[sock_name].default_value
        if lb_bump is not None:
            dst_bump = next((n for n in nodes if n.type == "BUMP"), None)
            if dst_bump is not None:
                dst_bump.inputs["Strength"].default_value = lb_bump.inputs["Strength"].default_value
                dst_bump.inputs["Distance"].default_value = lb_bump.inputs["Distance"].default_value
        if lb_bsdf is not None:
            dst_bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
            if dst_bsdf is not None:
                dst_bsdf.inputs["Roughness"].default_value = lb_bsdf.inputs["Roughness"].default_value

        combine_node = next((n for n in nodes if n.type == "COMBXYZ"), None)
        geo_node = next((n for n in nodes if n.type == "NEW_GEOMETRY"), None)
        if combine_node is not None and geo_node is not None:
            for lk in list(links):
                if lk.to_node == combine_node and lk.to_socket.name == "X":
                    links.remove(lk)
            sub_node = nodes.new("ShaderNodeVectorMath")
            sub_node.operation = "SUBTRACT"
            sub_node.inputs[1].default_value = (origin.x, origin.y, origin.z)

            dot_node = nodes.new("ShaderNodeVectorMath")
            dot_node.operation = "DOT_PRODUCT"
            dot_node.inputs[1].default_value = (right.x, right.y, right.z)

            phase_node = nodes.new("ShaderNodeMath")
            phase_node.operation = "SUBTRACT"
            phase_node.inputs[0].default_value = u0_wall

            links.new(geo_node.outputs["Position"], sub_node.inputs[0])
            links.new(sub_node.outputs["Vector"], dot_node.inputs[0])
            links.new(dot_node.outputs["Value"], phase_node.inputs[1])
            links.new(phase_node.outputs["Value"], combine_node.inputs["X"])
        remapped[src_mat] = dst_mat
    return remapped


def build_apron_and_ramp_mesh(mesh_data):
    """Build closed watertight apron [-4.20, 2.80] x [-2.74, 0.0] around Q07 lawn
    plus a 1.85 m curb-gap threshold ramp [-0.925, 0.925] x [-3.20, -2.74].
    """
    bm = bmesh.new()

    def add_box(x0, x1, y0, y1, z0, z1):
        verts = [
            bm.verts.new((x0, y0, z0)),
            bm.verts.new((x1, y0, z0)),
            bm.verts.new((x1, y1, z0)),
            bm.verts.new((x0, y1, z0)),
            bm.verts.new((x0, y0, z1)),
            bm.verts.new((x1, y0, z1)),
            bm.verts.new((x1, y1, z1)),
            bm.verts.new((x0, y1, z1)),
        ]
        quads = (
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        )
        for q in quads:
            bm.faces.new([verts[i] for i in q])

    # Three rectangles decompose [-4.20, 2.80] x [-2.74, 0.0] minus Q07 [-4.20, -3.195] x [-1.18, -0.42]:
    # 1. Front strip across full width: y in [-2.74, -1.18]
    add_box(APRON_X_LEFT, APRON_X_RIGHT, APRON_Y_FRONT, LAWN_Y_FRONT, 0.0, APRON_Z_TOP)
    # 2. Right main apron block from Q07 right edge to +2.80: x in [-3.195, 2.80], y in [-1.18, 0.0]
    add_box(LAWN_X_RIGHT, APRON_X_RIGHT, LAWN_Y_FRONT, APRON_Y_BACK, 0.0, APRON_Z_TOP)
    # 3. Rear strip behind Q07 up to boarded windows: x in [-4.20, -3.195], y in [-0.42, 0.0]
    add_box(LAWN_X_LEFT, LAWN_X_RIGHT, LAWN_Y_BACK, APRON_Y_BACK, 0.0, APRON_Z_TOP)

    # Sloped pedestrian ramp through the 1.85 m curb gap [-0.925, +0.925] x [-3.20, -2.74]
    rv = [
        bm.verts.new((-PASSAGE_HALF_WIDTH, PASSAGE_RAMP_Y_FRONT, 0.0)),
        bm.verts.new((PASSAGE_HALF_WIDTH, PASSAGE_RAMP_Y_FRONT, 0.0)),
        bm.verts.new((PASSAGE_HALF_WIDTH, APRON_Y_FRONT, 0.0)),
        bm.verts.new((-PASSAGE_HALF_WIDTH, APRON_Y_FRONT, 0.0)),
        bm.verts.new((-PASSAGE_HALF_WIDTH, PASSAGE_RAMP_Y_FRONT, PASSAGE_RAMP_Z_FRONT)),
        bm.verts.new((PASSAGE_HALF_WIDTH, PASSAGE_RAMP_Y_FRONT, PASSAGE_RAMP_Z_FRONT)),
        bm.verts.new((PASSAGE_HALF_WIDTH, APRON_Y_FRONT, APRON_Z_TOP)),
        bm.verts.new((-PASSAGE_HALF_WIDTH, APRON_Y_FRONT, APRON_Z_TOP)),
    ]
    for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([rv[i] for i in q])

    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh_data)
    mesh_data.update()
    bm.free()


def add_local_box_object(name: str, bounds, material, collection, mount_matrix: Matrix):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [
        bm.verts.new((x0, y0, z0)),
        bm.verts.new((x1, y0, z0)),
        bm.verts.new((x1, y1, z0)),
        bm.verts.new((x0, y1, z0)),
        bm.verts.new((x0, y0, z1)),
        bm.verts.new((x1, y0, z1)),
        bm.verts.new((x1, y1, z1)),
        bm.verts.new((x0, y1, z1)),
    ]
    for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([verts[i] for i in q])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    mesh.update()
    bm.free()
    if material is not None:
        mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    obj.matrix_world = mount_matrix.copy()
    collection.objects.link(obj)
    return obj


def mount_v41_objects(s1, s2, mount_matrix: Matrix, origin: Vector, right: Vector, u0_wall: float) -> dict:
    # CRITICAL: evaluate s2 actively before reading any matrix_world
    bpy.context.window.scene = s2
    bpy.context.view_layer.update()

    identity4 = Matrix.Identity(4)
    captured = []
    non_identity = 0
    for src in s2.objects:
        if src.type != "MESH":
            continue
        mw = src.matrix_world.copy()
        if sum(abs(val) for row in (mw - identity4) for val in row) > 1e-6:
            non_identity += 1
        src_colls = [c.name for c in src.users_collection]
        captured.append((src, mw, src_colls))

    assert len(captured) == 894, "Expected 894 meshes in 02 Facade 5 V41, got {0}".format(len(captured))
    assert non_identity >= 880, "Evaluated matrix_world check failed: only {0} non-identity".format(non_identity)

    bpy.context.window.scene = s1
    bpy.context.view_layer.update()

    root_coll = bpy.data.collections.new(MOUNT_COLLECTION_NAME)
    s1.collection.children.link(root_coll)
    sub_colls = {}

    def get_subcoll(label: str):
        if label not in sub_colls:
            c = bpy.data.collections.new("V41 \u2014 " + label)
            root_coll.children.link(c)
            sub_colls[label] = c
        return sub_colls[label]

    mat_remap = make_rotated_brick_materials(origin, right, u0_wall)
    entry_masonry_mat = None
    mounted_count = 0

    for src, src_mw, src_colls in captured:
        dst = src.copy()
        dst.data = src.data.copy()
        dst.name = "V41 :: " + src.name
        dst.parent = None
        dst.matrix_world = mount_matrix @ src_mw

        for slot in dst.material_slots:
            if slot.material in mat_remap:
                slot.material = mat_remap[slot.material]
            if slot.material and slot.material.name.startswith("House4 entry uniform painted masonry"):
                entry_masonry_mat = slot.material

        if src.name == "Ground proxy":
            build_apron_and_ramp_mesh(dst.data)
            paving_mat = bpy.data.materials.get("Paving")
            if paving_mat is not None and len(dst.data.materials) > 0:
                dst.data.materials[0] = paving_mat
        elif src.name == "Q07 local lawn proxy":
            for v in dst.data.vertices:
                if v.co.z < 0.06:
                    v.co.z = 0.0
            dst.data.update()

        group_label = src_colls[0] if src_colls and src_colls[0] != "Scene Collection" else "Entry5 entrance and Q07"
        get_subcoll(group_label).objects.link(dst)
        mounted_count += 1

    # Close the tiny [x=-1.90..-1.765, z=3.54..3.72] & [x=-1.765..+1.90, z=3.712..3.72] header seam
    header_coll = get_subcoll("Facade and openings")
    add_local_box_object(
        "V41 :: Entry5 canopy left header closure",
        (-1.90, -1.765, 0.0, 0.30, 3.54, 3.72),
        entry_masonry_mat,
        header_coll,
        mount_matrix,
    )
    add_local_box_object(
        "V41 :: Entry5 canopy top header closure",
        (-1.765, 1.90, 0.0, 0.30, 3.712, 3.72),
        entry_masonry_mat,
        header_coll,
        mount_matrix,
    )
    mounted_count += 2

    bpy.context.view_layer.update()
    return {
        "source_v41_meshes": len(captured),
        "source_non_identity_matrices": non_identity,
        "mounted_meshes_total": mounted_count,
        "remapped_brick_materials": [m.name for m in mat_remap.values()],
    }


def cut_main_house_rear_wall(house, rear_face_index: int, mount_matrix: Matrix) -> dict:
    m_inv = mount_matrix.inverted()
    mw = house.matrix_world
    mw_inv = mw.inverted()

    bm = bmesh.new()
    bm.from_mesh(house.data)
    bm.faces.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.active

    target_face = bm.faces[rear_face_index]
    mat_idx = target_face.material_index

    corners = []
    for loop in target_face.loops:
        p_local = m_inv @ (mw @ loop.vert.co)
        uv = loop[uv_layer].uv.copy() if uv_layer is not None else Vector((0.0, 0.0))
        corners.append((loop.vert, p_local, uv))

    xs = [c[1].x for c in corners]
    zs = [c[1].z for c in corners]
    x_min, x_max = min(xs), max(xs)
    z_min, z_max = min(zs), max(zs)
    assert abs(z_min - SECTION_Z_BOTTOM) < 1e-3 and abs(z_max - SECTION_Z_TOP) < 1e-3, (
        "Unexpected rear wall Z bounds: [{0}, {1}]".format(z_min, z_max)
    )
    assert x_min < SECTION_X_LEFT < SECTION_X_RIGHT < x_max

    # Determine linear UV mapping u(x), v(z) from original face corners
    c_xmin = min(corners, key=lambda c: c[1].x + c[1].z)
    c_xmax = max(corners, key=lambda c: c[1].x - c[1].z)
    c_zmax = max(corners, key=lambda c: c[1].z - c[1].x)
    du_dx = (c_xmax[2].x - c_xmin[2].x) / (c_xmax[1].x - c_xmin[1].x)
    dv_dz = (c_zmax[2].y - c_xmin[2].y) / (c_zmax[1].z - c_xmin[1].z)
    u0 = c_xmin[2].x - du_dx * c_xmin[1].x
    v0 = c_xmin[2].y - dv_dz * c_xmin[1].z

    def uv_at(x_val: float, z_val: float) -> Vector:
        return Vector((u0 + du_dx * x_val, v0 + dv_dz * z_val))

    def vert_for_corner(target_x: float, target_z: float):
        for v_existing, p_loc, _ in corners:
            if abs(p_loc.x - target_x) < 1e-4 and abs(p_loc.z - target_z) < 1e-4:
                return v_existing
        world_pt = mount_matrix @ Vector((target_x, 0.0, target_z))
        return bm.verts.new(mw_inv @ world_pt)

    v_l_bot = vert_for_corner(x_min, z_min)
    v_l_top = vert_for_corner(x_min, z_max)
    v_r_bot = vert_for_corner(x_max, z_min)
    v_r_top = vert_for_corner(x_max, z_max)

    v_cut_l_bot = vert_for_corner(SECTION_X_LEFT, z_min)
    v_cut_l_top = vert_for_corner(SECTION_X_LEFT, z_max)
    v_cut_r_bot = vert_for_corner(SECTION_X_RIGHT, z_min)
    v_cut_r_top = vert_for_corner(SECTION_X_RIGHT, z_max)

    bmesh.ops.delete(bm, geom=[target_face], context="FACES_ONLY")

    # Winding so normal points along -Y_mount (+rear into courtyard):
    # (x0, 0, z0) -> (x1, 0, z0) -> (x1, 0, z1) -> (x0, 0, z1) gives (x1-x0,0,0) x (0,0,z1-z0) = (0, -(x1-x0)(z1-z0), 0)
    quad_specs = [
        ((v_l_bot, x_min, z_min), (v_cut_l_bot, SECTION_X_LEFT, z_min), (v_cut_l_top, SECTION_X_LEFT, z_max), (v_l_top, x_min, z_max)),
        ((v_cut_r_bot, SECTION_X_RIGHT, z_min), (v_r_bot, x_max, z_min), (v_r_top, x_max, z_max), (v_cut_r_top, SECTION_X_RIGHT, z_max)),
    ]
    for spec in quad_specs:
        f_new = bm.faces.new([item[0] for item in spec])
        f_new.material_index = mat_idx
        if uv_layer is not None:
            for loop, item in zip(f_new.loops, spec):
                loop[uv_layer].uv = uv_at(item[1], item[2])

    bm.normal_update()
    for f_check in bm.faces[-2:]:
        n_world = (mw.to_3x3() @ f_check.normal).normalized()
        n_mount = (m_inv.to_3x3() @ n_world).normalized()
        if n_mount.y > 0.0:
            f_check.normal_flip()

    bm.to_mesh(house.data)
    house.data.update()
    bm.free()
    return {
        "cut_x_m": [SECTION_X_LEFT, SECTION_X_RIGHT],
        "cut_z_m": [SECTION_Z_BOTTOM, SECTION_Z_TOP],
        "preserved_left_span_m": [round(x_min, 4), SECTION_X_LEFT],
        "preserved_right_span_m": [SECTION_X_RIGHT, round(x_max, 4)],
        "wall_uv_u0": float(u0),
    }


def split_rear_extrusion_band(obj, mount_matrix: Matrix, y_range, z_range, cut_left: float, cut_right: float) -> int:
    """Replace a continuous rear-wall rectangular tube overlapping y_range & z_range
    with two closed watertight boxes outside [cut_left, cut_right].
    """
    m_inv = mount_matrix.inverted()
    mw = obj.matrix_world
    mw_inv = mw.inverted()

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.active

    matched_faces = []
    all_pts = []
    mat_idx = 0
    for f in bm.faces:
        pts = [m_inv @ (mw @ v.co) for v in f.verts]
        xmin, xmax = min(p.x for p in pts), max(p.x for p in pts)
        ymin, ymax = min(p.y for p in pts), max(p.y for p in pts)
        zmin, zmax = min(p.z for p in pts), max(p.z for p in pts)
        if (
            ymin >= y_range[0] - 0.03
            and ymax <= y_range[1] + 0.03
            and zmin >= z_range[0] - 0.03
            and zmax <= z_range[1] + 0.03
            and (xmax > cut_left and xmin < cut_right or abs(xmin - xmax) < 1e-3)
        ):
            # Check that endcaps at far building ends belong to the same rear band
            matched_faces.append(f)
            all_pts.extend(pts)
            mat_idx = f.material_index

    assert len(matched_faces) in (4, 6), (
        "Unexpected face count {0} when splitting {1}".format(len(matched_faces), obj.name)
    )
    x0, x1 = min(p.x for p in all_pts), max(p.x for p in all_pts)
    y0, y1 = min(p.y for p in all_pts), max(p.y for p in all_pts)
    z0, z1 = min(p.z for p in all_pts), max(p.z for p in all_pts)

    bmesh.ops.delete(bm, geom=matched_faces, context="FACES")
    loose_v = [v for v in bm.verts if not v.link_faces]
    if loose_v:
        bmesh.ops.delete(bm, geom=loose_v, context="VERTS")

    for seg_x0, seg_x1 in ((x0, cut_left), (cut_right, x1)):
        local_corners = [
            Vector((seg_x0, y0, z0)),
            Vector((seg_x1, y0, z0)),
            Vector((seg_x1, y1, z0)),
            Vector((seg_x0, y1, z0)),
            Vector((seg_x0, y0, z1)),
            Vector((seg_x1, y0, z1)),
            Vector((seg_x1, y1, z1)),
            Vector((seg_x0, y1, z1)),
        ]
        bverts = [bm.verts.new(mw_inv @ (mount_matrix @ pt)) for pt in local_corners]
        quads = (
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        )
        new_faces = []
        for q in quads:
            nf = bm.faces.new([bverts[i] for i in q])
            nf.material_index = mat_idx
            if uv_layer is not None:
                for loop, vi in zip(nf.loops, q):
                    pt = local_corners[vi]
                    loop[uv_layer].uv = Vector((pt.x, pt.z if abs(pt.z - z0) > 1e-5 or abs(pt.z - z1) > 1e-5 else pt.y))
            new_faces.append(nf)
        bmesh.ops.recalc_face_normals(bm, faces=new_faces)

    bm.to_mesh(obj.data)
    obj.data.update()
    bm.free()
    return len(matched_faces)


def remove_overlapping_procedural_windows(scene, mount_matrix: Matrix) -> dict:
    """Group disconnected procedural rear-wall window box faces into 3D spatial clusters
    across all 9 procedural facade meshes and remove any cluster overlapping [-5.25, 12.50].
    """
    m_inv = mount_matrix.inverted()
    dilation = 0.03

    records = []
    for obj_name in PROCEDURAL_WINDOW_OBJECTS:
        obj = scene.objects.get(obj_name)
        if obj is None:
            continue
        mw = obj.matrix_world
        for poly in obj.data.polygons:
            pts = [m_inv @ (mw @ obj.data.vertices[vi].co) for vi in poly.vertices]
            ymin = min(p.y for p in pts)
            xmin = min(p.x for p in pts)
            xmax = max(p.x for p in pts)
            if ymin < 0.50 and xmax > -25.0 and xmin < 90.0:
                ymax = max(p.y for p in pts)
                zmin = min(p.z for p in pts)
                zmax = max(p.z for p in pts)
                records.append((obj_name, poly.index, xmin, xmax, ymin, ymax, zmin, zmax))

    # Union-Find over 3D dilated AABBs (spatial hash grid with 0.5 m cells for O(N) speed)
    n = len(records)
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i: int, j: int):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj

    grid = {}
    cell_size = 0.5
    for idx, (_, _, x0, x1, y0, y1, z0, z1) in enumerate(records):
        gx0 = int((x0 - dilation) // cell_size)
        gx1 = int((x1 + dilation) // cell_size)
        gz0 = int((z0 - dilation) // cell_size)
        gz1 = int((z1 + dilation) // cell_size)
        for gx in range(gx0, gx1 + 1):
            for gz in range(gz0, gz1 + 1):
                key = (gx, gz)
                for other in grid.get(key, ()):
                    _, _, ox0, ox1, oy0, oy1, oz0, oz1 = records[other]
                    if (
                        x0 - dilation <= ox1 + dilation
                        and x1 + dilation >= ox0 - dilation
                        and y0 - dilation <= oy1 + dilation
                        and y1 + dilation >= oy0 - dilation
                        and z0 - dilation <= oz1 + dilation
                        and z1 + dilation >= oz0 - dilation
                    ):
                        union(idx, other)
                grid.setdefault(key, []).append(idx)

    clusters = {}
    for idx, rec in enumerate(records):
        root_id = find(idx)
        clusters.setdefault(root_id, []).append(rec)

    to_delete_by_obj = {nm: set() for nm in PROCEDURAL_WINDOW_OBJECTS}
    removed_cluster_count = 0
    for members in clusters.values():
        c_xmin = min(m[2] for m in members)
        c_xmax = max(m[3] for m in members)
        if c_xmax > SECTION_X_LEFT and c_xmin < SECTION_X_RIGHT:
            removed_cluster_count += 1
            for m in members:
                to_delete_by_obj[m[0]].add(m[1])

    removed_faces_by_obj = {}
    crossing_unresolved = {}
    for obj_name in PROCEDURAL_WINDOW_OBJECTS:
        obj = scene.objects.get(obj_name)
        if obj is None:
            continue
        face_ids = to_delete_by_obj[obj_name]
        if face_ids:
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bm.faces.ensure_lookup_table()
            del_faces = [bm.faces[fi] for fi in sorted(face_ids)]
            bmesh.ops.delete(bm, geom=del_faces, context="FACES")
            loose_e = [e for e in bm.edges if not e.link_faces]
            if loose_e:
                bmesh.ops.delete(bm, geom=loose_e, context="EDGES")
            loose_v = [v for v in bm.verts if not v.link_faces]
            if loose_v:
                bmesh.ops.delete(bm, geom=loose_v, context="VERTS")
            bm.to_mesh(obj.data)
            obj.data.update()
            bm.free()
            removed_faces_by_obj[obj_name] = len(face_ids)

        # Verify zero remaining rear-wall faces inside or crossing [-5.25, 12.50]
        mw = obj.matrix_world
        bad = 0
        for poly in obj.data.polygons:
            pts = [m_inv @ (mw @ obj.data.vertices[vi].co) for vi in poly.vertices]
            if min(p.y for p in pts) < 0.50:
                xmin, xmax = min(p.x for p in pts), max(p.x for p in pts)
                if xmax > SECTION_X_LEFT + 1e-4 and xmin < SECTION_X_RIGHT - 1e-4:
                    bad += 1
        if bad:
            crossing_unresolved[obj_name] = bad

    assert not crossing_unresolved, "Unresolved crossing faces remain: {0}".format(crossing_unresolved)
    return {
        "clusters_removed": removed_cluster_count,
        "removed_faces": removed_faces_by_obj,
        "crossing_faces_unresolved": crossing_unresolved,
    }


def main():
    baseline_sha = ensure_baseline_backup()
    out_path = Path(
        os.environ.get(
            "DOROGO_MOUNT_TARGET",
            str(CANONICAL_UNIFIED),
        )
    )
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=str(BACKUP_BLEND))
    s1 = bpy.data.scenes[SCENE_DISTRICT]
    s2 = bpy.data.scenes[SCENE_V41]
    bpy.context.window.scene = s1
    bpy.context.view_layer.update()

    house, rear_face_idx, mount_matrix, origin, right, rear = compute_mount_frame(s1)
    archive_coll = bpy.data.collections[ARCHIVE_COLLECTION_NAME]

    archived_info = archive_superseded_entrance5(s1, archive_coll)
    wall_cut_info = cut_main_house_rear_wall(house, rear_face_idx, mount_matrix)
    mount_info = mount_v41_objects(s1, s2, mount_matrix, origin, right, wall_cut_info["wall_uv_u0"])

    bands_split = {
        "House4 facade \u2014 Stone base": split_rear_extrusion_band(
            s1.objects["House4 facade \u2014 Stone base"],
            mount_matrix,
            (-0.20, 0.05),
            (0.0, 0.70),
            SECTION_X_LEFT,
            SECTION_X_RIGHT,
        ),
        "House4 facade \u2014 Pipe": split_rear_extrusion_band(
            s1.objects["House4 facade \u2014 Pipe"],
            mount_matrix,
            (-0.15, 0.0),
            (2.80, 2.95),
            SECTION_X_LEFT,
            SECTION_X_RIGHT,
        ),
        "House4 facade \u2014 Concrete": split_rear_extrusion_band(
            s1.objects["House4 facade \u2014 Concrete"],
            mount_matrix,
            (-0.25, 0.08),
            (30.15, 30.38),
            SECTION_X_LEFT,
            SECTION_X_RIGHT,
        ),
        "House4 facade \u2014 Grass": split_rear_extrusion_band(
            s1.objects["House4 facade \u2014 Grass"],
            mount_matrix,
            (-2.65, -0.15),
            (0.0, 0.06),
            APRON_X_LEFT,
            APRON_X_RIGHT,
        ),
    }

    procedural_cleanup = remove_overlapping_procedural_windows(s1, mount_matrix)

    bpy.context.window.scene = s1
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out_path))

    out_sha = sha256_file(out_path)
    receipt = {
        "task": "H4-003A",
        "baseline_blend": str(BACKUP_BLEND.relative_to(ROOT)),
        "baseline_sha256": baseline_sha,
        "output_blend": str(out_path.relative_to(ROOT)),
        "output_sha256": out_sha,
        "origin_world": [round(origin.x, 6), round(origin.y, 6), round(origin.z, 6)],
        "local_x_world": [round(right.x, 6), round(right.y, 6), round(right.z, 6)],
        "local_minus_y_world": [round(rear.x, 6), round(rear.y, 6), round(rear.z, 6)],
        "archived_superseded": archived_info,
        "mount_summary": mount_info,
        "wall_cut": wall_cut_info,
        "continuous_bands_split": bands_split,
        "procedural_window_cleanup": procedural_cleanup,
    }
    receipt_path = EVIDENCE_DIR / "mount-receipt.json"
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("MOUNT_V41_COMPLETE", out_sha, flush=True)


if __name__ == "__main__":
    main()
