from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
random.seed(301)
W, H = 1080, 1920
positions = [(0, 0), (1, 0), (2, 0), (2, 1),
             (1, 1), (0, 1), (0, 2), (1, 2)]
paper = (231, 220, 196)
ink = (39, 38, 34)
red = (192, 46, 40)
ivory = (237, 228, 209)
muted = (162, 166, 157)
mono = r"C:\Windows\Fonts\courbd.ttf"
serif = r"C:\Windows\Fonts\georgiab.ttf"


def font(size, strong=False):
    return ImageFont.truetype(serif if strong else mono, size)


def fit(draw, text, size, max_width, strong=False):
    while size > 16:
        f = font(size, strong)
        if draw.textbbox((0, 0), text, font=f)[2] <= max_width:
            return f
        size -= 2
    raise ValueError(f"Text does not fit: {text}")


def label(draw, xy, text, size=34, color=ivory, strong=False, max_width=840):
    draw.text(xy, text, font=fit(draw, text, size, max_width, strong), fill=color)


def panel_background(board, x, y, index):
    d = ImageDraw.Draw(board)
    colors = [(22, 32, 38), (31, 35, 36), (30, 34, 36), (22, 34, 41),
              (31, 32, 31), (24, 35, 38), (30, 32, 34), (23, 33, 38)]
    d.rectangle((x, y, x + W - 1, y + H - 1), fill=colors[index])
    for xx in range(x, x + W, 90):
        d.line((xx, y, xx, y + H), fill=(37, 46, 48), width=1)
    for yy in range(y, y + H, 90):
        d.line((x, yy, x + W, yy), fill=(37, 46, 48), width=1)
    for _ in range(1200):
        xx, yy = x + random.randrange(W), y + random.randrange(H)
        d.point((xx, yy), fill=(55, 59, 57))


def pasted_card(board, image, x, y, w, h, angle=0):
    image = ImageOps.fit(image.convert("RGB"), (w - 48, h - 48), Image.Resampling.LANCZOS)
    card = Image.new("RGBA", (w, h), paper + (255,))
    card.paste(image, (24, 24))
    d = ImageDraw.Draw(card)
    d.rectangle((6, 6, w - 7, h - 7), outline=(169, 158, 136), width=3)
    card = card.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    alpha = card.getchannel("A")
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sh.putalpha(alpha.filter(ImageFilter.GaussianBlur(14)).point(lambda p: p // 2))
    board.paste(sh, (x + 14, y + 20), sh)
    board.paste(card, (x, y), card)
    return card.size


def sheet(title, sub, rows):
    im = Image.new("RGB", (850, 820), paper)
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, 830, 800), outline=(176, 163, 138), width=3)
    label(d, (60, 55), "DOCUMENT  /  RECONSTRUCTION", 24, (100, 91, 77), max_width=730)
    label(d, (60, 118), title, 53, ink, True, 730)
    label(d, (60, 200), sub, 30, (102, 91, 78), max_width=730)
    d.line((60, 266, 790, 266), fill=(155, 143, 120), width=3)
    for n, line in enumerate(rows):
        yy = 305 + n * 82
        label(d, (65, yy), line, 30, ink, max_width=720)
        d.line((60, yy + 58, 790, yy + 58), fill=(190, 179, 157), width=2)
    return im


def header(board, x, y, number, kicker, lines):
    d = ImageDraw.Draw(board)
    label(d, (x + 90, y + 180), f"CASE FILE   /   {number:02}", 28, muted)
    label(d, (x + 90, y + 238), kicker, 30, red)
    for i, line in enumerate(lines):
        label(d, (x + 90, y + 300 + 108*i), line, 88, ivory, True, 900)
    d.line((x + 90, y + 530, x + 710, y + 530), fill=red, width=6)


board = Image.new("RGB", (3 * W, 3 * H))
for i, (col, row) in enumerate(positions):
    panel_background(board, col * W, row * H, i)
panel_background(board, 2*W, 2*H, 7)

draw = ImageDraw.Draw(board)
label(draw, (2*W + 130, 2*H + 760), "TRADE", 75, ivory, True)
label(draw, (2*W + 130, 2*H + 870), "TECHNOLOGY", 65, ivory, True)
label(draw, (2*W + 130, 2*H + 980), "POWER", 75, ivory, True)
draw.line((2*W + 130, 2*H + 1120, 2*W + 780, 2*H + 1120), fill=red, width=6)
for a, b in zip(positions, positions[1:]):
    x1, y1 = a[0]*W + 940, a[1]*H + 1580
    x2, y2 = b[0]*W + 120, b[1]*H + 1580
    draw.line((x1, y1, x2, y2), fill=red, width=5)

