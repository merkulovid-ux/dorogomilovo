"""Sprint 20 (BUG-001 / BUG-003): Generate soft transparent snowflake texture, updated gate signs without XX/XXX,
and realistic technical plaque texture for Boilerhouse 4s2 door.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SEASON_TEX = ROOT / "Assets" / "Game" / "Art" / "Seasons" / "Textures"
COURTYARD_MAPS = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"


def get_font(size: int, bold: bool = True):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\tahomabd.ttf",
    ]
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def gen_soft_snowflake():
    SEASON_TEX.mkdir(parents=True, exist_ok=True)
    size = 64
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) * 0.5
    dx = (xx - c) / c
    dy = (yy - c) / c
    r = np.sqrt(dx * dx + dy * dy)
    theta = np.arctan2(dy, dx)

    # Soft radial core + subtle 6-fold crystal modulation, smoothly tapering to strict 0.0 at r >= 0.92
    crystal = 0.88 + 0.12 * np.cos(6.0 * theta) * np.clip(r * 1.4, 0.0, 1.0)
    radial = np.clip(1.0 - (r / 0.92), 0.0, 1.0)
    alpha_f = (radial ** 1.75) * crystal
    alpha_f[r >= 0.92] = 0.0
    # Guarantee border pixels are strictly 0 alpha
    alpha_f[0, :] = 0.0
    alpha_f[-1, :] = 0.0
    alpha_f[:, 0] = 0.0
    alpha_f[:, -1] = 0.0

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = 246
    rgba[:, :, 1] = 250
    rgba[:, :, 2] = 255
    rgba[:, :, 3] = np.clip(alpha_f * 245.0, 0, 255).astype(np.uint8)
    out = SEASON_TEX / "Winter_Snowflake_Soft.png"
    Image.fromarray(rgba, "RGBA").save(out)
    print(f"GENERATED {out.name} shape={rgba.shape} edge_alpha_max={int(max(rgba[0,:,3].max(), rgba[:,0,3].max()))}")


def gen_4s2_door_plaque():
    COURTYARD_MAPS.mkdir(parents=True, exist_ok=True)
    w, h = 384, 256
    img = Image.new("RGB", (w, h), (234, 236, 239))
    dr = ImageDraw.Draw(img)
    dr.rectangle([6, 6, w - 7, h - 7], outline=(58, 64, 72), width=4)
    dr.rectangle([16, 16, w - 17, 78], fill=(176, 38, 36))
    dr.text((w // 2, 47), "ТЕХНИЧЕСКИЙ ОБЪЕКТ", fill=(250, 250, 250), font=get_font(26, True), anchor="mm")
    dr.text((w // 2, 124), "СТР. 4 С 2 · ЦТП / КОТЕЛЬНАЯ", fill=(34, 38, 44), font=get_font(22, True), anchor="mm")
    dr.text((w // 2, 174), "ПОСТОРОННИМ ВХОД", fill=(156, 32, 32), font=get_font(23, True), anchor="mm")
    dr.text((w // 2, 212), "СТРОГО ВОСПРЕЩЁН", fill=(156, 32, 32), font=get_font(23, True), anchor="mm")
    out = COURTYARD_MAPS / "Yard030_4s2_DoorPlaque.png"
    img.save(out)
    print(f"GENERATED {out.name}")


if __name__ == "__main__":
    gen_soft_snowflake()
    gen_4s2_door_plaque()
