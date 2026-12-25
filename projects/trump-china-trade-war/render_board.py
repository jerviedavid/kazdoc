import argparse
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
FONT = r"C:\Windows\Fonts\courbd.ttf"
SERIF = r"C:\Windows\Fonts\georgiab.ttf"


def date_image(name, text):
    directory = WORK / name
    directory.mkdir(exist_ok=True)
    for i in range(len(text) + 1):
        im = Image.new("RGBA", (780, 80))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 779, 79), fill=(18, 19, 20, 230))
        d.line((0, 76, 779, 76), fill=(192, 46, 40, 255), width=4)
        d.text((24, 15), text[:i], font=ImageFont.truetype(FONT, 37), fill=(239, 230, 211))
        im.save(directory / f"{i:03}.png")


date_image("date-2017", "AUGUST 2017  /  INVESTIGATION")
date_image("date-2018", "06 JULY 2018  /  TARIFFS")
date_image("date-2020", "15 JAN 2020  /  PHASE ONE")
for name in ("circle", "string"):
    directory = WORK / name
    directory.mkdir(exist_ok=True)
    for i in range(16):
        im = Image.new("RGBA", (800, 160))
        d = ImageDraw.Draw(im)
        if i and name == "circle":
            d.arc((10, 15, 790, 145), -90, -90 + 360*i/15, fill=(205, 48, 41, 245), width=8)
        elif i:
            d.line((25, 115, 25 + 750*i/15, 115 - 65*i/15), fill=(205, 48, 41, 245), width=7)
            d.ellipse((14, 104, 36, 126), fill=(205, 48, 41, 245))
            if i == 15:
                d.ellipse((764, 39, 786, 61), fill=(205, 48, 41, 245))
        im.save(directory / f"{i:03}.png")
stamp = Image.new("RGBA", (360, 190))
d = ImageDraw.Draw(stamp)
d.rounded_rectangle((8, 8, 350, 178), radius=15, outline=(203, 47, 42, 245), width=9)
d.text((42, 14), "25%", font=ImageFont.truetype(SERIF, 115), fill=(203, 47, 42, 245))
stamp.save(WORK / "stamp.png")
title = Image.new("RGBA", (1080, 1920))
d = ImageDraw.Draw(title)
d.rectangle((50, 725, 1030, 1180), fill=(12, 17, 20, 220))
for text, y, size in (("THE TRADE WAR", 765, 88), ("TRUMP VS. CHINA", 885, 70)):
    f = ImageFont.truetype(SERIF, size)
    d.text(((1080-d.textlength(text, font=f))/2, y), text, font=f, fill=(239, 231, 211))
f = ImageFont.truetype(FONT, 29)
s = "A BATTLE FOR ECONOMIC POWER"
d.text(((1080-d.textlength(s, font=f))/2, 1035), s, font=f, fill=(210, 63, 54))
title.save(WORK / "end-title.png")

parser = argparse.ArgumentParser()
parser.add_argument("--preview", action="store_true")
args = parser.parse_args()

positions = [(0, 0), (1, 0), (2, 0), (2, 1),
             (1, 1), (0, 1), (0, 2), (1, 2)]
starts = [9, 19, 30, 41, 52, 64, 75]


def progress(start, length):
    return f"(0.5-0.5*cos(PI*clip((on/30-{start})/{length},0,1)))"


def position(axis):
    extent = (1080, 1920)[axis]
    terms = ["0"]
    for i, t in enumerate(starts):
        delta = (positions[i+1][axis] - positions[i][axis])*extent
        if delta:
            terms.append(f"({delta})*{progress(t-0.65, 1.1)}")
    return "(" + "+".join(terms) + f")*(1-{progress(81.3, 3.2)})"


pullback = progress(81.3, 3.2)
scene_starts = [0, *starts]
scene_ends = [*starts, 81.3]
pushes = []
for start, end in zip(scene_starts, scene_ends):
    fade_out = progress(end - 0.65, 1.1) if end < 81.3 else pullback
    pushes.append(f"{progress(start + 0.45, max(1, end-start-1.6))}*(1-{fade_out})")
z = f"3+0.14*({'+'.join(pushes)})-2*{pullback}"
x = f"{position(0)}+(1080-iw/zoom)/2"
y = f"{position(1)}+(1920-ih/zoom)/2"
base = (f"[0:v]loop=loop=-1:size=1:start=0,"
        f"zoompan=z='{z}':x='{x}':y='{y}':"
        "d=1:s=1080x1920:fps=30,format=yuv420p[base]")
filters = [base]
specs = [
    ("date-2017", 9.16, 12.5, 150, 100, 24),
    ("date-2018", 19.14, 21.8, 150, 100, 24),
    ("date-2020", 52.1, 54.5, 150, 100, 24),
    ("stamp.png", 22.64, 27.5, 630, 1140, 0),
    ("circle", 24.48, 28.0, 85, 1510, 30),
    ("string", 34.0, 39.0, 120, 1440, 30),
    ("circle", 58.8, 62.7, 120, 965, 30),
    ("end-title.png", 82.4, 85.0, 0, 0, 0),
]
inputs = []
last = "base"
for i, (name, start, end, x, y, sequence_rate) in enumerate(specs, 1):
    if sequence_rate:
        inputs += ["-framerate", str(sequence_rate), "-i", str(WORK / name / "%03d.png")]
        source = f"format=rgba,tpad=stop_mode=clone:stop_duration=85,setpts=PTS-STARTPTS+{start}/TB"
    else:
        inputs += ["-loop", "1", "-framerate", "30", "-i", str(WORK / name)]
        source = "format=rgba"
    fade_in = 0.05 if name == "stamp.png" else 0.15
    filters.append(f"[{i}:v]{source},fade=t=in:st={start}:d={fade_in}:alpha=1,"
                   f"fade=t=out:st={end-0.2}:d=0.2:alpha=1[o{i}]")
    ypos = f"if(lt(t,{start + 0.18}),{y}-({start + 0.18}-t)*800,{y})" if name == "stamp.png" else str(y)
    filters.append(f"[{last}][o{i}]overlay=x={x}:y='{ypos}':enable='between(t,{start},{end})':"
                   f"eof_action=pass[v{i}]")
    last = f"v{i}"

target = WORK / ("board-preview.mp4" if args.preview else "board.mp4")
duration = "12" if args.preview else "85"
subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error", "-filter_complex_threads", "2",
    "-i", str(ROOT / "assets" / "evidence-board.png"), *inputs,
    "-filter_complex", ";".join(filters), "-map", f"[{last}]", "-t", duration,
    "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
    "-threads", "4", "-pix_fmt", "yuv420p", str(target)
], check=True)
print(f"Rendered {target}")
