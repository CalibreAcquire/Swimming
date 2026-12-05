#!/usr/bin/env python3
"""Calibre Acquire edit renderer.

Turns an edit file (JSON), the source footage and a word-level transcript
(tools/transcribe.py) into a finished video in the house style (VIDEO_STYLE.md):
pauses and retakes removed, zooms, stacked word-by-word captions, black/white
text cards, logo watermark, a light grade and loudness-normalised audio.

Usage:
  calibre_edit.py plan   <edit.json>                 print cuts, shots, captions, cards
  calibre_edit.py render <edit.json> <out.mp4> [--draft]
  calibre_edit.py cards  <edit.json> <outdir>         preview every card as a PNG
  calibre_edit.py srt    <edit.json> <out.srt>        subtitle file for YouTube
  calibre_edit.py stills <edit.json> <video> <outdir> <t> [<t> ...]

Edit file keys (times are SOURCE seconds unless noted):
  source, transcript         paths, relative to the edit file
  format                     "16x9" (1920x1080) or "9x16" (1080x1920)
  window                     [start, end] of the source to use
  cuts                       [[a, b], ...] source ranges to drop (retakes, fluffs)
  max_gap                    longest pause kept between words, seconds
  anchor                     [x, y] subject's face in source pixels; zooms centre on it
  zoom                       {"wide": 1.0, "tight": 1.3, "every": 5.0}  auto shot rhythm
  shots                      [{"at": t, "zoom": z, "move": "pop"|"push"|"pull", "to": z1}]
                             a shot change at t (splits the segment there: a punch-in cut)
  captions                   caption markup, see parse_markup()
  cards                      [{"from": t, "to": t, "style": "black"|"white", "text": markup}]
  title_card                 {"text": markup, "dur": s}  hook title over the opening (reels)
  broll                      [{"from": t, "to": t, "file": path, "start": s, "focus": [fx, fy],
                               "zoom": z, "move": "push"|"pull"|"pan"|"none", "dir": 1|-1}]  property footage / photos over the
                             talking head while he speaks (video: "start" into the clip; image:
                             slow push-in to "zoom")
                             "side": true puts portrait footage beside him instead (full height on
                             the right, Jake re-centred on the left, white hairline between)
                             "stack": true (4:5, 9:16) puts landscape footage full width at the top and
                             Jake in the panel below it, so 16:9 footage is never blown up to fill a tall
                             frame (Jake, 5 Dec 2026: the cropped drone looked pixelated); "stack_y" =
                             where Jake's panel is taken from his frame (0-1 of the frame, default 0.42)
                             "graphic": true marks a full-screen designed graphic (PNG or moving
                             MP4): fitted inside the frame on "pad" (default white), held on its last
                             frame if the line runs long, captions and watermark hidden while it shows
  overlays                   [{"from": t, "to": t, "file": png, "dy": px}] transparent PNG overlays (lower thirds,
                             report pointers) over the talking head; 16:9 art is fitted to the frame
                             width and sits at the bottom on other formats
  tail                       [{"file": path, "dur": s}] graphics after the last word (proof roll, end
                             card): no captions, music carries on and lifts by music "tail_lift" dB (default 9)
  broll_shade                0-1: dark fade over the bottom half of B-roll so captions read on
                             bright photos (0.45 suits white interiors; off by default)
  look                       "house" (default: VIDEO_STYLE.md) or "warm" (STYLE_WARM.md, Jake's
                             choice 17 Nov 2026): one-line DM Sans phrase captions, warm grade,
                             dark grid cards with cream type, count-up figures, boxed hook title
  grade                      ffmpeg filter string for the colour grade
  audio                      {"preset": "basic"|"clean"|"studio"|"deep"|"full", "pitch": semitones}
                             voice processing, see voice.py
  music                      {"track": id from brand/music/library.json, "start": s, "bed": LUFS, "duck": ratio}
  outro                      true (default) appends Jake's outro for the format (brand/outros: YouTube
                             outro on 16x9, reel/Short outro on 9x16); false leaves it off
"""
import json, math, os, re, subprocess, sys, difflib, shutil, tempfile, wave
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import ImageFont
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(REPO, "brand", "fonts")
LOGOS = os.path.join(REPO, "brand", "logos")
YELLOW = "&H59DEFF&"  # #FFDE59 in ASS BGR order
FPS = 25
SR = 48000

FORMATS = {
    "16x9": dict(W=1920, H=1080, cap_base=968, cap_maxw=0.62,
                 italic=96, bold=66, key=150, card_plain=70, card_italic=160, card_key=78, card_label=34,
                 wm=72, wm_margin=48,
                 wcap=62, wcap_base=930, wcard_label=28, wcard_body=50, wcard_head=84, wcard_num=190),
    "9x16": dict(W=1080, H=1920, cap_base=1460, cap_maxw=0.86,
                 italic=134, bold=92, key=220, card_plain=84, card_italic=176, card_key=96, card_label=40,
                 wm=64, wm_margin=56,
                 wcap=68, wcap_base=1130, wcard_label=30, wcard_body=54, wcard_head=88, wcard_num=210),
    "4x5": dict(W=1080, H=1350, cap_base=1110, cap_maxw=0.84,
                italic=112, bold=78, key=180, card_plain=74, card_italic=150, card_key=84, card_label=36,
                wm=60, wm_margin=48,
                wcap=60, wcap_base=1090, wcard_label=28, wcard_body=50, wcard_head=84, wcard_num=190),
}

# style -> (ASS family, ttf file, bold, italic)
FONT_STYLES = {
    "italic":      ("Cormorant Garamond Medium", "CormorantGaramond-500-Italic.ttf", 0, 1),
    "bold":        ("Montserrat ExtraBold", "Montserrat-800.ttf", 0, 0),
    "key":         ("Montserrat Black", "Montserrat-900.ttf", 0, 0),
    "card_plain":  ("Montserrat Medium", "Montserrat-500.ttf", 0, 0),
    "card_italic": ("Cormorant Garamond Medium", "CormorantGaramond-500-Italic.ttf", 0, 1),
    "card_key_black": ("Montserrat ExtraBold", "Montserrat-800.ttf", 0, 0),
    "card_key_white": ("Cormorant Garamond Medium", "CormorantGaramond-500-Italic.ttf", 0, 1),
    "card_label":  ("Montserrat SemiBold", "Montserrat-600.ttf", 0, 0),
    # warm look
    "warm_cap":    ("DM Sans SemiBold", "DMSans-600.ttf", 0, 0),
    "warm_title":  ("DM Sans", "DMSans-700.ttf", 1, 0),
    "warm_label":  ("DM Sans SemiBold", "DMSans-600.ttf", 0, 0),
    "warm_body":   ("DM Sans Medium", "DMSans-500.ttf", 0, 0),
    "warm_head":   ("DM Sans Medium", "DMSans-500.ttf", 0, 0),
    "warm_num":    ("DM Sans SemiBold", "DMSans-600.ttf", 0, 0),
}

# white balance only, measured on the office wall (Jake chose look 1, 26 Oct 2026; looks/README.md).
# Footage from another location needs its own measurement: set "grade" in that EDL.
DEFAULT_GRADE = "colorchannelmixer=rr=0.973:bb=1.028"
# warm look (STYLE_WARM.md): office white balance, then warm mids and highlights, slightly
# softer contrast and a gentle vignette. On location, replace the first filter with that
# location's white balance.
WARM_GRADE = ("colorchannelmixer=rr=0.973:bb=1.028,colortemperature=temperature=4400:mix=0.88,"
              "eq=contrast=0.93:brightness=-0.025:saturation=1.05:gamma=0.98,vignette=angle=PI/3.8")
WARM = dict(bg="&H0A0C0E&", grid="&HD8E6EF&", cream="&HD8E6EF&", label="&H7A8A99&",
            paper="&HC0D7E5&", ink="&H18212B&")  # ASS BGR: #0E0C0A, #EFE6D8, #998A7A, #E5D7C0, #2B2118

OUTROS = os.path.join(REPO, "brand", "outros")
OUTRO_LUFS = -14.0  # the outros arrive at about -8.6 LUFS, peaking at 0 dBFS


def outro_clip(fmt, fps=FPS):
    """Jake's outro for this format, scaled to the output size at FPS with its audio at
    OUTRO_LUFS (a plain gain, so the sting keeps its shape). Cached in brand/outros/cache."""
    info = json.load(open(os.path.join(OUTROS, "outros.json")))[fmt]
    src = os.path.join(OUTROS, info["file"])
    if not os.path.exists(src):
        run(["curl", "-sSL", "-o", src,
             f"https://drive.usercontent.google.com/download?id={info['drive_id']}&export=download&confirm=t"])
    F = FORMATS[fmt]
    out = os.path.join(OUTROS, "cache", f"{fmt}_{F['W']}x{F['H']}_{fps}.mp4")
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(src):
        return out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    meas = subprocess.run(["ffmpeg", "-i", src, "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", meas)[-1])
    run(["ffmpeg", "-v", "error", "-y", "-i", src,
         "-vf", f"scale={F['W']}:{F['H']}:flags=lanczos,fps={fps},setsar=1,format=yuv420p",
         "-af", f"volume={OUTRO_LUFS - lufs:.2f}dB,aresample={SR},aformat=channel_layouts=stereo",
         "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-c:a", "pcm_s16le", out])
    return out


# ---------------------------------------------------------------- utilities

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"command failed: {' '.join(cmd[:6])}...\n{r.stderr[-3000:]}")
    return r


def snap(t, up=False):
    f = t * FPS
    return (math.ceil(f - 1e-6) if up else math.floor(f + 1e-6)) / FPS


def norm(w):
    return re.sub(r"[^a-z0-9£$%]", "", w.lower())


class Font:
    """Measures text the way libass will draw it."""
    _cache = {}

    def __init__(self, style):
        self.family, fname, self.b, self.i = FONT_STYLES[style]
        path = os.path.join(FONTS, fname)
        t = TTFont(path)
        os2 = t["OS/2"]
        self.upm = t["head"].unitsPerEm
        self.win = os2.usWinAscent + os2.usWinDescent
        self.win_desc = os2.usWinDescent
        self.path = path

    @classmethod
    def get(cls, style):
        if style not in cls._cache:
            cls._cache[style] = Font(style)
        return cls._cache[style]

    def em(self, size):  # libass size is the win ascent+descent height
        return size * self.upm / self.win

    def pil(self, size):
        return ImageFont.truetype(self.path, max(1, round(self.em(size))))

    def width(self, text, size):
        return self.pil(size).getlength(text)

    def extents(self, text, size):
        """(top above baseline, bottom below baseline) of the actual glyphs."""
        x0, y0, x1, y1 = self.pil(size).getbbox(text, anchor="ls")
        return -y0, max(0, y1)

    def box_below_baseline(self, size):
        return size * self.win_desc / self.win


