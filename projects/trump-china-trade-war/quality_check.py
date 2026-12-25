import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
VIDEO = ROOT / "output" / "trump-china-trade-war-final.mp4"
times = [2, 10.5, 23, 30.4, 30.6, 31.8, 33.4, 33.6,
         37, 42.9, 43.2, 44.5, 45.9, 46.1, 53.5, 67, 76.5, 84.5]
tiles = []
for t in times:
    path = ROOT / "work" / f"qc-{t}.jpg"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(VIDEO),
        "-frames:v", "1", "-vf", "scale=270:480", str(path)
    ], check=True)
    tiles.append(Image.open(path).convert("RGB"))
sheet = Image.new("RGB", (270*6, 510*3), (12, 16, 18))
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype(r"C:\Windows\Fonts\courbd.ttf", 20)
for i, tile in enumerate(tiles):
    x, y = (i % 6)*270, (i // 6)*510
    sheet.paste(tile, (x, y))
    draw.text((x+8, y+484), f"{times[i]:.1f}s", font=font, fill=(235, 230, 215))
sheet.save(ROOT / "output" / "final-contact-sheet.jpg", quality=90)
print("Extracted 18 final-video quality-control frames.")
