"""Fix heights of courtyard entry gates/fence/housing/booth and dog park fence/wicket
in DorogomilovoUnified.blend based on photo measurements:
- P001-dog-area-and-gable-2025.png:
    * Grey entry sliding gate, pedestrian wicket & right fixed fence: Z_max = 2.08 m
      (above BMW X3 roof ~1.68 m by ~0.35-0.40 m, flush with orange ramp parapet)
    * Dark-green sliding gate housing box & left rail: Z_max = 2.18 m
      (cleanly accommodates 2.08 m sliding gate leaf)
    * Guard booth: Z_max = 2.38 m (canopy ~0.30 m above entry gates)
- dog-fence-gate.png & P005-fence-zoom.png:
    * Pink dog park perimeter fence (all segments): Z_max = 2.20 m
      (above Peugeot 308 roof 1.50 m by ~0.70 m, flush with gazebo eaves)
    * Dog park pink wicket (Wicket hinge pivot.003): Z_max = 2.16 m
    * Lower wire mesh: Z_max = 1.25 m
Idempotent: scales each group strictly to target Z_max relative to ground pivot z0.
"""
import os
import bpy
from mathutils import Vector, Matrix

ARTIFACT_DIR = r"C:\Users\U_M16X2\.gemini\antigravity\brain\907544ad-212a-4a5b-ae72-483840092f8d"

