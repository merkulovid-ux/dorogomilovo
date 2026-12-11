"""Export scene '01 District unified' (with mounted V41 facade) from DorogomilovoUnified.blend
into Unity 6 URP format (FBX + explicit PBR v2 manifest) without modifying the source .blend.

Outputs:
- Assets/Game/Art/UnifiedV41/DorogomilovoUnifiedV41.fbx
- Assets/Game/Art/UnifiedV41/manifest.json (schema_version 2, fbx_urp_explicit_pbr_v2)
- Evidence/UnityUnifiedV41/export-receipt.json (includes independent FBX roundtrip check)
"""
from pathlib import Path
import hashlib
import json
import math
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Tools"))
from blender_export import export_fbx  # noqa: E402

SOURCE_BLEND = ROOT / "ArtSource" / "Blender" / "District" / "DorogomilovoUnified.blend"
BRICK_MAPS_JSON = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "BrickMaps" / "brick-materials.json"
OUT_DIR = ROOT / "Assets" / "Game" / "Art" / "UnifiedV41"
EVIDENCE_DIR = ROOT / "Evidence" / "UnityUnifiedV41"

SCENE_DISTRICT = "01 District unified"
ARCHIVE_COLLECTION_NAME = "Archive \u2014 replaced district geometry"
PLINTH_SPLIT_Z = 0.88

PEACH_PLINTH_SOURCE_MATS = (
    "Rear lower wall right peach plinth (unified)",
    "Entry5 peach painted base below visible transition",
)
UNIFIED_LIGHT_BRICK_MATS = (
    "Rear06 single buff brick palette \u2014 lighting uncalibrated (unified)",
)


def sha256_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def bbox_center_world(obj) -> Vector:
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return sum(pts, Vector((0.0, 0.0, 0.0))) / 8.0


def get_mount_frame(scene):
    house = next(o for o in scene.objects if o.get("osm_id") == "way/35815252")
    doors = {
        i: bpy.data.objects["House4 entrance {0:02d} \u2014 Door".format(i)]
        for i in range(1, 7)
    }
    axis = bbox_center_world(doors[6]) - bbox_center_world(doors[1])
    axis.z = 0.0
    axis.normalize()
    rear = Vector((-axis.y, axis.x, 0.0))
    if rear.dot(bbox_center_world(doors[5]) - bbox_center_world(house)) < 0.0:
        rear = -rear
    right = Vector((-rear.y, rear.x, 0.0))
    rear_poly = next(
        p for p in house.data.polygons
        if (house.matrix_world.to_3x3() @ p.normal).normalized().dot(rear) > 0.999
    )
    if scene.get("h4011_v41_relocated_to_entrance5") and scene.get("h4011_origin_e2"):
        origin = Vector(tuple(scene["h4011_origin_e2"]))
        origin.z = 0.0
    else:
        d5_c = bbox_center_world(doors[5])
        f_pt = house.matrix_world @ house.data.vertices[rear_poly.vertices[0]].co
        origin = Vector((d5_c.x, d5_c.y, 0.0)) + rear * (f_pt - d5_c).dot(rear)
        origin.z = 0.0
    rot = Matrix((right, -rear, Vector((0.0, 0.0, 1.0)))).transposed().to_4x4()
    mount_matrix = Matrix.Translation(origin) @ rot

    # Read UV u0 offset from house rear wall so baked Light brick tiles phase-lock seamlessly
    m_inv = mount_matrix.inverted()
    uv_layer = house.data.uv_layers.active
    u0_wall = 33.53594
    if uv_layer is not None:
        l0 = rear_poly.loop_indices[0]
        p0 = m_inv @ (house.matrix_world @ house.data.vertices[house.data.loops[l0].vertex_index].co)
        u0_wall = float(uv_layer.data[l0].uv.x + p0.x)
    return mount_matrix, u0_wall


def apply_wall_metre_uvs(obj, mount_matrix: Matrix, u0_wall: float):
    """Assign metre-calibrated wall UVs u = u0_wall - x_local, v = z_local (and y for side returns)."""
    m_inv = mount_matrix.inverted()
    mw = obj.matrix_world
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv_data = me.uv_layers.active.data
    rot_m = m_inv.to_3x3() @ mw.to_3x3()
    for poly in me.polygons:
        n_loc = (rot_m @ poly.normal).normalized()
        use_y_horiz = abs(n_loc.x) > abs(n_loc.y)
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            p = m_inv @ (mw @ me.vertices[vi].co)
            u_val = p.y if use_y_horiz else (u0_wall - p.x)
            uv_data[li].uv = (u_val, p.z)
    me.update()


def split_peach_plinth_geometry(obj, peach_mat, brick_mat, mount_matrix: Matrix, u0_wall: float):
    """Split mesh cleanly at world Z = 0.88 m so Unity URP gets peach plinth below and baked Light brick above."""
    mw = obj.matrix_world
    mw_inv = mw.inverted()
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    plane_co_local = mw_inv @ Vector((0.0, 0.0, PLINTH_SPLIT_Z))
    plane_no_local = (mw_inv.to_3x3() @ Vector((0.0, 0.0, 1.0))).normalized()
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=plane_co_local, plane_no=plane_no_local)
    bm.faces.ensure_lookup_table()

    me.materials.clear()
    me.materials.append(brick_mat)
    me.materials.append(peach_mat)

    for f in bm.faces:
        cz = sum((mw @ v.co).z for v in f.verts) / len(f.verts)
        f.material_index = 1 if cz < PLINTH_SPLIT_Z else 0

    bm.to_mesh(me)
    bm.free()
    apply_wall_metre_uvs(obj, mount_matrix, u0_wall)


