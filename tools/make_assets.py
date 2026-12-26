#!/usr/bin/env python3
"""Génère les visuels de l'application Atelier des Saisons (icônes, logo, bannière)."""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

NAVY = (6, 15, 28)
TEAL = (10, 38, 52)
GOLD = (242, 184, 75)
GOLD_LIGHT = (255, 212, 120)
WHITE = (243, 247, 255)
MUTED = (160, 185, 210)
SPRING = (95, 211, 141)
SUMMER = (242, 193, 78)
AUTUMN = (224, 122, 63)
WINTER = (127, 184, 230)


def font(size: int, bold: bool = True, family: str = "bahnschrift.ttf") -> ImageFont.FreeTypeFont:
    for name in (family, "segoeuib.ttf" if bold else "segoeui.ttf", "arialbd.ttf" if bold else "arial.ttf"):
        p = Path(r"C:\Windows\Fonts") / name
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:  # noqa: BLE001
                pass
    return ImageFont.load_default()


def vertical_gradient(w: int, h: int, top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    img = Image.new("RGB", (w, h), top)
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(w):
            px[x, y] = c
    return img


def draw_wheel(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, s: float) -> None:
    """Roue des 4 saisons + engrenage doré."""
    # Halo
    for i in range(6, 0, -1):
        rr = r * (1.0 + i * 0.035)
        draw.ellipse([cx - rr * s, cy - rr * s, cx + rr * s, cy + rr * s], outline=(35, 80, 95), width=max(1, int(1.2 * s)))
    # 4 arcs saisonniers
    arc_r = r * s
    width = max(2, int(r * 0.16 * s))
    pad = 6
    for idx, color in enumerate([SPRING, SUMMER, AUTUMN, WINTER]):
        start = idx * 90 - 90 + pad
        end = (idx + 1) * 90 - 90 - pad
        draw.arc([cx - arc_r, cy - arc_r, cx + arc_r, cy + arc_r], start=start, end=end, fill=color, width=width)
        # petits points aux extrémités
        for ang in (start, end):
            a = math.radians(ang)
            px, py = cx + math.cos(a) * arc_r, cy + math.sin(a) * arc_r
            dot = r * 0.035 * s
            draw.ellipse([px - dot, py - dot, px + dot, py + dot], fill=color)
    # Disque intérieur
    inner = r * 0.63 * s
    draw.ellipse([cx - inner, cy - inner, cx + inner, cy + inner], fill=NAVY, outline=GOLD, width=max(2, int(r * 0.045 * s)))
    # Engrenage doré (dents)
    teeth = 8
    tooth_len = r * 0.17 * s
    for i in range(teeth):
        ang = 2 * math.pi * i / teeth + math.pi / 8
        x1 = cx + math.cos(ang) * (inner - r * 0.04 * s)
        y1 = cy + math.sin(ang) * (inner - r * 0.04 * s)
        x2 = cx + math.cos(ang) * (inner + tooth_len)
        y2 = cy + math.sin(ang) * (inner + tooth_len)
        wdt = max(2, int(r * 0.11 * s))
        draw.line([x1, y1, x2, y2], fill=GOLD, width=wdt)
        draw.ellipse([x2 - wdt / 2, y2 - wdt / 2, x2 + wdt / 2, y2 + wdt / 2], fill=GOLD)
    # Étoile / rose des vents au centre
    star_r = r * 0.42 * s
    pts = []
    for i in range(16):
        ang = 2 * math.pi * i / 16 - math.pi / 2
        rr = star_r if i % 4 == 0 else (star_r * 0.62 if i % 2 == 0 else star_r * 0.32)
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    draw.polygon(pts, fill=GOLD_LIGHT)
    # Petit moyeu
    hub = r * 0.12 * s
    draw.ellipse([cx - hub, cy - hub, cx + hub, cy + hub], fill=NAVY, outline=GOLD, width=max(1, int(1.5 * s)))


def make_icon(size: int = 1024) -> Image.Image:
    s = size / 1024
    ss = 2  # supersampling
    W = size * ss
    img = vertical_gradient(W, W, (10, 34, 48), NAVY).convert("RGBA")
    draw = ImageDraw.Draw(img)
    # Légère lueur radiale
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W * 0.12, W * 0.10, W * 0.88, W * 0.86], fill=(30, 90, 105, 95))
    glow = glow.filter(ImageFilter.GaussianBlur(W * 0.12))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img)
    # Cadre arrondi doré discret
    m = W * 0.06
    draw.rounded_rectangle([m, m, W - m, W - m], radius=W * 0.16, outline=(242, 184, 75, 210), width=int(W * 0.014))
    draw_wheel(draw, W / 2, W / 2, size * 0.255, ss)
    return img.resize((size, size), Image.LANCZOS)


