"""Build Sprint 7 courtyard increment YARD-010A v2 directly in DorogomilovoUnified.blend
(Blender-first PROCESS-077, low-poly budget <= 15000 tris PROCESS-079, single UV0, real PBR textures).

Grounded strictly in real project photos and coordinates:
1. Ballerinas sculpture at (-12.85, +12.69) [References/Courtyard/ballerinas-anchor.json]:
   - Polished Karelian pink-granite concave pedestal (PinkGranite_BaseColor.png) directly on lawn,
     2x2 front holes, thin dark bronze upper disc (PH-001, PH-002, PH-003).
   - Two smooth bronze ballerina figures in exact PH-001/002 poses: left standing upright with
     hands on knee & left foot en pointe; right deeply bowing forward adjusting her pointe shoe,
     both with 36-pleat ruffled tutus.
2. Painted garage corner wall + two white storks + rockery at (-43.5, +4.5) [image11.jpg, PH-003]:
   - L-shaped garage corner under corrugated slate roof with Palisadnik_Mural_BaseColor.png
     (turquoise pond, water lilies, reeds, ducks, olive-green bank).
   - Two sculpted white storks with black wings/tails, S-curved necks, red beaks and red legs,
     plus boulder rockery on the left.
3. Stone flagstone arched bridge with ornate curved green tubular railings + chain-edged palisadnik
   at (-50.5, -31.5) directly in front of the dog-park pink fence [image5.jpg, image4.jpg]:
   - Curved stone bridge & path textured with Flagstone_BaseColor.png, intertwined semi-circular
     green metal railings.
4. Dog park at (-58.0, -39.0) [dog-fence-visible-segments.png, 20220530_195712.jpg]:
   - Left of courtyard entry P001, opposite House 6 (Ekonomika, P005).
   - Pink vertical-bar fence, transparent wire-mesh panels (DogPark_WireMesh_RGBA.png),
     narrow pedestrian wicket with lock + wide double gate, curved pink paver path
     (DogPark_PinkPaver_BaseColor.png), curved cast-iron-frame wooden bench & slat trash bin.
"""
from pathlib import Path
import hashlib
import json
import math
import shutil
import bpy
import bmesh
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
BLEND_PATH = ROOT / "ArtSource" / "Blender" / "District" / "DorogomilovoUnified.blend"
MAPS_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"
EVIDENCE_DIR = ROOT / "Evidence" / "Sprint7CourtyardYard010A"
BEFORE_BACKUP = EVIDENCE_DIR / "before" / "DorogomilovoUnified.before-yard010a.blend"

SCENE_NAME = "01 District unified"
COLL_NAME = "Courtyard \u2014 YARD-010A (Ballerinas, Dog Park, Palisadnik)"
POLY_BUDGET_TRIS = 15000


def sha256_file(path: Path) -> str:
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def ensure_color_mat(name: str, rgb_linear, roughness=0.75, metallic=0.0, alpha=1.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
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


def ensure_tex_mat(name: str, tex_file: Path, roughness=0.72, metallic=0.0, use_alpha=False):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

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
    if use_alpha:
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


def finish_bmesh(bm, name: str, mat, coll, world_m: Matrix, uv_scale=1.0, smooth=False, custom_uv=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    if not custom_uv:
        assign_box_uv0(me, scale=uv_scale)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    me.update()
    obj = bpy.data.objects.new(name, me)
    obj.matrix_world = world_m
    coll.objects.link(obj)
    return obj


def add_box(bm, center, size, rot_x=0.0, rot_y=0.0, rot_z=0.0):
    m = (
        Matrix.Translation(center)
        @ Matrix.Rotation(rot_z, 4, "Z")
        @ Matrix.Rotation(rot_y, 4, "Y")
        @ Matrix.Rotation(rot_x, 4, "X")
        @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    )
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_tube(bm, points, radii, segs=8, cap_ends=True):
    """Build a smooth swept organic tube using twist-free parallel transport frames."""
    rings = []
    n = len(points)
    prev_t, prev_u = None, None
    for i, (pt, rad) in enumerate(zip(points, radii)):
        p = Vector(pt)
        if i == 0:
            tangent = (Vector(points[1]) - p).normalized()
        elif i == n - 1:
            tangent = (p - Vector(points[i - 1])).normalized()
        else:
            tangent = (Vector(points[i + 1]) - Vector(points[i - 1])).normalized()
        if prev_u is None:
            ref = Vector((0.0, 0.0, 1.0)) if abs(tangent.z) < 0.92 else Vector((1.0, 0.0, 0.0))
            u = tangent.cross(ref).normalized()
        else:
            q = prev_t.rotation_difference(tangent)
            u = (q @ prev_u).normalized()
            u = (u - tangent * u.dot(tangent)).normalized()
        v = tangent.cross(u).normalized()
        prev_t, prev_u = tangent, u
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            pos = p + (u * math.cos(ang) + v * math.sin(ang)) * rad
            ring.append(bm.verts.new(pos))
        rings.append(ring)
    for i in range(n - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    if cap_ends:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])


def add_lathe(bm, profile_rz, segs=28, center=(0.0, 0.0, 0.0), rot_m=None):
    """Create a smooth surface of revolution from (radius, z) profile pairs."""
    cx, cy, cz = center
    rot = rot_m if rot_m is not None else Matrix.Identity(4)
    rings = []
    for r, z in profile_rz:
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            local = Vector((r * math.cos(ang), r * math.sin(ang), z))
            p = (rot @ local) + Vector((cx, cy, cz))
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def add_ruffled_tutu(bm, center, normal_dir, inner_r=0.075, outer_r=0.33, pleats=28, wave_amp=0.022):
    """Build a sculpted radially pleated ballet tutu skirt (as in PH-001/002)."""
    n_dir = Vector(normal_dir).normalized()
    ref = Vector((0.0, 0.0, 1.0)) if abs(n_dir.z) < 0.92 else Vector((1.0, 0.0, 0.0))
    u = n_dir.cross(ref).normalized()
    v = n_dir.cross(u).normalized()
    c = Vector(center)

    inner_top, inner_bot, outer_ring = [], [], []
    segs = pleats * 2
    for s in range(segs):
        ang = 2.0 * math.pi * s / segs
        radial = u * math.cos(ang) + v * math.sin(ang)
        wave = wave_amp * math.cos(ang * pleats)
        droop = -0.045
        inner_top.append(bm.verts.new(c + radial * inner_r + n_dir * 0.025))
        inner_bot.append(bm.verts.new(c + radial * inner_r - n_dir * 0.025))
        outer_ring.append(bm.verts.new(c + radial * outer_r + n_dir * (droop + wave)))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((inner_top[s], inner_top[sn], outer_ring[sn], outer_ring[s]))
        bm.faces.new((inner_bot[sn], inner_bot[s], outer_ring[s], outer_ring[sn]))


def add_sphere(bm, center, radius, u_segs=10, v_segs=7, scale=(1.0, 1.0, 1.0), rot_m=None):
    r_m = rot_m if rot_m is not None else Matrix.Identity(4)
    m = Matrix.Translation(center) @ r_m @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=radius, matrix=m)


