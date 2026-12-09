"""Generate 5 seamless 1024x1024 procedural seasonal textures for SEASON-002 (ADR-0002)
into Assets/Game/Art/Seasons/Textures/ (deterministic seeded numpy+PIL).
"""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Assets" / "Game" / "Art" / "Seasons" / "Textures"
OUT.mkdir(parents=True, exist_ok=True)


def tileable_noise(size, freqs, weights, seed):
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    ys = np.linspace(0, 1, size, endpoint=False)[:, None]
    xs = np.linspace(0, 1, size, endpoint=False)[None, :]
    for freq, w in zip(freqs, weights):
        grid = rng.random((freq, freq), dtype=np.float32)
        u = xs * freq
        v = ys * freq
        x0 = np.floor(u).astype(np.int32) % freq
        y0 = np.floor(v).astype(np.int32) % freq
        x1 = (x0 + 1) % freq
        y1 = (y0 + 1) % freq
        fx = u - np.floor(u)
        fy = v - np.floor(v)
        sx = fx * fx * (3 - 2 * fx)
        sy = fy * fy * (3 - 2 * fy)
        n00 = grid[y0, x0]
        n10 = grid[y0, x1]
        n01 = grid[y1, x0]
        n11 = grid[y1, x1]
        nx0 = n00 * (1 - sx) + n10 * sx
        nx1 = n01 * (1 - sx) + n11 * sx
        acc += (nx0 * (1 - sy) + nx1 * sy) * w
    acc = (acc - acc.min()) / max(1e-6, acc.max() - acc.min())
    return acc


def save_rgb(name, arr):
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    p = OUT / name
    Image.fromarray(arr, mode="RGB").save(p)
    print(f"WROTE {name} {arr.shape[1]}x{arr.shape[0]}")


def main():
    sz = 1024
    # 1. Winter_Snow_Cover.png — dense crisp Moscow courtyard snow with subtle blue-grey shadows & trodden footpath (VIS-006)
    n1 = tileable_noise(sz, (4, 12, 32, 96), (0.45, 0.30, 0.16, 0.09), seed=1601)
    ys, xs = np.mgrid[0:sz, 0:sz].astype(np.float32)
    u = xs / sz
    v = ys / sz
    path_center = 0.50 + 0.045 * np.sin(2.0 * np.pi * v) + 0.018 * np.cos(4.0 * np.pi * v + 0.7)
    path_dist = np.abs(u - path_center)
    footpath = np.clip(1.0 - path_dist / 0.11, 0.0, 1.0) ** 1.6
    # Subtle soft boot print depressions along trodden snow path
    step_wave = 0.5 + 0.5 * np.sin(2.0 * np.pi * v * 14.0)
    foot_dark = footpath * (0.11 + 0.05 * step_wave)
    r = (216 + n1 * 32) * (1.0 - foot_dark)
    g = (222 + n1 * 28) * (1.0 - foot_dark * 0.92)
    b = (232 + n1 * 22) * (1.0 - foot_dark * 0.78)
    save_rgb("Winter_Snow_Cover.png", np.stack([r, g, b], axis=-1))

    # 2. Winter_Asphalt_Slush.png — damp winter asphalt with 2 realistic car tire tracks & salted slush ridges (VIS-006)
    n2 = tileable_noise(sz, (6, 18, 64, 128), (0.40, 0.30, 0.20, 0.10), seed=1602)
    jitter = 0.014 * np.sin(2.0 * np.pi * v * 2.0 + 0.4)
    track_l = np.exp(-(((u - (0.26 + jitter)) / 0.068) ** 2))
    track_r = np.exp(-(((u - (0.74 + jitter)) / 0.068) ** 2))
    tracks = np.clip(track_l + track_r, 0.0, 1.0)
    # Slush accumulates along outer/inner shoulders of tire tracks
    ridge_l = np.exp(-(((np.abs(u - (0.26 + jitter)) - 0.095) / 0.045) ** 2))
    ridge_r = np.exp(-(((np.abs(u - (0.74 + jitter)) - 0.095) / 0.045) ** 2))
    slush = np.clip(((n2 - 0.52) * 2.4 + (ridge_l + ridge_r) * 0.55) * (1.0 - tracks * 0.85), 0.0, 1.0)
    tread = 0.5 + 0.5 * np.sin(2.0 * np.pi * v * 96.0)
    base_a = 52 + n2 * 26 - tracks * (14.0 + 3.0 * tread)
    r = base_a * (1 - slush * 0.58) + 188 * (slush * 0.58)
    g = (base_a + 2) * (1 - slush * 0.58) + 193 * (slush * 0.58)
    b = (base_a + 6) * (1 - slush * 0.58) + 202 * (slush * 0.58)
    save_rgb("Winter_Asphalt_Slush.png", np.stack([r, g, b], axis=-1))

    # 3. Winter_Paving_Dusted.png — sidewalk paving with trodden darker wet center & snow-dusted borders (VIS-006)
    n3 = tileable_noise(sz, (8, 24, 64), (0.45, 0.35, 0.20), seed=1603)
    ysi, xsi = np.mgrid[0:sz, 0:sz]
    seam = ((xsi % 128) < 5) | ((ysi % 64) < 5)
    center_wear = np.clip(1.0 - np.abs(u - 0.50) / 0.26, 0.0, 1.0)
    dust = np.clip((n3 - 0.36) * 1.95 * (1.0 - center_wear * 0.55), 0.0, 1.0)
    base_p = 114 + n3 * 36 - center_wear * 22.0
    r = base_p * (1 - dust * 0.65) + 224 * (dust * 0.65)
    g = (base_p + 2) * (1 - dust * 0.65) + 228 * (dust * 0.65)
    b = (base_p + 6) * (1 - dust * 0.65) + 236 * (dust * 0.65)
    r = np.where(seam, np.minimum(245, r + 40), r)
    g = np.where(seam, np.minimum(247, g + 42), g)
    b = np.where(seam, np.minimum(252, b + 46), b)
    save_rgb("Winter_Paving_Dusted.png", np.stack([r, g, b], axis=-1))

    # 4. Spring_Grass_Thaw.png — damp April soil, thawed ochre-green grass & rare remaining snow specks
    n4 = tileable_noise(sz, (5, 16, 48, 96), (0.42, 0.30, 0.18, 0.10), seed=1604)
    r = 78 + n4 * 42
    g = 86 + n4 * 52
    b = 52 + n4 * 24
    save_rgb("Spring_Grass_Thaw.png", np.stack([r, g, b], axis=-1))

    # 5. Spring_Asphalt_Wet.png — wet April dark asphalt
    n5 = tileable_noise(sz, (6, 20, 64, 128), (0.38, 0.30, 0.20, 0.12), seed=1605)
    v = 34 + n5 * 26
    save_rgb("Spring_Asphalt_Wet.png", np.stack([v, v + 2, v + 5], axis=-1))
    print("SEASON002_TEXTURES_OK")


if __name__ == "__main__":
    main()
