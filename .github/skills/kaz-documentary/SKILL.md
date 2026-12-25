---
name: kaz-documentary
description: This skill should be used when the user asks to "make a Kaz documentary", "make a documentary video", "make an evidence-board video", "animate this history script", "turn my voiceover into a documentary", "add a vintage 2D animation part", "make a silent-film style section", or wants a narrated explainer with archival photos, maps, red annotations, typed labels and one continuous camera rendered to MP4.
---

# Kaz Documentary

Build narrated documentary videos in code, in the Kaz evidence-board style. Optionally cut in vintage 2D silent-film sections for key moments. Render to MP4 with the voiceover, music bed and SFX.

Bundled scripts are in `.github/skills/kaz-documentary/scripts/` relative to the workspace root. In this workspace, replace `python3` in the examples with the workspace's `.venv\\Scripts\\python.exe` on Windows and use Git Bash for the `.sh` scripts; see `.github/README.md` for setup.

| Script | Role |
|---|---|
| `board_engine.py` | Evidence-board renderer: one world surface, a camera with keyframes, pinned cards, tags, strings, circles, stamps, year card, thesis card, end title, grain and vignette. |
| `vintage_engine.py` | Vintage 2D silent-film renderer: sepia street map, side-view street scene, intertitle card, boiling lines, grain, scratches, flicker, gate weave and iris wipes. |
| `align_timing.py` | Estimates sentence start times from the script and silence detection, for when Whisper is unavailable. |
| `sound_bed.py` | Synthesizes a drone, pulse and SFX from a cue JSON. No downloads. |
| `splice.sh` | Replaces a frame range of the board video with a vintage insert. |
| `mix_and_mux.sh` | Ducks the bed under the voice, normalizes to -14 LUFS and outputs a shareable MP4. |

Both engines are worked examples from a real project. For each new video, copy them into a project folder and edit the data blocks: asset paths, card layout, camera keys, tags, lines, ellipses, overlay times and scene drawings. Keep rendering machinery intact unless a concrete project requirement requires changes.

Read `references/style-guide.md` before planning shots. Read `references/engine-guide.md` before editing an engine.

## Workflow

1. **Intake.** Collect voiceover/script, images, aspect ratio (16:9 default), resolution (1080p default), and optional vintage 2D moments. Use defaults when unstated.
2. **Assets rule.** Photos of real people and real archival photos must come from the user. Never download photos of real people from the web. Suggest public-domain sources. Generate maps, notes, stamps, labels, intertitles and 2D drawings yourself. Never recreate a real outlet's logo or masthead.
3. **Voice and timing — narration is the master clock.** Generate or use the narration at its natural/default speaking rate. Measure the actual rendered audio. Do not time-stretch, speed up, slow down, truncate, or fit speech into scene durations or a target runtime. Do not use FFmpeg `atempo`, `asetrate`, playback-rate changes, or speech `atrim` to solve a runtime mismatch. Preserve meaningful sentence pauses. Scene durations are estimates only. If the voiceover is longer than planned, extend the video and retime visuals. If a shorter runtime is required, edit the script first, regenerate at natural rate, and never accelerate speech.
4. **Alignment.** Prefer faster-whisper word timestamps on the final assembled voiceover. Otherwise use actual source clip durations plus known concatenation offsets; use `align_timing.py` only as an estimate and verify. Never allocate scene timing by character count or fixed duration. Record scene and word times in one shared timing manifest.
5. **Shot list.** One beat per sentence. For each beat provide actual time range from narration, recipe, assets, trigger word and camera move. Mark vintage-2D beats.
6. **Build board.** Copy `board_engine.py` and edit data blocks. Render stills at representative word/scene timestamps, make a contact sheet, inspect layout, colours, glyphs and camera targets.
7. **Vintage inserts.** Set insert ranges from the actual narration timestamps. Keep film treatment, twos, iris wipes and red-only accent. Verify action order against spoken words.
8. **Render.** Render the full visual timeline through the measured voiceover duration plus any planned outro hold. Split into chunks if useful. No fixed-duration truncation.
9. **Sound.** Generate a cue JSON spanning the actual video duration. Add whooshes, typing, stamp impacts and film/engine ranges at actual aligned events. Keep all SFX/music below narration. Mix without changing narration speed or duration.
10. **QC and deliver.** Check every spoken line, timing alignment, insert boundaries, no clipped text, no black frames, full decode, balanced audio and correct stream metadata. Final video must be at least as long as the narration. Log measured audio/video duration, frame count, TTS rate and confirm narration time-stretch factor is exactly 1.0.

## Rules

- Keep one continuous camera with no hard cuts, except planned world changes (iris wipes into/out of vintage inserts, glitch into end title).
- Use red only for meaning: circles, strings, stamps, key labels and end title.
- Keep violence non-graphic.
- Keep the file small: shareable encodes at CRF 24. Grain inflates bitrate.

## Absolute timing rule

**Never sacrifice natural narration to satisfy a visual runtime target. Audio is authoritative; visuals must adapt. A 100-second documentary with natural narration is preferable to an 85-second documentary with rushed narration.**
