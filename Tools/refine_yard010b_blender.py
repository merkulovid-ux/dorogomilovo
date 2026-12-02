"""YARD-010B (S7-03) Blender refinement in DorogomilovoUnified.blend:
Based on VISUAL_REFERENCE_ATLAS.md (A-09, A-10, A-11, [45], [54]) and ballerinas-03.jpg:
1. Fix inverted face normals (backface-culling holes in Unity!) and generate clean box-projected UV0
   on ALL 95 meshes in `Courtyard — garages and 4с2` and 5 meshes in `4s2 entrance study PH-006`.
2. Upgrade `Boilerhouse4s2 provisional wall envelope`:
   - Assign `4s2 terracotta plaster - photo candidate` cleanly to all wall faces (removes grey fallback).
   - Add dark-brown plinth band (Z=0.0..0.35 m) along the east/south facades.
   - Add white barred window (1.55 x 1.45 m, Z=0.60..2.05 m) with glass, white frame & metal grille
     on the east facade facing the Ballerinas lawn (exact match to ballerinas-03.jpg).
3. Audit YARD-010B triangle budget (<= 15 000) and UV0 coverage (0 missing), save .blend, render 3 QA views.
"""
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

ARTIFACT_DIR = r"C:\Users\U_M16X2\.gemini\antigravity\brain\907544ad-212a-4a5b-ae72-483840092f8d"

def ensure_box_uv_and_normals(obj):
    if obj.type != 'MESH' or not obj.data.polygons:
        return
    mw = obj.matrix_world
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = (mw.to_3x3() @ f.normal).normalized()
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            w = mw @ loop.vert.co
            if az >= ax and az >= ay:
                loop[uv_layer].uv = (w.x * 0.5, w.y * 0.5)
            elif ax >= ay:
                loop[uv_layer].uv = (w.y * 0.5, w.z * 0.5)
            else:
                loop[uv_layer].uv = (w.x * 0.5, w.z * 0.5)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

