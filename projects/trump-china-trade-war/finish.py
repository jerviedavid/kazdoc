import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
OUT = ROOT / "output"
SCRIPTS = ROOT.parents[1] / ".github" / "skills" / "kaz-documentary" / "scripts"
BASH = r"C:\Program Files\Git\bin\bash.exe"
FPS = 30
parser = argparse.ArgumentParser()
parser.add_argument("--remix-only", action="store_true")
args = parser.parse_args()
log = (OUT / "render-log.txt").open("a" if args.remix_only else "w", encoding="utf-8")


def run(command, cwd=ROOT):
    log.write("\n> " + subprocess.list2cmdline([str(x) for x in command]) + "\n")
    log.flush()
    result = subprocess.run([str(x) for x in command], cwd=cwd,
                            stdout=log, stderr=subprocess.STDOUT)
    log.write(f"exit code: {result.returncode}\n")
    log.flush()
    if result.returncode:
        raise subprocess.CalledProcessError(result.returncode, command)


try:
    board = WORK / "board.mp4"
    if not board.is_file():
        raise FileNotFoundError(board)
    if not args.remix_only:
        for kind, start in (("shipping", 30.5), ("industry", 43.0)):
            segment = WORK / f"{kind}-composite.mp4"
            run([
                "ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-i", board,
                "-framerate", "12", "-i", WORK / kind / "%03d.png",
                "-filter_complex",
                "[0:v]setpts=PTS-STARTPTS[board];"
                "[1:v]fps=30,scale=1080:1920:flags=lanczos,format=rgba,setpts=PTS-STARTPTS[art];"
                "[board][art]overlay=shortest=1:format=auto,format=yuv420p[v]",
                "-map", "[v]", "-frames:v", str(3*FPS), "-r", str(FPS),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-threads", "4", "-pix_fmt", "yuv420p", segment
            ])
        run([BASH, SCRIPTS / "splice.sh", "board.mp4", "shipping-composite.mp4",
             str(int(30.5*FPS)), str(int(33.5*FPS)), "with-shipping.mp4"], WORK)
        run([BASH, SCRIPTS / "splice.sh", "with-shipping.mp4", "industry-composite.mp4",
             str(43*FPS), str(46*FPS), "with-inserts.mp4"], WORK)
    final = OUT / "trump-china-trade-war-final.mp4"
    mixed = WORK / "mixed.mp4"
    run([BASH, SCRIPTS / "mix_and_mux.sh", WORK / "with-inserts.mp4",
         ROOT / "voiceover" / "vo.mp3", WORK / "sound-bed.wav", mixed], WORK)
    run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", mixed,
        "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy",
        "-af", "acompressor=threshold=0.025:ratio=10:attack=0.1:release=100,"
               "loudnorm=I=-14:TP=-2.0:LRA=11",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final
    ])
    run(["ffmpeg", "-v", "error", "-i", final, "-f", "null", "-"])
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(final)
    ], text=True)
    info = json.loads(probe)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    audio = next(s for s in info["streams"] if s["codec_type"] == "audio")
    if (video["codec_name"], video["width"], video["height"], video["r_frame_rate"],
        int(video["nb_frames"])) != ("h264", 1080, 1920, "30/1", 2550):
        raise ValueError(f"Unexpected video stream: {video}")
    if audio["codec_name"] != "aac" or abs(float(info["format"]["duration"]) - 85.0) >= .15:
        raise ValueError("Unexpected audio codec or final duration")
    checks = [
        ("qc-blackdetect.txt", ["-vf", "blackdetect=d=0.033:pix_th=0.05", "-an"]),
        ("qc-loudness.txt", ["-af", "ebur128=peak=true", "-vn"]),
    ]
    for filename, filters in checks:
        check = subprocess.run(
            ["ffmpeg", "-hide_banner", "-nostats", "-i", str(final), *filters, "-f", "null", "-"],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, check=True
        )
        (OUT / filename).write_text(check.stderr, encoding="utf-8")
    black = (OUT / "qc-blackdetect.txt").read_text(encoding="utf-8")
    if "black_start:" in black:
        raise ValueError("Black frames detected; see qc-blackdetect.txt")
    loudness = (OUT / "qc-loudness.txt").read_text(encoding="utf-8")
    values = re.findall(r"I:\s*(-?\d+(?:\.\d+)?) LUFS", loudness)
    if not values or abs(float(values[-1]) + 14) > .3:
        raise ValueError(f"Integrated loudness is not near -14 LUFS: {values[-1:]}")
    log.write(f"\nVERIFIED: H.264 1080x1920, 30 fps, 2550 frames, AAC, 85 seconds, "
              f"full decode, no detected black frames, {values[-1]} LUFS.\n")
    log.flush()
    print(f"Finished {final}")
finally:
    log.close()
