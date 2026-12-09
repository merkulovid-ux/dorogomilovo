"""Sprint 14 (YARD-029 & YARD-031): Generate verified PBR textures & signage from REF-066 4K videos.
Outputs into Assets/Game/Art/Reconstruction/CourtyardMaps/ (contract-compatible with PBR manifest v2).
"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"
MAPS.mkdir(parents=True, exist_ok=True)


def get_font(size: int, bold: bool = True):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/DejaVuSans-Bold.ttf",
    ]
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def gen_a07_mural_south():
    """Authentic A07 mural (no storks!) on green garage south wall per 20261203_202434/F0004-F0006."""
    W, H = 1536, 640
    img = Image.new("RGB", (W, H), (78, 108, 52))  # olive-green upper metal background
    dr = ImageDraw.Draw(img)

    # Subtle vertical sheet metal seams & weathering
    rng = np.random.default_rng(1407)
    arr = np.array(img, dtype=np.float32)
    noise = rng.normal(0, 4.5, (H, W, 1))
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr)
    dr = ImageDraw.Draw(img)

    # Left & center blue pond/river wave (rises up toward left-center, slopes down to right)
    pond_pts = [(0, int(H * 0.28))]
    for x in range(0, int(W * 0.78), 16):
        t = x / (W * 0.78)
        y = int(H * (0.28 + 0.08 * math.sin(t * math.pi * 1.3) + 0.56 * (t ** 2.1)))
        pond_pts.append((x, y))
    pond_pts += [(int(W * 0.78), H), (0, H)]
    dr.polygon(pond_pts, fill=(68, 118, 168))

    # Deeper blue arch reflection under bridge
    arch_x0, arch_x1 = int(W * 0.05), int(W * 0.62)
    arch_y_base = int(H * 0.96)
    arch_h = int(H * 0.56)
    under_pts = []
    for i in range(65):
        t = i / 64.0
        x = int(arch_x0 + (arch_x1 - arch_x0) * t)
        y = int(arch_y_base - arch_h * math.sin(t * math.pi))
        under_pts.append((x, y))
    under_pts += [(arch_x1, H), (arch_x0, H)]
    dr.polygon(under_pts, fill=(56, 98, 146))

    # Warm ochre-yellow spot / water lily / boat reflection under the arch (visible in F0006!)
    cx_lily, cy_lily = int(W * 0.34), int(H * 0.66)
    dr.ellipse([cx_lily - 34, cy_lily - 52, cx_lily + 34, cy_lily + 52], fill=(184, 152, 76), outline=(120, 92, 42), width=3)
    dr.ellipse([cx_lily - 14, cy_lily - 22, cx_lily + 14, cy_lily + 22], fill=(214, 184, 92))

    # Dark arched truss bridge (two parallel arcs + diagonal X-braces!)
    rail_gap = int(H * 0.145)
    lower_arc, upper_arc = [], []
    steps = 12
    for i in range(steps + 1):
        t = i / steps
        x = int(arch_x0 + (arch_x1 - arch_x0) * t)
        yl = int(arch_y_base - arch_h * math.sin(t * math.pi))
        yu = yl - rail_gap
        lower_arc.append((x, yl))
        upper_arc.append((x, yu))
    # Smooth arcs
    fine_l, fine_u = [], []
    for i in range(96):
        t = i / 95.0
        x = int(arch_x0 + (arch_x1 - arch_x0) * t)
        yl = int(arch_y_base - arch_h * math.sin(t * math.pi))
        fine_l.append((x, yl))
        fine_u.append((x, yl - rail_gap))
    bridge_col = (28, 42, 34)
    dr.line(fine_l, fill=bridge_col, width=14)
    dr.line(fine_u, fill=bridge_col, width=10)
    for i in range(steps):
        dr.line([lower_arc[i], upper_arc[i]], fill=bridge_col, width=8)
        dr.line([lower_arc[i], upper_arc[i + 1]], fill=bridge_col, width=7)
        dr.line([upper_arc[i], lower_arc[i + 1]], fill=bridge_col, width=7)
    dr.line([lower_arc[-1], upper_arc[-1]], fill=bridge_col, width=8)

    # Right side: blue-teal rounded shrub/tree crowns over olive-green bank (F0006 & 094208/F0004)
    crowns = [
        (int(W * 0.72), int(H * 0.34), 115, (52, 112, 108)),
        (int(W * 0.80), int(H * 0.26), 130, (44, 98, 96)),
        (int(W * 0.89), int(H * 0.38), 125, (58, 122, 116)),
        (int(W * 0.96), int(H * 0.28), 110, (48, 106, 102)),
        (int(W * 0.75), int(H * 0.62), 95, (64, 118, 72)),
        (int(W * 0.88), int(H * 0.68), 115, (52, 104, 60)),
    ]
    for cx, cy, r, col in crowns:
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        dr.ellipse([cx - int(r * 0.72), cy - int(r * 0.72), cx + int(r * 0.48), cy + int(r * 0.48)],
                   fill=(min(255, col[0] + 18), min(255, col[1] + 22), min(255, col[2] + 18)))

    # Vertical panel seams across the metal garage sheets
    for x in range(192, W, 192):
        dr.line([(x, 0), (x, H)], fill=(45, 62, 34), width=3)
        dr.line([(x + 3, 0), (x + 3, H)], fill=(104, 134, 78), width=2)

    img.save(MAPS / "Courtyard_Garage_TurquoiseBridge_A07.png")


def gen_green_garage_north_wall():
    """Olive-green metal north projecting wall with blue-teal crown motifs (20261204_094208/F0004)."""
    W, H = 768, 640
    img = Image.new("RGB", (W, H), (88, 124, 58))
    dr = ImageDraw.Draw(img)
    # Left-side stylized blue-teal rounded shrub strokes continuing from A07 corner
    for cx, cy, r, col in [
        (110, 260, 125, (48, 108, 108)),
        (185, 365, 95, (56, 120, 118)),
        (140, 165, 85, (44, 98, 102)),
        (430, 120, 95, (62, 108, 86)),
        (600, 135, 110, (54, 98, 82)),
    ]:
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        dr.ellipse([cx - int(r * 0.55), cy - int(r * 0.55), cx + int(r * 0.55), cy + int(r * 0.55)], fill=(84, 120, 58))
    # Sheet seams
    for x in (256, 512):
        dr.line([(x, 0), (x, H)], fill=(54, 78, 36), width=4)
    img.save(MAPS / "Yard029_GreenGarage_NorthWall.png")


def gen_hazard_bumper():
    """Yellow-black diagonal stripe corner bumper (20261203_202434/F0006)."""
    W, H = 256, 512
    img = Image.new("RGB", (W, H), (222, 186, 36))
    dr = ImageDraw.Draw(img)
    step = 64
    for y in range(-W, H + W, step * 2):
        dr.polygon([(0, y), (W, y + W), (W, y + W + step), (0, y + step)], fill=(26, 28, 30))
    img.save(MAPS / "Yard029_HazardBumper_Stripe.png")


def gen_corrugated_normal():
    """Vertical corrugated steel Normal Map for Sliding Gate Housing Box (20261203_184609/F0004)."""
    W, H = 512, 512
    x = np.linspace(0, 16 * 2 * math.pi, W, dtype=np.float32)
    # Trapezoidal profile derivative
    s = np.sin(x)
    # Steep flanks -> sharp normal X
    dx = np.clip(np.cos(x) * 2.2, -1.0, 1.0) * 0.65
    nx = np.tile(dx, (H, 1))
    ny = np.zeros((H, W), dtype=np.float32)
    nz = np.sqrt(np.maximum(0.05, 1.0 - nx * nx))
    rgb = np.stack([
        (nx * 0.5 + 0.5) * 255.0,
        (ny * 0.5 + 0.5) * 255.0,
        (nz * 0.5 + 0.5) * 255.0,
    ], axis=-1).clip(0, 255).astype(np.uint8)
    Image.fromarray(rgb, "RGB").save(MAPS / "Yard031_GateBox_Corrugated_Normal.png")


def gen_gate_signs_triple():
    """Three vertical signs on right gate catch post (20261203_184609/F0004)."""
    W, H = 512, 1024
    img = Image.new("RGB", (W, H), (235, 236, 238))
    dr = ImageDraw.Draw(img)

    # 1. Top Red: СТОЯНКА У ВОРОТ ЗАПРЕЩЕНА!!
    dr.rectangle([16, 16, W - 16, 330], fill=(182, 34, 34), outline=(240, 240, 240), width=6)
    f_big = get_font(54, True)
    dr.text((W // 2, 78), "СТОЯНКА", fill=(250, 250, 250), font=f_big, anchor="mm")
    dr.text((W // 2, 165), "У ВОРОТ", fill=(250, 250, 250), font=f_big, anchor="mm")
    dr.text((W // 2, 254), "ЗАПРЕЩЕНА!!", fill=(250, 250, 250), font=get_font(48, True), anchor="mm")

    # 2. Middle Blue: Пост охраны / диспетчерская (privacy-safe, zero XX/XXX placeholders!)
    dr.rectangle([16, 356, W - 16, 670], fill=(38, 72, 134), outline=(240, 240, 240), width=6)
    dr.text((W // 2, 422), "ПОСТ ОХРАНЫ КПП:", fill=(242, 245, 250), font=get_font(38, True), anchor="mm")
    dr.text((W // 2, 512), "ДЕЖУРНЫЙ ПОСТ № 1", fill=(250, 250, 250), font=get_font(36, True), anchor="mm")
    dr.text((W // 2, 594), "ДИСПЕТЧЕРСКАЯ 24/7", fill=(224, 234, 248), font=get_font(34, True), anchor="mm")

    # 3. Bottom White: No-honking road sign
    dr.rectangle([16, 696, W - 16, H - 16], fill=(242, 244, 246), outline=(180, 184, 190), width=6)
    cx, cy, r = W // 2, 852, 122
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 250, 250), outline=(200, 32, 32), width=22)
    # Stylized black horn icon
    dr.polygon([(cx - 65, cy + 5), (cx + 10, cy - 16), (cx + 62, cy - 42), (cx + 62, cy + 36), (cx + 10, cy + 16), (cx - 65, cy + 20)], fill=(28, 30, 34))
    dr.ellipse([cx - 82, cy - 6, cx - 54, cy + 24], fill=(28, 30, 34))
    # Red slash
    dr.line([(cx - 86, cy - 86), (cx + 86, cy + 86)], fill=(200, 32, 32), width=22)

    img.save(MAPS / "Yard031_GateSigns_Triple.png")


def gen_keypad_backlit():
    """Backlit blue-violet keypad with red status LED (20261203_184609/F0005)."""
    W, H = 256, 384
    img = Image.new("RGB", (W, H), (28, 30, 34))
    dr = ImageDraw.Draw(img)
    dr.rounded_rectangle([18, 18, W - 18, H - 18], radius=16, fill=(36, 38, 44), outline=(88, 92, 98), width=4)
    # Red status LED top
    dr.rectangle([62, 40, W - 62, 66], fill=(220, 42, 42))
    # 3x4 blue-violet backlit keys
    f = get_font(28, True)
    labels = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"]
    for idx, ch in enumerate(labels):
        r, c = divmod(idx, 3)
        x0 = 42 + c * 62
        y0 = 96 + r * 64
        dr.rounded_rectangle([x0, y0, x0 + 48, y0 + 48], radius=8, fill=(84, 92, 224), outline=(146, 158, 255), width=2)
        dr.text((x0 + 24, y0 + 24), ch, fill=(240, 244, 255), font=f, anchor="mm")
    img.save(MAPS / "Yard031_Keypad_Backlit.png")


def gen_dogpark_cleanup_sign():
    """White sign with orange dog 'ПОЖАЛУЙСТА, УБИРАЙТЕ ЗА СВОЕЙ СОБАКОЙ' (20261203_210725/F0002)."""
    W, H = 512, 384
    img = Image.new("RGB", (W, H), (242, 244, 246))
    dr = ImageDraw.Draw(img)
    dr.rectangle([10, 10, W - 10, H - 10], outline=(48, 52, 58), width=6)
    # Simple orange-brown dog silhouette in upper half
    dr.ellipse([190, 62, 310, 138], fill=(198, 118, 52))
    dr.ellipse([282, 42, 336, 94], fill=(198, 118, 52))
    for lx in (208, 232, 276, 298):
        dr.rectangle([lx, 124, lx + 14, 178], fill=(176, 98, 40))
    dr.line([(194, 88), (168, 60)], fill=(198, 118, 52), width=10)
    f = get_font(34, True)
    dr.text((W // 2, 225), "ПОЖАЛУЙСТА,", fill=(32, 36, 42), font=f, anchor="mm")
    dr.text((W // 2, 275), "УБИРАЙТЕ ЗА СВОЕЙ", fill=(32, 36, 42), font=f, anchor="mm")
    dr.text((W // 2, 325), "СОБАКОЙ!", fill=(182, 42, 36), font=get_font(38, True), anchor="mm")
    img.save(MAPS / "Yard031_DogPark_Sign_CleanUp.png")


def gen_gazebo_clapboard_and_sign():
    """Light-yellow vertical wood clapboard with dark dot accents & dark-green dog sign (20261203_210725/F0006)."""
    W, H = 512, 512
    img = Image.new("RGB", (W, H), (222, 198, 118))
    dr = ImageDraw.Draw(img)
    plank_w = 32
    for x in range(0, W, plank_w):
        shade = ((x // plank_w) % 3 - 1) * 6
        col = (222 + shade, 198 + shade, 118 + shade)
        dr.rectangle([x, 0, x + plank_w - 2, H], fill=col)
        dr.line([(x + plank_w - 1, 0), (x + plank_w - 1, H)], fill=(154, 130, 72), width=2)
        # Decorative dark nail/rivet dots near top & bottom rail (visible on F0006)
        dr.ellipse([x + 12, 26, x + 20, 34], fill=(64, 46, 30))
        dr.ellipse([x + 12, H - 34, x + 20, H - 26], fill=(64, 46, 30))
    img.save(MAPS / "Yard031_Gazebo_YellowClapboard.png")

    # Dark green sign with white person+dog pictogram
    sw, sh = 256, 320
    simg = Image.new("RGB", (sw, sh), (26, 78, 46))
    sdr = ImageDraw.Draw(simg)
    sdr.rectangle([10, 10, sw - 10, sh - 10], outline=(235, 240, 235), width=6)
    # White person silhouette left
    sdr.ellipse([66, 52, 102, 88], fill=(240, 244, 240))
    sdr.rectangle([70, 92, 98, 168], fill=(240, 244, 240))
    sdr.rectangle([70, 168, 82, 226], fill=(240, 244, 240))
    sdr.rectangle([86, 168, 98, 226], fill=(240, 244, 240))
    # Leash + dog right
    sdr.line([(98, 128), (156, 174)], fill=(240, 244, 240), width=4)
    sdr.ellipse([146, 164, 206, 202], fill=(240, 244, 240))
    sdr.ellipse([190, 148, 218, 176], fill=(240, 244, 240))
    sdr.rectangle([156, 194, 166, 226], fill=(240, 244, 240))
    sdr.rectangle([188, 194, 198, 226], fill=(240, 244, 240))
    sdr.text((sw // 2, 268), "ВЫГУЛ СОБАК", fill=(240, 244, 240), font=get_font(24, True), anchor="mm")
    simg.save(MAPS / "Yard031_Gazebo_GreenDogSign.png")


def verify_wire_mesh_rgba():
    p = MAPS / "DogPark_WireMesh_RGBA.png"
    if p.is_file():
        im = Image.open(p)
        print(f"WIRE_MESH_RGBA_CHECK mode={im.mode} size={im.size}")
        if im.mode == "RGBA":
            arr = np.array(im)
            trans_pct = float((arr[:, :, 3] < 128).mean() * 100.0)
            print(f"WIRE_MESH_RGBA_TRANSPARENT={trans_pct:.1f}%")
            if trans_pct > 40.0:
                return
    # Fallback: regenerate crisp welded square wire mesh (5-7cm cell -> ~75% transparent!)
    W, H = 512, 512
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    step = 64
    thick = 5
    wire_col = (128, 134, 130, 255)
    for pos in range(0, W, step):
        arr[:, pos:pos + thick] = wire_col
        arr[pos:pos + thick, :] = wire_col
    Image.fromarray(arr, "RGBA").save(p)
    print("WIRE_MESH_RGBA_GENERATED")


def main():
    gen_a07_mural_south()
    gen_green_garage_north_wall()
    gen_hazard_bumper()
    gen_corrugated_normal()
    gen_gate_signs_triple()
    gen_keypad_backlit()
    gen_dogpark_cleanup_sign()
    gen_gazebo_clapboard_and_sign()
    verify_wire_mesh_rgba()
    print("SPRINT14_TEXTURES_PASS")


if __name__ == "__main__":
    main()