def get_or_create_mat(name, rgba, roughness=0.75, metallic=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return m

def add_box_uv(bm, center, ax, ay, sx, sy, z0, z1, mat_idx=0):
    hx, hy = sx * 0.5, sy * 0.5
    p = [
        center - ax * hx - ay * hy + Vector((0, 0, z0)),
        center + ax * hx - ay * hy + Vector((0, 0, z0)),
        center + ax * hx + ay * hy + Vector((0, 0, z0)),
        center - ax * hx + ay * hy + Vector((0, 0, z0)),
        center - ax * hx - ay * hy + Vector((0, 0, z1)),
        center + ax * hx - ay * hy + Vector((0, 0, z1)),
        center + ax * hx + ay * hy + Vector((0, 0, z1)),
        center - ax * hx + ay * hy + Vector((0, 0, z1)),
    ]
    vs = [bm.verts.new(pt) for pt in p]
    uv_layer = bm.loops.layers.uv.verify()
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx
        for loop, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            loop[uv_layer].uv = uv

def fix_garages_and_4s2_normals_uv():
    fixed = 0
    for cn in ["Courtyard — garages and 4с2", "4s2 entrance study PH-006"]:
        c = bpy.data.collections.get(cn)
        if not c:
            continue
        for o in c.all_objects:
            if o.type == 'MESH' and not o.hide_render:
                ensure_box_uv_and_normals(o)
                fixed += 1
    print(f"NORMALS_AND_UV_FIXED meshes={fixed}")

def upgrade_4s2_facade():
    bh = bpy.data.objects.get("Boilerhouse4s2 provisional wall envelope")
    assert bh is not None, "Missing Boilerhouse4s2 provisional wall envelope"
    col = bh.users_collection[0]

    # Ensure rich terracotta plaster on ALL wall faces of 4s2 (matching ballerinas-03.jpg)
    mat_terra = get_or_create_mat("4s2 terracotta plaster - photo candidate", (0.48, 0.16, 0.06, 1.0), roughness=0.82)
    bh.data.materials.clear()
    bh.data.materials.append(mat_terra)
    for p in bh.data.polygons:
        p.material_index = 0
    bh.data.update()

    # Find the exact east-facing wall plane of Boilerhouse4s2 (facing House 4 & Ballerinas)
    mw = bh.matrix_world
    east_faces = []
    for p in bh.data.polygons:
        n = (mw.to_3x3() @ p.normal).normalized()
        if n.x > 0.65 and abs(n.z) < 0.25:
            east_faces.append((p.area, mw @ p.center, n, [mw @ bh.data.vertices[vi].co for vi in p.vertices]))
    assert east_faces, "Could not find east-facing facade of Boilerhouse4s2"
    # Combine all vertices on east wall
    e_pts = [v for item in east_faces for v in item[3]]
    n_east = east_faces[0][2].normalized()
    t_east = Vector((-n_east.y, n_east.x, 0.0)).normalized()  # along east wall (south -> north)
    if t_east.y < 0:
        t_east = -t_east
    low_pts = sorted([v for v in e_pts if v.z < 0.5], key=lambda q: Vector((q.x, q.y)).dot(Vector((t_east.x, t_east.y))))
    ep0, ep1 = low_pts[0], low_pts[-1]
    e_span = (Vector((ep1.x, ep1.y)) - Vector((ep0.x, ep0.y))).length
    e_center = (ep0 + ep1) * 0.5
    e_center.z = 0.0
    print(f"4S2_EAST_WALL span={e_span:.2f}m p0=({ep0.x:.2f},{ep0.y:.2f}) p1=({ep1.x:.2f},{ep1.y:.2f}) normal=({n_east.x:.3f},{n_east.y:.3f})")

    # Remove previous detail mesh if re-run
    old = bpy.data.objects.get("YARD010B :: 4s2 Plinth & Barred Window")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)

    mat_plinth = get_or_create_mat("YARD010B :: 4s2 Dark Plinth", (0.20, 0.08, 0.04, 1.0), roughness=0.88)
    mat_white  = get_or_create_mat("YARD010B :: 4s2 Window White Frame", (0.82, 0.82, 0.80, 1.0), roughness=0.45)
    mat_glass  = get_or_create_mat("YARD010B :: 4s2 Window Dark Glass", (0.04, 0.06, 0.08, 1.0), roughness=0.12, metallic=0.15)

    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")

    # 1. Dark-brown plinth band along east facade (Z=0.0..0.35 m, protruding 0.03 m)
    add_box_uv(bm, e_center + n_east * 0.015, t_east, n_east, e_span + 0.04, 0.04, 0.0, 0.35, mat_idx=0)

    # 2. White barred window on east facade (ballerinas-03.jpg: right of Ballerinas, south of door PH-006)
    # Door PH-006 is at Y=[16.0, 16.8]; place window centered around s = 0.55 * e_span (roughly Y ~ 10.5..12.0)
    win_c = ep0.lerp(ep1, 0.56)
    win_c.z = 0.0
    w_w = 1.55
    w_z0, w_z1 = 0.58, 2.02
    # Backing dark glass (3 cm proud)
    add_box_uv(bm, win_c + n_east * 0.025, t_east, n_east, w_w - 0.12, 0.02, w_z0 + 0.06, w_z1 - 0.06, mat_idx=2)
    # White outer frame (top, bottom, left, right)
    add_box_uv(bm, win_c + n_east * 0.045, t_east, n_east, w_w, 0.06, w_z0, w_z0 + 0.07, mat_idx=1)
    add_box_uv(bm, win_c + n_east * 0.045, t_east, n_east, w_w, 0.06, w_z1 - 0.07, w_z1, mat_idx=1)
    add_box_uv(bm, win_c - t_east * (w_w * 0.5 - 0.035) + n_east * 0.045, t_east, n_east, 0.07, 0.06, w_z0, w_z1, mat_idx=1)
    add_box_uv(bm, win_c + t_east * (w_w * 0.5 - 0.035) + n_east * 0.045, t_east, n_east, 0.07, 0.06, w_z0, w_z1, mat_idx=1)
    # White metal security grille bars (5 vertical + 3 horizontal, matching ballerinas-03.jpg)
    for frac in (-0.33, -0.165, 0.0, 0.165, 0.33):
        add_box_uv(bm, win_c + t_east * (w_w * frac) + n_east * 0.065, t_east, n_east, 0.022, 0.022, w_z0 + 0.05, w_z1 - 0.05, mat_idx=1)
    for zf in (0.94, 1.30, 1.66):
        add_box_uv(bm, win_c + n_east * 0.065, t_east, n_east, w_w - 0.08, 0.022, zf - 0.011, zf + 0.011, mat_idx=1)

    bm.normal_update()
    mesh = bpy.data.meshes.new("YARD010B :: 4s2 Plinth & Barred Window")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_plinth)
    mesh.materials.append(mat_white)
    mesh.materials.append(mat_glass)
    det_obj = bpy.data.objects.new(mesh.name, mesh)
    col.objects.link(det_obj)
    print(f"4S2_DETAIL_ADDED tris={sum(len(p.vertices)-2 for p in mesh.polygons)} window_center=({win_c.x:.2f},{win_c.y:.2f})")

