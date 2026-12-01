#!/usr/bin/env python3
"""Does the edit say every word of the script? Builds the edited voice track from an EDL's plan
(no video, no music), transcribes it afresh and lines it up word by word against the EDL's
caption text (the script as it should be heard). Catches what the plan's own warnings miss:
a word whose ending the cut clips ("instruction" heard as "instructor", Vendor VSL, 1 Dec 2026),
a word dropped at a join, a retake left in.

Usage: speech_check.py <edl.json> [--model large-v3] [--keep <out.wav>]
       speech_check.py --render <render.mp4> <edl.json>   (check a finished render instead)

Prints each difference with its output time. Whisper mishears names and numbers ("Fabian",
"£4,775,000"): judge each line, a real problem shows as a missing or changed word at a cut.
"""
import argparse, difflib, os, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calibre_edit as ce

NUM = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
       "seven": "7", "eight": "8", "nine": "9", "ten": "10"}


def words(text):
    text = re.sub(r"[\[\]*|]", " ", text).replace("£", " £").replace("-", " ")
    out = []
    for w in text.split():
        w = re.sub(r"[^a-z0-9£%']", "", w.lower()).strip("'")
        if w:
            out.append(NUM.get(w, w))
    return out


def fmt(t):
    m, s = divmod(t, 60)
    return f"{int(m)}:{s:05.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--model", default="large-v3")
    ap.add_argument("--keep")
    ap.add_argument("--render")
    a = ap.parse_args()
    e = ce.Edit(a.edl)
    tmp = tempfile.mkdtemp(prefix="speechcheck_")
    wav = a.keep or os.path.join(tmp, "voice.wav")
    if a.render:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.render, "-vn", "-ac", "1", "-ar", "16000", wav],
                       check=True)
    else:  # the plan's voice: every kept range, butted together
        fc = "".join(f"[0:a]atrim={s['a']:.3f}:{s['b']:.3f},asetpts=PTS-STARTPTS[a{i}];"
                     for i, s in enumerate(e.segments))
        fc += "".join(f"[a{i}]" for i in range(len(e.segments))) + f"concat=n={len(e.segments)}:v=0:a=1[o]"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", e.src, "-filter_complex", fc, "-map", "[o]",
                        "-ac", "1", "-ar", "16000", wav], check=True)
    from faster_whisper import WhisperModel
    m = WhisperModel(a.model, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(wav, word_timestamps=True, language="en", vad_filter=False,
                           condition_on_previous_text=False, beam_size=5)
    heard = []
    for s in segs:
        for w in s.words:
            for x in words(w.word):
                heard.append((x, w.start))
    want = words(e.cfg.get("captions", ""))
    got = [w for w, _ in heard]
    sm = difflib.SequenceMatcher(a=want, b=got, autojunk=False)
    n = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        t = heard[min(j1, len(heard) - 1)][1] if heard else 0
        print(f"{op.upper():8} {fmt(t)}  script: {' '.join(want[max(0, i1 - 2):i2 + 2])!r:60}  "
              f"heard: {' '.join(got[max(0, j1 - 2):j2 + 2])!r}")
        n += 1
    ratio = sm.ratio()
    print(f"{len(want)} script words, {len(got)} heard, match {ratio:.1%}, {n} differences")


if __name__ == "__main__":
    main()
