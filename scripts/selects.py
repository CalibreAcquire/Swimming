#!/usr/bin/env python3
"""String chosen takes together, in any order, into one "selects" file for calibre_edit.py.

calibre_edit.py plays the source in order (window + cuts). When the best version of a line is
in an earlier take (or the edit reorders blocks), build a selects file first and edit that.

    selects.py <spec.json>

spec = {"source": "../raw/C0411S03.MP4", "transcript": "../transcript/phrases_large.json",
        "out": "../work/selects_page.mkv",
        "keep": [[a, b, "label"], ...],          source seconds, in output order
        "scale": [w, h], "crf": n}              optional: downsize a 4K original, intermediate quality

Each boundary is nudged (within 0.25 s) to the quietest 20 ms in the source audio, so a cut
lands in a pause, and the pieces get 10 ms audio fades. Writes:
  <out>                 H.264 CRF 10 + PCM audio (an intermediate, not a deliverable)
  <out>.json            the transcript with word times moved to the selects timeline
  <out>.map.json        [[src_a, src_b, sel_a, label], ...] to place graphics by source time
Paths in the spec are relative to the spec file. A boundary louder than -32 dB after the nudge
is reported: it is probably inside a word.
"""
import json, os, subprocess, sys

import numpy as np

FPS, SR = 25, 48000


def main(spec_path):
    spec = json.load(open(spec_path))
    d = os.path.dirname(os.path.abspath(spec_path))
    p = lambda x: os.path.normpath(os.path.join(d, x))
    src, out = p(spec["source"]), p(spec["out"])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = SR // 50  # 20 ms

    def level(t):
        i = int(t * SR)
        seg = x[max(0, i - hop // 2):i + hop // 2]
        return 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9) if len(seg) else -99

    def nudge(t):
        cands = [t + k * 0.02 for k in range(-12, 13)]
        best = min(cands, key=lambda c: (round(level(c), 0), abs(c - t)))
        return round(round(best * FPS) / FPS, 3)

    keep = []
    for a, b, *lab in spec["keep"]:
        a2, b2 = nudge(a), nudge(b)
        for t, name in ((a2, "start"), (b2, "end")):
            if level(t) > -32:
                print(f"WARNING: {lab[0] if lab else ''} {name} {t:.2f} is loud ({level(t):.0f} dB): inside a word?",
                      file=sys.stderr)
        keep.append((a2, b2, lab[0] if lab else ""))

    # one seeked input per piece: trimming many ranges from a single input makes ffmpeg buffer the
    # decoded video between them (ran out of memory on a 25-minute source, 30 Nov 2026)
    fc, n, ins = "", len(keep), []
    # "scale": [w, h] downsizes a 4K original for the intermediate (disk space); "crf" sets its quality
    scale = f",scale={spec['scale'][0]}:{spec['scale'][1]}:flags=lanczos" if spec.get("scale") else ""
    for k, (a, b, _) in enumerate(keep):
        ss = max(0.0, a - 2.0)
        ins += ["-ss", f"{ss:.3f}", "-t", f"{b - ss + 0.5:.3f}", "-i", src]
        fc += (f"[{k}:v]trim=start={a - ss:.3f}:end={b - ss:.3f},setpts=PTS-STARTPTS,fps={FPS}{scale}[v{k}];"
               f"[{k}:a]atrim=start={a - ss:.3f}:end={b - ss:.3f},asetpts=PTS-STARTPTS,"
               f"afade=t=in:d=0.01,afade=t=out:st={b - a - 0.01:.3f}:d=0.01[a{k}];")
    fc += "".join(f"[v{k}][a{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    # analysis caches belong to the file they were measured on: clear them, and write to a temporary
    # name so nothing measures a half-written file (1 Dec 2026: a plan run mid-build cached voice
    # detection for only the first 56 s, and the follow-up cut rendered from it)
    for d in {os.path.dirname(out), os.path.normpath(os.path.join(os.path.dirname(out), "..", "work"))}:
        for ext in (".levels.npy", ".silences.json", ".auto.silences.json", ".vad.json", ".restore.json"):
            f = os.path.join(d, os.path.basename(out) + ext)
            if os.path.exists(f):
                os.remove(f)
    part = out + ".part.mkv"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", str(spec.get("crf", 10)), "-pix_fmt", "yuv420p",
                    "-c:a", "pcm_s16le", "-ar", str(SR), part], check=True)
    os.replace(part, out)

    words = [w for s in json.load(open(p(spec["transcript"])))["segments"] for w in s["words"]]
    segs, mp, off = [], [], 0.0
    for a, b, lab in keep:
        ws = [dict(w, s=round(max(w["s"], a) - a + off, 3), e=round(min(w["e"], b) - a + off, 3))
              for w in words if a <= (w["s"] + w["e"]) / 2 <= b]
        segs.append({"start": off, "end": off + b - a, "label": lab, "words": ws})
        mp.append([a, b, round(off, 3), lab])
        off += b - a
    json.dump({"segments": segs}, open(out + ".json", "w"), indent=0)
    json.dump(mp, open(out + ".map.json", "w"), indent=1)
    print(f"{out}: {len(keep)} pieces, {off:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1])