# ---------------------------------------------------------------- edit model

class Edit:
    def __init__(self, path):
        self.path = os.path.abspath(path)
        self.dir = os.path.dirname(self.path)
        self.cfg = json.load(open(path))
        c = self.cfg
        self.src = self._p(c["source"])
        self.fmt = c.get("format", "16x9")
        self.F = FORMATS[self.fmt]
        self.max_gap = c.get("max_gap", 0.45)
        self.words = [w for s in json.load(open(self._p(c["transcript"])))["segments"] for w in s["words"]]
        self.silences = self._silences()
        self.segments = self._build_segments()
        self._assign_shots()

    def _p(self, p):
        return p if os.path.isabs(p) else os.path.join(self.dir, p)

    # -- silences from the audio, cached next to the source
    def _silences(self):
        work = os.path.join(self.dir, "..", "work")  # raw/ is read-only: keep caches in work/
        mode = self.cfg.get("silence_db")
        tag = "" if mode is None else f".{mode}"
        cache = (os.path.join(work, os.path.basename(self.src) + f"{tag}.silences.json")
                 if os.path.isdir(work) else self.src + f"{tag}.silences.json")
        if os.path.exists(cache):
            return json.load(open(cache))
        if mode is not None:
            sil = self._silences_rms(mode)
            json.dump(sil, open(cache, "w"))
            return sil
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", self.src, "-af",
                            "silencedetect=noise=-38dB:d=0.2", "-f", "null", "-"],
                           capture_output=True, text=True)
        st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
        en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
        sil = [[a, b] for a, b in zip(st, en)]
        json.dump(sil, open(cache, "w"))
        return sil

    def _levels(self, mode):
        """Speech level every 10 ms (30 ms frames) and the pause threshold, cached in work/.
        "auto" puts the threshold 12 dB above the quietest 10% of the recording; a number
        sets it in dBFS."""
        work = os.path.join(self.dir, "..", "work")
        cache = os.path.join(work if os.path.isdir(work) else os.path.dirname(self.src),
                             os.path.basename(self.src) + ".levels.npy")
        if os.path.exists(cache):
            db = np.load(cache)
        else:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", self.src, "-ac", "1", "-ar", "16000",
                                  "-f", "s16le", "-"], capture_output=True).stdout
            x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
            hop, win = 160, 480
            n = (len(x) - win) // hop
            db = np.empty(n, dtype=np.float32)
            for k in range(0, n, 20000):  # in blocks: an 11-minute file is 66k frames
                i = np.arange(k, min(n, k + 20000))
                idx = np.arange(win)[None, :] + hop * i[:, None]
                db[i] = 20 * np.log10(np.sqrt((x[idx] ** 2).mean(1)) + 1e-9)
            np.save(cache, db)
        thr = float(mode) if mode != "auto" else float(np.clip(np.percentile(db, 10) + 12, -40, -28))
        return db, thr

    def _silences_rms(self, mode):
        """Pauses from the speech level rather than a fixed -38 dB: rooms with a noise floor
        above that (office hum, wireless mic hiss) otherwise show no pauses at all, and a
        word whisper stretches over a pause keeps the whole pause."""
        db, thr = self._levels(mode)
        quiet = db < thr
        sil, start, loud = [], None, 0
        for i, q in enumerate(quiet):
            if q:
                start, loud = (i if start is None else start), 0
            elif start is not None:
                loud += 1
                if loud > 6:  # more than 60 ms of sound ends the pause
                    end = i - loud + 1
                    if (end - start) * 0.01 >= 0.2:
                        sil.append([round(start * 0.01 + 0.015, 3), round(end * 0.01 + 0.015, 3)])
                    start, loud = None, 0
        print(f"silences: threshold {thr:.1f} dB, {len(sil)} pauses", file=sys.stderr)
        return sil

    def _pause(self, a, b):
        """A gap between two words long enough to cut. Whisper's word times drift on spoken
        numbers ("thirty-six thousand three hundred and eighty"), leaving gaps that are really
        speech, so with measured levels a gap is kept only if speech-level sound (10 dB over
        the pause threshold) fills a good part of it. Room noise and shuffling between takes
        still count as a pause."""
        if b - a <= self.max_gap:
            return False
        mode = self.cfg.get("silence_db")
        if mode is None:
            return True
        db, thr = self._levels(mode)
        seg = db[max(0, int(a * 100)):int(b * 100)]
        if len(seg) == 0 or (seg > thr + 10).mean() < 0.35:
            return True
        # a loud breath fills the gap with sound but no voice (VAD): still a pause (1 Dec 2026)
        if self.cfg.get("edge_snap", True):
            return not any(x < b - 0.1 and y > a + 0.1 for x, y in self._vad())
        return False

    def _speech(self, a, b):
        """True when [a, b] holds speech-level sound (only with measured levels)."""
        mode = self.cfg.get("silence_db")
        if mode is None or b <= a:
            return False
        db, thr = self._levels(mode)
        seg = db[max(0, int(a * 100)):int(b * 100)]
        return len(seg) > 0 and (seg > thr + 14).sum() >= 8  # 80 ms above speech level

    def _vad(self):
        """Voice-activity spans (Silero, bundled with faster-whisper), cached in work/. Breaths
        count as non-speech. Shared with breath_check.py (same cache)."""
        work = os.path.join(self.dir, "..", "work")
        cache = os.path.join(work if os.path.isdir(work) else os.path.dirname(self.src),
                             os.path.basename(self.src) + ".vad.json")
        if os.path.exists(cache):
            return json.load(open(cache))
        from faster_whisper.vad import get_speech_timestamps, VadOptions
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", self.src, "-ac", "1", "-ar", "16000",
                              "-f", "s16le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
        ts = get_speech_timestamps(x, VadOptions(threshold=0.5, min_silence_duration_ms=150,
                                                 speech_pad_ms=30, min_speech_duration_ms=100))
        sp = [(t["start"] / 16000, t["end"] / 16000) for t in ts]
        json.dump(sp, open(cache, "w"))
        return sp

    def _snap_edges(self, out, kept):
        """Move each cut onto the voice itself (1 Dec 2026: the Vendor VSL kept a heavy breath at
        a take's start and clipped the end of "instruction"). Whisper stretches a take's first
        word back over the breath before it and ends words early, and a quiet breath sits above
        the pause threshold, so word times alone leave breaths in and clip tails.
          start: if the stretch before the VAD's voice onset holds breath (8 dB over the room's
                 floor), start 0.06 s before the voice (walked back over a soft consonant).
          end:   if sound is still over the pause threshold - 2 dB after the cut, run on until it falls back,
                 up to 0.35 s and no further than the VAD's speech span, never into the next kept
                 word, a removed take or a "joins" point (selects piece boundaries).
        "edge_snap": false in the EDL turns this off."""
        db, thr = self._levels(self.cfg.get("silence_db"))
        floor = float(np.percentile(db, 10))
        lvl = lambda t: float(db[min(max(int(round(t * 100)), 0), len(db) - 1)])
        sp = self._vad()
        vst = np.array([a for a, _ in sp]); ven = np.array([b for _, b in sp])

        voice = float(np.percentile(db, 90))  # typical speech level

        joins = sorted(self.cfg.get("joins", []))
        cuts = self.cfg.get("cuts", [])
        starts = sorted(w["s"] for w in self.words)
        res = [list(r) for r in out]
        for n, r in enumerate(res):
            a, b = r
            if n == 0 or res[n - 1][1] < a - 0.001:
                k = np.searchsorted(vst, a)  # the next VAD onset: the jump from breath to voice
                if k < len(vst) and vst[k] < b and (k == 0 or ven[k - 1] < a + 0.1):
                    on = vst[k]
                    while on > vst[k] - 0.12 and lvl(on - 0.01) > voice - 12:  # onset of a soft consonant
                        on -= 0.01
                    new = snap(on - 0.05)
                    # never past a whole word that ends before the voice onset: a soft "I" can sit
                    # below breath level ("I read every one myself", 1 Dec 2026). A word whisper
                    # stretched over the breath runs on into the voice, so it doesn't block.
                    for w in kept:
                        if a - 0.05 <= w["s"] and w["e"] < on - 0.02 and w["s"] < new:
                            new = snap(max(a, w["s"] - 0.05))
                            break
                    if new > a + 0.04 and \
                            sum(lvl(a + i / 100) > floor + 8 for i in range(int((new - a) * 100))) >= 8:
                        print(f"edge: {a:.2f} -> {new:.2f} (breath before the voice)", file=sys.stderr)
                        r[0] = new
            if n == len(res) - 1 or res[n + 1][0] > b + 0.001:
                k = np.searchsorted(ven, b - 0.05)  # the VAD span the cut ends in: stop with the voice
                lim = min(b + 0.35, ven[k] + 0.04) if k < len(vst) and vst[k] < b else b
                lim = min([lim] + [j for j in joins if j > b - 0.02] + [ca for ca, cb in cuts if ca > b - 0.02]
                          + [s0 - 0.03 for s0 in starts if s0 > b - 0.02 and s0 > r[0]]
                          + ([res[n + 1][0]] if n + 1 < len(res) else []))
                # run on to the last sound before 60 ms of quiet (dips inside "Insta-gram"); a stop
                # consonant's closure ("la-ter") can be 0.12 s of quiet before the rest of the word
                e, t, quiet, found = b, b, 0, False
                while t < lim and (quiet < 6 or (not found and t < b + 0.15)):
                    if lvl(t) > thr - 2:  # the pause threshold: a tail of the word, not the room
                        e, quiet, found = t + 0.01, 0, True
                    else:
                        quiet += 1
                    t += 0.01
                if found:
                    e = round(min(e + 0.03, lim) * FPS) / FPS  # nearest frame: not into the next sound
                if e > b + 0.03:  # sound right after the cut, inside the VAD's speech ("la-ter": 1 Dec 2026)
                    print(f"edge: {b:.2f} -> {e:.2f} (voice still going at the cut)", file=sys.stderr)
                    r[1] = e
                else:  # a cut well after the voice has stopped keeps the breath that follows it
                    k = np.searchsorted(ven, b, side="right") - 1
                    if k >= 0 and ven[k] < b - 0.15 and not (k + 1 < len(vst) and vst[k + 1] < b) and \
                            ven[k] > r[0] and sum(lvl(ven[k] + i / 100) > floor + 8
                                                  for i in range(int((b - ven[k]) * 100))) >= 8:
                        new = snap(ven[k] + 0.08, up=True)
                        print(f"edge: {b:.2f} -> {new:.2f} (breath after the voice)", file=sys.stderr)
                        r[1] = new
        return res

    def _restore_words(self, out, kept):
        """A transcript word whose middle falls in a gap the edit drops is either a breath whisper
        stretched a word over (drop it) or a soft word under the pause threshold ("A standard sale",
        "I read every one", 1 Dec 2026: keep it). Breaths sit above the pause threshold (that's why
        word timing kept them in); a soft word sits below it but above the room. So a dropped word
        whose span is quiet (under 0.1 s at breath level, nothing louder than the threshold + 3 dB)
        yet holds sound is put back, from just before that sound. Loud breaths stay out.
        (Checking with whisper doesn't work: it fills in the missing "a" from context.)"""
        db, thr = self._levels(self.cfg.get("silence_db"))
        floor = float(np.percentile(db, 10))
        lvl = lambda t: float(db[min(max(int(round(t * 100)), 0), len(db) - 1)])
        cuts = self.cfg.get("cuts", [])
        joins = self.cfg.get("joins", [])
        res = [list(r) for r in out]
        for n in range(len(res) - 1):
            b0, a1 = res[n][1], res[n + 1][0]
            if any(b0 - 0.02 <= j <= a1 + 0.02 for j in joins) or any(ca < a1 and cb > b0 for ca, cb in cuts):
                continue  # a join between takes or a removed take
            for w in kept:
                if not b0 <= (w["s"] + w["e"]) / 2 <= a1:
                    continue
                lo = max(w["s"], b0)
                ts = [lo + i / 100 for i in range(int((min(w["e"], a1 - 0.02) - lo) * 100))]  # the dropped part
                if not ts:
                    continue
                breath = sum(lvl(t) > thr - 2 for t in ts) / 100  # seconds at breath level
                loudest = max(lvl(t) for t in ts)
                run, on = 0, None
                for t in ts:
                    run = run + 1 if lvl(t) > floor + 4 else 0
                    if run >= 4:
                        on = t - 0.04
                        break
                if on is not None and breath < 0.1 and loudest < thr + 3:  # quiet: keep it as filmed
                    new = max(b0, snap(on - 0.05))
                    print(f"edge: {a1:.2f} -> {new:.2f} (keeps the soft '{w['w']}')", file=sys.stderr)
                    res[n + 1][0] = new
                    break
        return res

    def _in_silence(self, t):
        for a, b in self.silences:
            if a < t < b:
                return a, b
        return None

    # -- which source ranges survive
    def _build_segments(self):
        c = self.cfg
        lo, hi = c.get("window", [0, 1e9])
        cuts = c.get("cuts", [])
        pad_in, pad_out = c.get("pad", [0.06, 0.10])

        def cut(w):
            m = (w["s"] + w["e"]) / 2
            return not (lo <= m <= hi) or any(a <= m <= b for a, b in cuts)

        # a window end or cut start inside a word drops that word (it's judged by its midpoint)
        # and clips its sound: warn so the point can be moved to the word's end
        for t in [hi] + [a for a, b in cuts]:
            for w in self.words:
                if w["s"] + 0.03 < t < w["e"] - 0.03:
                    print(f"WARNING: cut at {t} is inside '{w['w']}' ({w['s']:.2f}-{w['e']:.2f})",
                          file=sys.stderr)
        kept = [w for w in self.words if not cut(w)]
        groups, cur = [], []
        for w in kept:
            if cur and (self._pause(cur[-1]["e"], w["s"]) or self._cut_between(cur[-1], w, cuts)):
                groups.append(cur)
                cur = []
            cur.append(w)
        if cur:
            groups.append(cur)

        ranges = []
        for g in groups:
            s, e = g[0]["s"], g[-1]["e"]
            sil = self._in_silence(s)
            if sil and g[0]["e"] > sil[1] - 0.02:  # the word runs on past the quiet: whisper stretched it
                s = sil[1]
                # a quick word at speech level inside the end of the pause, too short to break it
                # ("Woodford Green, a freehold", 70 ms at -21 dB, 1 Dec 2026): start at it
                if c.get("silence_db") is not None:
                    db, thr = self._levels(c["silence_db"])
                    t0 = max(sil[0], sil[1] - 0.3)
                    hot = [i / 100 for i in range(int(t0 * 100), int(sil[1] * 100)) if db[min(i, len(db) - 1)] > thr + 6]
                    if len(hot) >= 4:
                        s = hot[0] - 0.02
            elif sil:  # a whole word inside the quiet is a soft word ("I read...", 1 Dec 2026): keep it
                pass
            else:  # whisper often starts a word late: begin where the silence before it ends
                prev = [b for a, b in self.silences if b <= s and s - b < 0.35]
                if prev:
                    s = max(prev)
            sil = self._in_silence(e)
            if sil:
                e = sil[0]
            else:
                # whisper often ends a word early (the "-ber" of "November"): with measured
                # levels, run on to the next pause if it starts within half a second
                reach = 0.5 if c.get("silence_db") is not None else 0.3
                nxt = [a for a, b in self.silences if a >= e and a - e < reach]
                if nxt:
                    e = min(nxt)
            # breaths: a short burst, a pause, then a word whose timing swallows both
            # (whisper stretches the word over the breath). Start after the pause;
            # likewise drop a breath after the last word.
            # With measured levels, only trim what is quieter than speech: a dip inside a
            # word ("twenty | twenty-seven") or a short word on its own ("Fourth.") is not a breath.
            for a, b in self.silences:
                if s < a < s + 0.7 and b - a >= 0.12 and g[0]["e"] > b and not self._speech(s, a):
                    s = b
            for a, b in reversed(self.silences):
                if e - 0.7 < b < e and b - a >= 0.12 and g[-1]["s"] < a and not self._speech(b, e):
                    e = a
            # split on long silences inside the group (whisper sometimes stretches words over pauses)
            pieces, start = [], s
            for a, b in self.silences:
                if start < a and b < e and b - a > self.max_gap:
                    pieces.append([start, a])
                    start = b
            pieces.append([start, e])
            for a, b in pieces:
                a, b = a - pad_in, b + pad_out
                for ca, cb in cuts:  # never let padding reach into a removed take
                    if a < cb <= g[0]["s"]:
                        a = max(a, cb)
                    if g[-1]["e"] <= ca < b:
                        b = min(b, ca)
                ranges.append([a, b])

        out = []
        for a, b in ranges:
            a, b = snap(max(a, lo)), snap(min(b, hi), up=True)
            if out and a <= out[-1][1]:
                out[-1][1] = max(out[-1][1], b)
            elif b - a >= 0.2:
                out.append([a, b])
        if c.get("silence_db") is not None and c.get("edge_snap", True):
            out = self._snap_edges(out, kept)
            out = self._restore_words(out, kept)
        self.kept_words = kept
        if c.get("silence_db") is not None:  # sound left out between kept ranges, outside cuts
            for (_, b0), (a1, _) in zip(out, out[1:]):
                gap = [(b0, a1)]
                for ca, cb in cuts:
                    gap = [p for x, y in gap for p in ((x, min(y, ca)), (max(x, cb), y)) if p[1] > p[0]]
                for x, y in gap:
                    loud = (y - x) - sum(max(0, min(y, q) - max(x, p)) for p, q in self.silences)
                    if loud > 0.15:
                        print(f"WARNING: {loud:.2f}s of sound dropped between {x:.2f} and {y:.2f}"
                              " (speech, or a breath?)", file=sys.stderr)
            # sound kept with no words on it: whisper leaves out a repeated line, so this is
            # usually a retake the transcript doesn't show
            for a, b in out:
                spans = [(a, b)]
                for w in kept:
                    spans = [p for x, y in spans for p in ((x, min(y, w["s"])), (max(x, w["e"]), y))
                             if p[1] > p[0]]
                for x, y in spans:
                    loud = (y - x) - sum(max(0, min(y, q) - max(x, p)) for p, q in self.silences)
                    if loud > 0.5:
                        print(f"WARNING: {loud:.2f}s of sound kept with no transcript words between"
                              f" {x:.2f} and {y:.2f} (a retake whisper left out?)", file=sys.stderr)
        return [dict(a=a, b=b) for a, b in out]

    @staticmethod
    def _cut_between(w1, w2, cuts):
        # any cut reaching into the gap: a cut may start inside the last kept word's tail
        return any(a < w2["s"] and b > w1["e"] for a, b in cuts)

    # -- zoom rhythm
    def _assign_shots(self):
        zc = dict(wide=1.0, tight=1.3, every=5.0)
        zc.update(self.cfg.get("zoom", {}))
        shots = sorted(self.cfg.get("shots", []), key=lambda s: s["at"])
        # split segments at manual shot times and, for long takes, at the widest word gap
        for sh in shots:
            t = snap(sh["at"])
            for i, sg in enumerate(self.segments):
                if sg["a"] < t < sg["b"] - 0.2 and t - sg["a"] > 0.2:
                    self.segments[i:i + 1] = [dict(a=sg["a"], b=t), dict(a=t, b=sg["b"])]
                    break
        changed = True
        while changed:
            changed = False
            for i, sg in enumerate(self.segments):
                if sg["b"] - sg["a"] > zc["every"] * 1.6:
                    t = self._best_split(sg["a"] + 1.2, sg["b"] - 1.2, (sg["a"] + sg["b"]) / 2)
                    if t:
                        self.segments[i:i + 1] = [dict(a=sg["a"], b=t), dict(a=t, b=sg["b"])]
                        changed = True
                        break
        manual = {snap(s["at"]): s for s in shots}
        tight = False
        for sg in self.segments:
            sh = manual.get(sg["a"])
            if sh:
                sg.update(zoom=sh.get("zoom", zc["tight"]), move=sh.get("move"), to=sh.get("to"))
                tight = sg["zoom"] > 1.05
            else:
                tight = not tight
                sg.update(zoom=zc["tight"] if tight else zc["wide"], move=None, to=None)

    def _best_split(self, lo, hi, mid):
        best, score = None, -1
        for w1, w2 in zip(self.kept_words, self.kept_words[1:]):
            t = (w1["e"] + w2["s"]) / 2
            if lo < t < hi:
                gap = w2["s"] - w1["e"]
                sc = gap + (0.4 if re.search(r"[.,?!]$", w1["w"].strip()) else 0) - abs(t - mid) * 0.05
                if sc > score:
                    best, score = snap(t), sc
        return best

    # -- timeline mapping
    @property
    def tail_dur(self):
        return sum(t["dur"] for t in self.cfg.get("tail", []))

    def out_time(self, t):
        o = 0.0
        for sg in self.segments:
            if t < sg["a"]:
                return o
            if t <= sg["b"]:
                return o + t - sg["a"]
            o += sg["b"] - sg["a"]
        return o

    @property
    def duration(self):
        return sum(sg["b"] - sg["a"] for sg in self.segments)

    def in_kept(self, t):
        return any(sg["a"] <= t <= sg["b"] for sg in self.segments)


