"""Check the registered aperture rectangles against the saved V38 wall mesh."""
import hashlib
import itertools
import json
import os
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "Evidence"


def read(relative_path):
    return json.loads((EVIDENCE / relative_path).read_text(encoding="utf-8"))


def main():
    manifest = read(os.environ.get("DOROGO_APERTURE_MANIFEST", "Sprint4CombinedStudy/V38.provenance.json"))
    model = ROOT / manifest["source"]
    with model.open("rb") as stream:
        actual_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    assert actual_hash.lower() == manifest["source_sha256"].lower()
    bpy.ops.wm.open_mainfile(filepath=str(model))

    cells = read("Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    moved_b = [cell for cell in read("Sprint4StaggerCandidate20261118/receipt.json")["moves"]
               if cell["id"].startswith("B-visibleband")]
    moved_c = read("Sprint4AlignedWindows20261118/receipt.json")["relocated_ordinary_windows"]
    ordinary_d = read("Sprint4ApartmentTriads20261118/receipt.json")["new_openings"]
    d1 = read("Sprint4CombinedStudy/receipt.json")["opening"]
    assert len(moved_b) == len(moved_c) == 7
    current = {cell["id"]: cell for cell in cells + moved_b + moved_c + ordinary_d + [d1]}
    assert len(current) == 38

    slot = current["B-upper-slot"]
    widths = read("Sprint4WindowTerminations20261118/receipt.json")["model_width_m"]
    assert slot["w"] == widths["previous"]
    current["B-upper-slot"] = {**slot, "w": widths["candidate"]}

    wall = bpy.context.scene.objects["Rear06 wall with actual openings"]
    inverse = wall.matrix_world.inverted()
    direction = (inverse.to_3x3() @ Vector((0, 1, 0))).normalized()

    def blocked(cell):
        offsets = itertools.product((-.45, 0, .45), repeat=2)
        return sum(wall.ray_cast(
            inverse @ Vector((cell["x"] + dx * cell["w"], -2, cell["z"] + dz * cell["h"])),
            direction, distance=4,
        )[0] for dx, dz in offsets)

    negative_control = blocked(slot)
    failures = {name: count for name, cell in current.items() if (count := blocked(cell))}
    print(json.dumps({"version": manifest["version"], "source_sha256": actual_hash, "points": len(current) * 9,
                      "blocked": failures, "historic_slot_blocked_points": negative_control}))
    assert not failures and negative_control == 6


if __name__ == "__main__":
    main()

