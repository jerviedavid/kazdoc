import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
scenes = json.loads((ROOT / "narration.json").read_text(encoding="utf-8"))
parts = []
timing = []
start = 0.0
for i, scene in enumerate(scenes):
    raw = ROOT / "work" / f"voice-{i}.wav"
    part = ROOT / "work" / f"voice-fit-{i}.wav"
    quote = lambda s: "'" + str(s).replace("'", "''") + "'"
    command = (
        "$ErrorActionPreference='Stop'; $v=New-Object -ComObject SAPI.SpVoice; "
        "$v.Rate=1; $v.Voice=@($v.GetVoices() | Where-Object "
        "{ $_.GetDescription() -like '*David*' })[0]; "
        "if ($null -eq $v.Voice) { throw 'Microsoft David voice is not available.' }; "
        "$s=New-Object -ComObject SAPI.SpFileStream; "
        f"$s.Open({quote(raw)},3,$false); $v.AudioOutputStream=$s; "
        f"[void]$v.Speak({quote(scene['text'])}); $s.Close()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", command], check=True)
    raw_duration = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(raw)
    ], text=True).strip())
    duration = float(scene["duration"])
    tempo = max(1.0, raw_duration / (duration - 0.35))
    if tempo > 1.5:
        raise ValueError(f"Scene {i + 1} needs excessive acceleration: {tempo}")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
        "-af", (f"atempo={tempo:.5f},aresample=48000,adelay=150:all=1,"
                f"asetpts=N/SR/TB,apad,atrim=end_sample={round(duration*48000)},"
                "asetpts=N/SR/TB"),
        "-ar", "48000", "-ac", "1", str(part)
    ], check=True)
    parts.append(part)
    timing.append({"scene": i + 1, "name": scene["scene"], "start": start,
                   "end": start + duration, "source_seconds": raw_duration, "tempo": tempo})
    start += duration

inputs = [arg for path in parts for arg in ("-i", str(path))]
filters = "".join(f"[{i}:a]" for i in range(len(parts)))
subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error", *inputs,
    "-filter_complex", f"{filters}concat=n={len(parts)}:v=0:a=1[a]",
    "-map", "[a]", "-c:a", "libmp3lame", "-b:a", "192k",
    str(ROOT / "voiceover" / "vo.mp3")
], check=True)
(ROOT / "voiceover" / "scenes.json").write_text(json.dumps(timing, indent=2), encoding="utf-8")
print(f"Generated narration: {start:g} seconds.")