def world_z_range(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return min(p.z for p in pts), max(p.z for p in pts)

def scale_objects_z_world(objs, z_pivot, target_z_max, current_z_max=None):
    """Scale world Z of a set of mesh objects around z_pivot so max Z becomes target_z_max."""
    meshes = [o for o in objs if o.type == 'MESH']
    if not meshes:
        return
    if current_z_max is None:
        current_z_max = max(world_z_range(o)[1] for o in meshes)
    cur_h = current_z_max - z_pivot
    tgt_h = target_z_max - z_pivot
    if cur_h <= 1e-4 or abs(cur_h - tgt_h) < 0.005:
        return
    sz = tgt_h / cur_h
    M_scale = Matrix.Translation((0.0, 0.0, z_pivot)) @ Matrix.Diagonal((1.0, 1.0, sz, 1.0)) @ Matrix.Translation((0.0, 0.0, -z_pivot))
    for o in meshes:
        # Apply in world space directly to vertices if object has a parent with non-identity transform,
        # OR update matrix_world if top-level. Updating vertices in local space via M_local is safest
        # and keeps parent Empty pivots (for LitMotion!) completely untouched!
        mw = o.matrix_world
        m_local = mw.inverted() @ M_scale @ mw
        for v in o.data.vertices:
            v.co = m_local @ v.co
        o.data.update()

def fix_entry_gates_and_fence():
    col = bpy.data.collections.get("YARD010A R15 - entrance layout study")
    assert col is not None, "Missing YARD010A R15 - entrance layout study"

    # 1. Vehicle sliding gate + pedestrian wicket (exclude keypad) + fixed right fence -> Z_max = 2.08 m
    gate_objs = []
    for o in col.all_objects:
        if o.type != 'MESH':
            continue
        nl = o.name.lower()
        if any(k in nl for k in ("sliding vehicle gate", "pedestrian wicket", "fixed fence return")):
            if "keypad" not in nl:
                gate_objs.append(o)
    cur_max = max(world_z_range(o)[1] for o in gate_objs)
    scale_objects_z_world(gate_objs, z_pivot=0.08, target_z_max=2.08, current_z_max=cur_max)
    new_max = max(world_z_range(o)[1] for o in gate_objs)
    print(f"ENTRY_GATES_SCALED count={len(gate_objs)} z_max: {cur_max:.3f} -> {new_max:.3f}")

    # 2. Sliding gate housing box & left rail -> Z_max = 2.18 m
    for nm, z0, z_tgt in [
        ("YARD010A :: Sliding Gate Housing Box", 0.04, 2.18),
        ("Entry sliding gate left rail", 0.06, 2.14),
        ("Guard booth placement proxy", 0.055, 2.38),
    ]:
        o = bpy.data.objects.get(nm)
        if o:
            _, cz1 = world_z_range(o)
            scale_objects_z_world([o], z_pivot=z0, target_z_max=z_tgt, current_z_max=cz1)
            _, nz1 = world_z_range(o)
            print(f"ENTRY_OBJ_SCALED {nm}: z_max {cz1:.3f} -> {nz1:.3f}")

def fix_dog_park_fence_and_wicket():
    # 1. Main pink perimeter fence meshes -> Z_max = 2.20 m
    for nm in [
        "YARD010A :: Fence with single entrance",
        "YARD010A :: Pink fence along approach",
        "YARD010A :: DogPark Pink Fence",
    ]:
        o = bpy.data.objects.get(nm)
        if not o:
            continue
        z0, z1 = world_z_range(o)
        # First lift if bottom is sunk below -0.02 (e.g. Fence with single entrance was Z=[-0.15, 1.70])
        if z0 < -0.02:
            lift = -z0
            mw = o.matrix_world
            m_local = mw.inverted() @ Matrix.Translation((0.0, 0.0, lift)) @ mw
            for v in o.data.vertices:
                v.co = m_local @ v.co
            o.data.update()
            z0, z1 = world_z_range(o)
        scale_objects_z_world([o], z_pivot=0.0, target_z_max=2.20, current_z_max=z1)
        nz0, nz1 = world_z_range(o)
        print(f"DOGPARK_FENCE_SCALED {nm}: Z=[{nz0:.3f}, {nz1:.3f}]")

    # 2. Wire mesh -> Z_max = 1.25 m
    for nm in ["YARD010A :: Extended fence wire mesh", "YARD010A :: DogPark Wire Mesh"]:
        o = bpy.data.objects.get(nm)
        if o:
            z0, z1 = world_z_range(o)
            scale_objects_z_world([o], z_pivot=0.05, target_z_max=1.25, current_z_max=z1)
            nz0, nz1 = world_z_range(o)
            print(f"DOGPARK_WIRE_SCALED {nm}: Z=[{nz0:.3f}, {nz1:.3f}]")

    # 3. Dog park animated wicket (`Wicket hinge pivot.003` children) -> Z=[0.02, 2.16]
    piv = bpy.data.objects.get("Wicket hinge pivot.003")
    if piv:
        ch = [o for o in piv.children_recursive if o.type == 'MESH']
        min_z = min(world_z_range(o)[0] for o in ch)
        max_z = max(world_z_range(o)[1] for o in ch)
        # Lift so bottom is at +0.02 m above ground
        if min_z < 0.01:
            lift = 0.02 - min_z
            for o in ch:
                mw = o.matrix_world
                m_local = mw.inverted() @ Matrix.Translation((0.0, 0.0, lift)) @ mw
                for v in o.data.vertices:
                    v.co = m_local @ v.co
                o.data.update()
            max_z = max(world_z_range(o)[1] for o in ch)
        scale_objects_z_world(ch, z_pivot=0.02, target_z_max=2.16, current_z_max=max_z)
        nmin = min(world_z_range(o)[0] for o in ch)
        nmax = max(world_z_range(o)[1] for o in ch)
        print(f"DOGPARK_WICKET_SCALED count={len(ch)} Z=[{nmin:.3f}, {nmax:.3f}]")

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

    # Eye-level (Z=1.64 m) views to verify gates & dog park fence are clearly ABOVE eye level!
    snap("blender-heights-entry-gates", (-45.5, -55.5, 1.64), (-42.8, -46.5, 1.45))
    snap("blender-heights-dogpark-fence", (-45.0, -25.0, 1.64), (-52.0, -32.0, 1.45))

fix_entry_gates_and_fence()
fix_dog_park_fence_and_wicket()
bpy.ops.wm.save_mainfile()
print("SAVED DorogomilovoUnified.blend")
render_qa()