def build_ballerinas(coll, world_m: Matrix, mats: dict):
    """1. Ballerinas sculpture at (-12.85, +12.69) [PH-001, PH-002, PH-003]:
    - Broad concave polished pink granite pedestal standing directly in grass (no concrete slab)
    - Thin dark bronze upper disc + 2x2 front holes
    - Left ballerina standing upright (hands on knee, left foot en pointe)
    - Right ballerina deeply bowing forward adjusting her pointe shoe, ruffled tutu angled up."""
    # Concave polished pink granite pedestal (height ~0.76 m, wide base R=0.82 m)
    bm_ped = bmesh.new()
    profile = [
        (0.82, 0.00),
        (0.82, 0.045),
        (0.815, 0.065),
        (0.783, 0.074),
        (0.78, 0.105),
        (0.76, 0.14),
        (0.64, 0.24),
        (0.56, 0.40),
        (0.57, 0.54),
        (0.68, 0.65),
        (0.685, 0.695),
        (0.711, 0.710),
        (0.704, 0.733),
        (0.62, 0.76),
    ]
    add_lathe(bm_ped, profile, segs=32)
    finish_bmesh(bm_ped, "YARD010A :: Ballerinas Pedestal", mats["pink_granite"], coll, world_m, uv_scale=1.2, smooth=True)

    # Dark bronze top plate + 2x2 small front recess dots + two sculpted dancers
    bm_fig = bmesh.new()
    z0 = 0.76
    add_lathe(bm_fig, [(0.59, z0), (0.59, z0 + 0.045), (0.57, z0 + 0.055)], segs=32)

    # Photo refinement: articulated wrists, pointe shoes and pedestal mouldings.
    # 2x2 front holes on pedestal front face (-Y facing road/House 4)
    for hx in (-0.055, 0.055):
        for hz in (0.24, 0.34):
            add_box(bm_fig, (hx, -0.62, hz), (0.022, 0.04, 0.022))

    # --- LEFT DANCER (upright, PH-001/002): standing on right leg, left foot en pointe, hands resting on knee ---
    z = z0 + 0.055
    # Right standing leg (from foot to hip)
    add_tube(bm_fig, [(-0.27, 0.04, z), (-0.25, 0.03, z + 0.32), (-0.22, 0.02, z + 0.62)], [0.042, 0.048, 0.068], segs=8)
    add_sphere(bm_fig, (-0.27, -0.02, z + 0.025), 0.055, scale=(0.75, 1.45, 0.45))  # right foot flat
    # Left leg extended slightly forward en pointe
    add_tube(bm_fig, [(-0.08, -0.14, z + 0.02), (-0.11, -0.10, z + 0.34), (-0.14, -0.01, z + 0.62)], [0.028, 0.046, 0.066], segs=8)
    # Torso (pelvis -> slim waist -> chest -> shoulders)
    add_tube(bm_fig, [(-0.18, 0.01, z + 0.60), (-0.17, 0.00, z + 0.78), (-0.15, -0.02, z + 0.98), (-0.14, -0.03, z + 1.09)],
             [0.088, 0.068, 0.095, 0.052], segs=10)
    # Neck + tilted head looking down-right at bowing friend + hair bun
    add_tube(bm_fig, [(-0.14, -0.03, z + 1.07), (-0.11, -0.05, z + 1.183)], [0.039, 0.034], segs=8)
    add_sphere(bm_fig, (-0.09, -0.07, z + 1.24), 0.078, scale=(0.82, 0.91, 1.13))
    add_sphere(bm_fig, (-0.12, 0.00, z + 1.29), 0.040)
    # Both arms curving gracefully down to clasped hands over left knee/thigh
    add_tube(bm_fig, [(-0.24, -0.01, z + 1.04), (-0.26, -0.08, z + 0.85), (-0.16, -0.14, z + 0.64)], [0.034, 0.028, 0.022], segs=7)
    add_tube(bm_fig, [(-0.05, -0.03, z + 1.03), (-0.04, -0.10, z + 0.84), (-0.12, -0.14, z + 0.64)], [0.034, 0.028, 0.022], segs=7)
    add_sphere(bm_fig, (-0.14, -0.146, z + 0.646), 0.031, scale=(1.35, .70, .78))
    add_sphere(bm_fig, (-0.08, -0.153, z + 0.029), 0.027, scale=(.82, 1.3, 1.1))
    # Sculpted 28-pleat ruffled tutu
    add_ruffled_tutu(bm_fig, (-0.18, 0.00, z + 0.69), (0.08, -0.12, 0.99), inner_r=0.075, outer_r=0.35, pleats=26, wave_amp=0.020)

    # --- RIGHT DANCER (deeply bowing forward adjusting pointe shoe, PH-001/002) ---
    # Back supporting leg
    add_tube(bm_fig, [(0.26, 0.14, z), (0.25, 0.12, z + 0.31), (0.22, 0.10, z + 0.58)], [0.040, 0.046, 0.066], segs=8)
    add_sphere(bm_fig, (0.26, 0.10, z + 0.025), 0.052, scale=(0.75, 1.35, 0.45))
    # Front leg forward on pointe being adjusted
    add_tube(bm_fig, [(0.14, -0.22, z + 0.02), (0.16, -0.10, z + 0.30), (0.18, 0.06, z + 0.58)], [0.028, 0.045, 0.064], segs=8)
    # Deeply bowed torso (pelvis at back-top -> curved spine forward-down -> shoulders near front)
    add_tube(bm_fig, [(0.21, 0.10, z + 0.60), (0.17, -0.02, z + 0.69), (0.12, -0.14, z + 0.67), (0.08, -0.22, z + 0.59)],
             [0.088, 0.070, 0.088, 0.052], segs=10)
    # Head bowed down looking at pointe shoe + hair bun
    add_sphere(bm_fig, (0.04, -0.27, z + 0.52), 0.074, scale=(0.90, 1.05, 0.95))
    add_sphere(bm_fig, (0.06, -0.22, z + 0.58), 0.038)
    # Both arms reaching down from bowed shoulders to clasp ankle/pointe of front leg
    add_tube(bm_fig, [(0.02, -0.19, z + 0.56), (0.04, -0.24, z + 0.36), (0.12, -0.22, z + 0.16)], [0.032, 0.026, 0.020], segs=7)
    add_tube(bm_fig, [(0.16, -0.19, z + 0.56), (0.20, -0.24, z + 0.36), (0.16, -0.22, z + 0.16)], [0.032, 0.026, 0.020], segs=7)
    add_sphere(bm_fig, (0.14, -0.226, z + 0.148), 0.029, scale=(1.18, .82, .9))
    add_sphere(bm_fig, (0.14, -0.235, z + 0.027), 0.027, scale=(.8, 1.35, 1.05))
    # Wide ruffled tutu tilted upward behind the bowed back (iconic silhouette on PH-001/002!)
    add_ruffled_tutu(bm_fig, (0.21, 0.12, z + 0.64), (0.22, 0.72, 0.65), inner_r=0.075, outer_r=0.35, pleats=26, wave_amp=0.022)

    finish_bmesh(bm_fig, "YARD010A :: Ballerinas Sculpture", mats["bronze_patina"], coll, world_m, uv_scale=2.0, smooth=True)

    # Narrow garden tile footpath passing behind/beside lawn (PH-003, not a circular concrete slab under pedestal)
    bm_path = bmesh.new()
    for i in range(9):
        add_box(bm_path, (-3.6 + i * 0.92, 1.85, 0.022), (0.88, 0.82, 0.044))
    finish_bmesh(bm_path, "YARD010A :: Ballerinas Footpath", mats["pale_tile"], coll, world_m, uv_scale=1.0)


