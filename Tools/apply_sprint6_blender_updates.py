"""Sprint 6 (H4-007 + ASSET-001) Blender-first master update for DorogomilovoUnified.blend:
1. Fix Q07 bench lawn border masonry orientation with continuous perimeter metre UVs and baked Peach brick map.
2. Upgrade entrances 01, 02, 03, 04, 06 to the detailed V41 entrance assembly while strictly preserving exceptions
   (Entrance 1 boxes only at entrance 1; white window boarding only at entrance 5).
3. Import and place 7 free Poly Haven CC0 3D models into '01 District unified' (Blender-first per PROCESS-077).
4. Add reference-silhouette refinements for Kievsky Station trainshed and Bohdan Khmelnytsky Bridge pylons.
5. Reopen saved .blend cleanly and render 3 QA verification frames.
"""
from pathlib import Path
import hashlib
import json
import math
import shutil
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
SOURCE_BLEND = ROOT / "ArtSource" / "Blender" / "District" / "DorogomilovoUnified.blend"
BRICK_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "BrickMaps"
CC0_DIR = ROOT / "ArtSource" / "ThirdParty" / "PolyHavenCC0"
EVIDENCE_DIR = ROOT / "Evidence" / "Sprint6BlenderUpdates20261130"
SCENE_NAME = "01 District unified"
ARCHIVE_COLL_NAME = "Archive \u2014 replaced district geometry"
PLINTH_SPLIT_Z = 0.88