# ---------------------------------------------------------------- captions

def parse_markup(text):
    """Caption / card markup -> tokens.

      plain words      captions: bold white sans; cards: Montserrat Medium
      *words*          italic serif (Cormorant Garamond)
      [WORDS]          key words: captions big yellow caps; cards bold (black) or yellow serif (white)
      ~words~          cards only: small spaced-out label, e.g. ~Step 1~
      |                force a new caption chunk
      /                force a new line (only on its own, so URLs keep their slashes)
    """
    toks, chunk_br, line_br, group = [], False, False, 0
    for m in re.finditer(r"\[[^\]]+\]|\*[^*]+\*|~[^~]+~|\||(?<!\S)/(?!\S)|[^\s\[\]*~|]+", text):
        s = m.group(0)
        if s == "|":
            chunk_br = True
            continue
        if s == "/":
            line_br = True
            continue
        style, words = {"[": "key", "*": "italic", "~": "label"}.get(s[0], "bold"), None
        words = s[1:-1].split() if style != "bold" else [s]
        group += 1
        for j, w in enumerate(words):
            toks.append(dict(text=w, style=style, group=group,
                             chunk_br=chunk_br and j == 0, line_br=line_br and j == 0))
        chunk_br = line_br = False
    return toks


def align(tokens, words):
    """Give each markup token a time from the transcript (difflib alignment)."""
    a = [norm(t["text"]) for t in tokens]
    b = [norm(w["w"]) for w in words]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                tokens[i1 + k]["s"], tokens[i1 + k]["e"] = words[j1 + k]["s"], words[j1 + k]["e"]
                tokens[i1 + k]["heard"] = words[j1 + k]["w"]
        elif op == "replace":
            s, e = words[j1]["s"], words[j2 - 1]["e"]
            n = i2 - i1
            for k in range(n):
                tokens[i1 + k]["s"] = s + (e - s) * k / n
                tokens[i1 + k]["e"] = s + (e - s) * (k + 1) / n
    # tokens the transcript didn't have: place them between their matched neighbours,
    # or drop them when they sit outside the footage used (e.g. a reel cut from a longer edit)
    for i, t in enumerate(tokens):
        if "s" not in t:
            prev = next((tokens[j]["e"] for j in range(i - 1, -1, -1) if "s" in tokens[j] and not tokens[j].get("guess")), None)
            nxt = next((tokens[j]["s"] for j in range(i + 1, len(tokens)) if "s" in tokens[j]), None)
            if prev is not None and nxt is not None and nxt - prev < 2.0:
                t["s"] = t["e"] = prev
                t["guess"] = True
    return [t for t in tokens if "s" in t]