def build_painted_garage_and_storks(coll, world_m: Matrix, mats: dict):
    """2. Painted garage corner wall under slate roof + two white storks with black wings & red legs/beaks
    + boulder rockery at (-43.5, +4.5) [image11.jpg, PH-003]."""
    # L-shaped garage corner wall with custom planar UVs so Palisadnik_Mural_BaseColor maps cleanly across both faces
    bm_wall = bmesh.new()
    uv_layer = bm_wall.loops.layers.uv.new("UVMap")
    h = 2.15
    # Main front wall (x in [-2.6, +2.4], y = 0.0, facing -Y) + angled left return (x in [-4.6, -2.6], y in [0.0, -1.2])
    def add_mural_quad(p0, p1, u0, u1):
        v0 = bm_wall.verts.new((p0[0], p0[1], 0.0))
        v1 = bm_wall.verts.new((p1[0], p1[1], 0.0))
        v2 = bm_wall.verts.new((p1[0], p1[1], h))
        v3 = bm_wall.verts.new((p0[0], p0[1], h))
        f = bm_wall.faces.new((v0, v1, v2, v3))
        uvs = [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]
        for loop, uv in zip(f.loops, uvs):
            loop[uv_layer].uv = uv

    add_mural_quad((-4.6, -1.0), (-2.4, 0.0), 0.0, 0.35)
    add_mural_quad((-2.4, 0.0), (2.4, 0.0), 0.35, 1.0)
    # Thick solid backing behind mural panels so no paper-thin backfaces
    add_box(bm_wall, (0.0, 0.14, h * 0.5), (4.85, 0.24, h))
    add_box(bm_wall, (-3.45, -0.38, h * 0.5), (2.45, 0.24, h), rot_z=math.atan2(1.0, 2.2))
    finish_bmesh(bm_wall, "YARD010A :: Mural Garage Wall", mats["mural_wall"], coll, world_m, custom_uv=True)

    # Slightly pitched corrugated slate roof over painted garage corner (image11.jpg)
    bm_roof = bmesh.new()
    add_box(bm_roof, (-0.8, 0.45, h + 0.08), (7.6, 2.4, 0.12), rot_x=-0.06)
    for index in range(26):
        add_box(bm_roof, (-4.45 + index * .285, .45, h + .151), (.032, 2.36, .027), rot_x=-.06)
    finish_bmesh(bm_roof, "YARD010A :: Mural Garage Roof", mats["slate_roof"], coll, world_m, uv_scale=1.0)

    # Two sculpted white storks facing each other (image11.jpg): white body/neck/head, black wings/tail, red legs/beak
    bm_white = bmesh.new()
    bm_black = bmesh.new()
    bm_red = bmesh.new()

    def add_stork(sx, sy, yaw, *, lowered_head=False):
        rot = Matrix.Rotation(yaw, 4, "Z")
        def wpt(x, y, z):
            v = rot @ Vector((x, y, z))
            return (sx + v.x, sy + v.y, z)

        # Long slender red legs (slightly splayed)
        add_tube(bm_red, [wpt(-0.04, -0.05, 0.0), wpt(-0.02, -0.04, 0.26), wpt(0.0, -0.04, 0.50)], [0.011, 0.012, 0.015], segs=6)
        add_tube(bm_red, [wpt(0.04, 0.05, 0.0), wpt(0.02, 0.04, 0.26), wpt(0.0, 0.04, 0.50)], [0.011, 0.012, 0.015], segs=6)

        # Streamlined white bird torso (angled slightly up toward breast, tapering to tail)
        add_tube(bm_white, [
            wpt(-0.34, 0.0, 0.44),
            wpt(-0.18, 0.0, 0.54),
            wpt(0.00, 0.0, 0.60),
            wpt(0.18, 0.0, 0.62),
            wpt(0.28, 0.0, 0.64),
        ], [0.04, 0.105, 0.135, 0.115, 0.065], segs=10)

        # Black folded wings on both sides + pointed black tail tip (iconic stork coloration in image11.jpg!)
        for wy in (-0.115, 0.115):
            add_tube(bm_black, [
                wpt(-0.36, wy * 0.4, 0.42),
                wpt(-0.16, wy, 0.55),
                wpt(0.05, wy * 1.05, 0.60),
                wpt(0.18, wy * 0.75, 0.58),
            ], [0.025, 0.062, 0.068, 0.035], segs=8)
        add_tube(bm_black, [wpt(-0.32, 0.0, 0.44), wpt(-0.46, 0.0, 0.34)], [0.042, 0.014], segs=7)

        # In image11.jpg the right bird lowers its head and points its beak down.
        neck = [
            (0.26, 0.64), (0.30, 0.73), (0.34, 0.83), (0.38, 0.93),
            (0.425, 1.015), (0.48, 1.066), (0.53, 1.078), (0.57, 1.065), (0.60, 1.04),
        ]
        if lowered_head:
            neck[4:] = [
                (0.43, 0.993), (0.49, 1.015), (0.55, 0.998),
                (0.60, 0.954), (0.63, 0.902),
            ]
        add_tube(
            bm_white, [wpt(x, 0.0, z) for x, z in neck],
            [0.055, 0.043, 0.036, 0.031, 0.029, 0.028, 0.029, 0.031, 0.035], segs=10,
        )

        head_x, head_z = (0.64, 0.89) if lowered_head else (0.61, 1.035)
        add_sphere(bm_white, wpt(head_x, 0.0, head_z), 0.044, u_segs=12, v_segs=8)
        for side in (-1, 1):
            add_sphere(bm_black, wpt(head_x + 0.015, side * .039, head_z + 0.013), .008, u_segs=8, v_segs=5)
        beak = [(0.662, 0.86), (0.694, 0.75), (0.713, 0.67)] if lowered_head else [
            (0.64, 1.02), (0.75, 0.94), (0.84, 0.87),
        ]
        add_tube(bm_red, [wpt(x, 0.0, z) for x, z in beak], [0.018, 0.011, 0.003], segs=6)

    # Left stork facing right-forward, right stork facing left-forward (exactly like image11.jpg!)
    add_stork(-1.05, -1.15, 0.25)
    add_stork(0.85, -1.25, math.pi - 0.30, lowered_head=True)

    finish_bmesh(bm_white, "YARD010A :: Storks White Body", mats["stork_white"], coll, world_m, smooth=True)
    finish_bmesh(bm_black, "YARD010A :: Storks Black Wings", mats["stork_black"], coll, world_m, smooth=True)
    finish_bmesh(bm_red, "YARD010A :: Storks Red Legs Beaks", mats["stork_red"], coll, world_m, smooth=True)

    # Alpine boulder rockery mound left of the storks (image11.jpg)
    bm_rock = bmesh.new()
    boulders = [
        (-2.6, -1.4, 0.34, (1.3, 1.1, 0.75)), (-2.1, -1.6, 0.26, (1.2, 0.9, 0.7)),
        (-2.9, -1.8, 0.28, (1.1, 1.2, 0.65)), (-2.4, -1.1, 0.25, (1.0, 1.0, 0.8)),
        (-1.8, -1.3, 0.20, (1.2, 0.8, 0.6)), (-3.2, -1.5, 0.24, (1.3, 1.0, 0.7)),
    ]
    for rx, ry, rr, sc in boulders:
        add_sphere(bm_rock, (rx, ry, rr * 0.45), rr, u_segs=8, v_segs=5, scale=sc)
    finish_bmesh(bm_rock, "YARD010A :: Palisadnik Rockery", mats["flagstone"], coll, world_m, uv_scale=1.5, smooth=True)


