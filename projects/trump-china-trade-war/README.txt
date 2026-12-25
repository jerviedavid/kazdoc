THE TRADE WAR: TRUMP VS. CHINA — PROJECT

All four user images are illustrations, not claimed as archival photographs.
The supplied narration is in narration.txt and narration.json. The voice was
generated locally using Microsoft David and fit to the requested 85 seconds.
Some dense scenes were accelerated substantially; words.json contains
machine-estimated faster-whisper timestamps, not a human-verified transcript.

The original board_engine.py and vintage_engine.py were copied without changing
the skill. This project uses its own portrait board composition and ffmpeg
camera because the original engine's Sarajevo scene layout is landscape.
build_inserts.py imports the copied vintage engine's film and hand-drawn line
functions for the two portrait inserts. Inserts are rendered on twos at 12 fps,
upscaled to 1080x1920, and composited with transparent iris transitions.

Build from the project directory using the workspace's .venv Python:
  python generate_voice.py
  python build_board.py
  python build_inserts.py
  python render_board.py
  python ..\..\.github\skills\kaz-documentary\scripts\sound_bed.py cues.json work\sound-bed.wav
  python finish.py

The optional word alignment uses the locally installed faster-whisper and cached
base model: python align_words.py. It may require a separate Python environment
with faster-whisper installed. Git Bash, ffmpeg, ffprobe and the Windows David,
Courier New Bold, and Georgia Bold fonts are required.

finish.py invokes the bundled splice.sh and mix_and_mux.sh, then applies
transient control and a second normalization pass to reach the -14 LUFS
target. It logs the production steps and checks stream format, duration, full
decode, black frames, and measured loudness. quality_check.py extracts a final
contact sheet; it still needs visual review.
