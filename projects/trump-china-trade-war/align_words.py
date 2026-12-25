import json
from pathlib import Path

from faster_whisper import WhisperModel

root = Path(__file__).resolve().parent
model = WhisperModel("base", device="cpu", compute_type="int8", local_files_only=True)
segments, info = model.transcribe(str(root / "voiceover" / "vo.mp3"),
                                  language="en", word_timestamps=True, beam_size=3)
result = [{"start": word.start, "end": word.end, "word": word.word}
          for segment in segments for word in segment.words]
if not result:
    raise RuntimeError("Whisper returned no words")
(root / "voiceover" / "words.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(f"Aligned {len(result)} words; language {info.language}.")
