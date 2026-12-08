"""Generate crisp 2D signage & facade textures for Sprint 15 Wave 4 (H4-010E, H4-010F, ENV-003G, ENV-003H)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "Assets" / "Game" / "Art" / "Reconstruction" / "CourtyardMaps"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size, bold=True):
    candidates = (
        [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\calibrib.ttf"]
        if bold else
        [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\calibri.ttf"]
    )
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def gen_interier_salon_frieze():
    """H4-010E: Crisp white 'ИНТЕРЬЕРНЫЙ САЛОН' on dark anthracite metal frieze."""
    w, h = 2048, 256
    img = Image.new("RGB", (w, h), (26, 28, 32))
    draw = ImageDraw.Draw(img)
    # Subtle horizontal brushed metal seam bands
    draw.rectangle([0, 0, w, 14], fill=(20, 22, 25))
    draw.rectangle([0, h - 14, w, h], fill=(18, 20, 23))
    font = load_font(118, bold=True)
    text = "ИНТЕРЬЕРНЫЙ САЛОН"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (w - tw) // 2
    y = (h - th) // 2 - 12
    # Subtle drop shadow for 3D channel letter relief
    draw.text((x + 4, y + 5), text, fill=(10, 11, 13), font=font)
    draw.text((x, y), text, fill=(246, 248, 252), font=font)
    p = OUT_DIR / "H4010E_Frieze_InterierSalon.png"
    img.save(p)
    print(f"WROTE {p.name} {w}x{h}")


def gen_baxter_panel():
    """H4-010E: Right dark anthracite pier 'baxter / MADE IN ITALY' (182941/F0012)."""
    w, h = 1024, 1024
    img = Image.new("RGB", (w, h), (28, 30, 32))
    draw = ImageDraw.Draw(img)
    # Crisp white horizontal hairline top and bottom of oval
    draw.line([(40, 290), (w - 40, 290)], fill=(120, 122, 126), width=3)
    draw.line([(40, 620), (w - 40, 620)], fill=(238, 240, 244), width=7)
    # Oval ring
    draw.ellipse([120, 260, w - 120, 580], outline=(245, 247, 250), width=16)
    font_b = load_font(185, bold=True)
    tb = draw.textbbox((0, 0), "baxter", font=font_b)
    draw.text(((w - (tb[2] - tb[0])) // 2, 320), "baxter", fill=(245, 247, 250), font=font_b)
    font_s = load_font(76, bold=False)
    ts = draw.textbbox((0, 0), "MADE IN ITALY", font=font_s)
    draw.text(((w - (ts[2] - ts[0])) // 2, 650), "MADE IN ITALY", fill=(238, 240, 244), font=font_s)
    p = OUT_DIR / "H4010E_Baxter_Panel.png"
    img.save(p)
    print(f"WROTE {p.name} {w}x{h}")


def gen_baxter_pilaster():
    """H4-010E: Left light-grey pilaster 'BAXTER GALLERY MOSCOW' (182941/F0012)."""
    w, h = 512, 1024
    img = Image.new("RGB", (w, h), (168, 170, 168))
    draw = ImageDraw.Draw(img)
    font = load_font(42, bold=True)
    t1 = "BAXTER GALLERY"
    t2 = "MOSCOW"
    b1 = draw.textbbox((0, 0), t1, font=font)
    b2 = draw.textbbox((0, 0), t2, font=font)
    draw.text((w - (b1[2] - b1[0]) - 28, 430), t1, fill=(58, 60, 62), font=font)
    draw.text((w - (b2[2] - b2[0]) - 28, 488), t2, fill=(58, 60, 62), font=font)
    p = OUT_DIR / "H4010E_Baxter_Pilaster.png"
    img.save(p)
    print(f"WROTE {p.name} {w}x{h}")


def gen_address_lightbox():
    """H4-010E: Moscow blue address lightbox 'БЕРЕЖКОВСКАЯ НАБЕРЕЖНАЯ | 4'."""
    w, h = 1024, 384
    img = Image.new("RGB", (w, h), (18, 66, 148))
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, w - 10, h - 10], outline=(235, 240, 248), width=8)
    draw.line([(740, 24), (740, h - 24)], fill=(235, 240, 248), width=6)
    f_st = load_font(62, bold=True)
    f_sub = load_font(46, bold=False)
    f_num = load_font(220, bold=True)
    draw.text((48, 86), "БЕРЕЖКОВСКАЯ", fill=(246, 248, 252), font=f_st)
    draw.text((48, 186), "НАБЕРЕЖНАЯ", fill=(240, 244, 250), font=f_sub)
    draw.text((810, 64), "4", fill=(248, 250, 255), font=f_num)
    p = OUT_DIR / "H4010E_Address_Lightbox_4.png"
    img.save(p)
    print(f"WROTE {p.name} {w}x{h}")


def gen_fire_exit_sign():
    """ENV-003G: White sign 'ПОЖАРНЫЙ ВЫЕЗД — ПАРКОВКА ЗАПРЕЩЕНА!' (093639/F0006)."""
    w, h = 512, 384
    img = Image.new("RGB", (w, h), (236, 238, 240))
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, w - 10, h - 10], outline=(196, 34, 34), width=10)
    f1 = load_font(50, bold=True)
    f2 = load_font(44, bold=True)
    lines = [("ПОЖАРНЫЙ", (196, 30, 30), f1, 48),
             ("ВЫЕЗД", (196, 30, 30), f1, 110),
             ("ПАРКОВКА", (28, 30, 34), f2, 198),
             ("ЗАПРЕЩЕНА!", (28, 30, 34), f2, 258)]
    for text, col, fnt, y in lines:
        bb = draw.textbbox((0, 0), text, font=fnt)
        draw.text(((w - (bb[2] - bb[0])) // 2, y), text, fill=col, font=fnt)
    p = OUT_DIR / "ENV003G_Sign_FireExit.png"
    img.save(p)
    print(f"WROTE {p.name} {w}x{h}")


def gen_radisson_portal_sign():
    """ENV-003H: Blue street sign on Radisson stone corner portal (202922/F0005)."""
    w, h = 512, 192
    img = Image.new("RGB", (w, h), (20, 68, 152))
    draw = ImageDraw.Draw(img)
    draw.rectangle([6, 6, w - 6, h - 6], outline=(235, 240, 248), width=5)
    f1 = load_font(38, bold=True)
    f2 = load_font(34, bold=False)
    draw.text((28, 38), "ПЛОЩАДЬ ЕВРОПЫ", fill=(245, 248, 252), font=f1)
    draw.text((28, 102), "БЕРЕЖКОВСКАЯ НАБ., 2", fill=(235, 240, 248), font=f2)
    p = OUT_DIR / "ENV003H_Radisson_PortalSign.png"
    img.save(p)
    print(f"WROTE {p.name} {w}x{h}")


if __name__ == "__main__":
    gen_interier_salon_frieze()
    gen_baxter_panel()
    gen_baxter_pilaster()
    gen_address_lightbox()
    gen_fire_exit_sign()
    gen_radisson_portal_sign()
    print("WAVE4_TEXTURES_OK")
