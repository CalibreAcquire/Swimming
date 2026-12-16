"""Transcribe Kim's camera clips (raw/kim) into transcript/kim.json (large-v3, word timestamps)."""
import json, os, subprocess
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
res = {}
for f in sorted(os.listdir("raw/kim")):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f"raw/kim/{f}", "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
    ss, _ = m.transcribe(a, language="en", word_timestamps=True, vad_filter=True, condition_on_previous_text=False)
    res[f] = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
               "words": [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for w in s.words]} for s in ss]
    json.dump(res, open("transcript/kim.json", "w"), indent=1)
    print("==", f, flush=True)
    for s in res[f]:
        print(f"  {s['start']:6.2f}-{s['end']:6.2f} {s['text']}", flush=True)
