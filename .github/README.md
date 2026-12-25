# Kaz Documentary

Turns a voiceover and a folder of images into a narrated documentary video in the Kaz evidence-board style. It uses one continuous camera over a map or board, pinned archival photos, red circles and strings, typed name tags, stamps, year and thesis cards, and a glitch end title. For key moments it can cut in vintage silent-film 2D animation.

**To use it,** ask: "Make a Kaz documentary from this voiceover and these images", optionally adding "make the [moment] part a vintage 2D animation".

**What you provide:** a voiceover (MP3 or WAV) or a script, plus photos of the people and events. You supply photos of real people yourself.

**What it makes:** maps, notes, labels, stamps, 2D scenes, intertitles, music and sound effects, delivered as a 1080p MP4.

## Windows setup

The workspace skill is in `skills/kaz-documentary/` relative to this directory. The scripts are Sarajevo examples, not a generic one-command renderer: copy them to a video project and customize their paths, text, timing, layout, and shots for the supplied material. The example image paths are not included.

From the workspace root in PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .github\requirements.txt
ffmpeg -version
```

FFmpeg and ffprobe must be on PATH, with H.264 (`libx264`) and AAC encoders. Use Git Bash to run the included `.sh` scripts, for example `& 'C:\Program Files\Git\bin\bash.exe' .github\skills\kaz-documentary\scripts\mix_and_mux.sh video.mp4 voice.wav bed.wav output.mp4` from PowerShell. The renderers use Windows Courier New Bold and Georgia Bold by default; set `KAZ_MONO_FONT` and `KAZ_SERIF_FONT` to font file paths to use FreeMono Bold and Caladea Bold instead. On other platforms their original Linux font paths remain the defaults.

Faster-whisper and its model are optional. If unavailable, use the timing fallback described in the skill, and label the resulting timing as estimated.

Provide a voiceover or script and your own photos, plus any desired aspect ratio, resolution, and vintage-animation moments. The defaults are 16:9 and 1080p.
