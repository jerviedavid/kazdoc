# Kaz Documentary — Production Prompt (Natural Narration First)

## Critical production priority
**Narration is the master clock. The video must adapt to the authentic generated voiceover duration. Never accelerate, time-stretch, truncate, or squeeze speech to satisfy a target runtime.**

This project's previous edit was incorrectly forced into 85 seconds. The voiceover was approximately 100 seconds at the intended delivery, and some scenes were accelerated by up to 44%. This is a production defect. Do not repeat it.

### Non-negotiable audio rules
1. Generate the complete voiceover at the TTS engine's natural/default speaking rate. Do not increase the rate to meet a scene duration.
2. Do not use FFmpeg `atempo`, `asetrate`, playback-rate changes, or equivalent time compression on narration. Do not cut off words with `atrim`, `-t`, or fixed-length padding/trimming.
3. Do not fit a scene's speech into a predefined number of seconds. Scene durations in planning documents are estimates only, never constraints.
4. Preserve the TTS's natural sentence gaps and pauses. Small silence cleanup is allowed only if it does not change perceived delivery or remove meaningful dramatic pauses.
5. If the narration is longer than the initial estimate, extend the visual timeline. Do not speed up the voice.
6. If a shorter runtime is genuinely required, edit/rewrite the narration and regenerate it at normal rate. Never solve runtime mismatch by speeding up the voice.
7. Keep the original unprocessed voice masters. Any audio processing must be reversible and documented.

## Project
- Subject: THE TRADE WAR — TRUMP VS. CHINA
- Aspect ratio: 9:16 portrait
- Resolution: 1080 × 1920
- Frame rate: 30 fps
- Visual identity: Kaz evidence-board documentary
- Narration: serious, deliberate, natural documentary cadence
- Approximate duration: expected around 95–110 seconds, but actual measured voiceover duration is authoritative
- Output: H.264 MP4, AAC audio, CRF 24 delivery
- Supplied images: AI-generated editorial illustrations only; never describe or label them as historical photographs.

## Files to use
- `narration.txt`: authoritative eight-scene voiceover script
- `narration.json`: scene names and full text; do not use its old duration field as a speech-fit target
- `assets/01_trump_xi_standoff.png`
- `assets/02_global_shipping_routes.png`
- `assets/03_tariff_evidence_board.png`
- `assets/04_supply_chain_impact.png`

## Required workflow

### 1. Audit before editing
Inspect:
- `generate_voice.py`
- `narration.json`
- `align_words.py`
- `render_board.py`
- `build_inserts.py`
- `cues.json`
- `finish.py`
- the relevant Kaz Documentary skill and engine guides.

Identify all hard-coded 85-second assumptions and all audio tempo/trim operations.

### 2. Generate natural voiceover
Generate each scene at default TTS rate, keeping the chosen voice consistent. Save raw scene WAV files and concatenate them with only a short intentional inter-scene pause (for example 250–400 ms) where the script has a scene transition. Do not time-fit individual clips.

Record each scene's actual start, end, raw duration, and pause in `voiceover/scenes.json`. The scene end must be derived from the actual WAV duration plus the transition pause. Concatenate losslessly or encode once to MP3 after the master WAV is assembled.

After assembly, measure the total voiceover duration using ffprobe. This duration becomes `MASTER_DURATION`.

### 3. Align spoken words to scenes
Use faster-whisper on the final assembled voiceover, not on guessed durations. Derive scene boundaries from the known concatenation offsets and verify word timestamps are monotonic and inside the measured audio duration. Where an aligner is unavailable, use actual clip durations and the known scene offsets; never distribute timings by character count or force equal scene lengths.

### 4. Retiming visuals
Build an eight-scene visual timeline using actual scene starts/ends. Keep holds and slow camera drifts long enough for the narration to breathe. Animate annotations on the corresponding spoken words, not on old hard-coded timestamps.

Retiming must include:
- Board camera keyframes and scene transitions
- Year/date cards, tags, circles, lines, stamps, and end title
- Vintage insert start/end positions and splice frame indices
- Sound-bed cues and SFX
- Board render duration and frame count
- Final mux and quality-control assertions