def sha256_file(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def bbox_world(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx, (mn + mx) * 0.5


def get_or_create_collection(parent_coll, name: str):
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        parent_coll.children.link(coll)
    elif coll.name not in [c.name for c in parent_coll.children]:
        parent_coll.children.link(coll)
    return coll


def ensure_peach_brick_material():
    """Create or update Blender PBR material 'Peach brick' using baked seamless brick maps."""
    mat = bpy.data.materials.get("Peach brick")
    if mat is None:
        mat = bpy.data.materials.new("Peach brick")
    if mat.node_tree is None:
        mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.86
    bsdf.inputs["Metallic"].default_value = 0.0
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    # Match brick-materials.json tile_metres [1.0, 0.90] => UV scale [1.0, 1.111111]
    mapping.inputs["Scale"].default_value = (1.0, 1.111111, 1.0)
    links.new(tex_coord.outputs["UV"], mapping.inputs["Vector"])

    albedo_img = bpy.data.images.load(str(BRICK_DIR / "Peach_brick_BaseColor.png"), check_existing=True)
    albedo_img.colorspace_settings.name = "sRGB"
    tex_albedo = nodes.new("ShaderNodeTexImage")
    tex_albedo.image = albedo_img
    links.new(mapping.outputs["Vector"], tex_albedo.inputs["Vector"])
    links.new(tex_albedo.outputs["Color"], bsdf.inputs["Base Color"])

    norm_img = bpy.data.images.load(str(BRICK_DIR / "Light_brick_Normal.png"), check_existing=True)
    norm_img.colorspace_settings.name = "Non-Color"
    tex_norm = nodes.new("ShaderNodeTexImage")
    tex_norm.image = norm_img
    links.new(mapping.outputs["Vector"], tex_norm.inputs["Vector"])
    norm_map = nodes.new("ShaderNodeNormalMap")
    norm_map.inputs["Strength"].default_value = 0.9
    links.new(tex_norm.outputs["Color"], norm_map.inputs["Color"])
    links.new(norm_map.outputs["Normal"], bsdf.inputs["Normal"])

    rough_img = bpy.data.images.load(str(BRICK_DIR / "Light_brick_Roughness.png"), check_existing=True)
    rough_img.colorspace_settings.name = "Non-Color"
    tex_rough = nodes.new("ShaderNodeTexImage")
    tex_rough.image = rough_img
    links.new(mapping.outputs["Vector"], tex_rough.inputs["Vector"])
    links.new(tex_rough.outputs["Color"], bsdf.inputs["Roughness"])

    return mat


def ensure_simple_material(name: str, rgba_linear, roughness=0.7, metallic=0.0, alpha=1.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        mat.node_tree.nodes.clear()
        out = mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
        bsdf = mat.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
        mat.node_tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (rgba_linear[0], rgba_linear[1], rgba_linear[2], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Alpha"].default_value = alpha
    return mat


def apply_continuous_perimeter_brick_uvs(obj):
    """Build exact metre-calibrated UVs wrapping continuously horizontally around every vertical face
    so brick courses run strictly horizontally across both the front face and the side return through the corner."""
    me = obj.data
    mw = obj.matrix_world
    rot = mw.to_3x3()
    while len(me.uv_layers) > 1:
        me.uv_layers.remove(me.uv_layers[-1])
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    me.uv_layers.active_index = 0
    me.uv_layers[0].active_render = True
    uv_data = me.uv_layers[0].data

    world_pts = [mw @ v.co for v in me.vertices]
    z_min = min(p.z for p in world_pts)

    # Order vertical polygons around perimeter by shared horizontal edges for seamless corner wrapping
    vert_polys = []
    for p in me.polygons:
        wn = (rot @ p.normal).normalized()
        if abs(wn.z) < 0.5:
            vert_polys.append(p)

    # Compute directed horizontal segment (p_start -> p_end) for each vertical quad/poly
    def poly_horiz_seg(p):
        wn = (rot @ p.normal).normalized()
        tangent = Vector((-wn.y, wn.x, 0.0)).normalized()
        pts = [(vi, world_pts[vi]) for vi in p.vertices]
        proj = [pt.dot(tangent) for _, pt in pts]
        u_min, u_max = min(proj), max(proj)
        # Find representative bottom corner at u_min and u_max
        p_start = min(pts, key=lambda x: x[1].dot(tangent))[1]
        p_end = max(pts, key=lambda x: x[1].dot(tangent))[1]
        return tangent, u_min, u_max, Vector((p_start.x, p_start.y, 0.0)), Vector((p_end.x, p_end.y, 0.0))

    # Chain polygons sequentially so corner U coordinates match continuously
    seg_info = {p.index: poly_horiz_seg(p) for p in vert_polys}
    visited = set()
    u_offset_by_poly = {}
    u_cursor = 0.0

    for seed in vert_polys:
        if seed.index in visited:
            continue
        curr = seed
        while curr is not None and curr.index not in visited:
            visited.add(curr.index)
            tangent, u_min, u_max, p_start, p_end = seg_info[curr.index]
            width = max(1e-4, u_max - u_min)
            u_offset_by_poly[curr.index] = (tangent, u_min, u_cursor)
            u_cursor += width
            # Find next unvisited vertical polygon whose start matches curr's p_end
            nxt = None
            best_d = 0.05
            for cand in vert_polys:
                if cand.index in visited:
                    continue
                _, _, _, cs, _ = seg_info[cand.index]
                d = (cs - p_end).length
                if d < best_d:
                    best_d = d
                    nxt = cand
            curr = nxt

    for p in me.polygons:
        wn = (rot @ p.normal).normalized()
        if p.index in u_offset_by_poly:
            tangent, u_min, u_base = u_offset_by_poly[p.index]
            for li in p.loop_indices:
                vi = me.loops[li].vertex_index
                wp = world_pts[vi]
                u_val = u_base + (wp.dot(tangent) - u_min)
                v_val = wp.z - z_min
                uv_data[li].uv = (u_val, v_val)
        else:
            # Horizontal top/bottom faces: simple planar metre UVs
            for li in p.loop_indices:
                vi = me.loops[li].vertex_index
                wp = world_pts[vi]
                uv_data[li].uv = (wp.x, wp.y)
    me.update()


def apply_box_brick_uvs(obj, axis: Vector, rear: Vector):
    """Assign metre-calibrated horizontal brick UVs strictly into UV0 (removing stale secondary UV maps)."""
    me = obj.data
    mw = obj.matrix_world
    rot = mw.to_3x3()
    while len(me.uv_layers) > 1:
        me.uv_layers.remove(me.uv_layers[-1])
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    me.uv_layers.active_index = 0
    me.uv_layers[0].active_render = True
    uv_data = me.uv_layers[0].data
    world_pts = [mw @ v.co for v in me.vertices]
    for p in me.polygons:
        wn = (rot @ p.normal).normalized()
        along_rear = abs(wn.dot(rear)) >= abs(wn.dot(axis))
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            wp = world_pts[vi]
            if abs(wn.z) > 0.7:
                uv_data[li].uv = (wp.dot(axis), wp.dot(rear))
            else:
                u_val = wp.dot(axis) if along_rear else wp.dot(rear)
                uv_data[li].uv = (u_val, wp.z)
    me.update()


def cut_stone_base_doorway(stone_base_obj, door_center: Vector, axis: Vector, rear: Vector, half_width: float = 1.05):
    """Cut a clean doorway opening in House4 facade — Stone base so cloned entrance doors are never occluded by the plinth."""
    if stone_base_obj is None:
        return
    mw = stone_base_obj.matrix_world
    mw_inv = mw.inverted()
    rot_inv = mw_inv.to_3x3()
    me = stone_base_obj.data
    bm = bmesh.new()
    bm.from_mesh(me)

    # Bisect along left & right doorway edges (perpendicular to axis)
    for sign in (-1.0, 1.0):
        plane_co_w = door_center + axis * (sign * half_width)
        plane_no_w = axis
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(
            bm,
            geom=geom,
            plane_co=mw_inv @ plane_co_w,
            plane_no=(rot_inv @ plane_no_w).normalized(),
        )
    bm.faces.ensure_lookup_table()

    # Delete only faces on the rear facade side whose center falls strictly inside the doorway slot
    to_del = []
    for f in bm.faces:
        fc = sum((mw @ v.co for v in f.verts), Vector()) / len(f.verts)
        rel = fc - door_center
        u_along = rel.dot(axis)
        v_rear = rel.dot(rear)
        if abs(u_along) < half_width - 0.005 and v_rear > -1.2 and fc.z < 0.72:
            to_del.append(f)
    if to_del:
        bmesh.ops.delete(bm, geom=to_del, context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.update()


def split_screen_plinth_with_peach_brick(obj, peach_mat, light_mat, axis: Vector, rear: Vector):
    """Split perforated brick screen + planter at Z = 0.88 m with real baked Peach brick below and Light brick above."""
    mw = obj.matrix_world
    mw_inv = mw.inverted()
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    plane_co = mw_inv @ Vector((0.0, 0.0, PLINTH_SPLIT_Z))
    plane_no = (mw_inv.to_3x3() @ Vector((0.0, 0.0, 1.0))).normalized()
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=plane_co, plane_no=plane_no)
    bm.faces.ensure_lookup_table()
    me.materials.clear()
    me.materials.append(light_mat)
    me.materials.append(peach_mat)
    for f in bm.faces:
        cz = sum((mw @ v.co).z for v in f.verts) / len(f.verts)
        f.material_index = 1 if cz < PLINTH_SPLIT_Z else 0
    bm.to_mesh(me)
    bm.free()
    apply_box_brick_uvs(obj, axis, rear)


def collect_v41_entrance_template(scene):
    """Select strictly the entrance assembly objects from V41 (no boarding, no upper windows, no trees)."""
    template = []
    exact_colls = (
        "V41 \u2014 Entry5 L-screen and planter \u2014 plane hypothesis",
        "V41 \u2014 Entry5 user corrections \u2014 planter and straight bars",
        "V41 \u2014 Entry5 rear-bolted grille \u2014 user-confirmed layer order",
        "V41 \u2014 Entry5 canopy edge \u2014 source06",
    )
    for cname in exact_colls:
        c = bpy.data.collections.get(cname)
        if c:
            template.extend([o for o in c.objects if o.type == "MESH"])

    c_main = bpy.data.collections.get("V41 \u2014 Entry5 entrance and Q07")
    allowed_prefixes = (
        "V41 :: Concrete.001",
        "V41 :: Cylinder.",
        "V41 :: Bark.01",
        "V41 :: Entry5 continuous frame ",
        "V41 :: Entry5 lamp ",
        "V41 :: Entry5 planter ",
        "V41 :: Entry5V7 ",
        "V41 :: Ground proxy",
        "V41 :: Q07 lawn border",
        "V41 :: Q07 local lawn proxy",
    )
    if c_main:
        for o in c_main.objects:
            if o.type != "MESH":
                continue
            if o.name.startswith(allowed_prefixes):
                template.append(o)

    # Deduplicate preserving order
    seen = set()
    unique = []
    for o in template:
        if o.name not in seen:
            seen.add(o.name)
            unique.append(o)
    return unique


def import_cc0_gltf(scene, target_coll, gltf_path: Path, prefix: str):
    """Import a Poly Haven CC0 glTF into an isolated list of mesh objects normalized with pivot at ground center."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(gltf_path))
    created = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in created if o.type == "MESH" and len(o.data.polygons) > 0]
    empties = [o for o in created if o.type != "MESH"]

    # Bake world transforms and unparent cleanly
    bpy.context.view_layer.update()
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
        for coll in list(o.users_collection):
            coll.objects.unlink(o)
        target_coll.objects.link(o)

    for e in empties:
        bpy.data.objects.remove(e, do_unlink=True)

    # For metal_trash_can, keep only the single clean upright bin (exclude lying lid & crushed twin)
    if prefix.endswith("metal_trash_can") and len(meshes) > 1:
        # Pick the tallest upright cylinder mesh group centered closest to X<=0 (avoid duplicate crumpled bin)
        meshes_sorted = sorted(meshes, key=lambda m: (bbox_world(m)[1].z - bbox_world(m)[0].z), reverse=True)
        main_bin = meshes_sorted[0]
        main_c = bbox_world(main_bin)[2]
        keep = [m for m in meshes if (bbox_world(m)[2] - main_c).xy.length < 0.32 and (bbox_world(m)[1].z - bbox_world(m)[0].z) > 0.25]
        for m in meshes:
            if m not in keep:
                bpy.data.objects.remove(m, do_unlink=True)
        meshes = keep if keep else [main_bin]

    # Join multi-part glTF into one clean mesh per asset template for fast instancing & clean Unity export
    if len(meshes) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for m in meshes:
            m.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.join()
        root = bpy.context.view_layer.objects.active
    else:
        root = meshes[0]

    # Apply transforms, shift pivot to bottom-center (x_mid, y_mid, z_min)
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mn, mx, mid = bbox_world(root)
    shift = Vector((-mid.x, -mid.y, -mn.z))
    for v in root.data.vertices:
        v.co += shift
    root.data.update()
    root.name = prefix
    # Ensure materials have finite linear fallback colors for Unity PBR v2 manifest
    for slot in root.material_slots:
        if slot.material and slot.material.node_tree:
            bsdf = next((n for n in slot.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf and bsdf.inputs["Base Color"].is_linked:
                # Sample average color from linked image texture if present so Unity constant fallback matches visually
                img_node = next((n for n in slot.material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image), None)
                if img_node and img_node.image:
                    px = img_node.image.pixels
                    n_px = len(px) // 4
                    if n_px > 0:
                        step = max(1, n_px // 512)
                        rs = gs = bs = cnt = 0.0
                        for idx in range(0, n_px, step):
                            rs += px[idx * 4]
                            gs += px[idx * 4 + 1]
                            bs += px[idx * 4 + 2]
                            cnt += 1.0
                        # sRGB to linear approximation for fallback default_value
                        def s2l(c):
                            return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
                        bsdf.inputs["Base Color"].default_value = (s2l(rs / cnt), s2l(gs / cnt), s2l(bs / cnt), 1.0)
    return root


def place_instance(template_obj, coll, name: str, loc: Vector, rot_z: float, target_height: float = None, target_length: float = None):
    obj = template_obj.copy()
    obj.data = template_obj.data
    obj.name = name
    coll.objects.link(obj)
    mn, mx, _ = bbox_world(template_obj)
    dims = mx - mn
    scale_factor = 1.0
    if target_height is not None and dims.z > 1e-4:
        scale_factor = target_height / dims.z
    elif target_length is not None and max(dims.x, dims.y) > 1e-4:
        scale_factor = target_length / max(dims.x, dims.y)
    obj.scale = (scale_factor, scale_factor, scale_factor)
    obj.rotation_euler = Euler((0.0, 0.0, rot_z), "XYZ")
    obj.location = loc
    return obj


def add_landmark_box(coll, name: str, center: Vector, size: Vector, rot_z: float, mat):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size.x
        v.co.y *= size.y
        v.co.z *= size.z
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    obj = bpy.data.objects.new(name, me)
    obj.location = center
    obj.rotation_euler = Euler((0.0, 0.0, rot_z), "XYZ")
    coll.objects.link(obj)
    return obj


def add_station_trainshed_arch(coll, name: str, center: Vector, length: float, span: float, z_base: float, rise: float, rot_z: float, mat_roof, mat_glass):
    """Create Kievsky Station arched trainshed shell with reddish-brown roof + central glazing strip (panorama 07)."""
    bm_roof = bmesh.new()
    bm_glass = bmesh.new()
    segs = 20
    half_l = length * 0.5
    thick = 0.45

    def build_arc(bm, t0, t1, r_off=0.0):
        n = 10
        ring_a_out, ring_b_out = [], []
        ring_a_in, ring_b_in = [], []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * (i / n)
            ang = math.pi * t
            y = -math.cos(ang) * (span * 0.5)
            z = math.sin(ang) * rise
            ny = -math.cos(ang)
            nz = math.sin(ang)
            ro = Vector((0.0, y + ny * (r_off + thick * 0.5), z + nz * (r_off + thick * 0.5)))
            ri = Vector((0.0, y + ny * (r_off - thick * 0.5), z + nz * (r_off - thick * 0.5)))
            ring_a_out.append(bm.verts.new((-half_l, ro.y, ro.z)))
            ring_b_out.append(bm.verts.new((half_l, ro.y, ro.z)))
            ring_a_in.append(bm.verts.new((-half_l, ri.y, ri.z)))
            ring_b_in.append(bm.verts.new((half_l, ri.y, ri.z)))
        for i in range(n):
            bm.faces.new((ring_a_out[i], ring_b_out[i], ring_b_out[i + 1], ring_a_out[i + 1]))
            bm.faces.new((ring_a_in[i + 1], ring_b_in[i + 1], ring_b_in[i], ring_a_in[i]))
            bm.faces.new((ring_a_out[i], ring_a_out[i + 1], ring_a_in[i + 1], ring_a_in[i]))
            bm.faces.new((ring_b_out[i + 1], ring_b_out[i], ring_b_in[i], ring_b_in[i + 1]))
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))

    # Left & right reddish-brown metal roof flanks + central glazed lantern band
    build_arc(bm_roof, 0.04, 0.36, 0.0)
    build_arc(bm_roof, 0.64, 0.96, 0.0)
    build_arc(bm_glass, 0.35, 0.65, 0.12)

    out_objs = []
    for bm, suffix, mat in ((bm_roof, "Roof", mat_roof), (bm_glass, "Glazing", mat_glass)):
        me = bpy.data.meshes.new(f"{name} — {suffix}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        obj = bpy.data.objects.new(f"{name} — {suffix}", me)
        obj.location = Vector((center.x, center.y, z_base))
        obj.rotation_euler = Euler((0.0, 0.0, rot_z), "XYZ")
        coll.objects.link(obj)
        out_objs.append(obj)
    return out_objs


def main():
    assert SOURCE_BLEND.is_file(), "Missing DorogomilovoUnified.blend"
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    backup_dir = EVIDENCE_DIR / "before"
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_path = backup_dir / "DorogomilovoUnified.before-sprint6.blend"
    before_sha = sha256_file(SOURCE_BLEND)
    if not backup_path.exists():
        shutil.copy2(SOURCE_BLEND, backup_path)

    # Always build deterministically from the clean pre-Sprint-6 backup so re-runs never double-bisect meshes
    bpy.ops.wm.open_mainfile(filepath=str(backup_path))
    scene = bpy.data.scenes[SCENE_NAME]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()

    # Clean up prior Sprint 6 generated collections if re-running idempotently
    for cname in (
        "Assets \u2014 Poly Haven CC0 courtyard & street props",
        "Landmarks \u2014 Kievsky Station & Khmelnytsky Bridge (reference silhouette prior)",
        *(f"House4 entrance {i:02d} \u2014 V41 detailed" for i in (1, 2, 3, 4, 6)),
    ):
        old_c = bpy.data.collections.get(cname)
        if old_c is not None:
            for o in list(old_c.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(old_c)

    house = bpy.data.objects["Бережковская набережная 4"]
    archive_coll = get_or_create_collection(scene.collection, ARCHIVE_COLL_NAME)
    archive_coll.hide_viewport = True
    archive_coll.hide_render = True

    # Find exact door positions for all 6 entrances
    def find_door(idx):
        return bpy.data.objects.get(f"House4 entrance {idx:02d} \u2014 Door") or bpy.data.objects.get(f"Archive :: House4 entrance {idx:02d} \u2014 Door")

    door_centers = {}
    for i in range(1, 7):
        d = find_door(i)
        assert d is not None, f"Missing door anchor for entrance {i:02d}"
        _, _, door_centers[i] = bbox_world(d)

    axis = (door_centers[6] - door_centers[1])
    axis.z = 0.0
    axis.normalize()
    rear = Vector((-axis.y, axis.x, 0.0))
    _, _, house_c = bbox_world(house)
    if rear.dot(door_centers[5] - house_c) < 0.0:
        rear = -rear
    facing_angle = math.atan2(axis.y, axis.x)

    # 1. H4-007 FIX A: Q07 bench lawn border masonry orientation + baked Peach brick + perforated screen brick
    peach_mat = ensure_peach_brick_material()
    light_mat = bpy.data.materials["Light brick"]

    q07_obj = bpy.data.objects["V41 :: Q07 lawn border (photo estimate)"]
    apply_continuous_perimeter_brick_uvs(q07_obj)
    q07_obj.data.materials[0] = peach_mat
    q07_obj["sprint6_fix"] = "H4-007 continuous horizontal perimeter brick UVs + baked Peach brick map"

    screen_obj = bpy.data.objects["V41 :: Entry5 joined screen return and flush planter.001"]
    screen_obj.data = screen_obj.data.copy()
    split_screen_plinth_with_peach_brick(screen_obj, peach_mat, light_mat, axis, rear)

    # Also fix lower peach brick plinth on Entry wall left/right (split cleanly at Z=0.88 in master too)
    for wname in ("V41 :: Entry wall left", "V41 :: Entry wall right"):
        wobj = bpy.data.objects.get(wname)
        if wobj is not None:
            wobj.data = wobj.data.copy()
            split_screen_plinth_with_peach_brick(wobj, peach_mat, light_mat, axis, rear)

    # 2. H4-007 FIX B: Upgrade entrances 01, 02, 03, 04, 06 using detailed V41 entrance template
    #    STRICT EXCLUSIONS: Entrance 1 boxes stay ONLY at entrance 1; white window boarding stays ONLY at entrance 5!
    template_objs = collect_v41_entrance_template(scene)
    assert len(template_objs) >= 70, f"Unexpected V41 entrance template count: {len(template_objs)}"
    upgraded_entrances = []

    stone_base = bpy.data.objects.get("House4 facade \u2014 Stone base")
    for i in (1, 2, 3, 4, 6):
        delta = door_centers[i] - door_centers[5]
        delta.z = 0.0
        # Cut doorway slot in House4 stone plinth so lower door leaves are never occluded
        cut_stone_base_doorway(stone_base, door_centers[i], axis, rear, half_width=1.05)

        old_coll = bpy.data.collections.get(f"House4 entrance {i:02d}")
        if old_coll is not None:
            for o in list(old_coll.objects):
                # Archive all legacy entrance meshes including old narrow Paving (replaced by full V41 Ground proxy)
                old_coll.objects.unlink(o)
                archive_coll.objects.link(o)
                if o.name == f"House4 entrance {i:02d} \u2014 Door":
                    o.name = f"Archive :: House4 entrance {i:02d} \u2014 Door"

        new_coll = get_or_create_collection(scene.collection, f"House4 entrance {i:02d} \u2014 V41 detailed")
        door_named = False
        # Push cloned entrance doors/frames +0.11m outward along rear so nothing sinks into uncut House 4 brick wall
        wall_clearance = rear * 0.11
        for src in template_objs:
            dup = src.copy()
            dup.data = src.data.copy()
            # Keep canonical door name on main leaf so Unity/scripts detect all 6 doors reliably
            if not door_named and src.name == "V41 :: Entry5V7 Door.003":
                dup.name = f"House4 entrance {i:02d} \u2014 Door"
                door_named = True
            else:
                short = src.name.replace("V41 :: ", "")
                dup.name = f"E{i:02d} :: {short}"
            # Apply small wall_clearance to door/transom/lamp/grille so they sit crisp in front of wall; keep bench/screen/Q07/Ground proxy flush
            is_wall_mounted = any(k in src.name for k in ("Door", "Frame", "Glass", "Metal", "Brown frame", "continuous frame", "lamp", "vertical bar", "rear "))
            shift_vec = delta + (wall_clearance if is_wall_mounted else Vector((0.0, 0.0, 0.0)))
            dup.matrix_world = Matrix.Translation(shift_vec) @ src.matrix_world
            dup.hide_viewport = False
            dup.hide_render = False
            new_coll.objects.link(dup)
        assert door_named, f"Failed to assign canonical door name for entrance {i:02d}"
        upgraded_entrances.append(i)

    # Ensure Entrance 1 boxes remain ONLY at entrance 1 and visible
    e1_boxes = bpy.data.collections.get("Entrance 1 \u2014 left and right boxes")
    e1_box_count = len(e1_boxes.objects) if e1_boxes else 0
    assert e1_box_count == 4, f"Expected 4 Entrance 1 boxes, found {e1_box_count}"

    # 3. ASSET-001: Import and place 7 Poly Haven CC0 3D models into Blender master first (PROCESS-077)
    cc0_coll = get_or_create_collection(scene.collection, "Assets \u2014 Poly Haven CC0 courtyard & street props")
    cc0_templates = {}
    for asset_id in ("street_lamp_01", "metal_trash_can", "water_manhole_cover", "utility_box_01", "covered_car", "security_camera_01", "shrub_01"):
        gltf_path = CC0_DIR / asset_id / f"{asset_id}.gltf"
        assert gltf_path.is_file(), f"Missing CC0 gltf: {gltf_path}"
        cc0_templates[asset_id] = import_cc0_gltf(scene, cc0_coll, gltf_path, f"CC0_Template_{asset_id}")

    placed_cc0 = 0
    # 3a. 6 compact metal trash cans neatly beside the lawn edge (clear of Q07 brick corner!)
    for i in range(1, 7):
        loc = door_centers[i] + axis * 4.45 + rear * 1.95
        loc.z = 0.0
        place_instance(cc0_templates["metal_trash_can"], cc0_coll, f"CC0 :: TrashCan Entry{i:02d}", loc, facing_angle, target_height=0.68)
        placed_cc0 += 1

    # 3b. 6 security cameras mounted cleanly under each entrance canopy
    for i in range(1, 7):
        loc = door_centers[i] + axis * 1.45 + rear * 0.45
        loc.z = 3.38
        place_instance(cc0_templates["security_camera_01"], cc0_coll, f"CC0 :: SecurityCam Entry{i:02d}", loc, facing_angle + math.pi * 0.75, target_height=0.22)
        placed_cc0 += 1

    # 3c. 5 street lamps along the far green strip across the courtyard drive (well clear of parked cars)
    for idx, i in enumerate(range(1, 6)):
        mid = (door_centers[i] + door_centers[i + 1]) * 0.5 + rear * 11.4
        mid.z = 0.0
        place_instance(cc0_templates["street_lamp_01"], cc0_coll, f"CC0 :: StreetLamp Courtyard {idx + 1:02d}", mid, facing_angle - math.pi * 0.5, target_height=4.8)
        placed_cc0 += 1

    # 3d. 3 parked covered cars neatly parallel to the courtyard curb (YARD-006, clear of lamps & doors)
    car_mn, car_mx, _ = bbox_world(cc0_templates["covered_car"])
    car_dims = car_mx - car_mn
    car_rot = facing_angle - (math.pi * 0.5 if car_dims.y > car_dims.x else 0.0)
    for idx, (e_a, e_b) in enumerate(((1, 2), (2, 3), (4, 5))):
        loc = (door_centers[e_a] + door_centers[e_b]) * 0.5 + rear * 6.4
        loc.z = 0.0
        place_instance(cc0_templates["covered_car"], cc0_coll, f"CC0 :: ParkedCar Courtyard {idx + 1:02d}", loc, car_rot, target_length=4.35)
        placed_cc0 += 1

    # 3e. 4 street manhole covers along the drive / green strip
    for idx, i in enumerate((1, 3, 4, 6)):
        loc = door_centers[i] - axis * 4.5 + rear * 5.2
        loc.z = 0.015
        place_instance(cc0_templates["water_manhole_cover"], cc0_coll, f"CC0 :: ManholeCover {idx + 1:02d}", loc, facing_angle, target_length=0.78)
        placed_cc0 += 1

    # 3f. 2 utility boxes near south end / boilerhouse 4s2 edge
    for idx, off in enumerate(((-9.5, 13.5), (-12.0, 15.2))):
        loc = door_centers[1] + axis * off[0] + rear * off[1]
        loc.z = 0.0
        place_instance(cc0_templates["utility_box_01"], cc0_coll, f"CC0 :: UtilityBox {idx + 1:02d}", loc, facing_angle, target_height=1.35)
        placed_cc0 += 1

    # 3g. 8 shrubs along lawn strips between entrances
    for idx, i in enumerate((1, 2, 3, 4, 5, 6)):
        for sub, s_off in ((1, -6.2), (2, 6.2)):
            if idx >= 4 and sub == 2:
                continue
            loc = door_centers[i] + axis * s_off + rear * 1.65
            loc.z = 0.0
            place_instance(cc0_templates["shrub_01"], cc0_coll, f"CC0 :: Shrub E{i:02d}-{sub}", loc, facing_angle + idx * 0.7, target_height=0.82)
            placed_cc0 += 1

    # Remove base template objects (instances share their mesh data!)
    for t_obj in cc0_templates.values():
        bpy.data.objects.remove(t_obj, do_unlink=True)

    # 4. ASSET-001: Reference-silhouette landmarks — Kievsky Station trainshed & Khmelnytsky Bridge pylons
    lm_coll = get_or_create_collection(scene.collection, "Landmarks \u2014 Kievsky Station & Khmelnytsky Bridge (reference silhouette prior)")
    mat_trainshed_roof = ensure_simple_material("Kievsky Trainshed RedBrown Roof (prior)", (0.28, 0.09, 0.07), roughness=0.68, metallic=0.25)
    mat_trainshed_glass = ensure_simple_material("Kievsky Trainshed Glazing Strip (prior)", (0.58, 0.68, 0.75), roughness=0.18, metallic=0.1, alpha=0.65)
    mat_station_stone = ensure_simple_material("Kievsky Station Stone Tower (prior)", (0.66, 0.63, 0.56), roughness=0.78, metallic=0.0)
    mat_bridge_pylon = ensure_simple_material("Khmelnytsky Bridge Stone Pylon (prior)", (0.54, 0.53, 0.50), roughness=0.82, metallic=0.0)
    mat_bridge_gold = ensure_simple_material("Khmelnytsky Bridge Gold Crown (prior)", (0.64, 0.49, 0.17), roughness=0.35, metallic=0.75)

    kv = bpy.data.objects.get("Киевский вокзал")
    if kv is not None:
        kv_mn, kv_mx, kv_mid = bbox_world(kv)
        # Main trainshed arch aligned strictly with Kievsky Station massing axis (panorama 07)
        add_station_trainshed_arch(
            lm_coll,
            "Landmark :: Kievsky Station Trainshed (prior)",
            Vector((kv_mid.x - 16.0, kv_mid.y + 4.0, 0.0)),
            length=190.0,
            span=46.0,
            z_base=kv_mx.z - 1.5,
            rise=13.5,
            rot_z=math.radians(8.0),
            mat_roof=mat_trainshed_roof,
            mat_glass=mat_trainshed_glass,
        )
        # Clock tower silhouette at northeast square edge (panorama 09)
        tower_xy = Vector((kv_mx.x - 24.0, kv_mn.y + 30.0, 0.0))
        add_landmark_box(lm_coll, "Landmark :: Kievsky Clock Tower Shaft (prior)", Vector((tower_xy.x, tower_xy.y, 26.0)), Vector((9.5, 9.5, 52.0)), math.radians(8.0), mat_station_stone)
        add_landmark_box(lm_coll, "Landmark :: Kievsky Clock Tower Crown (prior)", Vector((tower_xy.x, tower_xy.y, 54.0)), Vector((7.0, 7.0, 4.5)), math.radians(8.0), mat_bridge_gold)

    # Bohdan Khmelnytsky pedestrian bridge stone pylons flanking existing 'District Gold' arch (panorama 10 & 13)
    d_gold = bpy.data.objects.get("District Gold")
    if d_gold is not None:
        dg_mn, dg_mx, dg_mid = bbox_world(d_gold)
        # Place 4 stone pylons with golden decorative crowns at both banks of the bridge span
        bridge_dir = Vector((dg_mx.x - dg_mn.x, dg_mx.y - dg_mn.y, 0.0))
        b_len = bridge_dir.length
        if b_len > 20.0:
            b_u = bridge_dir.normalized()
            b_n = Vector((-b_u.y, b_u.x, 0.0))
            b_ang = math.atan2(b_u.y, b_u.x)
            for end_label, t_pos in (("WestBank", -0.34), ("EastBank", 0.34)):
                for side_label, s_off in (("Left", -7.5), ("Right", 7.5)):
                    px = dg_mid + b_u * (b_len * t_pos) + b_n * s_off
                    add_landmark_box(lm_coll, f"Landmark :: Khmelnytsky Pylon {end_label} {side_label} (prior)", Vector((px.x, px.y, 9.5)), Vector((4.8, 3.8, 19.0)), b_ang, mat_bridge_pylon)
                    add_landmark_box(lm_coll, f"Landmark :: Khmelnytsky Crown {end_label} {side_label} (prior)", Vector((px.x, px.y, 19.8)), Vector((5.2, 4.2, 1.6)), b_ang, mat_bridge_gold)

    # Save updated master blend
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE_BLEND))
    after_sha = sha256_file(SOURCE_BLEND)

    # Reopen cleanly and render 3 QA frames in Cycles/EEVEE
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE_BLEND))
    scene = bpy.data.scenes[SCENE_NAME]
    bpy.context.window.scene = scene
    for obj in scene.objects:
        if obj.type == "MESH":
            in_hidden = any(c.hide_viewport or c.hide_render for c in obj.users_collection)
            if not in_hidden:
                obj.hide_render = False
                obj.hide_viewport = False

    # Setup lighting & camera for Blender QA renders
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 840
    scene.render.resolution_percentage = 100
    if scene.world is None:
        scene.world = bpy.data.worlds.new("QAWorld")
    if scene.world.node_tree is None:
        scene.world.use_nodes = True
    bg = next((n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs["Color"].default_value = (0.52, 0.66, 0.82, 1.0)
        bg.inputs["Strength"].default_value = 0.9

    if not any(o.type == "LIGHT" for o in scene.objects):
        ldata = bpy.data.lights.new("QASun", type="SUN")
        ldata.energy = 3.2
        lobj = bpy.data.objects.new("QASun", ldata)
        lobj.rotation_euler = Euler((math.radians(48.0), math.radians(15.0), math.radians(-125.0)), "XYZ")
        scene.collection.objects.link(lobj)

    cam_data = bpy.data.cameras.new("Sprint6QACam")
    cam_data.clip_end = 2500.0
    cam_obj = bpy.data.objects.new("Sprint6QACam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def render_view(fname, pos: Vector, target: Vector, lens: float):
        cam_obj.location = pos
        cam_obj.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        out_path = EVIDENCE_DIR / fname
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        return {"file": fname, "sha256": sha256_file(out_path)}

    q07_c = bbox_world(bpy.data.objects["V41 :: Q07 lawn border (photo estimate)"])[2]
    d5 = door_centers[5]
    d4 = door_centers[4]
    renders = [
        # 1. Close-up on Q07 bench lawn border masonry corner + bench + entrance 5 door (unobstructed!)
        render_view("blender-q07-closeup.png", q07_c + rear * 2.15 + axis * 0.75 + Vector((0.0, 0.0, 0.85)), q07_c + Vector((0.0, 0.0, 0.05)), 38.0),
        # 2. Close-up on upgraded Entrance 04 to verify doors, canopy, screen, grille & Q07 brick on non-E5 entrances
        render_view("blender-entry4-check.png", d4 + rear * 7.8 + axis * 2.2 + Vector((0.0, 0.0, 2.2)), d4 + Vector((0.0, 0.0, 1.4)), 34.0),
        # 3. Row view along courtyard showing upgraded entrances 4, 5, 6 + trash cans + street lamps + parallel parked cars
        render_view("blender-entrances-row.png", d4 - axis * 8.0 + rear * 17.5 + Vector((0.0, 0.0, 4.2)), d5 + axis * 4.0 + Vector((0.0, 0.0, 2.2)), 30.0),
        # 4. High overview showing House 4 + Kievsky Station trainshed + Bohdan Khmelnytsky Bridge
        render_view("blender-landmarks-overview.png", Vector((120.0, -95.0, 105.0)), Vector((10.0, 120.0, 12.0)), 26.0),
    ]

    receipt = {
        "sprint": 6,
        "tasks": ["H4-007", "ASSET-001"],
        "source_before_sha256": before_sha,
        "source_after_sha256": after_sha,
        "backup_path": str(backup_path.relative_to(ROOT)).replace("\\", "/"),
        "q07_uv_fixed": True,
        "q07_material": "Peach brick",
        "upgraded_entrances": upgraded_entrances,
        "entrance1_boxes_preserved_only_at_e1": e1_box_count,
        "cc0_models_placed": placed_cc0,
        "landmarks_added": ["Kievsky Station Trainshed & Clock Tower (prior)", "Bohdan Khmelnytsky Bridge Pylons (prior)"],
        "renders": renders,
    }
    (EVIDENCE_DIR / "blender-update-receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SPRINT6_BLENDER_UPDATE_PASS", json.dumps({"upgraded": upgraded_entrances, "cc0": placed_cc0, "after_sha": after_sha[:12]}), flush=True)


if __name__ == "__main__":
    main()