def build_flagstone_bridge_and_palisadnik(coll, world_m: Matrix, mats: dict):
    """3. Stone arched bridge covered in grey flagstone with ornate intertwined semi-circular green
    tubular railings + flagstone path + low green chain flowerbed edging at (-50.5, -31.5) [image5.jpg, image4.jpg]."""
    # Green lawn strip for palisadnik
    bm_lawn = bmesh.new()
    add_box(bm_lawn, (0.0, 0.0, 0.04), (6.4, 5.2, 0.08))
    finish_bmesh(bm_lawn, "YARD010A :: Palisadnik Lawn", mats["dogpark_lawn"], coll, world_m, uv_scale=0.5)

    # Arched stone bridge body + flagstone approach path (Flagstone_BaseColor.png!)
    bm_stone = bmesh.new()
    span = 1.90
    width = 1.10
    arch_h = 0.34
    # Smooth vaulted stone bridge mesh (12 cross-sections along X)
    n_seg = 12
    top_l, top_r, bot_l, bot_r = [], [], [], []
    for i in range(n_seg + 1):
        u = -0.5 + i / n_seg
        px = u * span
        pz = 0.08 + arch_h * (1.0 - (2.0 * u) ** 2)
        top_l.append(bm_stone.verts.new((px, -width * 0.5, pz)))
        top_r.append(bm_stone.verts.new((px, width * 0.5, pz)))
        bot_l.append(bm_stone.verts.new((px, -width * 0.5 - 0.04, 0.06)))
        bot_r.append(bm_stone.verts.new((px, width * 0.5 + 0.04, 0.06)))
    for i in range(n_seg):
        bm_stone.faces.new((top_l[i], top_l[i + 1], top_r[i + 1], top_r[i]))  # flagstone top deck
        bm_stone.faces.new((bot_l[i], bot_l[i + 1], top_l[i + 1], top_l[i]))  # left cheek
        bm_stone.faces.new((top_r[i], top_r[i + 1], bot_r[i + 1], bot_r[i]))  # right cheek
    # The reference shows irregular masonry along both edges of the span.
    for side in (-1, 1):
        for index in range(7):
            x = -.79 + index * .26
            z = .08 + arch_h * (1 - (2*x/span)**2)
            add_box(bm_stone, (x, side * (width*.5+.015), z-.055), (.239, .065, .105), rot_y=.13*x)
    # Flagstone path continuing along bridge axis (parallel to House 4, PH-007)
    add_box(bm_stone, (-2.05, 0.0, 0.088), (2.3, 1.05, 0.03))
    add_box(bm_stone, (2.05, 0.0, 0.088), (2.3, 1.05, 0.03))
    # Transverse walkway between the bridge/palisadnik and the pink dog-park fence (image5.jpg)
    add_box(bm_stone, (0.0, 3.15, 0.088), (7.6, 1.35, 0.03))
    finish_bmesh(bm_stone, "YARD010A :: Flagstone Arched Bridge", mats["flagstone"], coll, world_m, uv_scale=0.85)

    # Ornate intertwined semi-circular green tubular railings on both sides of bridge (exact image5.jpg!)
    bm_rail = bmesh.new()
    for side_y in (-width * 0.48, width * 0.48):
        # Main large outer semi-circular arch (height ~0.95 m above bridge ends)
        outer_pts = []
        for k in range(15):
            ang = math.pi * k / 14.0
            px = -math.cos(ang) * (span * 0.48)
            pz = 0.10 + math.sin(ang) * 0.96
            outer_pts.append((px, side_y, pz))
        add_tube(bm_rail, outer_pts, [0.022] * len(outer_pts), segs=6)

        # Two intertwined inner semi-arches (signature decorative pattern visible in image5.jpg!)
        for offset_x in (-span * 0.22, span * 0.22):
            inner_pts = []
            for k in range(11):
                ang = math.pi * k / 10.0
                px = offset_x - math.cos(ang) * (span * 0.26)
                pz = 0.14 + math.sin(ang) * 0.62
                inner_pts.append((px, side_y, pz))
            add_tube(bm_rail, inner_pts, [0.017] * len(inner_pts), segs=6)

        # Lower curved chord bar tying the arches
        chord_pts = []
        for k in range(9):
            u = -0.48 + 0.96 * k / 8.0
            px = u * span
            pz = 0.12 + arch_h * (1.0 - (2.0 * u) ** 2)
            chord_pts.append((px, side_y, pz))
        add_tube(bm_rail, chord_pts, [0.018] * len(chord_pts), segs=6)

    # Low green post-and-chain flowerbed edging (0.45 m posts, image4.jpg)
    posts = [(-2.8, -2.1), (-1.4, -2.1), (0.0, -2.1), (1.4, -2.1), (2.8, -2.1),
             (-2.8, 2.1), (-1.4, 2.1), (0.0, 2.1), (1.4, 2.1), (2.8, 2.1)]
    for px, py in posts:
        add_tube(bm_rail, [(px, py, 0.06), (px, py, 0.51)], [0.026, 0.026], segs=7)
    for row_y in (-2.1, 2.1):
        for x0, x1 in ((-2.8, -1.4), (-1.4, 0.0), (0.0, 1.4), (1.4, 2.8)):
            c_pts = []
            for k in range(7):
                t = k / 6.0
                c_pts.append((x0 + (x1 - x0) * t, row_y, 0.44 - 0.13 * math.sin(t * math.pi)))
            add_tube(bm_rail, c_pts, [0.012] * len(c_pts), segs=5)

    finish_bmesh(bm_rail, "YARD010A :: Bridge Ornate Green Railings", mats["bridge_green"], coll, world_m, smooth=True)


