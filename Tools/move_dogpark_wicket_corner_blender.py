"""Move dog park wicket on the NE long fence side to the EAST-NORTH CORNER
(s = 0.35..1.49 m from corner A = (-42.83, -39.76)), and seal back the temporary
opening at the green bridge (s = 7.67..8.81 m).
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

ARTIFACT_DIR = r"C:\Users\U_M16X2\.gemini\antigravity\brain\907544ad-212a-4a5b-ae72-483840092f8d"

A = Vector((-42.83, -39.76, 0.0))  # East-North corner of dog park fence
B = Vector((-73.45, -21.82, 0.0))  # North-West corner of dog park fence
NE_DIR = (B - A).normalized()      # (-0.8628, +0.5055, 0) along NE fence
NE_INWARD = Vector((-NE_DIR.y, NE_DIR.x, 0.0)).normalized()  # (-0.5055, -0.8628, 0) into dog park

# New corner opening right next to corner A
S0 = 0.35
S1 = 1.49

# Old bridge opening to seal back
BRIDGE_S0 = 7.65
BRIDGE_S1 = 8.83

def cut_opening_in_mesh(obj, s0, s1, band_dist=0.35):
    mw = obj.matrix_world
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    to_del = []
    for f in bm.faces:
        c = mw @ f.calc_center_median()
        rel = Vector((c.x - A.x, c.y - A.y, 0.0))
        s = rel.dot(NE_DIR)
        d = abs(rel.dot(NE_INWARD))
        if d < band_dist and s0 <= s <= s1:
            to_del.append(f)
    if to_del:
        bmesh.ops.delete(bm, geom=to_del, context='FACES')
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    print(f"CUT_CORNER_OPENING {obj.name}: removed_faces={len(to_del)}")

def add_box_uv(bm, center, axis_x, axis_y, sx, sy, z0, z1):
    hx, hy = sx * 0.5, sy * 0.5
    p = [
        center - axis_x * hx - axis_y * hy + Vector((0, 0, z0)),
        center + axis_x * hx - axis_y * hy + Vector((0, 0, z0)),
        center + axis_x * hx + axis_y * hy + Vector((0, 0, z0)),
        center - axis_x * hx + axis_y * hy + Vector((0, 0, z0)),
        center - axis_x * hx - axis_y * hy + Vector((0, 0, z1)),
        center + axis_x * hx - axis_y * hy + Vector((0, 0, z1)),
        center + axis_x * hx + axis_y * hy + Vector((0, 0, z1)),
        center - axis_x * hx + axis_y * hy + Vector((0, 0, z1)),
    ]
    vs = [bm.verts.new(pt) for pt in p]
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    uv_layer = bm.loops.layers.uv.verify()
    for fi in faces:
        f = bm.faces.new([vs[i] for i in fi])
        for loop, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            loop[uv_layer].uv = uv

def add_fence_segment(bm, p0, p1, n_bars=8):
    d = (p1 - p0).normalized()
    n = Vector((-d.y, d.x, 0.0)).normalized()
    c = (p0 + p1) * 0.5
    length = (p1 - p0).length
    add_box_uv(bm, c, d, n, length, 0.045, 0.06, 0.11)
    add_box_uv(bm, c, d, n, length, 0.045, 2.04, 2.09)
    add_box_uv(bm, c, d, n, length, 0.045, 2.15, 2.20)
    for i in range(n_bars + 1):
        pos = p0.lerp(p1, i / n_bars)
        add_box_uv(bm, pos, d, n, 0.025, 0.025, 0.02, 2.18)

def rebuild_seals_and_posts():
    col = bpy.data.collections.get("YARD010A :: Extended dog park fence candidate")
    fence = bpy.data.objects["YARD010A :: Fence with single entrance"]
    mat_pink = fence.data.materials[0] if fence.data.materials else None

    old_patch = bpy.data.objects.get("YARD010A :: East Opening Seal & NE Gate Posts")
    if old_patch:
        bpy.data.objects.remove(old_patch, do_unlink=True)

    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")

    # 1. Seal old east opening
    add_fence_segment(bm, Vector((-43.22, -40.39, 0.0)), Vector((-43.95, -41.52, 0.0)), n_bars=8)
    # 2. Seal back the bridge opening on NE side
    add_fence_segment(bm, A + NE_DIR * BRIDGE_S0, A + NE_DIR * BRIDGE_S1, n_bars=8)
    # 3. Frame the new NE CORNER opening with 2 square posts
    for s_post in (S0, S1):
        pp = A + NE_DIR * s_post
        add_box_uv(bm, pp, NE_DIR, NE_INWARD, 0.065, 0.065, 0.0, 2.22)

    bm.normal_update()
    mesh = bpy.data.meshes.new("YARD010A :: East Opening Seal & NE Gate Posts")
    bm.to_mesh(mesh)
    bm.free()
    if mat_pink:
        mesh.materials.append(mat_pink)
    patch_obj = bpy.data.objects.new(mesh.name, mesh)
    col.objects.link(patch_obj)
    print("REBUILT_SEALS_AND_CORNER_POSTS")

def move_wicket_to_corner():
    piv = bpy.data.objects["Wicket hinge pivot.003"]
    p_old = piv.matrix_world.translation.copy()
    p_new = A + NE_DIR * (S0 + 0.04)
    p_new.z = p_old.z
    # Already aligned along NE_DIR from previous script; just translate cleanly along NE fence to corner!
    piv.matrix_world = Matrix.Translation(p_new - p_old) @ piv.matrix_world
    bpy.context.view_layer.update()
    ch = [o for o in piv.children_recursive if o.type == 'MESH']
    pts2 = [o.matrix_world @ Vector(c) for o in ch for c in o.bound_box]
    print(
        f"WICKET_AT_NE_CORNER pivot=({p_new.x:.2f},{p_new.y:.2f}) "
        f"X=[{min(q.x for q in pts2):.2f},{max(q.x for q in pts2):.2f}] "
        f"Y=[{min(q.y for q in pts2):.2f},{max(q.y for q in pts2):.2f}]"
    )

def render_qa():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    cam_data = bpy.data.cameras.new("CornerWicketCam")
    cam_data.lens = 28.0
    cam_obj = bpy.data.objects.new("CornerWicketCam", cam_data)
    scene.collection.objects.link(cam_obj)
    # Eye-level view from courtyard/palisadnik side looking at the NE corner wicket + sealed bridge fence
    cam_obj.location = Vector((-41.5, -32.5, 1.64))
    direction = Vector((-44.2, -39.0, 1.15)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam_obj
    out = os.path.join(ARTIFACT_DIR, "blender-ne-corner-wicket.png")
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)
    print("RENDERED:", out)

cut_opening_in_mesh(bpy.data.objects["YARD010A :: Fence with single entrance"], S0, S1, band_dist=0.35)
cut_opening_in_mesh(bpy.data.objects["YARD010A :: Extended fence wire mesh"], S0, S1, band_dist=0.35)
rebuild_seals_and_posts()
move_wicket_to_corner()
bpy.ops.wm.save_mainfile()
print("SAVED DorogomilovoUnified.blend")
render_qa()
