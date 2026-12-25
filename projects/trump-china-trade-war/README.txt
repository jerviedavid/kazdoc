THE TRADE WAR: TRUMP VS. CHINA — PROJECT

IMPORTANT AUDIO/TIMING CORRECTION
The previous render forced the narration into an 85-second target. The voiceover
was approximately 100 seconds at the intended natural delivery, and some scenes
were accelerated by as much as 44%. This is a known production defect, not an
acceptable creative choice.

The corrected production rule is: NARRATION IS THE MASTER CLOCK.
Generate speech at the TTS engine's natural/default rate. Do not time-stretch,
speed up, truncate, or fit speech to scene durations. Derive actual scene
boundaries from generated audio and align visuals to those boundaries. Extend
the video instead of shortening or accelerating speech.

Read NATURAL_NARRATION_FIX_PROMPT.md before making another render. It contains
the implementation audit, detailed acceptance criteria, and the required
natural narration workflow.

All four supplied images are AI-generated illustrations, not archival photos.
The supplied narration is in narration.txt and narration.json.

Current project notes:
- Existing generate_voice.py contains the defective atempo + fixed-duration fit.
- Existing render_board.py, cues.json, finish.py and QC assumptions contain
  hard-coded 85-second timestamps/duration checks.
- These must be refactored together around one shared timing manifest. Do not
  patch only the voice generator while leaving the rest of the timeline fixed.
- Keep the raw voice masters and the assembled narration master.
- The final video must be at least as long as the assembled narration, with
  an optional 1–2 second visual outro hold.

The original board_engine.py and vintage_engine.py were copied without changing
the engines. This project uses its own portrait board composition and FFmpeg
camera because the original engine's Sarajevo scene layout is landscape.
build_inserts.py imports the copied vintage engine's film and hand-drawn line
functions for the portrait inserts. Inserts are rendered on twos at 12 fps.

Build from the project directory using the workspace's .venv Python:
  python generate_voice.py
  python align_words.py
  python build_board.py
  python build_inserts.py
  python render_board.py
  python ..\\..\\.github\\skills\\kaz-documentary\\scripts\\sound_bed.py cues.json work\\sound-bed.wav
  python finish.py

Do not use the old build sequence until the timing refactor has been implemented:
the current scripts still contain the fixed-85-second behaviour documented above.