def chunk(tokens):
    """Split tokens into caption chunks. Hand-placed '|' breaks are respected; long
    unbroken runs are split automatically (sentence ends, key words, size, time)."""
    manual = any(t["chunk_br"] for t in tokens)
    max_words = 5 if manual else 3
    chunks, cur = [], []
    for i, t in enumerate(tokens):
        if cur:
            prev = cur[-1]
            words_in = len(cur)
            brk = (t["chunk_br"]
                   or re.search(r"[.?!:;]$", prev["text"])
                   or (not manual and re.search(r",$", prev["text"]) and words_in >= 2)
                   or (prev["style"] == "key" and t["style"] != "key")
                   or (words_in >= max_words and t["group"] != prev["group"] and t["style"] != "key")
                   or t["s"] - prev["e"] > 0.6
                   or t["e"] - cur[0]["s"] > 2.4)
            if brk:
                chunks.append(cur)
                cur = []
        cur.append(t)
    if cur:
        chunks.append(cur)
    return chunks


def display(text, style, card=False):
    if not card:
        text = re.sub(r"[.,;:]+$", "", text)
    if style.startswith("warm"):
        return text.upper() if style == "warm_label" else text
    return text.upper() if style in ("key", "card_label") and not (card and style == "key") else text


TRACKING = {"card_label": 8, "warm_label": 6}


class Line:
    """One line of text made of runs; each run is consecutive tokens in one style."""

    def __init__(self, card=False):
        self.runs, self.card = [], card

    def add(self, tok, style, size):
        if not self.runs or self.runs[-1]["style"] != style:
            self.runs.append(dict(style=style, font=Font.get(style), size=size, toks=[]))
        self.runs[-1]["toks"].append(tok)

    @property
    def toks(self):
        return [t for r in self.runs for t in r["toks"]]

    def run_text(self, r):
        return " ".join(display(t["text"], r["style"], self.card) for t in r["toks"])

    def width(self):
        w = 0
        for i, r in enumerate(self.runs):
            txt = self.run_text(r) + (" " if i < len(self.runs) - 1 else "")
            w += r["font"].width(txt, r["size"]) + TRACKING.get(r["style"], 0) * len(txt)
        return w

    def extents(self):
        ex = [r["font"].extents(self.run_text(r) or "x", r["size"]) for r in self.runs]
        return max(e[0] for e in ex), max(e[1] for e in ex)

    def box_below(self):
        return max(r["font"].box_below_baseline(r["size"]) for r in self.runs)

    @property
    def size(self):
        return max(r["size"] for r in self.runs)


def layout_lines(tokens, styles, sizes, maxw, card=False):
    """Captions: a new line whenever the style changes (the stacked tiers).
    Cards: lines break only at '/', styles mix within a line. Over-wide lines are
    shrunk (key words) or wrapped."""
    lines = []
    for t in tokens:
        st = styles(t["style"])
        new_line = (not lines or t["line_br"]
                    or (not card and lines[-1].runs[-1]["style"] != st))
        if new_line:
            lines.append(Line(card))
        lines[-1].add(t, st, sizes[st])
    out = []
    for ln in lines:
        w = ln.width()
        if w <= maxw:
            out.append(ln)
        elif len(ln.runs) == 1 and ln.runs[0]["style"] == "key" and w * 0.6 <= maxw:
            ln.runs[0]["size"] *= maxw / w
            out.append(ln)
        else:  # wrap greedily
            cur = Line(card)
            for r in ln.runs:
                for t in r["toks"]:
                    trial = Line(card)
                    for rr in cur.runs:
                        for tt in rr["toks"]:
                            trial.add(tt, rr["style"], rr["size"])
                    trial.add(t, r["style"], r["size"])
                    if cur.runs and trial.width() > maxw:
                        out.append(cur)
                        cur = Line(card)
                    cur.add(t, r["style"], r["size"])
            out.append(cur)
    return out


def stack(lines, bottom_baseline, gap_ratio=0.16):
    """Baselines for lines stacked upwards from the bottom one."""
    y = bottom_baseline
    for ln in reversed(lines):
        top, desc = ln.extents()
        ln.baseline, ln.top, ln.desc = y, y - top, desc
        y = ln.top - ln.size * gap_ratio
    # make room for descenders of the line above
    for i in range(len(lines) - 1):
        upper, lower = lines[i], lines[i + 1]
        clash = upper.baseline + upper.desc - (lower.top - lower.size * 0.05)
        if clash > 0:
            for ln in lines[:i + 1]:
                ln.baseline -= clash
                ln.top -= clash
    return lines