panels = [
    ("A GLOBAL CONFRONTATION", ["THE TRADE WAR", "TRUMP VS CHINA"]),
    ("2017 / 2018", ["THE", "INVESTIGATION"]),
    ("06 JULY 2018", ["THE FIRST", "TARIFFS"]),
    ("2018 / ESCALATION", ["A CONFLICT", "EXPANDS"]),
    ("THE HUMAN IMPACT", ["THE PRICE", "OF TRADE"]),
    ("15 JANUARY 2020", ["THE PHASE ONE", "AGREEMENT"]),
    ("THE AFTERMATH", ["A DEAL, NOT", "AN END"]),
    ("THE FINAL REVEAL", ["THE GLOBAL", "RIVALRY"]),
]
for i, ((col, row), (kicker, lines)) in enumerate(zip(positions, panels)):
    x, y = col * W, row * H
    header(board, x, y, i + 1, kicker, lines)
    if i == 0:
        im = Image.open(ASSETS / "01_trump_xi_standoff.png")
        pasted_card(board, im, x + 180, y + 600, 720, 880, 2)
        note = "ILLUSTRATION / NOT AN ARCHIVAL PHOTO"
        footer = "MONEY   /   TECHNOLOGY   /   TARIFFS"
    elif i == 1:
        im = sheet("SECTION 301", "U.S. INVESTIGATION", [
            "AUG 2017  /  INVESTIGATION", "TECHNOLOGY TRANSFER",
            "INTELLECTUAL PROPERTY", "MAR 2018  /  USTR REPORT",
            "TARIFF ACTION FOLLOWS"])
        pasted_card(board, im, x + 110, y + 630, 850, 850, -2)
        note = "GRAPHIC RECONSTRUCTION"
        footer = "WASHINGTON  /  BEIJING"
    elif i == 2:
        im = Image.open(ASSETS / "03_tariff_evidence_board.png")
        pasted_card(board, im, x + 180, y + 600, 720, 850, -2)
        note = "ILLUSTRATION / NOT AN ARCHIVAL PHOTO"
        footer = "$34 BILLION  /  CHINESE IMPORTS"
    elif i == 3:
        im = Image.open(ASSETS / "02_global_shipping_routes.png")
        pasted_card(board, im, x + 180, y + 600, 720, 850, 2)
        note = "ILLUSTRATION / NOT AN ARCHIVAL PHOTO"
        footer = "U.S. EXPORTS  /  RETALIATION"
    elif i == 4:
        im = Image.open(ASSETS / "04_supply_chain_impact.png")
        pasted_card(board, im, x + 180, y + 600, 720, 850, -2)
        note = "ILLUSTRATION / NOT AN ARCHIVAL PHOTO"
        footer = "FARMS  /  FACTORIES  /  IMPORTERS"
    elif i == 5:
        im = sheet("PHASE ONE", "SIGNED  /  15 JANUARY 2020", [
            "UNITED STATES  +  CHINA",
            "$200 BILLION  /  ADDITIONAL",
            "GOODS  +  SERVICES",
            "TWO YEARS  /  2020 - 2021",
            "BASELINE  /  2017"])
        pasted_card(board, im, x + 110, y + 630, 850, 850, 2)
        note = "GRAPHIC RECONSTRUCTION"
        footer = "PURCHASE COMMITMENT / NOT ACTUAL SALES"
    elif i == 6:
        im = sheet("UNRESOLVED", "THE CONFLICT CONTINUES", [
            "MOST TARIFFS REMAIN",
            "TECHNOLOGY",
            "INTELLECTUAL PROPERTY",
            "ECONOMIC POWER",
            "THE RIVALRY CONTINUES"])
        pasted_card(board, im, x + 110, y + 630, 850, 850, -2)
        note = "GRAPHIC RECONSTRUCTION"
        footer = "THE AGREEMENT DID NOT END THE DISPUTE"
    else:
        im = sheet("THE TRADE WAR", "TRUMP VS. CHINA", [
            "A GLOBAL ECONOMY",
            "CONNECTED SUPPLY CHAINS",
            "TARIFFS  /  TECHNOLOGY",
            "POWER  /  CONSEQUENCES",
            "THE RIVALRY CONTINUES"])
        pasted_card(board, im, x + 110, y + 630, 850, 850, 2)
        note = "GRAPHIC RECONSTRUCTION"
        footer = "A BATTLE FOR ECONOMIC POWER"
    d = ImageDraw.Draw(board)
    label(d, (x + 110, y + 1510), note, 21, muted)
    label(d, (x + 110, y + 1580), footer, 28, ivory)
    d.ellipse((x + 515, y + 578, x + 545, y + 608), fill=red, outline=(249, 196, 171), width=2)

board.save(ASSETS / "evidence-board.png", optimize=True)
tiles = []
for col, row in positions:
    tile = board.crop((col*W, row*H, (col+1)*W, (row+1)*H))
    tiles.append(tile.resize((270, 480), Image.Resampling.LANCZOS))
contact = Image.new("RGB", (1080, 960), (0, 0, 0))
for i, tile in enumerate(tiles):
    contact.paste(tile, ((i % 4)*270, (i // 4)*480))
contact.save(ROOT / "output" / "contact-sheet.jpg", quality=90)
print("Built 8-panel portrait evidence board.")
