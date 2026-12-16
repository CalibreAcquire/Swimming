"""Word timings (large-v3, one pass per window) for the lines used in the talking reel -> transcript/talk_words.json.
Run from the project folder."""
import json, subprocess
import numpy as np
from faster_whisper import WhisperModel
WIN = [("IMG_3597.mov", 3.0, 13.3), ("IMG_3598.MOV", 5.5, 19.3)]
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
out = {}
for f, a, b in WIN:
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-to", str(b), "-i", f"raw/{f}", "-map", "0:a:0",
                          "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    au = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    ss, _ = m.transcribe(au, language="en", word_timestamps=True, condition_on_previous_text=False)
    out.setdefault(f, []).extend({"w": w.word.strip(), "s": round(w.start + a, 2), "e": round(w.end + a, 2),
                                  "p": round(w.probability, 2)} for s in ss for w in s.words)
    print(f, a, b, " ".join(w["w"] for w in out[f] if a <= w["s"] < b))
json.dump(out, open("transcript/talk_words.json", "w"), indent=1)