def ass_time(t):
    t = max(0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ass_header(W, H):
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat ExtraBold,80,&H00FFFFFF,&H00FFFFFF,&H70000000,&H00000000,0,0,0,0,100,100,0,0,1,3,0,2,0,0,0,1
Style: Box,DM Sans,64,&H00000000,&H00000000,&H00FFFFFF,&H00FFFFFF,1,0,0,0,100,100,0,0,3,20,0,2,0,0,0,1
Style: Card,Montserrat Medium,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def line_event(ln, x, revealed, new, start, end, layer, style, base_tags, colours, rise=0, dy=0):
    """One ASS event drawing a line; tokens past `revealed` are invisible (they keep
    their space so the layout doesn't shift), token `new` animates in."""
    parts, k = [], 0
    for r in ln.runs:
        f = r["font"]
        head = (rf"\fn{f.family}\fs{r['size']:.0f}\b{f.b}\i{f.i}"
                rf"\fsp{TRACKING.get(r['style'], 0)}{colours.get(r['style'], '')}")
        words = []
        for t in r["toks"]:
            word = display(t["text"], r["style"], ln.card)
            if k >= revealed:
                tags = r"\alpha&HFF&"
            elif k == new and r["style"] == "key":
                tags = r"\fscx88\fscy88\t(0,110,\fscx100\fscy100)"
            elif k == new:
                tags = r"\alpha&HFF&\t(0,70,\alpha&H00&)"
            else:
                tags = ""
            words.append(("{" + tags + "}" if tags else "") + word)
            k += 1
        parts.append("{" + head + "}" + " ".join(words))
    y = ln.baseline + ln.box_below() + dy
    if rise:
        lead = rf"{{\an2\move({x:.0f},{y + rise:.0f},{x:.0f},{y:.0f},0,320){base_tags}}}"
    else:
        lead = rf"{{\an2\pos({x:.0f},{y:.0f}){base_tags}}}"
    return f"Dialogue: {layer},{ass_time(start)},{ass_time(end)},{style},,0,0,0,,{lead}{' '.join(parts)}\n"


CAPTION_STYLES = {"bold": "bold", "italic": "italic", "key": "key", "label": "bold"}


def caption_events(edit, card_spans):
    if is_warm(edit):
        return warm_caption_events(edit, card_spans)
    F = edit.F
    W = F["W"]
    toks = align(parse_markup(edit.cfg.get("captions", "")), edit.kept_words)
    if not toks:
        return ""
    # options (30 Nov, VSL style samples): caption_scale, italic_scale, key_colour ("yellow"/"white"),
    # reveal ("word" builds word by word; "phrase" shows each chunk at once), caption_base (baseline px)
    cs = edit.cfg.get("caption_scale", 1.0)
    sizes = dict(italic=F["italic"] * cs * edit.cfg.get("italic_scale", 1.0), bold=F["bold"] * cs, key=F["key"] * cs)
    colours = dict(key=rf"\1c{YELLOW}") if edit.cfg.get("key_colour", "yellow") == "yellow" else {}
    base = edit.cfg.get("caption_base", F["cap_base"])
    phrase = edit.cfg.get("reveal", "word") == "phrase"
    shadow = r"\bord3\3c&H000000&\3a&H90&\blur4"
    if edit.cfg.get("caption_fade"):  # soft fade in/out per phrase (luxury samples)
        shadow += r"\fad(110,0)"  # fade in only: phrases are short, a fade out flickers
    # "caption_map": token style -> FONT_STYLES name (e.g. plain words in Montserrat Medium, key words in
    # Cormorant italic); "caption_sizes": px for the mapped styles (scaled by caption_scale)
    cmap = edit.cfg.get("caption_map")
    style_of = (lambda st: cmap.get(st, CAPTION_STYLES.get(st))) if cmap else CAPTION_STYLES.get
    for k, v in edit.cfg.get("caption_sizes", {}).items():
        sizes[k] = v * cs
    ev, timed = [], []
    for ch in chunk(toks):
        if any(edit.in_kept(t["s"]) or edit.in_kept(t["e"]) for t in ch):
            timed.append(ch)
    for n, ch in enumerate(timed):
        lines = stack(layout_lines(ch, style_of, sizes, W * F["cap_maxw"]), base)
        order = [t for ln in lines for t in ln.toks]
        reveal_at = [edit.out_time(t["s"]) for t in order]
        start = reveal_at[0]
        nxt = edit.out_time(timed[n + 1][0]["s"]) if n + 1 < len(timed) else edit.out_time(ch[-1]["e"]) + 0.6
        # hold briefly after the last word, but never past the start of the next caption
        end = min(max(edit.out_time(ch[-1]["e"]) + 0.7, start + 0.35), nxt)
        for k in range(len(order)):
            if phrase and k:
                break
            s = max(start, reveal_at[k])
            e = end if phrase else (reveal_at[k + 1] if k + 1 < len(order) else end)
            e = max(min(e, end), s)
            for a, b in card_spans:  # no captions over cards
                if s < b and e > a:
                    if s >= a:
                        s = b
                    else:
                        e = a
            if e - s < 0.04:
                continue
            seen = 0
            for ln in lines:
                cnt = len(ln.toks)
                revealed = cnt if phrase else max(0, min(cnt, k + 1 - seen))
                new = -1 if phrase else (k - seen if 0 <= k - seen < cnt else -1)
                if revealed:
                    ev.append(line_event(ln, W / 2, revealed, new, s, e, 1, "Cap", shadow, colours))
                seen += cnt
    return "".join(ev)


def card_events(edit):
    if is_warm(edit):
        return warm_card_events(edit)
    F = edit.F
    W, H = F["W"], F["H"]
    ev, spans = [], []
    for c in edit.cfg.get("cards", []):
        a, b = edit.out_time(c["from"]), edit.out_time(c["to"])
        if b - a < 0.3:
            continue
        black = c.get("style", "black") == "black"
        spans.append((a, b, "black" if black else "white"))
        bg, fg = ("&H000000&", "&HFFFFFF&") if black else ("&HFFFFFF&", "&H000000&")
        ev.append(f"Dialogue: 5,{ass_time(a)},{ass_time(b)},Card,,0,0,0,,"
                  rf"{{\an7\pos(0,0)\p1\bord0\shad0\1c{bg}}}m 0 0 l {W} 0 {W} {H} 0 {H}{{\p0}}" "\n")
        key = "card_key_black" if black else "card_key_white"
        styles = {"bold": "card_plain", "italic": "card_italic", "key": key, "label": "card_label"}.get
        sizes = dict(card_plain=F["card_plain"], card_italic=F["card_italic"], card_label=F["card_label"],
                     card_key_black=F["card_key"], card_key_white=F["card_italic"] * 1.1)
        lines = stack(layout_lines(parse_markup(c["text"]), styles, sizes, W * 0.8, card=True), 0,
                      gap_ratio=0.24 if len(parse_markup(c["text"])) < 12 else 0.5)  # lists need air
        labelled = len(lines) > 1 and all(r["style"] == "card_label" for r in lines[0].runs)
        if labelled:  # breathing room for the hairline under the label
            lines[0].baseline -= F["card_label"] * 0.9
            lines[0].top -= F["card_label"] * 0.9
        top, bottom = lines[0].top, lines[-1].baseline + lines[-1].desc
        shift = H / 2 - (top + bottom) / 2 - H * 0.02
        for ln in lines:
            ln.baseline += shift
            ln.top += shift
        colours = {"card_key_white": rf"\1c{fg}",
                   "card_plain": rf"\1c{fg}", "card_italic": rf"\1c{fg}",
                   "card_key_black": rf"\1c{fg}", "card_label": rf"\1c{fg}\1a&H50&"}
        # a fine hairline between a label and the headline under it
        if labelled:
            y = (lines[0].baseline + lines[0].desc + lines[1].top) / 2
            rw = F["card_label"] * 1.6
            ev.append(f"Dialogue: 6,{ass_time(a)},{ass_time(b)},Card,,0,0,0,,"
                      rf"{{\an7\pos({W / 2 - rw / 2:.0f},{y:.0f})\p1\bord0\shad0\1c{fg}\1a&H70&}}"
                      f"m 0 0 l {rw:.0f} 0 {rw:.0f} 2 0 2{{\\p0}}\n")
        build = c.get("build", True)
        step = min(0.45, (b - a) * 0.5 / max(1, len(lines))) if build else 0
        for i, ln in enumerate(lines):
            tags = r"\bord0\shad0" + (r"\fad(140,0)" if i and build else "")
            ev.append(line_event(ln, W / 2, len(ln.toks), -1, a + i * step, b, 6, "Card", tags, colours))
    return "".join(ev), spans


def title_events(edit):
    """Hook title over the opening seconds: {"text": markup, "dur": seconds}.
    Write key words in capitals; titles keep the author's case."""
    if is_warm(edit):
        return warm_title_events(edit)
    ti = edit.cfg.get("title_card")
    if not ti:
        return ""
    F = edit.F
    W, H = F["W"], F["H"]
    styles = {"bold": "bold", "italic": "italic", "key": "key", "label": "card_label"}.get
    sizes = dict(bold=F["bold"], italic=F["italic"] * 1.05, key=F["key"] * 0.7, card_label=F["card_label"])
    # sits where the captions go; captions start once it's gone
    lines = stack(layout_lines(parse_markup(ti["text"]), styles, sizes, W * F["cap_maxw"], card=True),
                  F["cap_base"], gap_ratio=0.18)
    colours = dict(key=rf"\1c{YELLOW}")
    dur = ti.get("dur", 3.0)
    tags = r"\bord3\3c&H000000&\3a&H90&\blur4\fad(120,200)"
    return "".join(line_event(ln, W / 2, len(ln.toks), -1, 0, dur, 4, "Cap", tags, colours) for ln in lines)


# ---------------------------------------------------------------- warm look (STYLE_WARM.md)

def is_warm(edit):
    return edit.cfg.get("look", "house") == "warm"


def clip_spans(s, e, spans):
    """Trim [s, e] so it doesn't overlap any (a, b) span."""
    for a, b in spans:
        if s < b and e > a:
            if s >= a:
                s = b
            else:
                e = a
    return s, e


def warm_caption_events(edit, hide):
    """One line of 2-4 words in DM Sans SemiBold, white, soft shadow, shown a phrase at a
    time in the lower middle of the frame. Case is kept as written; no colour accents."""
    F = edit.F
    W = F["W"]
    toks = align(parse_markup(edit.cfg.get("captions", "")), edit.kept_words)
    if not toks:
        return ""
    for t in toks:
        t["text"] = re.sub(r"[.,;:]+$", "", t["text"])
    sizes = {"warm_cap": F["wcap"]}
    timed = [ch for ch in chunk(toks) if any(edit.in_kept(t["s"]) or edit.in_kept(t["e"]) for t in ch)]
    ev = []
    for n, ch in enumerate(timed):
        lines = stack(layout_lines(ch, lambda st: "warm_cap", sizes, W * 0.8, card=True),
                      F["wcap_base"], gap_ratio=0.14)
        start = edit.out_time(ch[0]["s"])
        nxt = edit.out_time(timed[n + 1][0]["s"]) if n + 1 < len(timed) else edit.out_time(ch[-1]["e"]) + 0.6
        end = min(max(edit.out_time(ch[-1]["e"]) + 0.45, start + 0.4), nxt)
        s, e = clip_spans(start, end, hide)
        if e - s < 0.08:
            continue
        for ln in lines:
            n_t = len(ln.toks)
            ev.append(line_event(ln, W / 2, n_t, -1, s, e, 1, "Cap",
                                 r"\bord0\shad0\1c&H000000&\1a&H70&\blur9\fad(60,0)", {}, dy=4))
            ev.append(line_event(ln, W / 2, n_t, -1, s, e, 2, "Cap",
                                 r"\bord0\shad0\1c&HFFFFFF&\fad(60,0)", {}))
    return "".join(ev)


NUM_RE = re.compile(r"^([£$€]?)(\d[\d,]*)(\.\d+)?([%kKmM]?|bn)?$")


def count_frames(text, dur=0.75):
    """Count-up for a figure: [(t, shown text)], ending exactly on `text`."""
    m = NUM_RE.match(text)
    if not m:
        return [(0, text)]
    pre, whole, dec, suf = m.group(1), m.group(2), m.group(3) or "", m.group(4) or ""
    target = float(whole.replace(",", "") + dec)
    places = len(dec) - 1 if dec else 0
    out, steps = [], max(2, round(dur * FPS))
    for i in range(steps):
        p = i / steps
        v = target * (1 - (1 - p) ** 3)  # ease out
        num = f"{v:,.{places}f}" if "," in whole or target >= 10000 else f"{v:.{places}f}"
        out.append((i / FPS, f"{pre}{num}{dec[:0]}{suf}"))
    out.append((steps / FPS, text))
    return out


def grid_path(W, H, step):
    p = []
    for x in range(step // 2, W, step):
        p.append(f"m {x} 0 l {x + 1} 0 l {x + 1} {H} l {x} {H}")
    for y in range(step // 2, H, step):
        p.append(f"m 0 {y} l {W} {y} l {W} {y + 1} l 0 {y + 1}")
    return " ".join(p)


def round_rect(x, y, w, h, r):
    k = r * 0.45
    return (f"m {x + r} {y} l {x + w - r} {y} b {x + w - k} {y} {x + w} {y + k} {x + w} {y + r} "
            f"l {x + w} {y + h - r} b {x + w} {y + h - k} {x + w - k} {y + h} {x + w - r} {y + h} "
            f"l {x + r} {y + h} b {x + k} {y + h} {x} {y + h - k} {x} {y + h - r} "
            f"l {x} {y + r} b {x} {y + k} {x + k} {y} {x + r} {y}")


def warm_card_events(edit):
    """Full-screen warm cards: near-black with a faint grid; a small spaced label, cream
    headline or a large figure that counts up. "panel": true puts the text on a cream paper
    panel with a soft shadow (dark ink). Lines fade and rise in, one after another.
      markup: ~LABEL~  *headline*  [FIGURE or big words]  plain = supporting line"""
    F = edit.F
    W, H = F["W"], F["H"]
    ev, spans = [], []
    for c in edit.cfg.get("cards", []):
        a, b = edit.out_time(c["from"]), edit.out_time(c["to"])
        if b - a < 0.3:
            continue
        spans.append((a, b, "black"))
        panel = c.get("panel", False)
        ev.append(f"Dialogue: 5,{ass_time(a)},{ass_time(b)},Card,,0,0,0,,"
                  rf"{{\an7\pos(0,0)\p1\bord0\shad0\1c{WARM['bg']}}}m 0 0 l {W} 0 {W} {H} 0 {H}{{\p0}}" "\n")
        ev.append(f"Dialogue: 5,{ass_time(a)},{ass_time(b)},Card,,0,0,0,,"
                  rf"{{\an7\pos(0,0)\p1\bord0\shad0\1c{WARM['grid']}\1a&HF3&}}{grid_path(W, H, round(W / 22))}{{\p0}}" "\n")
        styles = {"bold": "warm_body", "italic": "warm_head", "key": "warm_num", "label": "warm_label"}.get
        sizes = dict(warm_body=F["wcard_body"], warm_head=F["wcard_head"], warm_num=F["wcard_num"],
                     warm_label=F["wcard_label"])
        toks = parse_markup(c["text"])
        maxw = W * (0.66 if panel else 0.82)
        lines = stack(layout_lines(toks, styles, sizes, maxw, card=True), 0, gap_ratio=0.6)
        if len(lines) > 1 and all(r["style"] == "warm_label" for r in lines[0].runs):
            lines[0].baseline -= F["wcard_label"] * 0.8
            lines[0].top -= F["wcard_label"] * 0.8
        top, bottom = lines[0].top, lines[-1].baseline + lines[-1].desc
        shift = H / 2 - (top + bottom) / 2 - H * 0.03
        for ln in lines:
            ln.baseline += shift
            ln.top += shift
        ink = WARM["ink"] if panel else WARM["cream"]
        colours = {"warm_body": rf"\1c{ink}\1a&H20&", "warm_head": rf"\1c{ink}", "warm_num": rf"\1c{ink}",
                   "warm_label": rf"\1c{WARM['ink'] if panel else WARM['label']}"}
        if panel:
            pw = max(ln.width() for ln in lines) + W * 0.12
            ph = (bottom - top) + W * 0.17
            px, py = W / 2 - pw / 2, H / 2 - H * 0.03 - ph / 2
            r = W * 0.025
            ev.append(f"Dialogue: 5,{ass_time(a)},{ass_time(b)},Card,,0,0,0,,"
                      rf"{{\an7\move(0,{H * 0.02:.0f},0,{H * 0.012:.0f},0,320)\p1\bord0\shad0\1c&H000000&\1a&H50&\blur24\fad(180,0)}}"
                      f"{round_rect(px, py, pw, ph, r)}{{\\p0}}\n")
            ev.append(f"Dialogue: 5,{ass_time(a)},{ass_time(b)},Card,,0,0,0,,"
                      rf"{{\an7\move(0,{H * 0.012:.0f},0,0,0,320)\p1\bord0\shad0\1c{WARM['paper']}\fad(180,0)}}"
                      f"{round_rect(px, py, pw, ph, r)}{{\\p0}}\n")
        step = min(0.35, (b - a) * 0.4 / max(1, len(lines)))
        for i, ln in enumerate(lines):
            t0 = a + (0.15 if panel else 0) + i * step
            tags = r"\bord0\shad0\fad(200,0)"
            single = len(ln.runs) == 1 and len(ln.toks) == 1 and ln.runs[0]["style"] == "warm_num"
            if single and c.get("count", True) and NUM_RE.match(ln.toks[0]["text"]):
                fr = count_frames(ln.toks[0]["text"])
                orig = ln.toks[0]["text"]
                for j, (dt, shown) in enumerate(fr):
                    s0 = t0 + dt
                    s1 = t0 + fr[j + 1][0] if j + 1 < len(fr) else b
                    ln.toks[0]["text"] = shown
                    tg = r"\bord0\shad0" + (r"\fad(120,0)" if j == 0 else "") + (r"\blur1.5" if j < len(fr) - 1 else "")
                    ev.append(line_event(ln, W / 2, 1, -1, s0, s1, 6, "Card", tg, colours))
                ln.toks[0]["text"] = orig
            else:
                ev.append(line_event(ln, W / 2, len(ln.toks), -1, t0, b, 6, "Card", tags, colours, rise=18))
    return "".join(ev), spans


def warm_title_events(edit):
    """Hook title: bold black DM Sans on white boxes, one box per line, over the opening."""
    ti = edit.cfg.get("title_card")
    if not ti:
        return ""
    F = edit.F
    W = F["W"]
    sizes = {"warm_title": F["wcap"] * 1.4}
    toks = parse_markup(ti["text"])
    lines = stack(layout_lines(toks, lambda st: "warm_title", sizes, W * 0.84, card=True),
                  F["wcap_base"] - F["wcap"] * 0.6, gap_ratio=0.62)
    dur = ti.get("dur", 2.5)
    return "".join(line_event(ln, W / 2, len(ln.toks), -1, 0, dur, 4, "Box", r"\fad(0,150)", {}) for ln in lines)


# ---------------------------------------------------------------- render

def base_window(edit):
    sw, sh = probe_size(edit.src)
    if edit.fmt == "16x9":
        return 0, 0, sw, sh
    bw = sh * edit.F["W"] / edit.F["H"]  # the output's own shape (was 9:16 for every tall format, which
                                          # stretched 4:5 renders 1.42x wide: Jake, 5 Dec 2026)
    ax = edit.cfg.get("anchor", [sw / 2, sh / 3])[0]
    x0 = min(max(0, ax - bw / 2), sw - bw)
    return x0, 0, bw, sh


def probe_size(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height", "-of", "csv=p=0", path])
    w, h = r.stdout.strip().split(",")
    return int(w), int(h)


def segment_filter(edit, sg, draft):
    F = edit.F
    OW, OH = F["W"], F["H"]
    x0, y0, bw, bh = base_window(edit)
    sw, sh = probe_size(edit.src)
    anc = edit.cfg.get("anchor", [sw / 2, sh / 3])
    ax, ay = (anc[0] - x0) / bw, (anc[1] - y0) / bh
    grade = edit.cfg.get("grade", WARM_GRADE if is_warm(edit) else DEFAULT_GRADE)
    z0 = sg["zoom"]
    move = sg.get("move")
    sharpen = "unsharp=5:5:0.45:5:5:0" if not draft else "null"
    if not move:
        cw, chh = bw / z0, bh / z0
        cx, cy = x0 + ax * bw * (1 - 1 / z0), y0 + ay * bh * (1 - 1 / z0)
        return (f"{grade},crop={cw:.2f}:{chh:.2f}:{cx:.2f}:{cy:.2f},"
                f"scale={OW}:{OH}:flags=lanczos,{sharpen},setsar=1")
    z1 = sg.get("to") or (z0 + (0.06 if move == "push" else 0.25 if move == "pop" else -0.25))
    n = round((sg["b"] - sg["a"]) * FPS)
    span = n - 1 if move == "push" else max(1, round(0.4 * FPS))
    p = f"min(1,on/{span})"
    ease = f"({p})*({p})*(3-2*({p}))"
    z = f"{z0}+({z1}-{z0})*{ease}"
    pw, ph = OW * 2, OH * 2  # oversample so zoompan's integer offsets don't judder
    return (f"{grade},crop={bw:.2f}:{bh:.2f}:{x0:.2f}:{y0:.2f},scale={pw}:{ph}:flags=lanczos,"
            f"zoompan=z='{z}':x='{ax}*iw*(1-1/zoom)':y='{ay}*ih*(1-1/zoom)':d=1:s={OW}x{OH}:fps={FPS},"
            f"{sharpen},setsar=1")


def render_segment(edit, i, sg, tmp, draft):
    out = os.path.join(tmp, f"seg{i:04d}.mp4")
    n = round((sg["b"] - sg["a"]) * FPS)
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{sg['a']:.3f}", "-i", edit.src, "-an",
         "-vf", segment_filter(edit, sg, draft), "-r", str(FPS), "-frames:v", str(n),
         "-c:v", "libx264", "-preset", "ultrafast" if draft else "veryfast", "-crf", "12",
         "-pix_fmt", "yuv420p", out])
    return out


def render_audio(edit, tmp):
    raw = os.path.join(tmp, "src.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", edit.src, "-vn", "-ac", "2", "-ar", str(SR), raw])
    with wave.open(raw) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32)
    fade = int(0.012 * SR)
    ramp = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
    parts = []
    for sg in edit.segments:
        p = a[round(sg["a"] * SR):round(sg["b"] * SR)].copy()
        want = round((sg["b"] - sg["a"]) * SR)
        if len(p) < want:
            p = np.vstack([p, np.zeros((want - len(p), 2), np.float32)])
        p[:fade] *= ramp
        p[-fade:] *= ramp[::-1]
        parts.append(p)
    if edit.tail_dur:
        parts.append(np.zeros((round(edit.tail_dur * SR), 2), np.float32))
    cut = os.path.join(tmp, "cut.wav")
    with wave.open(cut, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.clip(np.vstack(parts), -32768, 32767).astype(np.int16).tobytes())
    out = os.path.join(tmp, "audio.wav")
    a = edit.cfg.get("audio", {})
    voice.process(cut, out, a.get("preset", "clean"), a.get("pitch", 0))
    if edit.cfg.get("music"):
        mixed = os.path.join(tmp, "mix.wav")
        m = dict(edit.cfg["music"])
        if edit.tail_dur:
            m.setdefault("tail_lift", 9.0)
            m["lift_at"] = edit.duration
        voice.mix_music(out, mixed, m)
        out = mixed
    return out


IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp")


def broll_spans(edit):
    """B-roll inserts mapped to the output timeline: (out_start, duration, spec)."""
    spans = []
    for b in edit.cfg.get("broll", []):
        a, e = edit.out_time(b["from"]), edit.out_time(b["to"])
        if e - a >= 0.4:
            spans.append((snap(a), snap(e - a, up=True), b))
    return spans


SIDE_GAP = 4  # white hairline between the talking head and portrait B-roll


def side_width(W, H):
    """Width of a 9:16 panel at full frame height (even)."""
    return 2 * round(H * 9 / 32)


def stack_height(W):
    """Height of 16:9 footage at full frame width (even)."""
    return 2 * round(W * 9 / 32)


def side_captions(caps, sides, W, H):
    """Move caption events that start during a side-by-side span to the centre of Jake's panel."""
    cx = (W - side_width(W, H) - SIDE_GAP) / 2

    def secs(t):
        h, m, x = t.split(":")
        return int(h) * 3600 + int(m) * 60 + float(x)

    out = []
    for ln in caps.splitlines(keepends=True):
        f = ln.split(",", 9)
        if ln.startswith("Dialogue:") and any(a - 0.05 <= secs(f[1]) < b for a, b in sides):
            ln = re.sub(r"\\pos\(([\d.]+),", lambda mo: f"\\pos({cx:.0f},", ln)
            ln = re.sub(r"\\move\(([\d.]+),([\d.]+),([\d.]+),",
                        lambda mo: f"\\move({cx:.0f},{mo.group(2)},{cx:.0f},", ln)
        out.append(ln)
    return "".join(out)


