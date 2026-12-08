"""YARD-032 texture calibration (Sprint 15 Wave 1):
1. Courtyard_Garage_YellowDiamond.png + Normal: matte light beige-yellow painted metal
   with crisp flat diamond steel ribs (NO bright orange pillow/quilted look; per 202434/F0005).
2. Courtyard_Parking_06.png: crisp high-res anti-aliased stencil digits '06' + muted faded
   white bay outline over natural medium-grey asphalt matching Garage Apron Asphalt.
"""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MAPS_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"


def gen_yellow_diamond_matte():
    """Generate matte beige-yellow painted garage gate texture with crisp flat diamond relief."""
    size = 1024
    rng = np.random.default_rng(1502)

    # Coordinate grid in [0, 1]
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / size

    # Outer steel door frame (border = 5.5%) + center vertical seam between two gate leaves
    border = 0.055
    in_panel = (x > border) & (x < 1.0 - border) & (y > border) & (y < 1.0 - border)
    center_seam = np.abs(x - 0.50) < 0.008

    # Diamond grid: 6 columns x 5 rows inside panel
    nx, ny = 6.0, 5.0
    u = ((x - border) / (1.0 - 2.0 * border)) * nx
    v = ((y - border) / (1.0 - 2.0 * border)) * ny
    # Distance to diagonal lattice lines (u+v = int) and (u-v = int)
    d1 = np.abs(((u + v) + 0.5) % 1.0 - 0.5)
    d2 = np.abs(((u - v) + 0.5) % 1.0 - 0.5)
    d_rib = np.minimum(d1, d2)

    # Flat metal plate inside each diamond + crisp raised/stamped narrow rib (width ~0.075)
    rib_mask = np.clip((0.085 - d_rib) / 0.040, 0.0, 1.0)
    rib_mask = np.where(in_panel & (~center_seam), rib_mask, 0.0)

    # Subtle weathered matte paint mottling (low contrast!)
    noise_lo = rng.normal(0.0, 1.0, (64, 64)).astype(np.float32)
    noise_lo = np.array(Image.fromarray(((noise_lo * 0.15 + 0.5) * 255).clip(0, 255).astype(np.uint8)).resize((size, size), Image.BILINEAR), dtype=np.float32) / 255.0 - 0.5
    noise_hi = rng.normal(0.0, 0.015, (size, size)).astype(np.float32)
    # Subtle lower dirt splash near ground (bottom of texture y -> 1.0 in image coords)
    dirt = np.clip((y - 0.72) / 0.28, 0.0, 1.0) ** 1.6

    # Base matte beige-yellow / pale ochre paint (calibrated to 202434/F0005)
    base_r = np.full((size, size), 198.0, dtype=np.float32)
    base_g = np.full((size, size), 178.0, dtype=np.float32)
    base_b = np.full((size, size), 124.0, dtype=np.float32)

    # Slight shade variation on outer frame & thin raised rib edge (NO pillow gradient!)
    frame_darken = np.where(~in_panel, -18.0, 0.0)
    seam_darken = np.where(center_seam & in_panel, -62.0, 0.0)
    rib_shade = rib_mask * (-14.0)  # subtle crevice/bevel tone on thin stamped rib
    mottle = (noise_lo * 18.0 + noise_hi * 120.0)

    r = base_r + frame_darken + seam_darken + rib_shade + mottle - dirt * 28.0
    g = base_g + frame_darken + seam_darken + rib_shade * 1.05 + mottle * 0.95 - dirt * 26.0
    b = base_b + frame_darken * 0.8 + seam_darken * 0.8 + rib_shade * 1.1 + mottle * 0.75 - dirt * 18.0

    rgb = np.stack([r, g, b], axis=-1).clip(20, 235).astype(np.uint8)
    alb_path = MAPS_DIR / "Courtyard_Garage_YellowDiamond.png"
    Image.fromarray(rgb, "RGB").save(alb_path)

    # Height map for crisp flat-panel normal map (flat diamonds, raised frame & narrow ribs)
    h = np.zeros((size, size), dtype=np.float32)
    h += np.where(~in_panel, 0.55, 0.0)
    h += rib_mask * 0.35
    h -= np.where(center_seam & in_panel, 0.45, 0.0)
    h += noise_lo * 0.06
    h_img = Image.fromarray(((h * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=1.2))
    hf = np.array(h_img, dtype=np.float32) / 255.0

    gx = np.zeros_like(hf)
    gy = np.zeros_like(hf)
    gx[:, 1:-1] = (hf[:, 2:] - hf[:, :-2]) * 2.4
    gy[1:-1, :] = (hf[2:, :] - hf[:-2, :]) * 2.4
    nz = np.ones_like(hf)
    norm = np.sqrt(gx * gx + gy * gy + nz * nz)
    n_rgb = np.stack([(-gx / norm) * 0.5 + 0.5, (-gy / norm) * 0.5 + 0.5, (nz / norm) * 0.5 + 0.5], axis=-1)
    nrm_path = MAPS_DIR / "Courtyard_Garage_YellowDiamond_Normal.png"
    Image.fromarray((n_rgb * 255).clip(0, 255).astype(np.uint8), "RGB").save(nrm_path)
    print(f"YARD032_TEX_SAVED {alb_path.name} & {nrm_path.name}")


def gen_parking_06_clean():
    """Generate crisp anti-aliased 1024x1024 '06' parking bay marking matching courtyard asphalt."""
    size = 1024
    rng = np.random.default_rng(1506)

    # Natural medium-grey courtyard asphalt matching Garage Apron Asphalt (NOT harsh dark slab!)
    noise_lo = rng.normal(0.0, 1.0, (96, 96)).astype(np.float32)
    noise_lo = np.array(
        Image.fromarray(((noise_lo * 0.16 + 0.5) * 255).clip(0, 255).astype(np.uint8)).resize((size, size), Image.BILINEAR),
        dtype=np.float32,
    ) / 255.0 - 0.5
    grain = rng.normal(0.0, 7.0, (size, size)).astype(np.float32)
    base = 84.0 + noise_lo * 22.0 + grain
    bg = np.stack([base, base + 1.0, base + 3.0], axis=-1).clip(45, 130).astype(np.uint8)
    img = Image.fromarray(bg, "RGB")

    # Draw smooth anti-aliased lines and stencil '06' at 2x supersampling
    hi = Image.new("L", (size * 2, size * 2), 0)
    dr = ImageDraw.Draw(hi)
    pad = 72
    lw = 46
    # U-shaped parking bay outline (top + left + right)
    dr.rectangle([pad, pad, size * 2 - pad, pad + lw], fill=215)
    dr.rectangle([pad, pad, pad + lw, size * 2 - pad], fill=215)
    dr.rectangle([size * 2 - pad - lw, pad, size * 2 - pad, size * 2 - pad], fill=215)

    # Load clean sans-serif Windows font (Arial Bold / Segoe UI Bold) for crisp smooth '06'
    font = None
    for fpath in (
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
    ):
        if Path(fpath).is_file():
            font = ImageFont.truetype(fpath, 620)
            break
    if font is None:
        font = ImageFont.load_default()

    txt = "06"
    bbox = dr.textbbox((0, 0), txt, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (size * 2 - tw) // 2 - bbox[0]
    ty = int(size * 2 * 0.52) - bbox[1]
    dr.text((tx, ty), txt, fill=220, font=font)

    # Downsample 2x with LANCZOS for silky edges + subtle road-wear breakup
    mask = np.array(hi.resize((size, size), Image.LANCZOS), dtype=np.float32) / 255.0
    wear = np.clip(0.84 + noise_lo * 0.55 + rng.normal(0.0, 0.05, (size, size)), 0.45, 0.96)
    alpha = mask * wear * 0.78  # muted road paint, never blinding #FFFFFF!

    paint = np.array([212.0, 210.0, 202.0], dtype=np.float32)
    out = bg.astype(np.float32) * (1.0 - alpha[..., None]) + paint[None, None, :] * alpha[..., None]
    out_path = MAPS_DIR / "Courtyard_Parking_06.png"
    Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGB").save(out_path)
    print(f"YARD032_TEX_SAVED {out_path.name}")


if __name__ == "__main__":
    gen_yellow_diamond_matte()
    gen_parking_06_clean()
