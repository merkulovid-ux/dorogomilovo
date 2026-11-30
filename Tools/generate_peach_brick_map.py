"""Generate baked Peach brick PBR map from Light_brick_BaseColor.png and register it in brick-materials.json."""
from pathlib import Path
import hashlib
import json
import bpy


ROOT = Path(__file__).resolve().parents[1]
BRICK_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "BrickMaps"
BRICK_JSON = BRICK_DIR / "brick-materials.json"


def sha256_file(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    light_path = BRICK_DIR / "Light_brick_BaseColor.png"
    peach_path = BRICK_DIR / "Peach_brick_BaseColor.png"
    assert light_path.is_file(), "Missing Light_brick_BaseColor.png"

    src = bpy.data.images.load(str(light_path))
    w, h = src.size
    px = list(src.pixels[:])
    # Apply warm peach-sand painted masonry tint matching gallery18.webp while preserving clear mortar seams
    out = [0.0] * len(px)
    for i in range(0, len(px), 4):
        r, g, b, a = px[i], px[i + 1], px[i + 2], px[i + 3]
        # Mortar pixels are darker/neutral; keep mortar slightly darker warm grey-tan, tint bricks peach
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        if lum < 0.63:
            nr = min(1.0, r * 0.94)
            ng = min(1.0, g * 0.78)
            nb = min(1.0, b * 0.64)
        else:
            nr = min(1.0, r * 1.12)
            ng = min(1.0, g * 0.87)
            nb = min(1.0, b * 0.70)
        out[i] = nr
        out[i + 1] = ng
        out[i + 2] = nb
        out[i + 3] = a

    dst = bpy.data.images.new("Peach_brick_BaseColor", width=w, height=h, alpha=False)
    dst.colorspace_settings.name = "sRGB"
    dst.pixels[:] = out
    dst.filepath_raw = str(peach_path)
    dst.file_format = "PNG"
    dst.save()

    data = json.loads(BRICK_JSON.read_text(encoding="utf-8"))
    light_rec = next(m for m in data["materials"] if m["name"] == "Light brick")
    peach_rec = json.loads(json.dumps(light_rec))
    peach_rec["name"] = "Peach brick"
    peach_rec["base_color_texture"] = "Assets/Game/Art/Reconstruction/BrickMaps/Peach_brick_BaseColor.png"
    peach_rec["file_hashes"]["base_color_texture"] = sha256_file(peach_path)
    peach_rec["color_status"] = "Warm peach painted masonry derived from Light brick seam geometry for Q07 bench border and entry plinth (gallery18.webp)."

    data["materials"] = [m for m in data["materials"] if m["name"] != "Peach brick"]
    data["materials"].append(peach_rec)
    BRICK_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PEACH_BRICK_MAP_GENERATED", str(peach_path), peach_rec["file_hashes"]["base_color_texture"], flush=True)


if __name__ == "__main__":
    main()