def render_broll(edit, i, a, dur, b, tmp, draft):
    """One B-roll insert rendered at the output size and frame rate.
    Video: cropped to fill the frame ("focus": [fx, fy] picks the area, 0-1).
    Image: fills the frame with a slow push-in (or "move": "none")."""
    W, H = edit.F["W"], edit.F["H"]
    src = edit._p(b["file"])
    n = round(dur * FPS)
    fx, fy = b.get("focus", [0.5, 0.5])
    out = os.path.join(tmp, f"broll{i:03d}.mp4")
    cover = (f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase:flags=lanczos,"
             f"crop={W * 2}:{H * 2}:(iw-{W * 2})*{fx}:(ih-{H * 2})*{fy}")
    if b.get("graphic"):  # designed full-screen art: fit, never crop; hold the last frame
        pad = b.get("pad", "white")
        fit = (f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,"
               f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color={pad},setsar=1")
        if src.lower().endswith(IMAGE_EXT):
            cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", src]
            vf = f"{fit},format=yuv420p"
        else:
            cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(b.get("start", 0)), "-i", src, "-an"]
            vf = f"fps={FPS},{fit},tpad=stop_mode=clone:stop_duration={dur + 1:.2f},format=yuv420p"
        run(cmd + ["-vf", vf, "-frames:v", str(n), "-c:v", "libx264",
                   "-preset", "ultrafast" if draft else "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", out])
        return out
    if b.get("side") or b.get("stack"):  # beside Jake (portrait) or above him (landscape on a tall frame)
        pw, ph = (side_width(W, H), H) if b.get("side") else (W, stack_height(W))
        vf = (f"scale={pw}:{ph}:force_original_aspect_ratio=increase:flags=lanczos,"
              f"crop={pw}:{ph}:(iw-{pw})*{fx}:(ih-{ph})*{fy},fps={FPS},setsar=1,format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y"] + ([] if src.lower().endswith(IMAGE_EXT) else
                                                  ["-ss", str(b.get("start", 0))]) + ["-i", src, "-an"]
        if src.lower().endswith(IMAGE_EXT):
            cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", src]
        run(cmd + ["-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "ultrafast" if draft else "veryfast",
                   "-crf", "14", "-pix_fmt", "yuv420p", out])
        return out
    if src.lower().endswith(IMAGE_EXT):
        move = b.get("move", "push")
        z1 = 1.0 if move == "none" else b.get("zoom", 1.08)
        t = f"on/{max(1, n - 1)}"
        e = f"({t})*({t})*(3-2*({t}))"  # eased, so the move starts and settles gently
        if move == "pull":    # starts close, eases out to the full frame
            z, x = f"{z1}-({z1}-1)*{e}", "iw/2-(iw/zoom/2)"
        elif move == "pan":   # held slightly close, drifts left to right (or "dir": -1)
            d = b.get("dir", 1)
            z, x = f"{z1}", f"(iw-iw/zoom)*({'' if d > 0 else '1-'}{e})"
        else:                 # push: slow, steady push-in to "zoom" (as on earlier videos)
            z, x = f"1+({z1}-1)*{t}", "iw/2-(iw/zoom/2)"
        vf = (f"{cover},zoompan=z='{z}':x='{x}':y='ih/2-(ih/zoom/2)':"
              f"d={n}:s={W}x{H}:fps={FPS},setsar=1")
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", src]
    else:
        vf = f"{cover},scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(b.get("start", 0)), "-i", src, "-an"]
    shade = edit.cfg.get("broll_shade", 0)
    if shade:  # soft dark fade over the bottom of bright photos so white captions stay readable
        from PIL import Image
        grad = os.path.join(tmp, f"shade_{W}x{H}_{shade}.png")
        if not os.path.exists(grad):
            g = Image.new("RGBA", (W, H))
            top = int(H * 0.5)
            for y in range(top, H):
                t = (y - top) / (H - top)
                a = int(255 * shade * t * t * (3 - 2 * t))
                g.paste((0, 0, 0, a), (0, y, W, y + 1))
            g.save(grad)
        cmd += ["-i", grad]
        args = ["-filter_complex", f"[0:v]{vf}[v];[v][1:v]overlay=0:0:format=auto,format=yuv420p"]
    else:
        args = ["-vf", vf]
    run(cmd + args + ["-frames:v", str(n), "-c:v", "libx264", "-preset", "ultrafast" if draft else "veryfast",
               "-crf", "14", "-pix_fmt", "yuv420p", out])
    return out


def tail_files(edit, tmp, draft):
    """Graphics after the last word (proof roll, end card), each rendered at the output size."""
    out = []
    for k, t in enumerate(edit.cfg.get("tail", [])):
        b = dict(t, graphic=True)
        out.append(render_broll(edit, 900 + k, 0, t["dur"], b, tmp, draft))
    return out


def render(edit_path, out, draft=False):
    edit = Edit(edit_path)
    F = edit.F
    tmp = tempfile.mkdtemp(prefix="calibre_")
    try:
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
            segs = list(ex.map(lambda a: render_segment(edit, a[0], a[1], tmp, draft), enumerate(edit.segments)))
            audio_f = ex.submit(render_audio, edit, tmp)
            brolls = broll_spans(edit)
            broll_files = list(ex.map(lambda x: render_broll(edit, x[0], *x[1], tmp, draft), enumerate(brolls)))
            audio = audio_f.result()
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
        base = os.path.join(tmp, "base.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

        cards, spans = card_events(edit)
        ass = os.path.join(tmp, "subs.ass")
        ti = edit.cfg.get("title_card")
        gspans = [(a, a + d) for a, d, b in brolls if b.get("graphic")]
        hide = [(a, b) for a, b, _ in spans] + gspans + ([(0, ti.get("dur", 3.0))] if ti else [])
        caps = caption_events(edit, hide)
        sides = [(a, a + d) for a, d, b in brolls if b.get("side")]
        if sides:  # captions centred under Jake's panel while portrait B-roll sits beside him
            caps = side_captions(caps, sides, F["W"], F["H"])
        open(ass, "w").write(ass_header(F["W"], F["H"]) + caps + cards + title_events(edit))
        shutil.copy(ass, os.path.splitext(out)[0] + ".ass")

        def when(style=None):
            sel = [(a, b) for a, b, s in spans if style is None or s == style]
            if style is None:
                sel += gspans + [(edit.duration, edit.duration + 9999)]  # no watermark over graphics or the tail
            return "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in sel) or "0"

        W, H = F["W"], F["H"]
        wm, m = F["wm"], F["wm_margin"]
        # B-roll goes over the talking head, under captions, cards and logos
        fc, prev = "", "0:v"
        for k, (a, dur, b) in enumerate(brolls):
            if b.get("side"):  # Jake re-centred in the left panel, the portrait clip full height on the right
                pw = side_width(W, H)
                lw = W - pw - SIDE_GAP
                fc += (f"[{prev}]split[bm{k}][bs{k}];"
                       f"[bs{k}]trim=start={a:.3f}:duration={dur:.3f},setpts=PTS-STARTPTS,"
                       f"crop={lw}:{H}:{(W - lw) // 2}:0,pad={W}:{H}:0:0:color=white[bl{k}];"
                       f"[bl{k}][{5 + k}:v]overlay={W - pw}:0:eof_action=pass,setpts=PTS-STARTPTS+{a:.3f}/TB[br{k}];"
                       f"[bm{k}][br{k}]overlay=0:0:eof_action=pass:enable='between(t,{a:.3f},{a + dur - 0.001:.3f})'[bv{k}];")
                prev = f"bv{k}"
                continue
            if b.get("stack"):  # the footage full width on top, Jake's panel below a white hairline
                bh = stack_height(W)
                lh = H - bh - SIDE_GAP
                y0 = max(0, min(H - lh, round(b.get("stack_y", 0.42) * H - lh / 2)))
                fc += (f"[{prev}]split[bm{k}][bs{k}];"
                       f"[bs{k}]trim=start={a:.3f}:duration={dur:.3f},setpts=PTS-STARTPTS,"
                       f"crop={W}:{lh}:0:{y0},pad={W}:{H}:0:{bh + SIDE_GAP}:color=white[bl{k}];"
                       f"[bl{k}][{5 + k}:v]overlay=0:0:eof_action=pass,setpts=PTS-STARTPTS+{a:.3f}/TB[br{k}];"
                       f"[bm{k}][br{k}]overlay=0:0:eof_action=pass:enable='between(t,{a:.3f},{a + dur - 0.001:.3f})'[bv{k}];")
                prev = f"bv{k}"
                continue
            fc += (f"[{5 + k}:v]setpts=PTS-STARTPTS+{a:.3f}/TB[br{k}];"
                   f"[{prev}][br{k}]overlay=0:0:eof_action=pass:enable='between(t,{a:.3f},{a + dur - 0.001:.3f})'[bv{k}];")
            prev = f"bv{k}"
        fc += (f"[{prev}]subtitles={ass}:fontsdir={FONTS}[s];"
              f"[2:v]scale={wm}:-1,format=rgba,colorchannelmixer=aa=0.6[wm];"
              f"[3:v]scale={round(wm * 0.8)}:-1[cw];[4:v]scale={round(wm * 0.8)}:-1[cb];"
              f"[s][wm]overlay={W - wm - m}:{m}:enable='eq(0,{when()})'[a];"
              f"[a][cw]overlay=(W-w)/2:H-h-{m + 20}:enable='{when('black')}'[b];"
              f"[b][cb]overlay=(W-w)/2:H-h-{m + 20}:enable='{when('white')}'[v0]")
        cur = "v0"
        # transparent overlays (lower thirds, pointers) on top of captions
        ov = []
        for k, o_ in enumerate(edit.cfg.get("overlays", [])):
            a, e = edit.out_time(o_["from"]), edit.out_time(o_["to"])
            ov.append((a, e, edit._p(o_["file"]), o_.get("dy", 0)))
        n_in = 5 + len(broll_files)
        for k, (a, e, f, dy) in enumerate(ov):
            fc += (f";[{n_in + k}:v]scale={W}:-1:flags=lanczos,format=rgba[ov{k}];"
                   f"[{cur}][ov{k}]overlay=0:H-h+({dy}):enable='between(t,{a:.3f},{e:.3f})'[vo{k}]")
            cur = f"vo{k}"
        n_in += len(ov)
        tail = tail_files(edit, tmp, draft)
        D = edit.duration
        for k, f in enumerate(tail):
            fc += f";[{n_in + k}:v]setsar=1,fps={FPS},format=yuv420p[tl{k}]"
        if tail:
            fc += f";[{cur}]trim=duration={D:.3f},setpts=PTS-STARTPTS[vb];" + \
                  "".join(f"[{x}]" for x in ["vb"] + [f"tl{k}" for k in range(len(tail))]) + \
                  f"concat=n={len(tail) + 1}:v=1:a=0[vt]"
            cur = "vt"
            D += edit.tail_dur
        fc += f";[{cur}]null[v]"
        n_in += len(tail)
        maps, outro_in = ["-map", "[v]", "-map", "1:a"], []
        if edit.cfg.get("outro", True):
            o = n_in
            fc += (f";[v]trim=duration={D:.3f},setpts=PTS-STARTPTS[vm];"
                   f"[1:a]atrim=duration={D:.3f},asetpts=PTS-STARTPTS[am];"
                   f"[vm][am][{o}:v][{o}:a]concat=n=2:v=1:a=1[vo][ao]")
            maps, outro_in = ["-map", "[vo]", "-map", "[ao]"], ["-i", outro_clip(edit.fmt)]
        run(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", audio,
             "-i", os.path.join(LOGOS, "monogram-white.png"),
             "-i", os.path.join(LOGOS, "monogram-white.png"),
             "-i", os.path.join(LOGOS, "monogram-black.png"),
             *[x for f in broll_files for x in ("-i", f)],
             *[x for _, _, f, _ in ov for x in ("-loop", "1", "-framerate", str(FPS), "-i", f)],
             *[x for f in tail for x in ("-i", f)], *outro_in,
             "-filter_complex", fc, *maps,
             "-c:v", "libx264", "-preset", "veryfast" if draft else "slow", "-crf", "20" if draft else "17",
             "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
             "-movflags", "+faststart", "-shortest", out])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"rendered {out}  {edit.duration:.1f}s  {len(edit.segments)} segments"
          + ("  + outro" if edit.cfg.get("outro", True) else ""))


