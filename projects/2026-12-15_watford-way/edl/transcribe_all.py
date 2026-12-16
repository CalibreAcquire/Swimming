"""Transcribe every clip in raw/ (word timestamps, VAD) into transcript/clips.json, one model load."""
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(os.environ.get("WHISPER_MODEL", "medium"), device="cpu", compute_type="int8", cpu_threads=4)
out = "transcript/clips.json"
res = json.load(open(out)) if os.path.exists(out) else {}
for f in sorted(os.listdir("raw")):
    if f in res:
        continue
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f"raw/{f}", "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
    segs = []
    if len(a):
        ss, _ = m.transcribe(a, language="en", word_timestamps=True, vad_filter=True, condition_on_previous_text=False)
        segs = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(), "p": round(s.avg_logprob, 2),
                 "nsp": round(s.no_speech_prob, 2),
                 "words": [{"w": w.word, "s": round(w.start, 2), "e": round(w.end, 2), "p": round(w.probability, 2)}
                           for w in s.words]} for s in ss]
    res[f] = {"dur": round(len(a) / 16000, 2), "segments": segs}
    json.dump(res, open(out, "w"), indent=1)
    print(f, res[f]["dur"], " | ".join(s["text"] for s in segs)[:200], flush=True)