def make_logo(icon: Image.Image) -> Image.Image:
    W = 512
    img = icon.resize((W, W), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, W - 1], radius=int(W * 0.22), fill=255)
    out = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out.resize((256, 256), Image.LANCZOS)


def make_hero(icon: Image.Image) -> Image.Image:
    W, H = 318, 250
    ss = 2
    img = vertical_gradient(W * ss, H * ss, (8, 26, 40), NAVY).convert("RGBA")
    draw = ImageDraw.Draw(img)
    random.seed(7)
    for _ in range(80):
        x, y = random.randint(0, W * ss), random.randint(0, H * ss)
        r = random.choice([1, 1, 1, 2])
        c = random.choice([(242, 184, 75, 110), (127, 184, 230, 90), (255, 255, 255, 70)])
        draw.ellipse([x, y, x + r, y + r], fill=c)
    glow = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([W * ss * 0.25, H * ss * 0.00, W * ss * 0.75, H * ss * 0.44], fill=(30, 100, 115, 105))
    glow = glow.filter(ImageFilter.GaussianBlur(36))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img)
    emblem_size = 124 * ss
    emblem = icon.resize((emblem_size, emblem_size), Image.LANCZOS)
    img.alpha_composite(emblem, ((W * ss - emblem_size) // 2, -6 * ss))
    # Textes
    f_title = font(int(28 * ss), True)
    f_sub = font(int(10 * ss), True, "segoeuib.ttf")
    f_tag = font(int(9 * ss), False, "segoeui.ttf")

    def centered(text: str, y: float, fnt, fill):
        box = draw.textbbox((0, 0), text, font=fnt)
        tw = box[2] - box[0]
        draw.text(((W * ss - tw) / 2, y), text, font=fnt, fill=fill)

    centered("ATELIER", H * ss * 0.505, f_title, GOLD)
    centered("DES SAISONS", H * ss * 0.630, f_title, WHITE)
    centered("VANILLA+  •  CREATE  •  SAISONS", H * ss * 0.795, f_sub, (127, 211, 200))
    centered("Fabrique. Cultive. Explore. Survole.", H * ss * 0.875, f_tag, MUTED)
    return img.resize((W, H), Image.LANCZOS).convert("RGB")


def draw_rounded_icon(base: Image.Image, size: int) -> Image.Image:
    ss = 4
    W = size * ss
    img = base.resize((W, W), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, W - 1], radius=int(W * 0.45), fill=255)
    out = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out.resize((size, size), Image.LANCZOS)


def main() -> None:
    with Image.open(ASSETS / "atelier-emblem.png") as source:
        emblem = source.convert("RGBA")
    emblem.resize((400, 400), Image.LANCZOS).save(ASSETS / "icon.png")
    icon = emblem.resize((256, 256), Image.LANCZOS)
    icon.save(ASSETS / "icon_256.png")
    icon.save(ASSETS / "logo_rounded.png")
    make_hero(emblem).save(ASSETS / "hero.png")
    emblem.save(ASSETS / "icon.ico", format="ICO",
                sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    web_assets = ASSETS.parent / "docs" / "assets"
    icon.save(web_assets / "logo_rounded.png")
    icon.save(web_assets / "favicon.png")
    print("Assets générés dans", ASSETS)


if __name__ == "__main__":
    main()