# ---------------------------------------------------------------- plan / stills

def plan(edit_path):
    edit = Edit(edit_path)
    print(f"source {edit.src}\nformat {edit.fmt}  output {edit.duration:.1f}s  "
          f"({len(edit.segments)} shots)\n")
    print("SHOTS  out_start  src_in-src_out  zoom")
    o = 0
    for sg in edit.segments:
        mv = f" {sg['move']}->{sg.get('to') or ''}" if sg.get("move") else ""
        print(f"  {o:7.2f}  {sg['a']:7.2f}-{sg['b']:7.2f}  {sg['zoom']:.2f}{mv}")
        o += sg["b"] - sg["a"]
    toks = align(parse_markup(edit.cfg.get("captions", "")), edit.kept_words)
    if toks:
        print("\nCAPTIONS (out time)")
        for ch in chunk(toks):
            txt = " / ".join(f"{t['text']}" if t["style"] == "bold" else
                             f"*{t['text']}*" if t["style"] == "italic" else t["text"].upper() for t in ch)
            print(f"  {edit.out_time(ch[0]['s']):7.2f}  {txt}")
    print("\nCARDS")
    for c in edit.cfg.get("cards", []):
        print(f"  {edit.out_time(c['from']):7.2f}-{edit.out_time(c['to']):7.2f}  {c.get('style', 'black'):5}  {c['text']}")


def card_stills(edit_path, outdir):
    """Render every card as a PNG for approval, without rendering the video."""
    edit = Edit(edit_path)
    F = edit.F
    os.makedirs(outdir, exist_ok=True)
    cards, spans = card_events(edit)
    ass = os.path.join(outdir, "cards.ass")
    open(ass, "w").write(ass_header(F["W"], F["H"]) + cards)
    for i, (a, b, style) in enumerate(spans):
        logo = os.path.join(LOGOS, "monogram-white.png" if style == "black" else "monogram-black.png")
        wm, m = F["wm"], F["wm_margin"]
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={F['W']}x{F['H']}:d={b + 1}",
             "-i", logo, "-filter_complex",
             f"[0]subtitles={ass}:fontsdir={FONTS}[s];[1]scale={round(wm * 0.8)}:-1[l];"
             f"[s][l]overlay=(W-w)/2:H-h-{m + 20}", "-ss", f"{b - 0.05:.2f}", "-frames:v", "1",
             os.path.join(outdir, f"card{i + 1:02d}.png")])
    print(f"{len(spans)} cards -> {outdir}")


ACRONYMS = {"HMO", "UK", "VAT", "SDLT", "ROI", "LTV", "GDV", "BTL", "EPC"}
# capitalised words from brand/glossary.txt (names, places), keyed by lower case
_GLOSSARY = [l.strip() for l in open(os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "brand", "glossary.txt")) if l.strip() and not l.startswith("#")]
# single words ("Brompton", "HMOs") set a word's case anywhere; multi-word terms ("Fabian House",
# "Commercial Road") only where the whole phrase appears, so "commercial lender" stays lower case
GLOSSARY_CASE = {w.lower().strip(".,"): w.strip(".,") for w in _GLOSSARY
                 if " " not in w and any(c.isupper() for c in w)}
GLOSSARY_PHRASES = [w.split() for w in _GLOSSARY if " " in w and any(c.isupper() for c in w)]


def _phrase_case(words, phrases=GLOSSARY_PHRASES):
    """Apply multi-word glossary terms to a list of {"text": ...} words, in place."""
    bare = [re.sub(r"[^\w'-]", "", w["text"]).lower() for w in words]
    for ph in phrases:
        low = [p.lower() for p in ph]
        for i in range(len(words) - len(ph) + 1):
            if bare[i:i + len(ph)] == low:
                for k, form in enumerate(ph):
                    t = words[i + k]["text"]
                    words[i + k]["text"] = re.sub(re.escape(bare[i + k]), form, t, count=1, flags=re.I)


def srt(edit_path, out):
    """Subtitle file (.srt) for upload to YouTube, from the caption text and word timings.
    Key words are written in capitals for the on-screen style; subtitles use the
    spelling as spoken. One sentence per subtitle, long ones split evenly."""
    edit = Edit(edit_path)
    toks = align(parse_markup(edit.cfg.get("captions", "")), edit.kept_words)
    words = []
    for t in toks:
        if not any(sg["a"] < t["e"] and sg["b"] > t["s"] for sg in edit.segments):
            continue
        text = t["text"]
        if t["style"] == "key" and text.isupper():
            # key words are capitals on screen; subtitles take names and acronyms from the
            # glossary and lower-case the rest (whisper's own capitals are unreliable,
            # e.g. "The Vendors Motivation.")
            punct = re.sub(r"^.*?([.,?!;:]*)$", r"\1", text)
            core = text[:len(text) - len(punct)]
            text = (core if core in ACRONYMS else GLOSSARY_CASE.get(core.lower(), core.lower())) + punct
        if not words or re.search(r"[.?!]$", words[-1]["text"]):  # sentence start
            text = text[:1].upper() + text[1:]
        words.append(dict(text=text, s=edit.out_time(t["s"]), e=edit.out_time(t["e"])))
    _phrase_case(words)
    # per-video terms cased anywhere in the subtitles, e.g. "srt_terms": ["Budget", "Section 24"]
    _phrase_case(words, [t.split() for t in edit.cfg.get("srt_terms", [])])

    sentences, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.?!]$", w["text"]):
            sentences.append(cur)
            cur = []
    if cur:
        sentences.append(cur)
    cues = []
    for snt in sentences:
        n = max(1, math.ceil(len(" ".join(w["text"] for w in snt)) / 80))
        size = len(snt) / n
        for k in range(n):
            part = snt[round(k * size):round((k + 1) * size)]
            if part:
                cues.append(part)

    def ts(t):
        ms = int(round(max(0, t) * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    lines = []
    for i, c in enumerate(cues):
        text = " ".join(x["text"] for x in c)
        if len(text) > 42:  # two balanced lines
            ws = text.split()
            best = min(range(1, len(ws)), key=lambda k: abs(len(" ".join(ws[:k])) - len(text) / 2))
            text = " ".join(ws[:best]) + "\n" + " ".join(ws[best:])
        end = min(c[-1]["e"] + 0.4, cues[i + 1][0]["s"]) if i + 1 < len(cues) else c[-1]["e"] + 0.4
        lines.append(f"{i + 1}\n{ts(c[0]['s'])} --> {ts(max(end, c[0]['s'] + 0.8))}\n{text}\n")
    open(out, "w").write("\n".join(lines))
    print(f"{len(cues)} subtitles -> {out}")


def stills(video, outdir, times):
    os.makedirs(outdir, exist_ok=True)
    for t in times:
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", video, "-frames:v", "1",
             os.path.join(outdir, f"still_{float(t):07.2f}.png")])


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "plan":
        plan(sys.argv[2])
    elif cmd == "render":
        render(sys.argv[2], sys.argv[3], draft="--draft" in sys.argv)
    elif cmd == "srt":
        srt(sys.argv[2], sys.argv[3])
    elif cmd == "cards":
        card_stills(sys.argv[2], sys.argv[3])
    elif cmd == "stills":
        stills(sys.argv[3], sys.argv[4], sys.argv[5:])
    else:
        sys.exit(__doc__)
