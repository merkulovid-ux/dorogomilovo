"""Sprint 18 (S18-03 PERF-002): Blender material hygiene & ground normal fix before Unity export.
1. Archives helper mesh 'Playground mapped extent for review' (2 polys, 0 slots, 0 UV).
2. Removes unused None material slots on 'V41 :: Rear06 wall with actual openings' and 12 entrance door meshes
   (eliminating all 14 EXPORT_FALLBACK_MATERIAL_ASSIGNED warnings -> 0!).
3. Flips inverted downward-facing polygons (world normal.z < 0) on 'District Grass', 'District Asphalt',
   'District Paving', and 'District Ground' so visible ground materials can safely drop _Cull = 0 in Unity URP!

Run headless:
  blender --factory-startup --python-exit-code 1 -b ArtSource/Blender/District/DorogomilovoUnified.blend \
    --python Tools/build_sprint18_perf002_cleanup_blender.py
"""
import bpy
import bmesh


def get_archive_collection():
    col = bpy.data.collections.get("Archive")
    if col is None:
        col = bpy.data.collections.new("Archive")
        bpy.context.scene.collection.children.link(col)
    col.hide_viewport = True
    col.hide_render = True
    return col


def archive_object(obj) -> bool:
    if obj is None:
        return False
    arch = get_archive_collection()
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    if obj.name not in arch.objects:
        arch.objects.link(obj)
    obj.hide_viewport = True
    obj.hide_render = True
    return True


def is_in_disabled_collection(obj) -> bool:
    if not obj.users_collection:
        return False
    # Object is active if at least one of its collections is visible/renderable and not Archive/UNCONFIRMED
    for col in obj.users_collection:
        if col.hide_viewport or col.hide_render:
            continue
        if "Archive" in col.name or "LOCATION UNCONFIRMED" in col.name:
            continue
        return False
    return True


def pop_unused_none_slots() -> list:
    cleaned = []
    for obj in bpy.data.objects:
        if obj.type != "MESH" or is_in_disabled_collection(obj):
            continue
        mats = obj.data.materials
        if len(mats) == 0:
            continue
        none_indices = [i for i, m in enumerate(mats) if m is None]
        if not none_indices:
            continue
        used_indices = set(p.material_index for p in obj.data.polygons)
        # Only pop from back to front if unused
        popped = 0
        for idx in reversed(none_indices):
            assert idx not in used_indices, f"Object {obj.name} has polygons referencing None material slot {idx}!"
            mats.pop(index=idx)
            # Remap higher indices if any polygon index > idx
            for p in obj.data.polygons:
                if p.material_index > idx:
                    p.material_index -= 1
            popped += 1
        if popped:
            obj.data.update()
            cleaned.append((obj.name, popped))
    return cleaned


def fix_inverted_ground_normals() -> dict:
    report = {}
    ground_names = ("District Grass", "District Asphalt", "District Paving", "District Ground")
    for gname in ground_names:
        obj = bpy.data.objects.get(gname)
        if obj is None or obj.type != "MESH":
            report[gname] = {"status": "missing"}
            continue
        mw = obj.matrix_world
        rot = mw.to_3x3()
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.normal_update()
        down_faces = [f for f in bm.faces if (rot @ f.normal).z < 0.0]
        flipped = len(down_faces)
        if down_faces:
            bmesh.ops.reverse_faces(bm, faces=down_faces)
            bm.normal_update()
            bm.to_mesh(obj.data)
            obj.data.update()
        # Post-verify
        still_down = sum(1 for f in bm.faces if (rot @ f.normal).z < 0.0)
        up_count = sum(1 for f in bm.faces if (rot @ f.normal).z > 0.0)
        bm.free()
        assert still_down == 0 and up_count > 0, f"{gname} normal fix failed: down={still_down} up={up_count}"
        report[gname] = {"flipped": flipped, "down": still_down, "up": up_count}
    return report


def audit_zero_missing_materials() -> list:
    bad = []
    for obj in bpy.data.objects:
        if obj.type != "MESH" or is_in_disabled_collection(obj):
            continue
        if len(obj.data.polygons) == 0:
            continue
        if len(obj.data.materials) == 0 or any(m is None for m in obj.data.materials):
            bad.append((obj.name, len(obj.data.materials)))
    return bad


def main():
    archived_pg = archive_object(bpy.data.objects.get("Playground mapped extent for review"))
    cleaned_slots = pop_unused_none_slots()
    norm_report = fix_inverted_ground_normals()
    bad_mats = audit_zero_missing_materials()
    assert len(bad_mats) == 0, f"Visible meshes still missing materials: {bad_mats}"

    bpy.ops.wm.save_mainfile()
    print(
        f"PERF002_BLENDER_CLEANUP_PASS archived_playground_sheet={archived_pg} "
        f"cleaned_none_slots={len(cleaned_slots)} ground_normals={norm_report} missing_mats=0"
    )


if __name__ == "__main__":
    main()
