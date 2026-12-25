import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import vintage_engine as vintage

W, H, FPS = 540, 960, 12
vintage.W, vintage.H = W, H
yy, xx = np.ogrid[:H, :W]
vintage.VIG = (1 - .5*np.clip(((xx-W/2)/(W*.65))**2 +
                              ((yy-H/2)/(H*.65))**2, 0, 1))[..., None].astype(np.float32)
FONT = r"C:\Windows\Fonts\courbd.ttf"
SERIF = r"C:\Windows\Fonts\georgiab.ttf"
PAPER = (226, 208, 172)
INK = (52, 38, 26)
RED = (178, 40, 32)


def heading(d, title, subtitle):
    d.text((40, 145), title, font=ImageFont.truetype(SERIF, 36), fill=INK)
    d.text((40, 205), subtitle, font=ImageFont.truetype(FONT, 18), fill=INK)
    d.line((40, 245, 500, 245), fill=INK, width=2)


def make_frame(kind, t):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 36):
        d.line((0, y, W, y), fill=(214, 195, 158), width=1)
    if kind == "shipping":
        heading(d, "TRADE ROUTES", "ILLUSTRATIVE MAP  /  NOT TO SCALE")
        # Abstract locator silhouettes, intentionally schematic.
        vintage.wpoly(d, [(42, 390), (68, 340), (145, 330), (170, 375),
                          (140, 430), (103, 440), (79, 405)], t, 10, (165, 141, 107), INK, 3)
        vintage.wpoly(d, [(355, 345), (408, 320), (495, 350), (505, 395),
                          (458, 430), (405, 412), (382, 440), (345, 405)], t, 11,
                       (165, 141, 107), INK, 3)
        d.text((65, 465), "UNITED STATES", font=ImageFont.truetype(FONT, 18), fill=INK)
        d.text((375, 465), "CHINA", font=ImageFont.truetype(FONT, 18), fill=INK)
        for i in range(10):
            x = 155 + i * 23
            d.line((x, 382 - 35*math.sin(i*math.pi/10),
                    x + 12, 382 - 35*math.sin((i+0.5)*math.pi/10)), fill=RED, width=4)
        x = 160 + min(1, t / 2.8) * 230
        y = 380 - 35*math.sin((x-155)/230*math.pi)
        vintage.wpoly(d, [(x-30, y+6), (x+30, y+6), (x+20, y+20), (x-20, y+20)],
                       t, 20, INK, INK, 2)
        for i in range(3):
            d.rectangle((x-22+i*15, y-14, x-10+i*15, y+5), fill=(138, 108, 76), outline=INK)
        d.text((78, 650), "CONTAINERS  /  SHIPPING", font=ImageFont.truetype(FONT, 21), fill=INK)
    else:
        heading(d, "CONNECTED", "AGRICULTURE  /  INDUSTRY  /  TRADE")
        d.line((75, 710, 465, 710), fill=INK, width=4)
        # Stylized grain grows and a factory conveyor moves.
        for i in range(6):
            x = 85 + i*30
            vintage.wline(d, [(x, 710), (x, 520)], t, 30+i, INK, 3)
            for j in range(4):
                oy = 555 + j*30
                d.ellipse((x-15, oy-9, x, oy+4), fill=(151, 123, 86), outline=INK)
                d.ellipse((x, oy-20, x+15, oy-7), fill=(151, 123, 86), outline=INK)
        d.rectangle((300, 490, 475, 710), fill=(164, 139, 107), outline=INK, width=4)
        d.polygon([(300, 490), (340, 455), (340, 490), (385, 455),
                   (385, 490), (430, 455), (430, 490)], fill=INK)
        for x in (330, 380, 430):
            d.rectangle((x, 535, x+23, 570), fill=PAPER, outline=INK, width=2)
        for i in range(3):
            x = 270 + ((i*90 + t*85) % 220)
            d.rectangle((x, 755, x+50, 795), fill=(150, 124, 92), outline=INK, width=3)
        d.line((270, 805, 515, 805), fill=RED, width=4)
        d.text((60, 350), "ONE SUPPLY CHAIN", font=ImageFont.truetype(SERIF, 32), fill=INK)
    return im


for kind in ("shipping", "industry"):
    directory = ROOT / "work" / kind
    directory.mkdir(parents=True, exist_ok=True)
    frames = 36
    for i in range(frames):
        t = i / FPS
        scene = make_frame(kind, t)
        filmed = vintage.film(scene, t, i)
        # Transparent iris reveals the moving board underneath, not black.
        edge = min(1.0, i / 7, (frames - 1 - i) / 7)
        edge = edge*edge*(3-2*edge)
        radius = math.hypot(W/2, H/2) * edge
        alpha = np.where((xx-W/2)**2 + (yy-H/2)**2 <= radius**2, 255, 0).astype(np.uint8)
        out = Image.fromarray(filmed, "RGB").convert("RGBA")
        out.putalpha(Image.fromarray(alpha))
        out.save(directory / f"{i:03}.png")
    print(f"Rendered {kind}: {frames} vintage frames.")