For visual actions that have old timestamps, map them to the actual scene/word timestamps. Do not merely stretch all old timestamps by one global multiplier if the per-scene speech durations differ.

### 5. Inserts
Place vintage shipping and industry inserts within the matching scene windows, using the actual word-aligned timing. Keep the insert length visually appropriate, but never let an insert overwrite or truncate speech. If an insert's position shifts, update its overlay and splice boundaries together.

### 6. Music and sound
Generate the sound bed for `MASTER_DURATION`. Keep music and SFX underneath speech. Extend the bed gracefully to the full duration, with a restrained ending tail. Narration remains untouched by sidechain/time-fit effects other than mixing and loudness compliance.

### 7. Final output duration
The final video must be at least as long as the voiceover. Add an intentional 1.0–2.0 second visual outro/hold after speech if appropriate. Do not force an 85-second output. Video may be slightly longer than audio; audio must never be shortened to match video.

### 8. Quality control
QC must derive expected duration and frame count dynamically:
- `expected_frames = ceil(MASTER_DURATION * FPS)` (plus any planned outro hold)
- video duration >= voiceover duration
- audio duration equals the original assembled voiceover duration within codec tolerance
- no `atempo`, `asetrate`, narration `atrim`, or fixed 85-second truncation in the narration pipeline
- confirm all narration words are present and correctly ordered
- verify word-alignment events land on the intended visuals
- inspect contact sheets at scene boundaries and insert boundaries
- decode the final MP4 fully; check black frames, clipping, and loudness.

The render log must record:
- raw per-scene audio durations
- assembled voiceover duration
- TTS rate used
- narration speed factor (must equal 1.0 / no time stretch)
- scene boundary timestamps
- video duration and frame count
- QC result.

## Narration
Use the full text in `narration.txt`. Do not remove sentences to hit an arbitrary runtime. If a revised cut is needed, ask for a shorter script or propose a deliberate script edit before generating the voice again.

## Final deliverables
- `output/trump-china-trade-war-final.mp4`
- original raw scene WAVs
- assembled voiceover master
- word and scene timing JSON
- render log and QC contact sheet
- updated asset manifest

**Success means natural, unhurried speech synchronized to visuals. A 100-second excellent documentary is better than an 85-second documentary with rushed narration.**


---

# Natural narration timing fix — implementation notes

## Confirmed defects in the current project
- `generate_voice.py` uses a fixed per-scene `duration`, computes `tempo = raw_duration / (duration - 0.35)`, runs FFmpeg `atempo`, then pads/trims each clip to the fixed duration.
- `narration.json` contains scene durations totaling 85 seconds; these were treated as constraints, not estimates.
- `render_board.py` hard-codes an 85-second output, fixed scene starts, fixed overlay times, and a fixed 85-second animation tail.
- `finish.py` splices inserts at absolute positions and asserts exactly 2,550 frames / 85 seconds.
- `cues.json` has a fixed 85-second duration and cue timestamps.
- README explicitly states speech was fit to 85 seconds and scenes accelerated.

## Required changes
1. Replace audio generation with a natural-rate pipeline. Generate raw scene files at SAPI default rate, concatenate without tempo filters or truncation, and save actual scene offsets/durations.
2. Remove fixed-duration scene fitting. Any estimated duration field in narration data must be ignored by TTS generation.
3. Align the final assembled audio with faster-whisper; generate scene boundaries from raw source durations and word timestamps.
4. Derive all board, insert, sound cue, splice, final mux, and QC timings from actual scene/word timing. Use one shared timing manifest.
5. Extend the video rather than the voiceover. For any scene timing overrun, keep its current visual state or extend a slow camera drift/hold.
6. Add automated guardrails: assert no atempo/asetrate in voice generation, assert narration duration unchanged through mux, and assert final video duration >= narration duration.
7. Update project README and asset manifest to state that speech remains at natural rate and output duration is variable.

## Acceptance tests
- Narration speed factor is 1.0.
- No narration `atempo`, `asetrate`, or speech `atrim`.
- All original lines appear in final audio.
- Video is >= voice duration, with optional 1–2 sec outro.
- Scene/word events are synchronized with actual timestamps.
- The 85-second constant is removed from generation, render, splice and QC logic.
