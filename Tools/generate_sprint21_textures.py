"""Sprint 21 (VIS-005 / VIS-007): Generate 2x2 soft snowflake atlas (256x256 RGBA) and
soft radial warm light-pool texture (64x64 RGBA) for Fake Snow Bounce under entrances 1-6.
"""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SEASON_TEX = ROOT / "Assets" / "Game" / "Art" / "Seasons" / "Textures"


def _make_flake_cell(size: int, variant: int) -> np.ndarray:
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) * 0.5
    dx = (xx - c) / c
    dy = (yy - c) / c
    r = np.sqrt(dx * dx + dy * dy)
    theta = np.arctan2(dy, dx)

    if variant == 0:
        # Fluffy soft snow puff
        radial = np.clip(1.0 - (r / 0.86), 0.0, 1.0)
        alpha = (radial ** 1.65) * (0.92 + 0.08 * np.cos(6.0 * theta))
    elif variant == 1:
        # 6-fold soft crystal star
        radial = np.clip(1.0 - (r / 0.88), 0.0, 1.0)
        star = 0.65 + 0.35 * np.power(np.clip(0.5 + 0.5 * np.cos(6.0 * theta), 0.0, 1.0), 1.6)
        alpha = (radial ** 1.45) * star
    elif variant == 2:
        # Fine compact grain
        radial = np.clip(1.0 - (r / 0.68), 0.0, 1.0)
        alpha = (radial ** 1.95) * (0.94 + 0.06 * np.sin(4.0 * theta))
    else:
        # Wind-stretched soft flake
        r_ell = np.sqrt((dx * 1.15) ** 2 + (dy * 0.88) ** 2)
        radial = np.clip(1.0 - (r_ell / 0.84), 0.0, 1.0)
        alpha = (radial ** 1.70) * (0.86 + 0.14 * np.cos(6.0 * theta + 0.5))

    alpha[r >= 0.88] = 0.0
    # Guarantee 2px zero-alpha guard border around every atlas cell (prevents mip/bilinear bleed)
    alpha[:2, :] = 0.0
    alpha[-2:, :] = 0.0
    alpha[:, :2] = 0.0
    alpha[:, -2:] = 0.0

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = 246
    rgba[:, :, 1] = 250
    rgba[:, :, 2] = 255
    rgba[:, :, 3] = np.clip(alpha * 245.0, 0.0, 255.0).astype(np.uint8)
    return rgba


def gen_snowflake_atlas_2x2():
    SEASON_TEX.mkdir(parents=True, exist_ok=True)
    cell = 128
    atlas = np.zeros((cell * 2, cell * 2, 4), dtype=np.uint8)
    atlas[0:cell, 0:cell] = _make_flake_cell(cell, 0)
    atlas[0:cell, cell:cell * 2] = _make_flake_cell(cell, 1)
    atlas[cell:cell * 2, 0:cell] = _make_flake_cell(cell, 2)
    atlas[cell:cell * 2, cell:cell * 2] = _make_flake_cell(cell, 3)

    out = SEASON_TEX / "Winter_Snowflake_Atlas2x2.png"
    Image.fromarray(atlas, "RGBA").save(out)
    edge_max = int(max(atlas[0, :, 3].max(), atlas[-1, :, 3].max(), atlas[:, 0, 3].max(), atlas[:, -1, 3].max()))
    print(f"GENERATED {out.name} shape={atlas.shape} edge_alpha_max={edge_max}")


def gen_warm_light_pool():
    SEASON_TEX.mkdir(parents=True, exist_ok=True)
    size = 64
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) * 0.5
    dx = (xx - c) / c
    dy = (yy - c) / c
    r = np.sqrt(dx * dx + dy * dy)
    radial = np.clip(1.0 - (r / 0.94), 0.0, 1.0)
    alpha = (radial ** 2.35)
    alpha[r >= 0.94] = 0.0
    alpha[0, :] = alpha[-1, :] = alpha[:, 0] = alpha[:, -1] = 0.0

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = 255
    rgba[:, :, 1] = 196
    rgba[:, :, 2] = 112
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0.0, 255.0).astype(np.uint8)
    out = SEASON_TEX / "WarmLightPool_Soft.png"
    Image.fromarray(rgba, "RGBA").save(out)
    print(f"GENERATED {out.name} shape={rgba.shape}")


if __name__ == "__main__":
    gen_snowflake_atlas_2x2()
    gen_warm_light_pool()