def make_constant_material(name: str, rgb_linear, roughness=0.82, metallic=0.0, alpha=1.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (rgb_linear[0], rgb_linear[1], rgb_linear[2], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Alpha"].default_value = alpha
    return mat


def extract_material_record(mat, brick_records: dict) -> dict:
    if mat.name in brick_records:
        rec = dict(brick_records[mat.name])
        rec.update(alpha=1.0, alpha_mode="OPAQUE", alpha_source="baked opaque brick profile")
        return rec

    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat.node_tree else None
    if bsdf is not None:
        color = [float(x) for x in bsdf.inputs["Base Color"].default_value]
        roughness = float(bsdf.inputs["Roughness"].default_value)
        metallic = float(bsdf.inputs["Metallic"].default_value)
        alpha = float(bsdf.inputs["Alpha"].default_value)
        trans = float(bsdf.inputs["Transmission Weight"].default_value) if "Transmission Weight" in bsdf.inputs else 0.0
        # Preserve glass transparency for Unity URP (e.g. rear-bolted door grilles behind glass)
        if trans > 0.35 and alpha > 0.9:
            alpha = round(max(0.22, 1.0 - trans * 0.85), 4)
        # Sample procedural color ramp/mix fallback for known V41 linked nodes
        if bsdf.inputs["Base Color"].is_linked:
            lname = mat.name.lower()
            if "q07 peach" in lname:
                color = [0.76, 0.49, 0.31, 1.0]
            elif "subtle lower door paint wear" in lname:
                color = [0.24, 0.055, 0.04, 1.0]
            elif "uniform painted masonry" in lname:
                color = [0.62, 0.51, 0.36, 1.0]
            elif "blue-grey parapet" in lname:
                color = [0.20, 0.26, 0.29, 1.0]
            elif "concrete slab" in lname:
                color = [0.33, 0.31, 0.25, 1.0]
    else:
        color = [float(x) for x in mat.diffuse_color]
        roughness = 0.8
        metallic = 0.0
        alpha = float(mat.diffuse_color[3])

    color = [min(1.0, max(0.0, c if math.isfinite(c) else 0.5)) for c in color[:4]]
    roughness = min(1.0, max(0.0, roughness if math.isfinite(roughness) else 0.8))
    metallic = min(1.0, max(0.0, metallic if math.isfinite(metallic) else 0.0))
    alpha = min(1.0, max(0.0, alpha if math.isfinite(alpha) else 1.0))

    courtyard_map = {}
    maps_dir = (BRICK_MAPS_JSON.parent.parent / "CourtyardMaps").resolve()
    if bsdf is not None and bsdf.inputs["Base Color"].is_linked:
        color_link = bsdf.inputs["Base Color"].links[0]
        node = color_link.from_node
        if node.type == "TEX_IMAGE" and node.image:
            raw_path = Path(bpy.path.abspath(node.image.filepath))
            path = (maps_dir / raw_path.name).resolve()
            if path.is_relative_to(maps_dir) and path.is_file():
                digest = sha256_file(path)
                if node.image.packed_file and hashlib.sha256(node.image.packed_file.data).hexdigest() != digest:
                    raise ValueError(f"Packed courtyard image differs from Unity source: {path}")
                alpha_socket = bsdf.inputs["Alpha"]
                courtyard_map = {
                    "courtyard_base_color_texture": path.relative_to(ROOT).as_posix(),
                    "courtyard_base_color_sha256": digest,
                    "courtyard_alpha_clip": alpha_socket.is_linked and alpha_socket.links[0].from_node == node,
                }
                color = [1.0, 1.0, 1.0, 1.0]
            elif mat.name.startswith(("YARD010A :: ", "H4010", "ENV003")):
                raise FileNotFoundError(f"Missing courtyard map for {mat.name}: {path}")
    if bsdf is not None and bsdf.inputs["Normal"].is_linked:
        n_node = bsdf.inputs["Normal"].links[0].from_node
        tex_node = None
        bump_scale = 0.7
        if n_node.type == "NORMAL_MAP":
            bump_scale = float(n_node.inputs["Strength"].default_value)
            if n_node.inputs["Color"].is_linked and n_node.inputs["Color"].links[0].from_node.type == "TEX_IMAGE":
                tex_node = n_node.inputs["Color"].links[0].from_node
        elif n_node.type == "TEX_IMAGE":
            tex_node = n_node
        if tex_node is not None and tex_node.image:
            n_path = (maps_dir / Path(bpy.path.abspath(tex_node.image.filepath)).name).resolve()
            if n_path.is_relative_to(maps_dir) and n_path.is_file():
                courtyard_map["courtyard_normal_texture"] = n_path.relative_to(ROOT).as_posix()
                courtyard_map["courtyard_normal_sha256"] = sha256_file(n_path)
                courtyard_map["courtyard_bump_scale"] = round(bump_scale, 4)

    return {
        **courtyard_map,
        "name": mat.name,
        "color": color,
        "roughness": roughness,
        "metallic": metallic,
        "alpha": alpha,
        "alpha_mode": "BLEND" if alpha < 0.9999 else "OPAQUE",
        "alpha_source": "Principled BSDF Alpha/Transmission profile",
        "original_brick": False,
    }


def decimate_mesh_datablock(me, ratio: float):
    """Apply fast in-memory collapse decimation to a high-poly vegetation/CC0 mesh data-block."""
    tmp_obj = bpy.data.objects.new("_decimate_tmp", me)
    bpy.context.scene.collection.objects.link(tmp_obj)
    mod = tmp_obj.modifiers.new(name="PerfDecimate", type="DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = tmp_obj.evaluated_get(depsgraph)
    new_me = bpy.data.meshes.new_from_object(eval_obj, depsgraph=depsgraph)
    # The evaluated mesh carries the source slots and face indices.
    # Clearing the slots resets every face to slot zero.
    bpy.data.objects.remove(tmp_obj, do_unlink=True)
    return new_me


def split_and_decimate_sapling(me, bark_ratio: float = 0.45, leaf_keep_step: int = 2):
    """PROCESS-084 + SEASON-001 + VIS-004 (ADR-0002): Decimate Sapling bark with COLLAPSE while pruning
    degenerate cross-branch 'sail' triangles, preserve whole leaf quads, and return SEPARATE
    (bark_mesh, leaves_mesh) so leaves live under Season_Summer_Foliage without mutating .blend!"""
    leaf_mat_indices = {
        idx for idx, m in enumerate(me.materials)
        if m and any(k in m.name.lower() for k in ("leaf", "foliage", "leaves"))
    }
    if not leaf_mat_indices or len(leaf_mat_indices) == len(me.materials):
        return decimate_mesh_datablock(me, bark_ratio), None

    # 1. Bark-only mesh (STATIC — always visible in Winter, Spring & Summer)
    bm_bark = bmesh.new()
    bm_bark.from_mesh(me)
    del_leaves = [f for f in bm_bark.faces if f.material_index in leaf_mat_indices]
    if del_leaves:
        bmesh.ops.delete(bm_bark, geom=del_leaves, context="FACES")
    loose_vb = [v for v in bm_bark.verts if not v.link_faces]
    if loose_vb:
        bmesh.ops.delete(bm_bark, geom=loose_vb, context="VERTS")

    # VIS-004: Record raw branch segment edge/area envelope BEFORE decimation (scale-invariant!)
    raw_max_edge = max((max(e.calc_length() for e in f.edges) for f in bm_bark.faces), default=0.05)
    raw_max_area = max((f.calc_area() for f in bm_bark.faces), default=0.001)

    tmp_bark = bpy.data.meshes.new("_sapling_bark_tmp")
    bm_bark.to_mesh(tmp_bark)
    bm_bark.free()
    for m in me.materials:
        tmp_bark.materials.append(m)
    dec_bark = decimate_mesh_datablock(tmp_bark, bark_ratio)
    bpy.data.meshes.remove(tmp_bark)

    # VIS-004: Prune any cross-branch 'sail' triangles created by COLLAPSE decimation
    max_allowed_edge = max(raw_max_edge * 2.2, 0.085)
    max_allowed_area = max(raw_max_area * 5.0, 0.004)
    bm_clean = bmesh.new()
    bm_clean.from_mesh(dec_bark)
    sail_faces = [
        f for f in bm_clean.faces
        if max(e.calc_length() for e in f.edges) > max_allowed_edge or f.calc_area() > max_allowed_area
    ]
    pruned_sails = len(sail_faces)
    if sail_faces:
        bmesh.ops.delete(bm_clean, geom=sail_faces, context="FACES")
        loose_vc = [v for v in bm_clean.verts if not v.link_faces]
        if loose_vc:
            bmesh.ops.delete(bm_clean, geom=loose_vc, context="VERTS")
        bm_clean.to_mesh(dec_bark)
        dec_bark.update()
    # Hard invariant: zero sail faces remaining!
    remaining_sails = sum(
        1 for f in bm_clean.faces
        if max(e.calc_length() for e in f.edges) > max_allowed_edge or f.calc_area() > max_allowed_area
    )
    bm_clean.free()
    if remaining_sails > 0:
        raise RuntimeError(f"VIS004_BARK_SAIL_AUDIT_FAIL mesh={me.name} remaining={remaining_sails}")
    dec_bark.name = me.name + "_bark_opt"
    print(f"VIS004_BARK_SAIL_PRUNED mesh={me.name} pruned={pruned_sails} remaining=0 max_edge_lim={max_allowed_edge:.4f}", flush=True)

    # 2. Leaves-only mesh (SEASONAL — toggled off in Winter, on in Spring/Summer)
    bm_leaves = bmesh.new()
    bm_leaves.from_mesh(me)
    del_non_leaves = [f for f in bm_leaves.faces if f.material_index not in leaf_mat_indices]
    if del_non_leaves:
        bmesh.ops.delete(bm_leaves, geom=del_non_leaves, context="FACES")
    bm_leaves.faces.ensure_lookup_table()
    if len(bm_leaves.faces) > 6000 and leaf_keep_step > 1:
        drop = [f for i, f in enumerate(bm_leaves.faces) if i % leaf_keep_step != 0]
        bmesh.ops.delete(bm_leaves, geom=drop, context="FACES")
    loose_v = [v for v in bm_leaves.verts if not v.link_faces]
    if loose_v:
        bmesh.ops.delete(bm_leaves, geom=loose_v, context="VERTS")

    if len(bm_leaves.faces) == 0:
        bm_leaves.free()
        return dec_bark, None

    leaves_me = bpy.data.meshes.new(me.name + "_summer_leaves_opt")
    bm_leaves.to_mesh(leaves_me)
    bm_leaves.free()
    for m in me.materials:
        leaves_me.materials.append(m)
    return dec_bark, leaves_me


def run_courtyard_proportions_audit(scene, selected):
    """PROCESS-084 + PROCESS-085: Automated Policy-as-Code courtyard metric invariants before FBX export (10 checks)."""
    import sys as _sys
    _tools = str(ROOT / "Tools")
    if _tools not in _sys.path:
        _sys.path.insert(0, _tools)
    import courtyard_frame as cf
    obj_sdz = cf.obj_sdz

    by_name = {o.name: o for o in selected if o.type == "MESH"}
    errors = []

    # 1. Boilerhouse 4s2 height >= 3.30 m
    bh = by_name.get("Boilerhouse4s2 roof")
    if bh:
        _, _, _, _, _, zmax = obj_sdz(bh)
        if zmax < 3.30:
            errors.append(f"4s2_height_too_low={zmax:.2f} (<3.30)")

    # 2. Gate line vs DogPark south fence gap <= 0.65 m
    gate = by_name.get("Sliding vehicle gate rail")
    fence = by_name.get("YARD010A :: Fence with single entrance")
    if gate and fence:
        gs0, gs1, _, _, _, _ = obj_sdz(gate)
        fs0, _, _, _, _, _ = obj_sdz(fence)
        gap = abs(0.5 * (gs0 + gs1) - fs0)
        if gap > 0.65:
            errors.append(f"gate_to_dogpark_gap={gap:.2f}m (>0.65)")

    # 3. Workout REF-022 vs Basketball court overlap == 0
    wk = by_name.get("YARD010B :: Burgundy rubber surfacing")
    bk = by_name.get("YARD010B :: Court Green utility")
    if wk and bk:
        ws0, ws1, wd0, wd1, _, _ = obj_sdz(wk)
        bs0, bs1, bd0, bd1, _, _ = obj_sdz(bk)
        ov_s = min(ws1, bs1) - max(ws0, bs0)
        ov_d = min(wd1, bd1) - max(wd0, bd0)
        if ov_s > 0.05 and ov_d > 0.05:
            errors.append(f"workout_basketball_overlap={ov_s:.2f}x{ov_d:.2f}m")

    # 4. No UtilityBox 01/02 inside dog park
    for uname in ("CC0 :: UtilityBox 01", "CC0 :: UtilityBox 02"):
        if uname in by_name:
            us0, us1, ud0, ud1, _, _ = obj_sdz(by_name[uname])
            if -14.0 <= us0 <= 4.0 and 9.0 <= ud0 <= 46.0:
                errors.append(f"{uname}_inside_dogpark_sector")

    # 5. Shrubs clear of House 4 wall (D>=0.20) & drive (D<=2.65)
    for o in selected:
        if o.type == "MESH" and o.name.startswith("CC0 :: Shrub"):
            _, _, d0, d1, _, _ = obj_sdz(o)
            if d0 < 0.20 or d1 > 2.65:
                errors.append(f"{o.name}_D=[{d0:.2f},{d1:.2f}]_out_of_[0.20,2.65]")

    # 6. Parked cars parallel to drive (width along D <= 2.20 m)
    for o in selected:
        if o.type == "MESH" and o.name.startswith("CC0 :: ParkedCar"):
            _, _, d0, d1, _, _ = obj_sdz(o)
            if (d1 - d0) > 2.20:
                errors.append(f"{o.name}_diagonal_width_D={d1-d0:.2f}m (>2.20)")

    # 7. Entrance 1 unique boxes strictly at Real Entrance 1 (S > 100 m)
    sb = by_name.get("Signboard")
    if sb:
        s0, _, _, _, _, _ = obj_sdz(sb)
        if s0 < 100.0:
            errors.append(f"Entrance1_Signboard_at_S={s0:.2f} (<100)")

    # 8. H4-011: Hero V41 rear section mounted strictly at Real Entrance 5 (S_center in [10, 32] m from Door 01)
    v41_wall = by_name.get("V41 :: Rear06 wall with actual openings")
    if v41_wall and scene.get("h4011_v41_relocated_to_entrance5"):
        vs0, vs1, _, _, _, _ = obj_sdz(v41_wall)
        vc = 0.5 * (vs0 + vs1)
        if not (10.0 <= vc <= 32.0):
            errors.append(f"V41_wall_center_S={vc:.2f} (expected [10,32])")

    # 9. PROCESS-085: Exactly 1 visible dog-park pink perimeter fence (no stacked legacy copies)
    dogpark_fences = [
        o for o in selected
        if o.type == "MESH" and (
            o.name in (
                "YARD010A :: Fence with single entrance",
                "YARD010A :: DogPark Pink Fence",
                "YARD010A :: Pink fence along approach",
            )
            or ("dogpark" in o.name.lower() and "fence" in o.name.lower())
            or ("pink" in o.name.lower() and "fence" in o.name.lower())
        )
    ]
    if len(dogpark_fences) != 1 or dogpark_fences[0].name != "YARD010A :: Fence with single entrance":
        errors.append(f"duplicate_or_missing_dogpark_fences={[o.name for o in dogpark_fences]}")

    # 10. PROCESS-085: Sliding gate housing box aligned to gate S-axis (<= 0.10 m) & encloses open trajectory
    hbox = by_name.get("YARD010A :: Sliding Gate Housing Box")
    if gate and hbox:
        gs0, gs1, gd0, gd1, _, _ = obj_sdz(gate)
        bs0, bs1, bd0, bd1, _, _ = obj_sdz(hbox)
        s_diff = abs(0.5 * (bs0 + bs1) - 0.5 * (gs0 + gs1))
        slide_dist = 4.18
        gate_root = scene.objects.get("Vehicle sliding gate root")
        if gate_root and "slide_distance_m" in gate_root:
            slide_dist = float(gate_root["slide_distance_m"])
        d_open_far = gd1 + slide_dist
        if s_diff > 0.10:
            errors.append(f"sliding_gate_box_S_misaligned={s_diff:.3f}m (>0.10)")
        if not (bs0 <= gs0 and bs1 >= gs1):
            errors.append(f"sliding_gate_box_S_channel_miss box=[{bs0:.2f},{bs1:.2f}] gate=[{gs0:.2f},{gs1:.2f}]")
        if bd0 > gd1 + 0.15 or bd1 < d_open_far - 0.05:
            errors.append(f"sliding_gate_box_D_trajectory_miss box_D=[{bd0:.2f},{bd1:.2f}] open_far={d_open_far:.2f}")

    # 11. Sprint 13 (H4-010A/B): Legacy river/gable removed, triangle budgets <= 15000, Stone base cut at 5 entrances
    for legacy_name in (
        "House4 facade — Signboard",
        "House4 facade — Ochre brick",
        "SouthGable basement enclosure — corrected slope candidate",
    ):
        if legacy_name in by_name:
            errors.append(f"legacy_h4010_still_visible={legacy_name}")
    h4010a_objs = [o for o in selected if o.type == "MESH" and o.name.startswith("H4010A :: ")]
    h4010b_objs = [o for o in selected if o.type == "MESH" and o.name.startswith("H4010B :: ")]
    if h4010a_objs:
        t_a = sum(sum(max(0, len(p.vertices) - 2) for p in o.data.polygons) for o in h4010a_objs)
        if t_a > 15000:
            errors.append(f"H4010A_tris_over_budget={t_a}")
        if "H4010A :: Sign Trio-Interior & Portals" not in by_name:
            errors.append("H4010A_signs_missing")
    if h4010b_objs:
        t_b = sum(sum(max(0, len(p.vertices) - 2) for p in o.data.polygons) for o in h4010b_objs)
        if t_b > 15000:
            errors.append(f"H4010B_tris_over_budget={t_b}")
    # Verify Stone base does NOT overlap lower courtyard doorways (S ~ -0.35, 42.02, 63.20, 84.38, 105.57)
    sb_obj = by_name.get("House4 facade — Stone base")
    if sb_obj and h4010b_objs:
        mw_sb = sb_obj.matrix_world
        door_s_checks = (-0.35, 42.02, 63.20, 84.384, 105.57)
        for p in sb_obj.data.polygons:
            cw = mw_sb @ p.center
            ps, pd, pz = cf.world_to_sdz(cw)
            if pd > -0.05 and pz < 0.65:
                for ds in door_s_checks:
                    if abs(ps - ds) < 0.60:
                        errors.append(f"stone_base_blocks_door_at_S={ps:.2f}")
                        break

    # 12. Sprint 13 (ENV-003B): Zero 15.25m OSM ghost rotunda, 2A & Rotunda heights & <= 15000 budget
    for ghost_2a in ("Building way/553147929", "Киевская"):
        if ghost_2a in by_name:
            errors.append(f"legacy_env003b_still_visible={ghost_2a}")
    env3b_objs = [o for o in selected if o.type == "MESH" and o.name.startswith("ENV003B :: ")]
    if env3b_objs:
        t_3b = sum(sum(max(0, len(p.vertices) - 2) for p in o.data.polygons) for o in env3b_objs)
        if t_3b > 15000:
            errors.append(f"ENV003B_tris_over_budget={t_3b}")
        rot_obj = by_name.get("ENV003B :: Rotunda Shell")
        if not rot_obj:
            errors.append("ENV003B_rotunda_missing")
        else:
            _, _, _, _, _, rz1 = obj_sdz(rot_obj)
            if not (4.0 <= rz1 <= 7.2):
                errors.append(f"ENV003B_rotunda_height_bad={rz1:.2f}")
        b2a_obj = by_name.get("ENV003B :: Building 2A Shell")
        if not b2a_obj:
            errors.append("ENV003B_2A_missing")
        else:
            _, _, _, _, _, az1 = obj_sdz(b2a_obj)
            if not (8.0 <= az1 <= 12.0):
                errors.append(f"ENV003B_2A_height_bad={az1:.2f}")

    # 13. Sprint 14 (YARD-029): Green garage A07 at 4s2 south gable, budget <= 15000, Birch.009 clear of south wall
    y29_objs = [o for o in selected if o.type == "MESH" and o.name.startswith("YARD029 :: ")]
    if y29_objs:
        t_29 = sum(sum(max(0, len(p.vertices) - 2) for p in o.data.polygons) for o in y29_objs)
        if t_29 > 15000:
            errors.append(f"YARD029_tris_over_budget={t_29}")
        if "YARD029 :: Green Garage A07 & Cat House" not in by_name:
            errors.append("YARD029_green_garage_missing")
        if "YARD029 :: Face2 Second Bay & Utility Pole" not in by_name:
            errors.append("YARD029_face2_second_bay_missing")

    # 14. Sprint 14 (YARD-031): Cantilever gate (no road rail in D=[5.15,9.10]), diagonal brace parented to gate root,
    #     0.80m alpha-cutout wire mesh (Z<=0.92), square wooden gazebo, budget <= 12000
    y31_objs = [o for o in selected if o.type == "MESH" and o.name.startswith("YARD031 :: ")]
    if y31_objs:
        t_31 = sum(sum(max(0, len(p.vertices) - 2) for p in o.data.polygons) for o in y31_objs)
        if t_31 > 12000:
            errors.append(f"YARD031_tris_over_budget={t_31}")
        brace = by_name.get("YARD031 :: Sliding Gate Diagonal Brace")
        if not brace or not brace.parent or brace.parent.name != "Vehicle sliding gate root":
            errors.append("YARD031_diagonal_brace_missing_or_unparented")
        lrail = by_name.get("Entry sliding gate left rail")
        if lrail:
            mw_lr = lrail.matrix_world
            for p in lrail.data.polygons:
                _, pd, pz = cf.world_to_sdz(mw_lr @ p.center)
                if 5.15 <= pd <= 9.10 and pz < 0.30:
                    errors.append(f"YARD031_road_rail_still_present_D={pd:.2f}")
                    break
        wire_obj = by_name.get("YARD010A :: Extended fence wire mesh")
        if wire_obj:
            _, _, _, _, _, wz1 = obj_sdz(wire_obj)
            if wz1 > 0.92:
                errors.append(f"YARD031_wire_mesh_too_tall={wz1:.2f}")
            wmat = wire_obj.data.materials[0] if wire_obj.data.materials else None
            wbsdf = next((n for n in wmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if (wmat and wmat.use_nodes) else None
            if not (wbsdf and wbsdf.inputs["Alpha"].is_linked):
                errors.append("YARD031_wire_mesh_not_alpha_clip")
        if "YARD031 :: DogPark Square Gazebo" not in by_name:
            errors.append("YARD031_square_gazebo_missing")

    # 15. Sprint 18 (YARD-022 & H4-010D): Zero parasitic north 1.8m walls S>50 in YARD010B,
    #     zero legacy Thuja duplicate in YARD017 (YARD036 preserved), YARD017 north lawn D<=36.90, H4010D present
    y10b_w = by_name.get("YARD010B :: OSM boundary walls")
    if y10b_w:
        mw_w = y10b_w.matrix_world
        n_north = sum(1 for p in y10b_w.data.polygons if cf.world_to_sdz(mw_w @ p.center)[0] > 50.0)
        if n_north > 0:
            errors.append(f"YARD022_parasitic_north_walls_remaining={n_north}")
    y17_fp = by_name.get("YARD017 :: Footpath, Thuja, Birch Curb & South Backboard")
    if y17_fp:
        thuja_rem = sum(
            1 for p in y17_fp.data.polygons
            if p.material_index < len(y17_fp.data.materials)
            and y17_fp.data.materials[p.material_index]
            and y17_fp.data.materials[p.material_index].name == "YARD017 :: Conical Thuja Foliage"
        )
        if thuja_rem > 0:
            errors.append(f"YARD022_legacy_thuja_duplicate_remaining={thuja_rem}")
    y17_lawn = by_name.get("YARD017 :: Courtyard Central Lawn")
    if y17_lawn:
        mw_l = y17_lawn.matrix_world
        max_dn = max(
            (cf.world_to_sdz(mw_l @ v.co)[1] for v in y17_lawn.data.vertices if cf.world_to_sdz(mw_l @ v.co)[0] > 70.0),
            default=0.0,
        )
        if max_dn > 36.90:
            errors.append(f"YARD022_lawn_rotunda_overlap_D={max_dn:.2f}")
    if "H4010D :: Courtyard Upper Galleries, Ladders & Roof" not in by_name:
        errors.append("H4010D_upper_courtyard_missing")

    # 16. Sprint 19 (ENV-003C & ENV-003E): Moskva River water at Z~=-3.80m upward normals,
    #     Berezhkovskaya granite parapet, Savvinskaya 2-tier quay, 6-lane roadway & 2 OSM bus stops
    env_w = by_name.get("ENV003C :: Moscow River Water")
    if not env_w:
        errors.append("ENV003C_river_water_missing")
    else:
        _, _, _, _, wz0, wz1 = obj_sdz(env_w)
        if not (-4.20 <= wz0 <= -3.40 and -4.20 <= wz1 <= -3.40):
            errors.append(f"ENV003C_water_z_out_of_range=({wz0:.2f},{wz1:.2f})")
    if "ENV003C :: Berezhkovskaya Granite Wall & Parapet" not in by_name:
        errors.append("ENV003C_berezhkovskaya_parapet_missing")
    if "ENV003C :: Savvinskaya Granite Levels & Stairs" not in by_name:
        errors.append("ENV003C_savvinskaya_levels_missing")
    if "ENV003E :: Roadway, Markings & Bridge Paving" not in by_name:
        errors.append("ENV003E_roadway_missing")
    if "ENV003E :: Bus Stop Pavilions" not in by_name:
        errors.append("ENV003E_bus_stops_missing")

    # 17. Sprint 20 (BUG-002..004): Unified Light brick on House 4, zero low orphan polygons in House4 facade — Roof,
    #     zero active duplicate Small pitched canopy on 4s2, wicket signs/keypad D >= 5.01, and zero downspout-window hits
    h4_shell = by_name.get("Бережковская набережная 4")
    if h4_shell:
        bad_h4_mats = [
            (h4_shell.data.materials[p.material_index].name if p.material_index < len(h4_shell.data.materials) and h4_shell.data.materials[p.material_index] else "NONE")
            for p in h4_shell.data.polygons
            if not (p.material_index < len(h4_shell.data.materials) and h4_shell.data.materials[p.material_index] and h4_shell.data.materials[p.material_index].name == "Light brick")
        ]
        if bad_h4_mats:
            errors.append(f"BUG004_house4_shell_not_light_brick={bad_h4_mats[:4]}")
    h4_roof = by_name.get("House4 facade — Roof")
    if h4_roof:
        mw_rf = h4_roof.matrix_world
        low_rf = sum(1 for p in h4_roof.data.polygons if (mw_rf @ p.center).z < 10.0)
        if low_rf > 0:
            errors.append(f"BUG002_orphan_low_roof_polygons={low_rf}")
    if "Small pitched canopy" in by_name:
        errors.append("BUG003_duplicate_4s2_small_pitched_canopy_still_visible")
    wk_signs = by_name.get("YARD031 :: Gate Catch Post Signs & Keypad")
    if wk_signs:
        _, _, wd0, _, _, _ = obj_sdz(wk_signs)
        if wd0 < 5.01:
            errors.append(f"BUG003_wicket_signs_encroach_leaf_D0={wd0:.3f}")
    ds_obj = by_name.get("H4010D :: Courtyard Balconies & Downspouts")
    if ds_obj:
        # Collect galvanized downspout vertex S centers (material slot 7: Galvanized Steel)
        mw_ds = ds_obj.matrix_world
        galv_s = []
        for p in ds_obj.data.polygons:
            mname = ds_obj.data.materials[p.material_index].name if p.material_index < len(ds_obj.data.materials) and ds_obj.data.materials[p.material_index] else ""
            if "Galvanized" in mname:
                cs, cd, cz = cf.world_to_sdz(mw_ds @ p.center)
                if 4.0 <= cz <= 28.0 and -0.35 <= cd <= 0.45:
                    galv_s.append(cs)
        win_ranges = []
        for wn in ("House4 facade — Glass", "House4 facade — Glass dark", "House4 facade — Glass pale"):
            wo = by_name.get(wn)
            if not wo:
                continue
            mw_w = wo.matrix_world
            for p in wo.data.polygons:
                pts_sdz = [cf.world_to_sdz(mw_w @ wo.data.vertices[vi].co) for vi in p.vertices]
                dm = sum(x[1] for x in pts_sdz) / len(pts_sdz)
                zm = sum(x[2] for x in pts_sdz) / len(pts_sdz)
                if -0.50 <= dm <= 0.50 and 0.8 <= zm <= 30.0:
                    win_ranges.append((min(x[0] for x in pts_sdz), max(x[0] for x in pts_sdz)))
        for gs in galv_s:
            for ws0, ws1 in win_ranges:
                if (ws0 - 0.05) <= gs <= (ws1 + 0.05):
                    errors.append(f"BUG004_downspout_hits_window_S={gs:.2f}_in_[{ws0:.2f},{ws1:.2f}]")
                    break
            if any(e.startswith("BUG004_downspout") for e in errors):
                break

    if errors:
        print(f"COURTYARD_PROPORTIONS_AUDIT_FAIL errors={errors}", flush=True)
        raise RuntimeError(f"PROCESS-084 COURTYARD_PROPORTIONS_AUDIT failed: {errors}")
    print("COURTYARD_PROPORTIONS_AUDIT_PASS checks=17 errors=[]", flush=True)


def optimize_scene_for_unity_export(scene, selected):
    """PERF-001 + PROCESS-084 + SEASON-001 (ADR-0002) in-memory export optimization (never mutates source .blend):
    1. Split Sapling trees into STATIC Bark + Season_Summer_Foliage :: <Tree> :: Leaves; decimate CC0 meshes.
    2. Mark summer planter/hosta foliage with Season_Summer_Foliage :: prefix.
    3. Merge small single-material static detail objects per collection+material, keeping Season_* unmerged from STATIC."""
    run_courtyard_proportions_audit(scene, selected)

    # Step 1: Decimate shared mesh datablocks, split Sapling Bark vs Season_Summer_Foliage Leaves,
    # and separate deciduous shrub/foliage materials (VIS-004) while keeping Evergreen Thuja STATIC!
    decimated_cache = {}
    decimated_count = 0
    sapling_bark_split = 0
    shrub_submesh_splits = 0
    extra_seasonal_objs = []
    summer_shrub_mat_tokens = ("courtyard low shrub", "mural flowerbed shrub")

    for obj in list(selected):
        me = obj.data
        poly_count = len(me.polygons)
        cname = obj.users_collection[0].name if obj.users_collection else ""
        mat_names_low = [m.name.lower() for m in me.materials if m]
        is_thuja_only = any("thuja" in mn for mn in mat_names_low) and len(mat_names_low) == 1

        # VIS-004: Split deciduous shrub faces out of multi-material static meshes (keeping Thuja/walls/paths STATIC!)
        if len(me.materials) > 1 and not obj.name.startswith("Season_"):
            shrub_idxs = {
                idx for idx, m in enumerate(me.materials)
                if m and any(tok in m.name.lower() for tok in summer_shrub_mat_tokens) and "thuja" not in m.name.lower()
            }
            if shrub_idxs and len(shrub_idxs) < len(me.materials):
                bm_keep = bmesh.new()
                bm_keep.from_mesh(me)
                del_sh = [f for f in bm_keep.faces if f.material_index in shrub_idxs]
                if del_sh:
                    bmesh.ops.delete(bm_keep, geom=del_sh, context="FACES")
                    bmesh.ops.delete(bm_keep, geom=[v for v in bm_keep.verts if not v.link_faces], context="VERTS")
                    keep_me = bpy.data.meshes.new(me.name + "_static_no_shrub")
                    bm_keep.to_mesh(keep_me)
                    for m in me.materials:
                        keep_me.materials.append(m)
                    obj.data = keep_me
                bm_keep.free()

                bm_sh = bmesh.new()
                bm_sh.from_mesh(me)
                del_non = [f for f in bm_sh.faces if f.material_index not in shrub_idxs]
                if del_non:
                    bmesh.ops.delete(bm_sh, geom=del_non, context="FACES")
                    bmesh.ops.delete(bm_sh, geom=[v for v in bm_sh.verts if not v.link_faces], context="VERTS")
                if len(bm_sh.faces) > 0:
                    sh_me = bpy.data.meshes.new(me.name + "_summer_shrubs")
                    bm_sh.to_mesh(sh_me)
                    for m in me.materials:
                        sh_me.materials.append(m)
                    sh_obj = bpy.data.objects.new(f"Season_Summer_Foliage :: {obj.name} :: Shrubs", sh_me)
                    sh_obj.matrix_world = obj.matrix_world.copy()
                    scene.collection.objects.link(sh_obj)
                    extra_seasonal_objs.append(sh_obj)
                    shrub_submesh_splits += 1
                bm_sh.free()
                me = obj.data
                poly_count = len(me.polygons)
                mat_names_low = [m.name.lower() for m in me.materials if m]

        # Tag single-purpose summer-only foliage/blossoms/shrubs/icosphere-leaves for SEASON-001 + VIS-004
        is_single_deciduous = (
            not obj.name.startswith("Season_")
            and not is_thuja_only
            and (
                obj.name.startswith("CC0 :: Shrub")
                or "planter foliage" in obj.name.lower()
                or "hosta blossoms" in obj.name.lower()
                or any(
                    "planter foliage" in mn
                    or "hosta blossoms" in mn
                    or mn == "leaves"
                    or mn == "shrub_01"
                    for mn in mat_names_low
                )
            )
        )
        if is_single_deciduous:
            obj.name = f"Season_Summer_Foliage :: {obj.name}"

        if poly_count < 10000:
            continue
        ratio = None
        is_sapling_tree = False
        if obj.name.startswith("CC0 :: Shrub") or obj.name.startswith("Season_Summer_Foliage :: CC0 :: Shrub"):
            ratio = 0.035
        elif "Leaves" in obj.name:
            ratio = 0.30
        elif "Sapling" in cname or "Maple" in obj.name or "Birch" in obj.name:
            ratio = 0.45
            is_sapling_tree = True
        elif obj.name.startswith("CC0 :: "):
            ratio = 0.22
        if ratio is None:
            continue
        key = (me.name, ratio, is_sapling_tree)
        if key not in decimated_cache:
            if is_sapling_tree:
                decimated_cache[key] = split_and_decimate_sapling(me, bark_ratio=ratio, leaf_keep_step=2)
            else:
                decimated_cache[key] = (decimate_mesh_datablock(me, ratio), None)
            decimated_count += 1
        bark_me, leaves_me = decimated_cache[key]
        obj.data = bark_me
        if is_sapling_tree and leaves_me is not None:
            orig_name = obj.name
            obj.name = f"{orig_name} :: Bark"
            leaf_obj = bpy.data.objects.new(f"Season_Summer_Foliage :: {orig_name} :: Leaves", leaves_me)
            leaf_obj.matrix_world = obj.matrix_world.copy()
            scene.collection.objects.link(leaf_obj)
            extra_seasonal_objs.append(leaf_obj)
            sapling_bark_split += 1

    selected.extend(extra_seasonal_objs)
    print(f"VIS004_SEASONAL_SHRUB_SPLITS count={shrub_submesh_splits}", flush=True)

    # Step 2: Merge small single-material static detail meshes per (collection, material)
    protected_exact = {
        "Бережковская набережная 4",
        "District Ground",
        "District Asphalt",
        "District Paving",
        "District Grass",
        "V41 :: Q07 lawn border (photo estimate)",
        "Export origin",
        "Export east",
        "Export north",
    }
    protected_prefixes = (
        "House4 entrance ", "CC0 :: ", "Landmark :: ", "District ",
        "YARD010A :: ", "YARD029 :: ", "YARD031 :: ",
        "H4010A :: ", "H4010B :: ", "ENV003B :: ", "Season_",
    )
    merge_groups = {}
    keep_direct = []

    for obj in selected:
        if (
            obj.name in protected_exact
            or obj.name.startswith(protected_prefixes)
            or obj.parent is not None  # keep animated hierarchies (gate/wicket roots) intact
            or len(obj.data.materials) != 1
            or obj.data.materials[0] is None
            or len(obj.data.polygons) > 4000
        ):
            keep_direct.append(obj)
            continue
        cname = obj.users_collection[0].name if obj.users_collection else "root"
        if "Sapling" in cname or "Entrance 1" in cname or cname.startswith("Season_"):
            keep_direct.append(obj)
            continue
        mname = obj.data.materials[0].name
        merge_groups.setdefault((cname, mname), []).append(obj)

    merged_objs = []
    for (cname, mname), objs in merge_groups.items():
        if len(objs) < 2:
            keep_direct.extend(objs)
            continue
        # Join copies into a single static batch mesh in world coordinates
        bm = bmesh.new()
        for o in objs:
            mw = o.matrix_world
            o_me = o.data
            # Ensure UV0 exists on all merged pieces so UV transfer never drops
            if not o_me.uv_layers:
                o_me.uv_layers.new(name="UVMap")
            sub = bmesh.new()
            sub.from_mesh(o_me)
            bmesh.ops.transform(sub, matrix=mw, verts=sub.verts)
            # Copy via temp mesh to preserve UVs cleanly
            tmp_me = bpy.data.meshes.new("_merge_tmp")
            sub.to_mesh(tmp_me)
            sub.free()
            bm.from_mesh(tmp_me)
            bpy.data.meshes.remove(tmp_me)
        prefix = "V41 :: Batch" if cname.startswith("V41") else "Batch"
        safe_c = cname[:28].replace("\u2014", "-").strip()
        safe_m = mname[:24].replace("\u2014", "-").strip()
        b_name = f"{prefix} :: {safe_c} :: {safe_m}"
        b_me = bpy.data.meshes.new(b_name)
        bm.to_mesh(b_me)
        bm.free()
        b_me.materials.append(objs[0].data.materials[0])
        b_obj = bpy.data.objects.new(b_name, b_me)
        scene.collection.objects.link(b_obj)
        merged_objs.append(b_obj)

    final_selected = keep_direct + merged_objs
    summer_nodes = sum(1 for o in final_selected if o.name.startswith("Season_Summer_Foliage"))
    winter_nodes = sum(1 for o in final_selected if o.name.startswith("Season_Winter_Snow"))
    print(f"SEASON001_SPLIT_PASS sapling_bark_split={sapling_bark_split} summer_foliage_nodes={summer_nodes} winter_snow_nodes={winter_nodes}", flush=True)

    # PROCESS-082: Audit UV0 on all YARD/ENV/H4009/H4010 meshes before FBX export
    yard_missing_uv = [
        o.name for o in final_selected
        if o.type == "MESH" and any(k in o.name for k in ("YARD010", "YARD011", "YARD012", "YARD013", "YARD015", "YARD016", "YARD017", "YARD018", "YARD019", "YARD029", "YARD031", "ENV003", "H4009", "H4010", "Boilerhouse4s2", "Third row"))
        and not o.data.uv_layers
    ]
    print(f"EXPORT_UV_AUDIT yard_missing_uv={yard_missing_uv}", flush=True)
    if yard_missing_uv:
        raise RuntimeError(f"PROCESS-082 UV0 audit failed on yard meshes: {yard_missing_uv}")
    print(f"PERF001_EXPORT_OPT decimated_blocks={decimated_count} before_objs={len(selected)} after_objs={len(final_selected)}", flush=True)
    return final_selected


def main():
    assert SOURCE_BLEND.is_file(), "Missing DorogomilovoUnified.blend"
    assert BRICK_MAPS_JSON.is_file(), "Missing baked brick-materials.json"
    source_sha = sha256_file(SOURCE_BLEND)
    brick_data = json.loads(BRICK_MAPS_JSON.read_text(encoding="utf-8"))
    brick_records = {r["name"]: r for r in brick_data["materials"]}
    assert {"Ochre brick", "Light brick", "Warm brick", "Peach brick"}.issubset(brick_records)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=str(SOURCE_BLEND))
    scene = bpy.data.scenes[SCENE_DISTRICT]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()

    mount_matrix, u0_wall = get_mount_frame(scene)
    excluded_objs = set()
    for coll in scene.collection.children_recursive:
        if coll.hide_viewport or coll.hide_render or coll.name == ARCHIVE_COLLECTION_NAME:
            excluded_objs.update(coll.all_objects)

    light_brick = bpy.data.materials["Light brick"]
    peach_urp = bpy.data.materials.get("Peach brick") or make_constant_material("V41 Peach Plinth URP", (0.78, 0.49, 0.31), roughness=0.83, metallic=0.0, alpha=1.0)

    selected = []
    split_plinth_count = 0
    remapped_brick_count = 0

    for obj in list(scene.objects):
        if obj.type != "MESH" or obj in excluded_objs or obj.hide_viewport:
            continue
        if len(obj.data.polygons) == 0:
            continue
        obj.hide_set(False)
        obj.hide_render = False
        # Convert procedural V41 brick / peach plinth meshes cleanly for Unity URP (in-memory only!)
        mat_names = {m.name for m in obj.data.materials if m}
        if any(nm in PEACH_PLINTH_SOURCE_MATS for nm in mat_names):
            obj.data = obj.data.copy()
            split_peach_plinth_geometry(obj, peach_urp, light_brick, mount_matrix, u0_wall)
            split_plinth_count += 1
        elif any(nm in UNIFIED_LIGHT_BRICK_MATS for nm in mat_names):
            obj.data = obj.data.copy()
            for slot in obj.material_slots:
                if slot.material and slot.material.name in UNIFIED_LIGHT_BRICK_MATS:
                    slot.material = light_brick
            apply_wall_metre_uvs(obj, mount_matrix, u0_wall)
            remapped_brick_count += 1
        selected.append(obj)

    # PERF-001: Decimate ultra-high-poly vegetation/CC0 and merge small static sub-meshes per collection+material
    selected = optimize_scene_for_unity_export(scene, selected)

    # Add 10 m metre axis calibration probes (standard ReconstructionBuild contract)
    probe_objs = []
    for pname, loc in (("Export origin", (0.0, 0.0, 0.5)), ("Export east", (10.0, 0.0, 0.5)), ("Export north", (0.0, 10.0, 0.5))):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        p_obj = bpy.context.object
        p_obj.name = pname
        p_obj.data.materials.append(bpy.data.materials["Concrete"])
        selected.append(p_obj)
        probe_objs.append(p_obj)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in selected:
        obj.select_set(True)

    # PERF-002: Hard material hygiene gate — zero missing/None materials allowed on exported meshes!
    missing_mat_meshes = []
    for obj in selected:
        if len(obj.data.materials) == 0 or any(m is None for m in obj.data.materials):
            missing_mat_meshes.append(obj.name)
    if missing_mat_meshes:
        print(f"EXPORT_MATERIAL_AUDIT_FAIL fallback_assigned={len(missing_mat_meshes)} meshes={missing_mat_meshes}", flush=True)
        raise RuntimeError(f"PERF-002 hard gate: {len(missing_mat_meshes)} meshes missing materials: {missing_mat_meshes}")
    print("EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0", flush=True)

    # Build deduplicated material manifest (preventing safe-path collisions)
    materials_by_name = {}
    safe_paths_seen = set()
    for obj in selected:
        for slot in obj.material_slots:
            mat = slot.material
            if mat is None:
                continue
            safe = "".join(c if c.isalnum() else "_" for c in mat.name)
            if mat.name not in materials_by_name:
                if safe.lower() in safe_paths_seen:
                    # Deduplicate rare safe-name collision in-memory for clean Unity .mat paths
                    idx = 2
                    while "{0}_{1}".format(safe, idx).lower() in safe_paths_seen:
                        idx += 1
                    mat.name = "{0} {1}".format(mat.name, idx)
                    safe = "".join(c if c.isalnum() else "_" for c in mat.name)
                safe_paths_seen.add(safe.lower())
                materials_by_name[mat.name] = extract_material_record(mat, brick_records)

    fbx_path = OUT_DIR / "DorogomilovoUnifiedV41.fbx"
    gate_root_names = {"Vehicle sliding gate root", "Pedestrian wicket root", "Wicket hinge pivot.003"}
    gate_roots = {
        obj.parent for obj in selected
        if obj.parent is not None
        and obj.parent.type == "EMPTY"
        and obj.parent.name in gate_root_names
        and obj.parent not in excluded_objs
        and not obj.parent.hide_viewport
    }
    for root in gate_roots:
        root.hide_set(False)
        root.select_set(True)
    export_fbx(fbx_path, include_selected_empties=bool(gate_roots))
    fbx_sha = sha256_file(fbx_path)

    manifest = {
        "schema_version": 2,
        "color_space": "linear",
        "material_profile": "fbx_urp_explicit_pbr_v2",
        "source_master": str(SOURCE_BLEND.relative_to(ROOT)).replace("\\", "/"),
        "source_master_sha256": source_sha,
        "fbx_file": str(fbx_path.relative_to(ROOT)).replace("\\", "/"),
        "geometry_sha256": fbx_sha,
        "mesh_count": len(selected),
        "split_plinth_meshes": split_plinth_count,
        "remapped_light_brick_meshes": remapped_brick_count,
        "brick_materials_source": str(BRICK_MAPS_JSON.relative_to(ROOT)).replace("\\", "/"),
        "brick_materials_sha256": sha256_file(BRICK_MAPS_JSON),
        "axis_probes": ["Export origin", "Export east", "Export north"],
        "materials": list(materials_by_name.values()),
    }
    manifest_path = OUT_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Independent FBX roundtrip check in a clean empty scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(fbx_path))
    reimported = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    house_rt = next((o for o in reimported if o.name == "Бережковская набережная 4"), None)
    assert house_rt is not None, "Roundtrip missing House 4"
    pts_h4 = [house_rt.matrix_world @ Vector(c) for c in house_rt.bound_box]
    h4_height = round(max(p.z for p in pts_h4) - min(p.z for p in pts_h4), 4)
    assert abs(h4_height - 30.35) < 0.02, "Roundtrip House 4 height mismatch: {0}".format(h4_height)
    v41_rt = [o for o in reimported if o.name.startswith("V41 :: ")]
    assert len(v41_rt) >= 15, "Roundtrip V41 mesh/batch count too low: {0}".format(len(v41_rt))
    season_rt = [o for o in reimported if o.name.startswith("Season_Summer_Foliage")]
    assert len(season_rt) >= 10, "SEASON-001 Roundtrip missing Season_Summer_Foliage nodes: {0}".format(len(season_rt))
    rt_names = {o.name for o in reimported}
    for required_name in ("District Ground", "District Asphalt", "District Paving", "House4 entrance 01 \u2014 Door"):
        assert required_name in rt_names, "Roundtrip missing required district mesh: {0}".format(required_name)
    assert sha256_file(SOURCE_BLEND) == source_sha, "Source DorogomilovoUnified.blend was modified!"

    receipt = {
        "task": "UNITY-011",
        "source_blend": str(SOURCE_BLEND.relative_to(ROOT)).replace("\\", "/"),
        "source_sha256": source_sha,
        "fbx_path": str(fbx_path.relative_to(ROOT)).replace("\\", "/"),
        "fbx_sha256": fbx_sha,
        "fbx_bytes": fbx_path.stat().st_size,
        "manifest_sha256": sha256_file(manifest_path),
        "exported_meshes": len(selected),
        "reimported_meshes": len(reimported),
        "reimported_v41_meshes": len(v41_rt),
        "reimported_season_summer_nodes": len(season_rt),
        "roundtrip_house4_height_m": h4_height,
        "material_count": len(materials_by_name),
        "source_unchanged": True,
    }
    (EVIDENCE_DIR / "export-receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("UNIFIED_UNITY_EXPORT_PASS", json.dumps({"meshes": len(reimported), "v41": len(v41_rt), "season_summer": len(season_rt), "materials": len(materials_by_name), "h4_height": h4_height}), flush=True)


if __name__ == "__main__":
    main()
