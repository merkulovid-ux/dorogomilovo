"""Move the dog park wicket (`Wicket hinge pivot.003`) from the east side (-43.29, -40.50)
to the NE long fence side facing the palisadnik & green arched bridge (per user confirmation
02.12.2026: 'калитка в сторону палисадника'):
1. Seal the old east opening with matching pink fence rails/pickets (Z=[0, 2.20]) + wire mesh.
2. Cut a clean 1.12 m opening in `YARD010A :: Fence with single entrance` and
   `YARD010A :: Extended fence wire mesh` on the NE fence line right where the palisadnik
   flagstone bridge path meets the fence (P_gate = (-49.94, -35.59)).
3. Relocate & align `Wicket hinge pivot.003` (and its 48 child meshes) to P_hinge = (-49.49, -35.86)
   spanning along the NE fence toward (-50.39, -35.33), opening INWARD into the dog park.
4. Save DorogomilovoUnified.blend and render 2 QA views (from palisadnik bridge & top-down).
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

S_CENTER = 8.24                    # meters from A along NE_DIR (aligned with green bridge path)
OPENING_W = 1.14                   # clean opening width in fence
S0 = S_CENTER - OPENING_W * 0.5
S1 = S_CENTER + OPENING_W * 0.5

def cut_opening_in_mesh(obj, s0, s1, band_dist=0.35):
    """Remove polygons whose centroid lies on the NE fence segment [s0, s1]."""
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
    print(f"CUT_OPENING {obj.name}: removed_faces={len(to_del)}")

def add_box_uv(bm, center, axis_x, axis_y, sx, sy, z0, z1):
    """Add an oriented box with UV0 into bmesh."""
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

def seal_old_east_opening_and_frame_new():
    col = bpy.data.collections.get("YARD010A :: Extended dog park fence candidate")
    fence = bpy.data.objects["YARD010A :: Fence with single entrance"]
    mat_pink = fence.data.materials[0] if fence.data.materials else None

    # Remove previous patch if re-run
    old_patch = bpy.data.objects.get("YARD010A :: East Opening Seal & NE Gate Posts")
    if old_patch:
        bpy.data.objects.remove(old_patch, do_unlink=True)

    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")

    # 1. Seal old east opening from (-43.29, -40.50) to (-43.92, -41.48)
    e0 = Vector((-43.22, -40.39, 0.0))
    e1 = Vector((-43.95, -41.52, 0.0))
    ed = (e1 - e0).normalized()
    en = Vector((-ed.y, ed.x, 0.0)).normalized()
    ec = (e0 + e1) * 0.5
    elen = (e1 - e0).length
    # Top/bottom rails + 7 vertical pickets matching height 2.20 m
    add_box_uv(bm, ec, ed, en, elen, 0.045, 0.06, 0.11)
    add_box_uv(bm, ec, ed, en, elen, 0.045, 2.04, 2.09)
    add_box_uv(bm, ec, ed, en, elen, 0.045, 2.15, 2.20)
    n_bars = 8
    for i in range(n_bars + 1):
        t = i / n_bars
        pos = e0.lerp(e1, t)
        add_box_uv(bm, pos, ed, en, 0.025, 0.025, 0.02, 2.18)

    # 2. Add 2 clean square gate posts framing the new NE opening at S0 and S1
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
    print("SEALED_OLD_EAST_AND_ADDED_NE_POSTS")

def relocate_wicket_to_ne():
    piv = bpy.data.objects["Wicket hinge pivot.003"]
    # Current leaf direction: from pivot (-43.29, -40.50) to child center
    ch = [o for o in piv.children_recursive if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in ch for c in o.bound_box]
    p_old = piv.matrix_world.translation.copy()
    # Find farthest child vertex in XY from pivot to determine current leaf vector
    far = max(pts, key=lambda q: (Vector((q.x, q.y)) - Vector((p_old.x, p_old.y))).length)
    cur_vec = Vector((far.x - p_old.x, far.y - p_old.y, 0.0)).normalized()

    cur_yaw = math.atan2(cur_vec.y, cur_vec.x)
    tgt_yaw = math.atan2(NE_DIR.y, NE_DIR.x)
    delta_yaw = tgt_yaw - cur_yaw

    p_new = A + NE_DIR * (S0 + 0.04)
    p_new.z = p_old.z

    # Transform pivot directly (all 48 children move cleanly with it!)
    M = (
        Matrix.Translation(p_new)
        @ Matrix.Rotation(delta_yaw, 4, 'Z')
        @ Matrix.Translation(-p_old)
    )
    piv.matrix_world = M @ piv.matrix_world
    bpy.context.view_layer.update()

    # Verify child span
    pts2 = [o.matrix_world @ Vector(c) for o in ch for c in o.bound_box]
    print(
        f"WICKET_MOVED_TO_NE pivot=({p_new.x:.2f},{p_new.y:.2f}) "
        f"X=[{min(q.x for q in pts2):.2f},{max(q.x for q in pts2):.2f}] "
        f"Y=[{min(q.y for q in pts2):.2f},{max(q.y for q in pts2):.2f}] "
        f"Z=[{min(q.z for q in pts2):.2f},{max(q.z for q in pts2):.2f}]"
    )

def render_qa():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720

    def snap(name, loc, target, ortho=False, ortho_scale=46.0):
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

    # 1. Eye-level from palisadnik bridge looking directly at the relocated NE wicket
    snap("blender-ne-wicket-bridge", (-46.2, -29.2, 1.64), (-50.0, -35.6, 1.15))
    # 2. Top-down of dog park + palisadnik
    snap("blender-ne-wicket-topdown", (-54.0, -36.0, 45.0), (-54.0, -36.0, 0.0), ortho=True, ortho_scale=46.0)

cut_opening_in_mesh(bpy.data.objects["YARD010A :: Fence with single entrance"], S0, S1, band_dist=0.35)
cut_opening_in_mesh(bpy.data.objects["YARD010A :: Extended fence wire mesh"], S0, S1, band_dist=0.35)
seal_old_east_opening_and_frame_new()
relocate_wicket_to_ne()
bpy.ops.wm.save_mainfile()
print("SAVED DorogomilovoUnified.blend")
render_qa()