def audit_yard010b():
    cols = [
        "Courtyard — garages and 4с2",
        "4s2 entrance study PH-006",
        "YARD-010B Court board fit PH-008",
        "YARD-010B playground REF-025 — estimated position",
        "YARD-010B workout REF-022 — estimated position",
        "YARD010B :: Basketball court retained geometry",
        "YARD010B :: Mapped boundary walls",
        "YARD010B :: Third garage row provisional short fit",
    ]
    total_tris = 0
    missing_uv = []
    seen = set()
    for cn in cols:
        c = bpy.data.collections.get(cn)
        if not c:
            continue
        for o in c.all_objects:
            if o.type == 'MESH' and not o.hide_render and o.name not in seen:
                seen.add(o.name)
                total_tris += sum(max(0, len(p.vertices) - 2) for p in o.data.polygons)
                if not o.data.uv_layers:
                    missing_uv.append(o.name)
    print(f"YARD010B_AUDIT tris={total_tris}/15000 uv0_missing={missing_uv}")
    assert total_tris <= 15000, f"YARD-010B budget exceeded: {total_tris}"
    assert not missing_uv, f"YARD-010B missing UV0: {missing_uv}"

def render_qa():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720

    def snap(name, loc, target):
        cam_data = bpy.data.cameras.new(name)
        cam_data.lens = 28.0
        cam_obj = bpy.data.objects.new(name, cam_data)
        scene.collection.objects.link(cam_obj)
        cam_obj.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        scene.camera = cam_obj
        out = os.path.join(ARTIFACT_DIR, name + ".png")
        scene.render.filepath = out
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam_obj, do_unlink=True)
        bpy.data.cameras.remove(cam_data, do_unlink=True)
        print("RENDERED:", out)

    # 1. Boilerhouse 4s2 east facade with plinth, barred window, PH-006 entrance & Ballerinas
    snap("blender-yard010b-4s2", (-20.0, -4.0, 1.75), (-35.5, 11.5, 1.3))
    # 2. Connected garages + 3rd white garage row with mural & storks (verify zero inverted-normal holes)
    snap("blender-yard010b-garages", (-42.0, -14.0, 2.2), (-62.0, 2.0, 1.2))
    # 3. Workout REF-022 + Basketball PH-008 + Playground REF-025 overview
    snap("blender-yard010b-playgrounds", (-16.0, 14.0, 5.5), (-34.0, 28.0, 1.2))

fix_garages_and_4s2_normals_uv()
upgrade_4s2_facade()
audit_yard010b()
bpy.ops.wm.save_mainfile()
print("SAVED DorogomilovoUnified.blend")
render_qa()