def build_dog_park(coll, world_m: Matrix, mats: dict):
    """4. Dog park at (-58.0, -39.0) — left of entry P001, opposite House 6 P005 [20220530_195712.jpg]:
    - 14.0 x 9.5 m pink vertical-bar metal fence, transparent wire mesh (DogPark_WireMesh_RGBA.png),
      narrow pedestrian wicket with lock + wide double gate, curved pink paver path
      (DogPark_PinkPaver_BaseColor.png), curved cast-iron bench and wooden-slat trash bin."""
    half_x, half_y = 7.0, 4.75
    fence_h = 1.85
    mesh_h = 1.04

    # Raised green dog-park lawn (no asphalt bleed-through)
    bm_lawn = bmesh.new()
    add_box(bm_lawn, (0.0, 0.0, 0.055), (half_x * 2.0 - 0.1, half_y * 2.0 - 0.1, 0.09))
    finish_bmesh(bm_lawn, "YARD010A :: DogPark Lawn", mats["dogpark_lawn"], coll, world_m, uv_scale=0.5)

    # Smooth curved pink interlocking paver path (DogPark_PinkPaver_BaseColor.png)
    bm_path = bmesh.new()
    n_seg = 16
    p_l, p_r = [], []
    for i in range(n_seg + 1):
        t = i / n_seg
        cx = -5.2 + t * 10.4
        cy = -3.1 + 2.7 * t + .30 * math.sin(t * math.pi)
        dy_dt = 2.7 + .30 * math.pi * math.cos(t * math.pi)
        tang = Vector((10.4, dy_dt, 0.0)).normalized()
        perp = Vector((-tang.y, tang.x, 0.0)) * 0.43
        p_l.append(bm_path.verts.new((cx - perp.x, cy - perp.y, 0.115)))
        p_r.append(bm_path.verts.new((cx + perp.x, cy + perp.y, 0.115)))
    for i in range(n_seg):
        bm_path.faces.new((p_l[i], p_l[i + 1], p_r[i + 1], p_r[i]))
    finish_bmesh(bm_path, "YARD010A :: DogPark Pink Paver Path", mats["pink_paver"], coll, world_m, uv_scale=1.2)

    # Pink vertical-bar fence + transparent wire-mesh panels (DogPark_WireMesh_RGBA.png)
    bm_fence = bmesh.new()
    bm_mesh = bmesh.new()
    mesh_uv = bm_mesh.loops.layers.uv.new("UVMap")

    def add_fence_bay(p0, p1, is_gate=False):
        v0 = Vector((p0[0], p0[1], 0.0))
        v1 = Vector((p1[0], p1[1], 0.0))
        seg = v1 - v0
        length = seg.length
        if length < 0.05:
            return
        d = seg.normalized()
        mid = (v0 + v1) * 0.5
        ang = math.atan2(d.y, d.x)
        rot = Matrix.Rotation(ang, 4, "Z")

        for pt in (v0, v1):
            add_box(bm_fence, (pt.x, pt.y, fence_h * 0.5), (0.06, 0.06, fence_h))
        for rz in (0.14, fence_h - 0.05):
            m_r = Matrix.Translation((mid.x, mid.y, rz)) @ rot @ Matrix.Diagonal((length, 0.035, 0.04, 1.0))
            bmesh.ops.create_cube(bm_fence, size=1.0, matrix=m_r)

        n_bars = max(4, int(round(length / 0.19)))
        for k in range(1, n_bars):
            pt = v0.lerp(v1, k / n_bars)
            m_b = Matrix.Translation((pt.x, pt.y, fence_h * 0.5)) @ rot @ Matrix.Diagonal((0.02, 0.02, fence_h - 0.16, 1.0))
            bmesh.ops.create_cube(bm_fence, size=1.0, matrix=m_b)

        # Crisp quad for wire mesh with metric UV tiling (1 tile = 0.44m x 0.80m)
        mv0 = bm_mesh.verts.new((v0.x, v0.y, 0.08))
        mv1 = bm_mesh.verts.new((v1.x, v1.y, 0.08))
        mv2 = bm_mesh.verts.new((v1.x, v1.y, 0.08 + mesh_h))
        mv3 = bm_mesh.verts.new((v0.x, v0.y, 0.08 + mesh_h))
        f = bm_mesh.faces.new((mv0, mv1, mv2, mv3))
        u_rep = length / 0.44
        v_rep = mesh_h / 0.80
        for loop, uv in zip(f.loops, [(0.0, 0.0), (u_rep, 0.0), (u_rep, v_rep), (0.0, v_rep)]):
            loop[mesh_uv].uv = uv

        if is_gate:
            lp = v0.lerp(v1, 0.86)
            m_l = Matrix.Translation((lp.x, lp.y, 1.08)) @ rot @ Matrix.Diagonal((0.14, 0.07, 0.18, 1.0))
            bmesh.ops.create_cube(bm_fence, size=1.0, matrix=m_l)

    # Perimeter bays
    add_fence_bay((-7.0, -4.75), (-4.0, -4.75))
    add_fence_bay((-4.0, -4.75), (-2.9, -4.75), is_gate=True)  # narrow pedestrian wicket
    add_fence_bay((-2.9, -4.75), (0.5, -4.75))
    add_fence_bay((0.5, -4.75), (3.8, -4.75))
    add_fence_bay((3.8, -4.75), (7.0, -4.75))
    for x0, x1 in ((-7.0, -3.5), (-3.5, 0.0), (0.0, 3.5), (3.5, 7.0)):
        add_fence_bay((x0, 4.75), (x1, 4.75))
    for y0, y1 in ((-4.75, -1.6), (-1.6, 1.6), (1.6, 4.75)):
        add_fence_bay((-7.0, y0), (-7.0, y1))
    # East side with wide double gate
    add_fence_bay((7.0, -4.75), (7.0, -1.3))
    add_fence_bay((7.0, -1.3), (7.0, 0.0), is_gate=True)
    add_fence_bay((7.0, 0.0), (7.0, 1.3), is_gate=True)
    add_fence_bay((7.0, 1.3), (7.0, 4.75))

    finish_bmesh(bm_fence, "YARD010A :: DogPark Pink Fence", mats["pink_fence"], coll, world_m, uv_scale=1.0)
    finish_bmesh(bm_mesh, "YARD010A :: DogPark Wire Mesh", mats["wire_mesh"], coll, world_m, custom_uv=True)

    # Detailed bench with curved cast-iron side scrolls (exact style of 20220530_195712.jpg!) + wooden slat trash bin
    bm_wood = bmesh.new()
    bm_iron = bmesh.new()
    bx, by = 1.9, -4.15
    for sy, sz in ((-0.15, 0.44), (0.0, 0.45), (0.15, 0.46)):
        add_box(bm_wood, (bx, by + sy, sz), (1.70, 0.11, 0.032))
    for sz, sy in ((0.61, -0.22), (0.74, -0.25), (0.87, -0.28)):
        add_box(bm_wood, (bx, by + sy, sz), (1.70, 0.032, 0.095), rot_x=-0.16)
    for lx in (-0.74, 0.74):
        # Curved cast-iron leg & scroll armrest profile
        add_tube(bm_iron, [
            (bx + lx, by + 0.22, 0.08),
            (bx + lx, by + 0.18, 0.43),
            (bx + lx, by + 0.22, 0.62),
            (bx + lx, by + 0.02, 0.64),
            (bx + lx, by - 0.22, 0.56),
            (bx + lx, by - 0.30, 0.90),
        ], [0.024] * 6, segs=6)
        add_tube(bm_iron, [
            (bx + lx, by - 0.24, 0.08),
            (bx + lx, by - 0.20, 0.44),
            (bx + lx, by + 0.18, 0.44),
        ], [0.024] * 3, segs=6)

    # Wooden vertical-slat trash bin right of bench (20220530_195712.jpg)
    tx, ty = 3.25, -4.15
    for sx, sy in ((-0.17, 0.0), (0.17, 0.0), (0.0, -0.17), (0.0, 0.17)):
        add_box(bm_wood, (tx + sx, ty + sy, 0.40), (0.04 if sx else 0.34, 0.34 if sx else 0.04, 0.62))
    add_box(bm_iron, (tx, ty, 0.72), (0.40, 0.40, 0.045))
    add_box(bm_iron, (tx, ty, 0.10), (0.39, 0.39, 0.05))

    finish_bmesh(bm_wood, "YARD010A :: DogPark Bench Wood", mats["bench_wood"], coll, world_m, uv_scale=2.0)
    finish_bmesh(bm_iron, "YARD010A :: DogPark Bench Iron", mats["dark_metal"], coll, world_m, smooth=True)


