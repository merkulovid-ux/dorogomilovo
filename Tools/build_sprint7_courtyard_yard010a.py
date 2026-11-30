"""Build Sprint 7 courtyard increment YARD-010A directly in DorogomilovoUnified.blend
(Blender-first PROCESS-077, low-poly budget <= 15000 tris PROCESS-079, single UV0).

Scope (confirmed by user & grounded in References/Dimensions/library.json):
1. Ballerinas sculpture on speckled pink stone pedestal + pale tile curved path
   (PH-001..009, right of Entrance 5 & garage access road).
2. Dog park (REF-008, 20220530_195712.jpg, P001): pink vertical-bar metal fence,
   lower green wire mesh, narrow pedestrian gate + wide double gate, pink tile path,
   wooden bench and wooden-slat trash bin.
3. Palisadnik / front garden (DriveIntake20261112, confirmed present in 2026 on 30.11.2026):
   green arched bridge (1.8 m), flagstone paving, low green post-and-chain flowerbed edging
   (0.45 m posts), turquoise painted garden wall with water lilies and two heron/bird figures.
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
EVIDENCE_DIR = ROOT / "Evidence" / "Sprint7CourtyardYard010A"
BEFORE_BACKUP = EVIDENCE_DIR / "before" / "DorogomilovoUnified.before-yard010a.blend"

SCENE_NAME = "01 District unified"
COLL_NAME = "Courtyard \u2014 YARD-010A (Ballerinas, Dog Park, Palisadnik)"
POLY_BUDGET_TRIS = 15000


def sha256_file(path: Path) -> str:
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def ensure_material(name: str, rgb_linear, roughness=0.78, metallic=0.0, alpha=1.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (rgb_linear[0], rgb_linear[1], rgb_linear[2], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Alpha"].default_value = alpha
    return mat


def assign_box_uv0(me, scale=1.0):
    """Ensure a single clean UVMap (UV0) on every YARD-010A mesh."""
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


def finish_bmesh(bm, name: str, mat, coll, world_matrix: Matrix, uv_scale=1.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    assign_box_uv0(me, scale=uv_scale)
    obj = bpy.data.objects.new(name, me)
    obj.matrix_world = world_matrix
    coll.objects.link(obj)
    return obj


def add_box(bm, center, size):
    cx, cy, cz = center
    sx, sy, sz = size
    m = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_cyl(bm, center, r1, r2, depth, segs=12, rot_x=0.0, rot_y=0.0, rot_z=0.0):
    m = (
        Matrix.Translation(center)
        @ Matrix.Rotation(rot_z, 4, "Z")
        @ Matrix.Rotation(rot_y, 4, "Y")
        @ Matrix.Rotation(rot_x, 4, "X")
    )
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r1,
        radius2=r2,
        depth=depth,
        matrix=m,
    )


def add_sphere(bm, center, radius, u_segs=10, v_segs=6, scale=(1.0, 1.0, 1.0)):
    m = Matrix.Translation(center) @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=radius, matrix=m)


def get_courtyard_frame(scene):
    d1 = sum(
        [scene.objects["House4 entrance 01 \u2014 Door"].matrix_world @ Vector(c)
         for c in scene.objects["House4 entrance 01 \u2014 Door"].bound_box],
        Vector(),
    ) / 8.0
    d2 = sum(
        [scene.objects["House4 entrance 02 \u2014 Door"].matrix_world @ Vector(c)
         for c in scene.objects["House4 entrance 02 \u2014 Door"].bound_box],
        Vector(),
    ) / 8.0
    d3 = sum(
        [scene.objects["House4 entrance 03 \u2014 Door"].matrix_world @ Vector(c)
         for c in scene.objects["House4 entrance 03 \u2014 Door"].bound_box],
        Vector(),
    ) / 8.0
    d5 = sum(
        [scene.objects["House4 entrance 05 \u2014 Door"].matrix_world @ Vector(c)
         for c in scene.objects["House4 entrance 05 \u2014 Door"].bound_box],
        Vector(),
    ) / 8.0
    d6 = sum(
        [scene.objects["House4 entrance 06 \u2014 Door"].matrix_world @ Vector(c)
         for c in scene.objects["House4 entrance 06 \u2014 Door"].bound_box],
        Vector(),
    ) / 8.0
    house = sum(
        [scene.objects["\u0411\u0435\u0440\u0435\u0436\u043a\u043e\u0432\u0441\u043a\u0430\u044f \u043d\u0430\u0431\u0435\u0440\u0435\u0436\u043d\u0430\u044f 4"].matrix_world @ Vector(c)
         for c in scene.objects["\u0411\u0435\u0440\u0435\u0436\u043a\u043e\u0432\u0441\u043a\u0430\u044f \u043d\u0430\u0431\u0435\u0440\u0435\u0436\u043d\u0430\u044f 4"].bound_box],
        Vector(),
    ) / 8.0

    along = d6 - d1
    along.z = 0.0
    along.normalize()
    rear = Vector((-along.y, along.x, 0.0))
    if rear.dot(d1 - house) < 0.0:
        rear = -rear
    up = Vector((0.0, 0.0, 1.0))

    def frame_at(origin: Vector):
        o = Vector((origin.x, origin.y, 0.0))
        rot = Matrix((along, rear, up)).transposed().to_4x4()
        return Matrix.Translation(o) @ rot

    return d2, d3, d5, along, rear, frame_at


def build_ballerinas(coll, world_m: Matrix, mats: dict):
    """1. Ballerinas sculpture on stepped speckled pink stone pedestal + pale tile path."""
    # Pedestal (stepped base + concave waist + upper torus + thin round top slab)
    bm_ped = bmesh.new()
    add_cyl(bm_ped, (0.0, 0.0, 0.09), 0.68, 0.66, 0.18, segs=18)
    add_cyl(bm_ped, (0.0, 0.0, 0.25), 0.56, 0.52, 0.14, segs=18)
    add_cyl(bm_ped, (0.0, 0.0, 0.52), 0.44, 0.34, 0.40, segs=18)
    add_cyl(bm_ped, (0.0, 0.0, 0.86), 0.34, 0.45, 0.28, segs=18)
    add_cyl(bm_ped, (0.0, 0.0, 1.05), 0.49, 0.49, 0.10, segs=18)
    add_cyl(bm_ped, (0.0, 0.0, 1.14), 0.54, 0.54, 0.08, segs=18)
    finish_bmesh(bm_ped, "YARD010A :: Ballerinas Pedestal", mats["pink_stone"], coll, world_m, uv_scale=1.5)

    # Two sculpted ballerina figures in dark bronze patina on top of pedestal (z=1.18)
    bm_fig = bmesh.new()
    z0 = 1.18

    # Dancer A (left, arabesque pose with raised right arm and extended back leg)
    ax, ay = -0.22, -0.02
    add_cyl(bm_fig, (ax, ay, z0 + 0.36), 0.042, 0.036, 0.72, segs=8)  # standing leg
    add_cyl(bm_fig, (ax - 0.16, ay + 0.14, z0 + 0.62), 0.038, 0.028, 0.54, segs=8, rot_x=0.75, rot_z=0.45)  # extended leg
    add_cyl(bm_fig, (ax, ay, z0 + 0.88), 0.055, 0.080, 0.34, segs=10)  # tapered torso
    add_cyl(bm_fig, (ax, ay, z0 + 0.73), 0.27, 0.08, 0.075, segs=16)   # radial tutu skirt
    add_sphere(bm_fig, (ax, ay, z0 + 1.15), 0.072, u_segs=10, v_segs=6)  # head
    add_sphere(bm_fig, (ax - 0.03, ay + 0.05, z0 + 1.21), 0.032, u_segs=6, v_segs=4)  # hair bun
    add_cyl(bm_fig, (ax + 0.12, ay - 0.04, z0 + 1.07), 0.024, 0.018, 0.34, segs=6, rot_x=-0.35, rot_y=-0.65)  # raised arm
    add_cyl(bm_fig, (ax - 0.16, ay - 0.03, z0 + 0.96), 0.024, 0.018, 0.34, segs=6, rot_y=1.15)  # balance arm

    # Dancer B (right, graceful turn pose with softly curved arms)
    bx, by = 0.22, 0.05
    add_cyl(bm_fig, (bx - 0.05, by, z0 + 0.34), 0.040, 0.034, 0.68, segs=8, rot_y=0.08)
    add_cyl(bm_fig, (bx + 0.08, by - 0.04, z0 + 0.32), 0.038, 0.032, 0.64, segs=8, rot_y=-0.14)
    add_cyl(bm_fig, (bx, by, z0 + 0.85), 0.052, 0.078, 0.33, segs=10)
    add_cyl(bm_fig, (bx, by, z0 + 0.70), 0.26, 0.08, 0.075, segs=16)  # tutu
    add_sphere(bm_fig, (bx, by, z0 + 1.11), 0.070, u_segs=10, v_segs=6)
    add_sphere(bm_fig, (bx + 0.02, by + 0.05, z0 + 1.17), 0.032, u_segs=6, v_segs=4)
    add_cyl(bm_fig, (bx - 0.14, by - 0.02, z0 + 1.01), 0.022, 0.017, 0.32, segs=6, rot_y=0.95)
    add_cyl(bm_fig, (bx + 0.14, by + 0.02, z0 + 1.05), 0.022, 0.017, 0.34, segs=6, rot_y=-0.72)

    finish_bmesh(bm_fig, "YARD010A :: Ballerinas Sculpture", mats["bronze_patina"], coll, world_m, uv_scale=2.0)

    # Pale tile plaza ring + curved approach path toward courtyard drive (-Y local)
    bm_path = bmesh.new()
    add_cyl(bm_path, (0.0, 0.0, 0.035), 1.65, 1.65, 0.07, segs=20)
    # Curved approach tiles leading to drive (-Y = toward House4)
    for i in range(7):
        t = i / 6.0
        px = -0.9 * math.sin(t * 1.1)
        py = -1.6 - t * 3.6
        add_box(bm_path, (px, py, 0.032), (1.15, 0.62, 0.064))
    # Secondary side branch toward entrance 5 (-X local)
    for i in range(5):
        px = -1.7 - i * 0.68
        py = -0.35 - 0.15 * i
        add_box(bm_path, (px, py, 0.032), (0.64, 1.05, 0.064))
    finish_bmesh(bm_path, "YARD010A :: Ballerinas Tile Path", mats["pale_tile"], coll, world_m, uv_scale=1.0)


def build_dog_park(coll, world_m: Matrix, mats: dict):
    """2. Dog park (REF-008, 20220530_195712.jpg): 12.0 x 9.0 m pink vertical-bar fence,
    lower green wire mesh, narrow pedestrian gate + wide double gate, pink tile path, bench, bin."""
    half_x, half_y = 6.0, 4.5
    fence_h = 1.85
    mesh_h = 0.92

    # Fresh dog-park lawn pad (raised above District Asphalt z~0.05 to avoid bleed-through)
    bm_lawn = bmesh.new()
    add_box(bm_lawn, (0.0, 0.0, 0.055), (half_x * 2.0 - 0.1, half_y * 2.0 - 0.1, 0.09))
    finish_bmesh(bm_lawn, "YARD010A :: DogPark Lawn", mats["dogpark_lawn"], coll, world_m, uv_scale=0.5)

    # Pink tile path curving smoothly inside dog park (visible in 20220530_195712.jpg)
    bm_path = bmesh.new()
    for i in range(14):
        t = i / 13.0
        px = -3.8 + t * 8.2
        py = -3.6 + 2.6 * math.sin(t * math.pi * 0.85)
        dy_dt = 2.6 * math.pi * 0.85 * math.cos(t * math.pi * 0.85)
        ang = math.atan2(dy_dt, 8.2)
        m_tile = Matrix.Translation((px, py, 0.112)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Diagonal((0.78, 0.96, 0.03, 1.0))
        bmesh.ops.create_cube(bm_path, size=1.0, matrix=m_tile)
    finish_bmesh(bm_path, "YARD010A :: DogPark Pink Path", mats["pink_tile"], coll, world_m, uv_scale=1.0)

    # Pink vertical-bar fence (single clean mesh for high FPS)
    # Front side (y = -half_y, facing House 4): narrow pedestrian gate at x in [-3.4, -2.4]
    # East/right side (x = +half_x): wide double service gate at y in [-1.3, +1.3]
    bm_fence = bmesh.new()
    bm_mesh = bmesh.new()

    def add_fence_segment(p0, p1, is_gate=False):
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

        # End posts
        for pt in (v0, v1):
            add_box(bm_fence, (pt.x, pt.y, fence_h * 0.5), (0.06, 0.06, fence_h))

        # Horizontal top & bottom rails
        for rz in (0.14, fence_h - 0.06):
            m_rail = Matrix.Translation((mid.x, mid.y, rz)) @ rot @ Matrix.Diagonal((length, 0.035, 0.04, 1.0))
            bmesh.ops.create_cube(bm_fence, size=1.0, matrix=m_rail)

        # Vertical pickets every ~0.22 m (optimized for low poly while preserving signature silhouette)
        n_pickets = max(3, int(round(length / 0.22)))
        for k in range(1, n_pickets):
            pt = v0.lerp(v1, k / n_pickets)
            m_bar = Matrix.Translation((pt.x, pt.y, fence_h * 0.5)) @ rot @ Matrix.Diagonal((0.022, 0.022, fence_h - 0.16, 1.0))
            bmesh.ops.create_cube(bm_fence, size=1.0, matrix=m_bar)

        # Lower translucent green wire mesh panel (0.05..0.95 m)
        m_panel = Matrix.Translation((mid.x, mid.y, mesh_h * 0.5 + 0.04)) @ rot @ Matrix.Diagonal((length - 0.06, 0.012, mesh_h, 1.0))
        bmesh.ops.create_cube(bm_mesh, size=1.0, matrix=m_panel)

        if is_gate:
            # Gate lock housing box (visible on left wicket in 20220530_195712.jpg)
            lp = v0.lerp(v1, 0.85)
            m_lock = Matrix.Translation((lp.x, lp.y, 1.08)) @ rot @ Matrix.Diagonal((0.14, 0.07, 0.18, 1.0))
            bmesh.ops.create_cube(bm_fence, size=1.0, matrix=m_lock)

    # Front side (y = -half_y): 2.5 m bays + narrow 1.0 m wicket
    add_fence_segment((-6.0, -4.5), (-3.5, -4.5))
    add_fence_segment((-3.5, -4.5), (-2.5, -4.5), is_gate=True)  # narrow pedestrian wicket
    add_fence_segment((-2.5, -4.5), (0.0, -4.5))
    add_fence_segment((0.0, -4.5), (3.0, -4.5))
    add_fence_segment((3.0, -4.5), (6.0, -4.5))

    # Back side (y = +half_y)
    for x0, x1 in ((-6.0, -3.0), (-3.0, 0.0), (0.0, 3.0), (3.0, 6.0)):
        add_fence_segment((x0, 4.5), (x1, 4.5))

    # West/left side (x = -half_x)
    for y0, y1 in ((-4.5, -1.5), (-1.5, 1.5), (1.5, 4.5)):
        add_fence_segment((-6.0, y0), (-6.0, y1))

    # East/right side (x = +half_x): wide double gate in center [-1.3, +1.3]
    add_fence_segment((6.0, -4.5), (6.0, -1.3))
    add_fence_segment((6.0, -1.3), (6.0, 0.0), is_gate=True)
    add_fence_segment((6.0, 0.0), (6.0, 1.3), is_gate=True)
    add_fence_segment((6.0, 1.3), (6.0, 4.5))

    finish_bmesh(bm_fence, "YARD010A :: DogPark Pink Fence", mats["pink_fence"], coll, world_m, uv_scale=1.0)
    finish_bmesh(bm_mesh, "YARD010A :: DogPark Green Mesh", mats["green_mesh"], coll, world_m, uv_scale=4.0)

    # Wooden bench along front pink fence (inside dog park, facing +Y, 1.65 x 0.48 x 0.85 m)
    bm_wood = bmesh.new()
    bm_metal = bmesh.new()
    bx, by = 1.6, -3.95
    # Seat slats
    for sy in (-0.16, 0.0, 0.16):
        add_box(bm_wood, (bx, by + sy, 0.45), (1.65, 0.11, 0.035))
    # Backrest slats
    for sz in (0.64, 0.77, 0.88):
        add_box(bm_wood, (bx, by - 0.22, sz), (1.65, 0.035, 0.095))
    # Metal legs/armrests
    for lx in (-0.72, 0.72):
        add_box(bm_metal, (bx + lx, by - 0.16, 0.44), (0.05, 0.05, 0.88))
        add_box(bm_metal, (bx + lx, by + 0.16, 0.22), (0.05, 0.05, 0.44))
        add_box(bm_metal, (bx + lx, by, 0.42), (0.045, 0.42, 0.045))
        add_box(bm_metal, (bx + lx, by - 0.02, 0.62), (0.045, 0.36, 0.035))

    # Trash bin with wooden vertical slats & dark metal rim right of bench (20220530_195712.jpg)
    tx, ty = 3.05, -3.95
    add_box(bm_wood, (tx, ty, 0.36), (0.38, 0.38, 0.62))
    add_box(bm_metal, (tx, ty, 0.68), (0.41, 0.41, 0.05))
    add_box(bm_metal, (tx, ty, 0.04), (0.40, 0.40, 0.08))

    finish_bmesh(bm_wood, "YARD010A :: DogPark Bench Wood", mats["bench_wood"], coll, world_m, uv_scale=2.0)
    finish_bmesh(bm_metal, "YARD010A :: DogPark Bench Metal", mats["dark_metal"], coll, world_m, uv_scale=2.0)


def build_palisadnik(coll, world_m: Matrix, mats: dict):
    """3. Palisadnik (DriveIntake20261112, confirmed in 2026):
    - Green arched bridge (length 1.80 m, width 0.95 m)
    - Flagstone paving strip
    - Low green post-and-chain flowerbed edging (0.45 m posts)
    - Turquoise painted low wall with water lilies and two white heron/bird figures."""
    # Green palisadnik lawn bed under bridge, flagstones and flowerbed
    bm_plawn = bmesh.new()
    add_box(bm_plawn, (0.0, 0.05, 0.025), (6.0, 3.8, 0.05))
    finish_bmesh(bm_plawn, "YARD010A :: Palisadnik Lawn", mats["dogpark_lawn"], coll, world_m, uv_scale=0.5)

    # Flagstone paving strip under & around bridge
    bm_flag = bmesh.new()
    stones = [
        (-1.6, -0.3, 0.65, 0.55), (-1.1, 0.25, 0.58, 0.50), (-0.5, -0.15, 0.62, 0.58),
        (0.0, 0.0, 0.72, 0.65), (0.55, 0.15, 0.60, 0.52), (1.15, -0.18, 0.64, 0.55),
        (1.65, 0.12, 0.62, 0.50), (2.15, -0.10, 0.58, 0.54), (-2.1, 0.05, 0.60, 0.52),
    ]
    for sx, sy, sw, sd in stones:
        add_cyl(bm_flag, (sx, sy, 0.058), max(sw, sd) * 0.52, max(sw, sd) * 0.48, 0.03, segs=7)
    finish_bmesh(bm_flag, "YARD010A :: Palisadnik Flagstone", mats["flagstone"], coll, world_m, uv_scale=1.5)

    # Green arched bridge (1.80 m span along X, 0.95 m width along Y)
    bm_bridge = bmesh.new()
    span = 1.80
    width = 0.95
    arch_h = 0.28
    # Deck planks following parabolic arch
    n_planks = 13
    for i in range(n_planks):
        u = -0.5 + i / (n_planks - 1)
        px = u * span
        pz = 0.06 + arch_h * (1.0 - (2.0 * u) ** 2)
        slope = -4.0 * arch_h * (2.0 * u) / span
        ang = math.atan(slope)
        m_p = Matrix.Translation((px, 0.0, pz)) @ Matrix.Rotation(-ang, 4, "Y") @ Matrix.Diagonal((0.125, width, 0.04, 1.0))
        bmesh.ops.create_cube(bm_bridge, size=1.0, matrix=m_p)

    # Side arch beams, handrail posts & curved top handrails
    for side_y in (-width * 0.48, width * 0.48):
        for i in range(6):
            u = -0.5 + i / 5.0
            px = u * span
            pz = 0.06 + arch_h * (1.0 - (2.0 * u) ** 2)
            add_box(bm_bridge, (px, side_y, pz + 0.36), (0.045, 0.045, 0.72))
        for i in range(5):
            u0 = -0.5 + i / 5.0
            u1 = -0.5 + (i + 1) / 5.0
            x0, x1 = u0 * span, u1 * span
            z0 = 0.78 + arch_h * (1.0 - (2.0 * u0) ** 2)
            z1 = 0.78 + arch_h * (1.0 - (2.0 * u1) ** 2)
            seg = Vector((x1 - x0, 0.0, z1 - z0))
            ang = math.atan2(seg.z, seg.x)
            m_r = Matrix.Translation(((x0 + x1) * 0.5, side_y, (z0 + z1) * 0.5)) @ Matrix.Rotation(-ang, 4, "Y") @ Matrix.Diagonal((seg.length + 0.03, 0.055, 0.045, 1.0))
            bmesh.ops.create_cube(bm_bridge, size=1.0, matrix=m_r)
    finish_bmesh(bm_bridge, "YARD010A :: Palisadnik Green Bridge", mats["bridge_green"], coll, world_m, uv_scale=1.5)

    # Low green post-and-chain flowerbed edging (0.45 m posts around front flowerbed)
    bm_chain = bmesh.new()
    posts = [
        (-2.8, -1.7), (-1.4, -1.7), (0.0, -1.7), (1.4, -1.7), (2.8, -1.7),
        (2.8, -0.4), (2.8, 1.0), (-2.8, -0.4), (-2.8, 1.0),
    ]
    for px, py in posts:
        add_cyl(bm_chain, (px, py, 0.225), 0.03, 0.03, 0.45, segs=8)
        add_sphere(bm_chain, (px, py, 0.46), 0.042, u_segs=6, v_segs=4)

    chain_pairs = [
        ((-2.8, -1.7), (-1.4, -1.7)), ((-1.4, -1.7), (0.0, -1.7)),
        ((0.0, -1.7), (1.4, -1.7)), ((1.4, -1.7), (2.8, -1.7)),
        ((2.8, -1.7), (2.8, -0.4)), ((2.8, -0.4), (2.8, 1.0)),
        ((-2.8, -1.7), (-2.8, -0.4)), ((-2.8, -0.4), (-2.8, 1.0)),
    ]
    for a, b in chain_pairs:
        va, vb = Vector((a[0], a[1], 0.36)), Vector((b[0], b[1], 0.36))
        for k in range(5):
            t0, t1 = k / 5.0, (k + 1) / 5.0
            p0 = va.lerp(vb, t0)
            p1 = va.lerp(vb, t1)
            p0.z -= 0.14 * math.sin(t0 * math.pi)
            p1.z -= 0.14 * math.sin(t1 * math.pi)
            seg = p1 - p0
            mid = (p0 + p1) * 0.5
            yaw = math.atan2(seg.y, seg.x)
            pitch = math.atan2(seg.z, math.hypot(seg.x, seg.y))
            m_c = Matrix.Translation(mid) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(-pitch, 4, "Y") @ Matrix.Diagonal((seg.length + 0.01, 0.018, 0.018, 1.0))
            bmesh.ops.create_cube(bm_chain, size=1.0, matrix=m_c)
    finish_bmesh(bm_chain, "YARD010A :: Palisadnik Chain Edging", mats["chain_green"], coll, world_m, uv_scale=2.0)

    # Turquoise painted low garden wall (at y = +1.75 local, facing -Y toward bridge & House 4)
    bm_wall = bmesh.new()
    add_box(bm_wall, (0.0, 1.75, 0.82), (3.60, 0.18, 1.64))
    add_box(bm_wall, (0.0, 1.75, 1.67), (3.72, 0.24, 0.08))  # top coping cap
    finish_bmesh(bm_wall, "YARD010A :: Palisadnik Turquoise Wall", mats["turquoise_wall"], coll, world_m, uv_scale=0.5)

    # Water lilies (green pads + pink/white blossoms) painted/relief along lower front face of turquoise wall
    bm_pads = bmesh.new()
    bm_lilies = bmesh.new()
    for lx, lz, lr in ((-1.15, 0.35, 0.24), (-0.45, 0.42, 0.28), (0.35, 0.34, 0.26), (1.10, 0.40, 0.24)):
        add_cyl(bm_pads, (lx, 1.64, lz), lr, lr, 0.025, segs=10, rot_x=math.pi * 0.5)
        add_sphere(bm_lilies, (lx + 0.04, 1.62, lz + 0.06), 0.08, u_segs=8, v_segs=5, scale=(1.2, 0.35, 0.9))
    finish_bmesh(bm_pads, "YARD010A :: Palisadnik Lily Pads", mats["lily_green"], coll, world_m, uv_scale=2.0)
    finish_bmesh(bm_lilies, "YARD010A :: Palisadnik Water Lilies", mats["lily_blossom"], coll, world_m, uv_scale=2.0)

    # Two decorative heron / crane bird figures standing in palisadnik near painted wall
    bm_birds = bmesh.new()
    for bx, by, scale_h, yaw in ((-1.35, 1.05, 1.0, 0.45), (1.25, 1.15, 0.88, -0.65)):
        rot_b = Matrix.Rotation(yaw, 4, "Z")
        def bpt(dx, dy, dz):
            v = rot_b @ Vector((dx, dy, dz))
            return (bx + v.x, by + v.y, dz)
        # Legs
        add_cyl(bm_birds, bpt(-0.04, 0.0, 0.24 * scale_h), 0.012, 0.012, 0.48 * scale_h, segs=6)
        add_cyl(bm_birds, bpt(0.04, 0.02, 0.24 * scale_h), 0.012, 0.012, 0.48 * scale_h, segs=6)
        # Oval body
        add_sphere(bm_birds, bpt(0.0, 0.0, 0.56 * scale_h), 0.14 * scale_h, u_segs=10, v_segs=6, scale=(1.45, 0.8, 0.85))
        # Curved neck + head + beak
        add_cyl(bm_birds, bpt(0.14 * scale_h, 0.0, 0.78 * scale_h), 0.024, 0.020, 0.34 * scale_h, segs=6, rot_y=0.28, rot_z=yaw)
        add_sphere(bm_birds, bpt(0.19 * scale_h, 0.0, 0.96 * scale_h), 0.052 * scale_h, u_segs=8, v_segs=5)
        add_cyl(bm_birds, bpt(0.28 * scale_h, 0.0, 0.94 * scale_h), 0.018, 0.004, 0.16 * scale_h, segs=6, rot_y=math.pi * 0.52, rot_z=yaw)
    finish_bmesh(bm_birds, "YARD010A :: Palisadnik Bird Figures", mats["bird_white"], coll, world_m, uv_scale=2.0)


def render_qa_views(scene, targets: dict):
    """Render 3 neutral-daylight Blender QA views for visual inspection via read_file."""
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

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
        out_path = EVIDENCE_DIR / f"blender-{name}.png"
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        rendered.append(str(out_path))

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)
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

    # Remove previous YARD-010A collection cleanly (idempotent)
    old_coll = bpy.data.collections.get(COLL_NAME)
    if old_coll is not None:
        for obj in list(old_coll.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old_coll)

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    # Create linear BSDF materials for YARD-010A
    mats = {
        "pink_stone": ensure_material("YARD010A :: Pink Stone Pedestal", (0.52, 0.31, 0.30), roughness=0.72),
        "bronze_patina": ensure_material("YARD010A :: Dark Bronze Patina", (0.07, 0.08, 0.075), roughness=0.42, metallic=0.65),
        "pale_tile": ensure_material("YARD010A :: Pale Tile Path", (0.58, 0.55, 0.50), roughness=0.86),
        "dogpark_lawn": ensure_material("YARD010A :: DogPark Lawn", (0.09, 0.24, 0.06), roughness=0.92),
        "pink_tile": ensure_material("YARD010A :: DogPark Pink Tile", (0.56, 0.38, 0.35), roughness=0.84),
        "pink_fence": ensure_material("YARD010A :: DogPark Pink Metal", (0.64, 0.36, 0.39), roughness=0.48, metallic=0.35),
        "green_mesh": ensure_material("YARD010A :: DogPark Green Mesh", (0.10, 0.30, 0.14), roughness=0.60, metallic=0.25, alpha=0.42),
        "bench_wood": ensure_material("YARD010A :: Bench Timber", (0.20, 0.10, 0.05), roughness=0.76),
        "dark_metal": ensure_material("YARD010A :: Dark Iron", (0.06, 0.065, 0.07), roughness=0.45, metallic=0.75),
        "flagstone": ensure_material("YARD010A :: Palisadnik Flagstone", (0.32, 0.31, 0.28), roughness=0.88),
        "bridge_green": ensure_material("YARD010A :: Palisadnik Bridge Green", (0.08, 0.28, 0.11), roughness=0.62),
        "chain_green": ensure_material("YARD010A :: Palisadnik Chain Green", (0.06, 0.24, 0.09), roughness=0.50, metallic=0.40),
        "turquoise_wall": ensure_material("YARD010A :: Palisadnik Turquoise Wall", (0.12, 0.48, 0.50), roughness=0.75),
        "lily_green": ensure_material("YARD010A :: Palisadnik Lily Pads", (0.07, 0.26, 0.09), roughness=0.68),
        "lily_blossom": ensure_material("YARD010A :: Palisadnik Water Lilies", (0.85, 0.72, 0.78), roughness=0.55),
        "bird_white": ensure_material("YARD010A :: Palisadnik Bird White", (0.82, 0.81, 0.77), roughness=0.52),
    }

    d2, d3, d5, along, rear, frame_at = get_courtyard_frame(scene)

    # Anchor positions grounded in courtyard layout (clear of drive, garages, 4s2 and existing props)
    ballerinas_origin = d5 + rear * 11.5 + along * 6.5
    dogpark_origin = d2 + rear * 16.5 + along * 3.0
    palisadnik_origin = d3 + rear * 13.5 + along * 8.5

    build_ballerinas(coll, frame_at(ballerinas_origin), mats)
    build_dog_park(coll, frame_at(dogpark_origin), mats)
    build_palisadnik(coll, frame_at(palisadnik_origin), mats)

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

    assert total_tris <= POLY_BUDGET_TRIS, f"YARD-010A exceeded poly budget: {total_tris} > {POLY_BUDGET_TRIS}"

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    after_sha = sha256_file(BLEND_PATH)

    # Render 3 QA views in Blender
    targets = {
        "ballerinas": (
            ballerinas_origin - rear * 5.2 - along * 2.4 + Vector((0.0, 0.0, 2.2)),
            ballerinas_origin + Vector((0.0, 0.0, 1.35)),
        ),
        "dogpark": (
            dogpark_origin - rear * 8.5 - along * 5.0 + Vector((0.0, 0.0, 2.8)),
            dogpark_origin + Vector((0.0, 0.0, 0.9)),
        ),
        "palisadnik": (
            palisadnik_origin - rear * 5.8 - along * 2.2 + Vector((0.0, 0.0, 2.1)),
            palisadnik_origin + Vector((0.0, 0.0, 0.9)),
        ),
    }
    rendered = render_qa_views(scene, targets)

    receipt = {
        "task": "YARD-010A",
        "blend_path": str(BLEND_PATH),
        "before_sha256": before_sha,
        "after_sha256": after_sha,
        "collection": COLL_NAME,
        "objects_created": total_objs,
        "triangles_added": total_tris,
        "poly_budget": POLY_BUDGET_TRIS,
        "anchors": {
            "ballerinas": [round(ballerinas_origin.x, 2), round(ballerinas_origin.y, 2)],
            "dogpark": [round(dogpark_origin.x, 2), round(dogpark_origin.y, 2)],
            "palisadnik": [round(palisadnik_origin.x, 2), round(palisadnik_origin.y, 2)],
        },
        "qa_renders": rendered,
        "status": "technical_pass",
    }
    (EVIDENCE_DIR / "build-receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8")
    print("YARD010A_BUILD_PASS", json.dumps(receipt, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
