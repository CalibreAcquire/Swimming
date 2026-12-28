#!/usr/bin/env python3
"""Knightsbridge four flats: the photoreal version of the graphics (27 Dec 2026, Jake: "Can you make more realistic
renders?"). 3D stills of a generic stucco street at dusk (scripts/street3d.py, rendered by edl/render_stills.sh into
work/renders/, 1260x2240) given slow camera moves (push-ins, a tilt, a pan), a soft glow on the lights and fine
film grain, with the same cards and name lockups as make_graphics.py on top. Not the real building or street.

Each clip comes twice: graphics/renders/<name>.mp4 (with text) and <name>_clean.mp4 (no text, to cut under Jake's
voice). Plus renders/preview.mp4 (the text versions in order) and renders/sheet.jpg.

Run from anywhere:  python3 projects/2026-12-27_knightsbridge-talking-head/edl/make_renders.py [name …]"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_graphics as G  # noqa: E402

SRC = os.path.join(HERE, "../work/renders")
OUT = os.path.join(HERE, "../graphics/renders")
W, H, FPS = 1080, 1920, 30
RNG = np.random.default_rng(3)


def load(name):
    return load_path(os.path.join(SRC, name + ".png"))


def load_path(path):
    """A render with a soft glow added round its brightest parts (lamps, lit windows), as a lens would."""
    a = np.asarray(Image.open(path).convert("RGB"), np.float32)
    lum = a.mean(axis=2, keepdims=True)
    hi = np.clip((lum - 170) / 85, 0, 1) * a
    glow = np.asarray(Image.fromarray(hi.astype(np.uint8)).filter(ImageFilter.GaussianBlur(28)), np.float32)
    glow2 = np.asarray(Image.fromarray(hi.astype(np.uint8)).filter(ImageFilter.GaussianBlur(8)), np.float32)
    return np.clip(a + glow * 0.55 + glow2 * 0.25, 0, 255)


def finish(arr, fall=0.5):
    """Vignette, a darker lower third under the text, fine grain."""
    if not hasattr(finish, "mask"):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
        finish.vig = np.clip(1 - 0.35 * r ** 2.2, 0, 1)[..., None]
        finish.fall = {}
    if fall not in finish.fall:
        y = np.linspace(0, 1, H, dtype=np.float32)
        finish.fall[fall] = (1 - 0.6 * np.clip((y - fall) / (1 - fall), 0, 1) ** 1.3)[:, None, None] if fall else 1
    out = arr * finish.vig * finish.fall[fall]
    out = out + RNG.normal(0, 3.2, (H, W, 1)).astype(np.float32)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")


def move(img_arr, t, z0, z1, c0, c1):
    """Crop of the render at time t (0-1): zoom z (1 = the whole render) centred at c (0-1 fractions), eased."""
    e = G.ease(t) * 0.7 + t * 0.3
    z = z0 + (z1 - z0) * e
    cx = c0[0] + (c1[0] - c0[0]) * e
    cy = c0[1] + (c1[1] - c0[1]) * e
    h, w = img_arr.shape[:2]
    cw, ch = w / z, h / z
    x0 = min(max(cx * w - cw / 2, 0), w - cw)
    y0 = min(max(cy * h - ch / 2, 0), h - ch)
    im = Image.fromarray(img_arr.astype(np.uint8))
    return np.asarray(im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)), np.float32)


# (name, source(s), seconds, zoom from/to, centre from/to, text, text start, lower-third darkening)
CLIPS = [
    ("01_title", "street", 5.0, 1.0, 1.1, (0.5, 0.5), (0.56, 0.47), ("lockup", "open", 0.665), 1.4, 0.45),
    ("02_four-flats", "windows", 4.5, 1.0, 1.06, (0.5, 0.45), (0.5, 0.42),
     ("card", "FOUR FLATS", "Sold together,\nas one purchase", 0.665), 2.4, 0.42),
    ("03_location", "close", 3.0, 1.1, 1.1, (0.44, 0.5), (0.56, 0.5),
     ("card", "LOCATION", "Prime Central London", 0.70), 0.5, 0.48),
    # on the railings (dark, soft): over the facade the text sat on lit windows and was hard to read
    ("04_below-market-value", "railings", 3.0, 1.0, 1.08, (0.42, 0.5), (0.55, 0.5),
     ("card", "BELOW MARKET VALUE", "For a buyer who\ncan move quickly", 0.66), 0.5, 0.42),
    ("05_proof-of-funds", "portico", 3.0, 1.0, 1.12, (0.5, 0.5), (0.52, 0.5),
     ("card", "DETAILS ON PROOF OF FUNDS", "Shared privately,\nwith serious buyers", 0.70), 0.5, 0.5),
    ("06_facade", "facade", 3.0, 1.12, 1.12, (0.5, 0.62), (0.5, 0.38), None, 0, 0),  # a tilt up the facade
    ("07_close", "street", 3.0, 1.12, 1.18, (0.56, 0.47), (0.58, 0.46), ("lockup", "close", 0.70), 0.3, 0.45),
]


ANIM_DIR = os.path.join(HERE, "../work/anim")
# 28 Dec: the last five shots cut to 3 s each (Jake chose shorter shots and parallel rendering to finish sooner);
# their cards come in at 0.5 s.
# Full 3D animation (Jake, 27 Dec: "A day is fine"; edl/render_anim.sh): when a shot's frames are all rendered, the clip
# uses them (the camera moves in 3D) instead of the 2D move on the still.
ANIM = {"01_title": "street", "02_four-flats": "windows", "03_location": "close", "04_below-market-value": "railings",
        "05_proof-of-funds": "portico", "06_facade": "facade", "07_close": "end"}


def anim_frames(name, secs):
    shot = ANIM.get(name)
    d = os.path.join(ANIM_DIR, shot or "-")
    n = int(secs * FPS)
    paths = [os.path.join(d, f"{shot}_{k:04d}.png") for k in range(1, n + 1)]
    if shot and all(os.path.exists(p) and os.path.getsize(p) > 0 for p in paths):
        return paths
    return None


def frames(spec, text=True):
    name, src, secs, z0, z1, c0, c1, txt, t0, fall = spec
    n = int(secs * FPS)
    paths = anim_frames(name, secs) if "--stills" not in sys.argv else None
    if paths:
        lay = None
        if text and txt:
            lay = (G.lockup_layer(txt[1], txt[2]) if txt[0] == "lockup" else G.card_layer(txt[1], txt[2], cy=txt[3]))
        for i, p in enumerate(paths):
            arr = load_path(p)
            if arr.shape[:2] != (H, W):
                arr = np.asarray(Image.fromarray(arr.astype(np.uint8)).resize((W, H), Image.LANCZOS), np.float32)
            img = finish(arr, fall if (text and txt) else 0)
            if lay is not None:
                G.text_in(img, lay, i / FPS, t0, 0.8)
            if txt is None or txt[1] != "close":
                G.monogram(img)
            yield img
        return
    if src == "windows":  # the four rooms light up in turn: cross-fade between the five renders
        stills = [load(f"windows_{k}") for k in range(5)]
    else:
        stills = [load(src)]
    lay = None
    if text and txt:
        lay = (G.lockup_layer(txt[1], txt[2]) if txt[0] == "lockup" else G.card_layer(txt[1], txt[2], cy=txt[3]))
    for i in range(n):
        t = i / FPS
        if len(stills) > 1:
            on = [G.ease((t - 0.4 - k * 0.45) / 0.35) for k in range(4)]
            lvl = sum(on)  # 0..4 rooms lit
            k = min(int(lvl), 3)
            f = lvl - k
            src_arr = stills[k] * (1 - f) + stills[k + 1] * f if lvl < 4 else stills[4]
        else:
            src_arr = stills[0]
        img = finish(move(src_arr, i / (n - 1), z0, z1, c0, c1), fall if (text and txt) else 0)
        if lay is not None:
            G.text_in(img, lay, t, t0, 0.8)
        if txt is None or txt[1] != "close":
            G.monogram(img)
        yield img


def write(name, it):
    path = os.path.join(OUT, name + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "medium",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for f in it:
        ff.stdin.write(f.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    print("wrote", path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    want = [a for a in sys.argv[1:] if not a.startswith("--")]
    for spec in CLIPS:
        if want and not any(w in spec[0] for w in want):
            continue
        write(spec[0], frames(spec, True))
        if spec[7] is not None and spec[7][1] != "close":
            write(spec[0] + "_clean", frames(spec, False))
    files = [os.path.join(OUT, s[0] + ".mp4") for s in CLIPS]
    if all(os.path.exists(f) for f in files):
        lst = os.path.join(OUT, "list.txt")
        open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        os.path.join(OUT, "preview.mp4")], check=True)
        os.remove(lst)
        ins, fc = [], ""
        for k, f in enumerate(files):
            ins += ["-sseof", "-0.4", "-i", f]
            fc += f"[{k}]scale=270:480,trim=end_frame=1[s{k}];"
        fc += "".join(f"[s{k}]" for k in range(len(files))) + f"hstack={len(files)}"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-frames:v", "1",
                        os.path.join(OUT, "sheet.jpg")], check=True)
        print("preview and sheet written")