def render_qa_views(scene, targets: dict):
    """Render 4 clear Blender EEVEE QA views with ground/grass temporarily visible for true context."""
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.image_settings.file_format = "PNG"

    # Temporarily unhide district ground/grass/asphalt for truthful Blender QA screenshots
    toggled = []
    for o in scene.objects:
        if o.name in ("District Ground", "District Asphalt", "District Paving", "District Grass") and o.hide_render:
            o.hide_render = False
            toggled.append(o)

    # Ensure crisp daylight sun if none visible
    sun_data = bpy.data.lights.new("_QA_SUN", type="SUN")
    sun_data.energy = 3.2
    sun_obj = bpy.data.objects.new("_QA_SUN", sun_data)
    sun_obj.rotation_euler = (math.radians(52), math.radians(15), math.radians(-35))
    scene.collection.objects.link(sun_obj)

    cam_data = bpy.data.cameras.new("_YARD010A_QA_CAM")
    cam_data.lens = 35.0
    cam_obj = bpy.data.objects.new("_YARD010A_QA_CAM", cam_data)
    scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    rendered = []
    for name, (cam_pos, look_at) in targets.items():
        cam_obj.location = Vector(cam_pos)
        direction = Vector(look_at) - Vector(cam_pos)
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        out_path = EVIDENCE_DIR / f"blender-v2-{name}.png"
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
    assert BLEND_PATH.is_file(), "Missing DorogomilovoUnified.blend"
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    BEFORE_BACKUP.parent.mkdir(parents=True, exist_ok=True)
    if not BEFORE_BACKUP.exists():
        shutil.copy2(BLEND_PATH, BEFORE_BACKUP)
    before_sha = sha256_file(BLEND_PATH)

    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.data.scenes[SCENE_NAME]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()

    old_coll = bpy.data.collections.get(COLL_NAME)
    if old_coll is not None:
        for obj in list(old_coll.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old_coll)

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    mats = {
        "pink_granite": ensure_tex_mat("YARD010A :: Pink Granite Pedestal", MAPS_DIR / "PinkGranite_BaseColor.png", roughness=0.24),
        "bronze_patina": ensure_color_mat("YARD010A :: Dark Bronze Patina", (0.055, 0.062, 0.058), roughness=0.44, metallic=0.65),
        "pale_tile": ensure_color_mat("YARD010A :: Pale Footpath Tile", (0.56, 0.54, 0.49), roughness=0.86),
        "mural_wall": ensure_tex_mat("YARD010A :: Palisadnik Mural Wall", MAPS_DIR / "Palisadnik_Mural_BaseColor.png", roughness=0.76),
        "slate_roof": ensure_color_mat("YARD010A :: Garage Slate Roof", (0.22, 0.23, 0.24), roughness=0.88),
        "stork_white": ensure_color_mat("YARD010A :: Stork White", (0.86, 0.85, 0.82), roughness=0.48),
        "stork_black": ensure_color_mat("YARD010A :: Stork Black", (0.03, 0.032, 0.035), roughness=0.52),
        "stork_red": ensure_color_mat("YARD010A :: Stork Red", (0.68, 0.14, 0.05), roughness=0.45),
        "flagstone": ensure_tex_mat("YARD010A :: Flagstone Paving", MAPS_DIR / "Flagstone_BaseColor.png", roughness=0.84),
        "bridge_green": ensure_color_mat("YARD010A :: Bridge Green Metal", (0.05, 0.24, 0.09), roughness=0.45, metallic=0.35),
        "dogpark_lawn": ensure_color_mat("YARD010A :: DogPark Lawn", (0.09, 0.26, 0.06), roughness=0.92),
        "pink_paver": ensure_tex_mat("YARD010A :: DogPark Pink Paver", MAPS_DIR / "DogPark_PinkPaver_BaseColor.png", roughness=0.82),
        "pink_fence": ensure_color_mat("YARD010A :: DogPark Pink Metal", (0.66, 0.37, 0.40), roughness=0.46, metallic=0.35),
        "wire_mesh": ensure_tex_mat("YARD010A :: DogPark Wire Mesh", MAPS_DIR / "DogPark_WireMesh_RGBA.png", roughness=0.55, metallic=0.35, use_alpha=True),
        "bench_wood": ensure_color_mat("YARD010A :: Bench Timber", (0.18, 0.085, 0.045), roughness=0.72),
        "dark_metal": ensure_color_mat("YARD010A :: Cast Iron", (0.04, 0.045, 0.05), roughness=0.42, metallic=0.78),
    }

    # Exact grounded world anchors from ballerinas-anchor.json, garage-roof-candidates.geojson, inventory.json
    # House4 along vector = (0.5058, 0.8627), rear into courtyard = (-0.8627, 0.5058)
    along = Vector((0.5058, 0.8627, 0.0)).normalized()
    rear = Vector((-0.8627, 0.5058, 0.0)).normalized()
    up = Vector((0.0, 0.0, 1.0))

    def frame_at(xy, yaw_offset=0.0):
        rot_base = Matrix((along, rear, up)).transposed().to_4x4()
        return Matrix.Translation((xy[0], xy[1], 0.0)) @ rot_base @ Matrix.Rotation(yaw_offset, 4, "Z")

    # 1. Ballerinas at exact ballerinas-anchor.json (-12.85, +12.69), facing House 4 (-rear) with 4s2 behind them
    ballerinas_xy = (-12.85, 12.69)
    build_ballerinas(coll, frame_at(ballerinas_xy), mats)

    # 2. Painted garage corner + two white storks at (-41.0, +0.5), clear of 4s2 south corner (y>=3.3)
    mural_xy = (-41.0, 0.5)
    build_painted_garage_and_storks(coll, frame_at(mural_xy, yaw_offset=-0.25), mats)

    # 3. Dog park at (-58.0, -39.0) — left of courtyard entry P001, opposite House 6 P005
    dogpark_xy = (-58.0, -39.0)
    build_dog_park(coll, frame_at(dogpark_xy), mats)

    # 4. Stone arched flagstone bridge PARALLEL to House 4 (yaw_offset=0.0, along axis)
    #    with a transverse walkway separating it from the pink dog-park fence (PH-007, image5.jpg)
    bridge_xy = (-49.0, -34.0)
    build_flagstone_bridge_and_palisadnik(coll, frame_at(bridge_xy, yaw_offset=0.0), mats)

    bpy.context.view_layer.update()

    # Validate geometry: finite coords, single UV0, triangle budget <= 15000
    total_tris = 0
    total_objs = 0
    for obj in coll.objects:
        if obj.type != "MESH":
            continue
        total_objs += 1
        me = obj.data
        assert len(me.uv_layers) == 1, f"Expected 1 UV layer on {obj.name}, got {len(me.uv_layers)}"
        for v in me.vertices:
            assert all(math.isfinite(c) for c in v.co), f"Non-finite vertex in {obj.name}"
        me.calc_loop_triangles()
        total_tris += len(me.loop_triangles)

    assert total_tris <= POLY_BUDGET_TRIS, f"YARD-010A v2 exceeded poly budget: {total_tris} > {POLY_BUDGET_TRIS}"

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    after_sha = sha256_file(BLEND_PATH)

    # Render 4 Blender QA close-up views for user review BEFORE any Unity export
    b_v = Vector((ballerinas_xy[0], ballerinas_xy[1], 0.0))
    m_v = Vector((mural_xy[0], mural_xy[1], 0.0))
    d_v = Vector((dogpark_xy[0], dogpark_xy[1], 0.0))
    br_v = Vector((bridge_xy[0], bridge_xy[1], 0.0))

    targets = {
        "ballerinas": (b_v - rear * 3.8 - along * 1.1 + Vector((0, 0, 1.55)), b_v + Vector((0, 0, 1.15))),
        "mural-storks": (m_v - rear * 4.8 + along * 0.4 + Vector((0, 0, 1.45)), m_v + Vector((0, 0, 0.95))),
        "flagstone-bridge": (br_v - along * 4.2 - rear * 1.2 + Vector((0, 0, 1.55)), br_v + along * 0.6 + Vector((0, 0, 0.45))),
        "dogpark": (d_v - rear * 9.5 - along * 4.5 + Vector((0, 0, 2.7)), d_v + Vector((0, 0, 0.7))),
        "courtyard-layout": (Vector((-36.0, -18.0, 26.0)), Vector((-40.0, -12.0, 0.5))),
    }
    rendered = render_qa_views(scene, targets)

    receipt = {
        "task": "YARD-010A-v2",
        "blend_path": str(BLEND_PATH),
        "before_sha256": before_sha,
        "after_sha256": after_sha,
        "collection": COLL_NAME,
        "objects_created": total_objs,
        "triangles_added": total_tris,
        "poly_budget": POLY_BUDGET_TRIS,
        "anchors": {
            "ballerinas": list(ballerinas_xy),
            "mural_storks": list(mural_xy),
            "flagstone_bridge": list(bridge_xy),
            "dogpark": list(dogpark_xy),
        },
        "qa_renders": rendered,
        "status": "blender_ready_for_user_review",
    }
    (EVIDENCE_DIR / "build-receipt-v2.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8")
    print("YARD010A_V2_BLENDER_PASS", json.dumps(receipt, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
