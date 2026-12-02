"""Playtest Fix Pass 2 (02.12.2026) in DorogomilovoUnified.blend:
1. Move Ballerinas (sculpture + granite pedestal + footpath) from wrong real Entrance 2
   (-1.2, +38.6) to the verified lawn corner at real Entrance 5 / garage access road turn
   (-24.8, -8.5) in front of Boilerhouse 4s2 (matching ballerinas-03.jpg & 29-garage-roofs-zoom.png).
2. Move turquoise duck/lily Mural Wall Decal + 2 white storks + rockery from middle connected
   garage wall GAR_F 2 onto the right/SE white gable wall of `Third row shell` (YARD010B :: Third
   garage row provisional short fit) directly next to the pink dog park fence (matching
   20260820_200427(0).jpg and user Unity screenshot media_1796204904079_4c47ca6f.png).
3. Verify YARD-010A triangle budget (<= 15 000) & UV0 coverage, save .blend, render 3 QA views.
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

ARTIFACT_DIR = r"C:\Users\U_M16X2\.gemini\antigravity\brain\907544ad-212a-4a5b-ae72-483840092f8d"

def world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )

def world_center(obj):
    b = world_bbox(obj)
    return Vector(((b[0] + b[1]) * 0.5, (b[2] + b[3]) * 0.5, (b[4] + b[5]) * 0.5))

def move_and_rotate_mesh_world(obj, pivot_old_xy, pivot_new_xy, delta_yaw_rad):
    """Apply translation + Z-rotation directly in mesh world space (keeps identity/clean transforms)."""
    # First bake existing transform if any, or transform matrix_world directly
    T_to_origin = Matrix.Translation(Vector((-pivot_old_xy.x, -pivot_old_xy.y, 0.0)))
    R_z = Matrix.Rotation(delta_yaw_rad, 4, 'Z')
    T_to_new = Matrix.Translation(Vector((pivot_new_xy.x, pivot_new_xy.y, 0.0)))
    M_world = T_to_new @ R_z @ T_to_origin
    obj.matrix_world = M_world @ obj.matrix_world

def fix_ballerinas():
    ped = bpy.data.objects.get("YARD010A :: Ballerinas Pedestal")
    scu = bpy.data.objects.get("YARD010A :: Ballerinas Sculpture")
    fp  = bpy.data.objects.get("YARD010A :: Ballerinas Footpath")
    assert ped and scu, "Missing Ballerinas objects!"

    old_c = world_center(ped)
    target_xy = Vector((-24.8, -8.5))
    # Rotate slightly so front faces SE toward House 4 Entrance 5 (+0.85, -0.52)
    # Previously at (-1.2, 38.6) it faced roughly SE as well; keep orientation clean facing House 4
    delta_xy = Vector((target_xy.x - old_c.x, target_xy.y - old_c.y, 0.0))
    for ob in (ped, scu, fp):
        if ob is None:
            continue
        ob.matrix_world = Matrix.Translation(delta_xy) @ ob.matrix_world

    # Ground Z check: pedestal bottom at Z=0.0, sculpture bottom at Z=0.75
    pb = world_bbox(ped)
    if abs(pb[4]) > 0.01:
        dz = -pb[4]
        ped.matrix_world = Matrix.Translation((0.0, 0.0, dz)) @ ped.matrix_world
        scu.matrix_world = Matrix.Translation((0.0, 0.0, dz)) @ scu.matrix_world
    print(f"BALLERINAS_MOVED from=({old_c.x:.2f},{old_c.y:.2f}) to=({target_xy.x:.2f},{target_xy.y:.2f})")

def fix_mural_and_storks():
    # Exact SE gable wall of `Third row shell` (facing courtyard & pink dog park fence):
    # p0=(-64.26, -6.34) (south/dog-park corner), p1=(-61.86, -1.72) (north/garage-front corner)
    p0 = Vector((-64.26, -6.34, 0.0))
    p1 = Vector((-61.86, -1.72, 0.0))
    wall_center = (p0 + p1) * 0.5
    wall_vec = p1 - p0
    wall_span = wall_vec.length  # ~5.20 m
    t = wall_vec.normalized()    # (+0.461, +0.887, 0) left -> right when viewing wall from courtyard
    n = Vector((t.y, -t.x, 0.0)).normalized()  # (+0.887, -0.461, 0) outward into courtyard

    # 1. Rebuild `YARD010A :: Mural Wall Decal` cleanly onto this exact gable wall
    decal = bpy.data.objects.get("YARD010A :: Mural Wall Decal")
    assert decal is not None, "Missing YARD010A :: Mural Wall Decal"
    mat = decal.data.materials[0] if decal.data.materials else None

    half_w = (wall_span - 0.10) * 0.5  # 5.10 m wide
    z0, z1 = 0.04, 2.30
    off = 0.035  # 3.5 cm in front of white garage wall (no z-fighting)

    c0 = wall_center - t * half_w + n * off + Vector((0.0, 0.0, z0))
    c1 = wall_center + t * half_w + n * off + Vector((0.0, 0.0, z0))
    c2 = wall_center + t * half_w + n * off + Vector((0.0, 0.0, z1))
    c3 = wall_center - t * half_w + n * off + Vector((0.0, 0.0, z1))

    decal.matrix_world = Matrix.Identity(4)
    bm = bmesh.new()
    v0 = bm.verts.new(c0)
    v1 = bm.verts.new(c1)
    v2 = bm.verts.new(c2)
    v3 = bm.verts.new(c3)
    f = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv
    bm.normal_update()
    # Ensure normal faces outward (+n)
    if f.normal.dot(n) < 0:
        bmesh.ops.reverse_faces(bm, faces=[f])
    bm.to_mesh(decal.data)
    bm.free()
    if mat and len(decal.data.materials) == 0:
        decal.data.materials.append(mat)
    decal.data.update()

    # 2. Relocate storks & rockery directly in front of this exact SE gable wall!
    prop_names = [
        "YARD010A :: Palisadnik Rockery",
        "YARD010A :: Storks Black Wings",
        "YARD010A :: Storks Red Legs Beaks",
        "YARD010A :: Storks White Body",
    ]
    props = [bpy.data.objects[nm] for nm in prop_names if nm in bpy.data.objects]
    if props:
        pts = [o.matrix_world @ Vector(c) for o in props for c in o.bound_box]
        old_cx = sum(p.x for p in pts) / len(pts)
        old_cy = sum(p.y for p in pts) / len(pts)
        old_min_z = min(p.z for p in pts)

        # Target center: 0.72 m in front of the SE gable wall center
        target_c = wall_center + n * 0.72
        T_shift = Matrix.Translation(Vector((target_c.x - old_cx, target_c.y - old_cy, -old_min_z)))
        for o in props:
            o.matrix_world = T_shift @ o.matrix_world

        # Verify no prop penetrates behind the wall plane (dot(p - wall_center, n) >= 0.15)
        min_dist = min((o.matrix_world @ Vector(c) - wall_center).dot(n) for o in props for c in o.bound_box)
        if min_dist < 0.15:
            push = (0.20 - min_dist) * n
            for o in props:
                o.matrix_world = Matrix.Translation(push) @ o.matrix_world

    print(f"MURAL_AND_STORKS_MOVED wall_center=({wall_center.x:.2f},{wall_center.y:.2f}) normal=({n.x:.3f},{n.y:.3f}) props={len(props)}")

def audit_yard010a():
    cols = [
        "Courtyard — YARD-010A (Ballerinas, Dog Park, Palisadnik)",
        "YARD010A :: Extended dog park fence candidate",
        "YARD010A :: Courtyard entry gate & booth",
        "YARD010A :: Palisadnik foliage",
    ]
    missing_uv = []
    for cn in cols:
        c = bpy.data.collections.get(cn)
        if not c:
            continue
        ctris = 0
        for o in c.all_objects:
            if o.type == 'MESH':
                ctris += sum(max(0, len(p.vertices) - 2) for p in o.data.polygons)
                if not o.data.uv_layers:
                    missing_uv.append(o.name)
        print(f"BLOCK_AUDIT {cn}: tris={ctris}/15000")
        assert ctris <= 15000, f"Block budget exceeded on {cn}: {ctris}"
    print(f"YARD010A_UV_AUDIT uv0_missing={missing_uv}")
    assert not missing_uv, f"Missing UV0: {missing_uv}"

def render_qa():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720

    def snap(name, loc, target, ortho=False, ortho_scale=120.0):
        cam_data = bpy.data.cameras.new(name)
        if ortho:
            cam_data.type = 'ORTHO'
            cam_data.ortho_scale = ortho_scale
        else:
            cam_data.lens = 28.0
        cam_obj = bpy.data.objects.new(name, cam_data)
        scene.collection.objects.link(cam_obj)
        cam_obj.location = Vector(loc)
        if ortho:
            cam_obj.rotation_euler = (0.0, 0.0, 0.0)
        else:
            direction = Vector(target) - Vector(loc)
            cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        scene.camera = cam_obj
        out = os.path.join(ARTIFACT_DIR, name + ".png")
        scene.render.filepath = out
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam_obj, do_unlink=True)
        bpy.data.cameras.remove(cam_data, do_unlink=True)
        print("RENDERED:", out)

    # 1. Exact user screenshot angle (pink dog park fence on left, white 3rd garage row + mural + storks on right)
    snap("blender-pass2-mural-user-angle", (-43.0, -17.5, 1.7), (-63.5, -5.5, 1.2))
    # 2. Ballerinas from real Entrance 5 (garage road on left, Boilerhouse 4s2 behind)
    snap("blender-pass2-ballerinas-e5", (-18.5, -13.5, 1.65), (-26.5, -6.5, 1.2))
    # 3. Top-down courtyard overview
    snap("blender-pass2-topdown", (-25.0, -5.0, 90.0), (-25.0, -5.0, 0.0), ortho=True, ortho_scale=120.0)

fix_ballerinas()
fix_mural_and_storks()
audit_yard010a()
bpy.ops.wm.save_mainfile()
print("SAVED DorogomilovoUnified.blend")
render_qa()
