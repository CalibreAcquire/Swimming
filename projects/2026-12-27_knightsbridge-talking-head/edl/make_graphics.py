#!/usr/bin/env python3
"""Knightsbridge four flats: graphics to cut between Jake's talking head (27 Dec 2026, Jake: "We have to keep them
discreet so I need you to create some nice eye catching and engaging video imagery of Knightsbridge and Central
London for me to talk in between shots and voiceover"; "Build the graphics now").

No footage of the building or the area yet (Kim is filming generic dusk B-roll), so everything here is drawn from
scratch in the outline style: thin white line, light glow, drawn on, black ground (the dark brand look). The terrace
is generic, not the real building. 9:16, 1080x1920, 30 fps, silent.

Cards follow VIDEO_STYLE.md (small spaced label, hairline, Cormorant Garamond italic headline, white only); the
property's accent (cream stucco, brand/identities/knightsbridge-four-flats.json) appears only in the name lockup
(opening and close). Wording: never "off-market" (section 8), no price (Instagram).

Run from the repository root:  python3 projects/2026-12-27_knightsbridge-talking-head/edl/make_graphics.py [name …]
Writes graphics/<nn>_<name>.mp4, graphics/preview.mp4 (all in order) and graphics/sheet.jpg."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import line_art as LA  # noqa: E402
import property_identity as PI  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../graphics")
SPEC = json.load(open(os.path.join(ROOT, "brand/identities/knightsbridge-four-flats.json")))
W, H, FPS = 1080, 1920, 30
WARM = (255, 219, 160)  # lit windows (light, not a brand colour)


# ---------- helpers
def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def place(lines, s, dx, dy):
    """Scale polylines about the frame centre-top and move them."""
    return [[(W / 2 + (x - W / 2) * s + dx, y * s + dy) for x, y in pl] for pl in lines]


def ground():
    """Black with a faint cool centre, so the frame is not flat."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.4) / H) ** 2)
    g = np.clip(1 - r * 1.6, 0, 1)[..., None]
    return (g * np.array([14, 16, 22], np.float32)).astype(np.float32)


GROUND = ground()


def glow_line(line_l, colour=(255, 255, 255), strength=0.45, bright=1.0):
    """line_l: an 'L' image of the drawn line -> float RGB layer with glow."""
    glow = np.asarray(line_l.filter(ImageFilter.GaussianBlur(10)), np.float32)[..., None] / 255 * 1.6
    l = np.asarray(line_l, np.float32)[..., None] / 255
    col = np.array(colour, np.float32)
    return np.clip((l + glow * strength) * col * bright, 0, 255)


def zoom(img, z, cy=0.4):
    if z <= 1.0001:
        return img
    cw, ch = int(W / z), int(H / z)
    x0, y0 = (W - cw) // 2, int((H - ch) * cy)
    return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)


def card_layer(label, headline, cy=0.66, size=96):
    """Label / hairline / italic headline, white (VIDEO_STYLE.md cards). Returns RGBA."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = int(H * cy)
    PI.spaced(d, (W / 2, y), label, PI.F("Montserrat-600.ttf", 30), (255, 255, 255, 255), 10)
    y += 52
    d.line([(W / 2 - 70, y), (W / 2 + 70, y)], fill=(255, 255, 255, 200), width=2)
    y += 22
    for k, ln in enumerate(headline.split("\n")):
        d.text((W / 2, y + size * 0.62 + k * size * 1.05), ln,
               font=PI.F("CormorantGaramond-500-Italic.ttf", size), fill=(255, 255, 255, 255), anchor="mm")
    return im


def lockup_layer(kind, cy):
    PI.P.clear(); PI.P.update(SPEC)
    im = Image.new("RGB", (W, H), (0, 0, 0))
    PI.lockup(im, int(H * cy), SPEC["accent"], scale=0.9, keyword=(kind == "close"), status=(kind == "open"))
    a = im.convert("L").point(lambda v: 255 if v > 18 else int(v * 14))
    out = im.convert("RGBA"); out.putalpha(a)
    if kind == "close":
        PI.wordmark(out, int(H * cy) - 90, width=220, opacity=0.75)
    return out


MONO = None


def monogram(img):
    global MONO
    if MONO is None:
        MONO = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        PI.monogram(MONO, margin=48, size=60, opacity=0.55)
    img.alpha_composite(MONO)


def text_in(base, layer, t, t0, dur=0.7, rise=18):
    """Fade a text layer in from t0, rising a little."""
    a = ease((t - t0) / dur)
    if a <= 0:
        return
    lay = layer if a >= 1 else layer.copy()
    if a < 1:
        lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
    base.alpha_composite(lay, (0, int(rise * (1 - a))))


def write(name, frames):
    path = os.path.join(OUT, name + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for f in frames:
        ff.stdin.write(f.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    print("wrote", path)


TERR = LA.terrace(5)
TERR_LEN = sum(LA.length(p) for p in TERR)


TS, TDY = 0.7, 40  # the terrace sits in the top 60%, clear of the text


def terrace_frame(frac, s=TS, dy=TDY, bright=1.0):
    li = Image.new("L", (W, H), 0)
    LA.draw_partial(ImageDraw.Draw(li), place(TERR, s, 0, dy), frac, 4, 255)
    return np.clip(GROUND + glow_line(li, bright=bright), 0, 255)


def to_img(arr):
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


# ---------- the clips
def c01_title(dur=5.0):
    """The terrace draws on; the name lockup (accent hairline and label) under it."""
    lay = lockup_layer("open", 0.665)
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        img = to_img(terrace_frame(min(1, t / 2.6) ** 0.8))
        img = zoom(img, 1 + 0.05 * t / dur)
        text_in(img, lay, t, 1.6, 0.9)
        monogram(img)
        yield img


def window_rects(s=TS, dy=TDY):
    """(bay, floor) -> rectangle of that window in the placed terrace."""
    bw, x0 = 860 / 5, (W - 860) / 2
    floors = {1: (1110, 1250, 1.0), 2: (920, 1040, 0.9), 3: (780, 862, 0.75)}
    out = {}
    for b in range(5):
        cx = x0 + b * bw + bw / 2
        for f, (yt, yb, k) in floors.items():
            ww = bw * 0.38 * k
            (xa, ya), (xb, yb2) = place([[(cx - ww / 2, yt), (cx + ww / 2, yb)]], s, 0, dy)[0]
            out[(b, f)] = (xa, ya, xb, yb2)
    return out


def c02_four_flats(dur=4.5):
    """The terrace dimmed; four windows light up one by one."""
    base = terrace_frame(1.0, bright=0.55)
    rects = window_rects()
    picks = [(1, 2), (3, 1), (0, 3), (4, 2)]
    lay = card_layer("FOUR FLATS", "Sold together,\nas one purchase", cy=0.665)
    lights = []
    for b, f in picks:
        m = Image.new("L", (W, H), 0)
        x0, y0, x1, y1 = rects[(b, f)]
        ImageDraw.Draw(m).rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], fill=255)
        core = np.asarray(m, np.float32)[..., None] / 255
        halo = np.asarray(m.filter(ImageFilter.GaussianBlur(26)), np.float32)[..., None] / 255
        lights.append(core * 0.85 + halo * 1.3)
    warm = np.array(WARM, np.float32)
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        arr = base.copy()
        for k, L in enumerate(lights):
            a = ease((t - 0.4 - k * 0.45) / 0.35)
            if a > 0:
                arr = arr + L * warm * a * (0.92 + 0.08 * math.sin(t * 7 + k))  # a faint flicker, like a room light
        img = zoom(to_img(np.clip(arr, 0, 255)), 1 + 0.04 * t / dur)
        text_in(img, lay, t, 2.3)
        monogram(img)
        yield img


def c03_location(dur=4.5):
    """An abstract street grid (not a real map) drawing towards one glowing point."""
    lines = LA.grid()
    fade = np.clip(1 - (np.mgrid[0:H, 0:W][0].astype(np.float32) / H - 0.45) / 0.25, 0.12, 1)[..., None]
    lay = card_layer("LOCATION", "Prime Central London", cy=0.70)
    n = int(dur * FPS)
    px, py = W * 0.56, H * 0.46
    for i in range(n):
        t = i / FPS
        li = Image.new("L", (W, H), 0)
        LA.draw_partial(ImageDraw.Draw(li), lines, min(1, t / 2.2) ** 0.8, 3, 255)
        arr = GROUND + glow_line(li, bright=0.5) * fade
        a = ease((t - 1.6) / 0.6)
        if a > 0:
            pt = Image.new("L", (W, H), 0)
            r = 9 + 3 * math.sin(t * 4)
            ImageDraw.Draw(pt).ellipse([px - r, py - r, px + r, py + r], fill=255)
            ring = Image.new("L", (W, H), 0)
            rr = 20 + 60 * ((t - 1.6) % 1.4) / 1.4  # a slow pulse outwards
            ImageDraw.Draw(ring).ellipse([px - rr, py - rr, px + rr, py + rr], outline=255, width=2)
            ra = 1 - ((t - 1.6) % 1.4) / 1.4
            arr = arr + (np.asarray(pt.filter(ImageFilter.GaussianBlur(16)), np.float32)[..., None] * 2.2
                         + np.asarray(pt, np.float32)[..., None]) * a + np.asarray(ring, np.float32)[..., None] * ra * a * 0.7
        img = zoom(to_img(np.clip(arr, 0, 255)), 1 + 0.06 * t / dur, cy=0.46)
        text_in(img, lay, t, 2.0)
        monogram(img)
        yield img


def c04_value(dur=4.5):
    """Two hairlines: market value, and the asking level drawing in below it."""
    lay = card_layer("BELOW MARKET VALUE", "For a buyer who\ncan move quickly", cy=0.64)
    small = PI.F("Montserrat-600.ttf", 24)
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        li = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(li)
        a1 = ease(t / 0.9)
        d.line([(170, 700), (170 + 740 * a1, 700)], fill=150, width=3)
        a2 = ease((t - 0.8) / 1.0)
        drop = 150 * ease((t - 0.8) / 1.2)
        if a2 > 0:
            d.line([(170, 700 + drop), (170 + 740 * a2, 700 + drop)], fill=255, width=4)
            for k in range(0, int(drop), 18):  # dotted drop line at the right
                d.line([(910, 700 + k), (910, 700 + min(drop, k + 8))], fill=170, width=2)
        arr = GROUND + glow_line(li, bright=1.0)
        img = to_img(np.clip(arr, 0, 255))
        dd = ImageDraw.Draw(img)
        if a1 > 0.6:
            PI.spaced(dd, (170 + dd.textlength("MARKET VALUE", font=small) / 2 + 33, 672), "MARKET VALUE", small, (200, 200, 200, int(255 * ease((a1 - 0.6) / 0.4))), 6,
                      anchor="lm")
        img = zoom(img, 1 + 0.03 * t / dur)
        text_in(img, lay, t, 2.1)
        monogram(img)
        yield img


def keyhole():
    cx, cy, r = W / 2, 760, 78
    circ = [(cx + r * math.sin(a), cy - r * math.cos(a))
            for a in np.linspace(math.radians(200), math.radians(200 + 320), 64)]
    body = [circ[-1], (cx + 46, cy + 230), (cx - 46, cy + 230), circ[0]]
    plate = LA.rect(cx - 170, cy - 230, cx + 170, cy + 330)
    return [plate, circ + body[1:]]


def c05_proof(dur=4.5):
    """A keyhole drawing on, then warm light through it."""
    lines = keyhole()
    lay = card_layer("DETAILS ON PROOF OF FUNDS", "Shared privately,\nwith serious buyers", cy=0.68)
    fill = Image.new("L", (W, H), 0)
    ImageDraw.Draw(fill).polygon(lines[1], fill=255)
    core = np.asarray(fill, np.float32)[..., None] / 255
    halo = np.asarray(fill.filter(ImageFilter.GaussianBlur(40)), np.float32)[..., None] / 255
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        li = Image.new("L", (W, H), 0)
        LA.draw_partial(ImageDraw.Draw(li), lines, min(1, t / 1.6) ** 0.8, 4, 255)
        arr = GROUND + glow_line(li)
        a = ease((t - 1.5) / 0.8)
        if a > 0:
            arr = arr + (core * 0.75 + halo * 1.1) * np.array(WARM, np.float32) * a
        img = zoom(to_img(np.clip(arr, 0, 255)), 1 + 0.05 * t / dur, cy=0.35)
        text_in(img, lay, t, 2.0)
        monogram(img)
        yield img


def c06_close(dur=5.0):
    """The terrace held (dim), wordmark + name lockup + Comment KNIGHTSBRIDGE, readable to the last frame."""
    base = terrace_frame(1.0, bright=0.6)
    lay = lockup_layer("close", 0.70)  # wordmark above at ~0.66
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        img = zoom(to_img(base), 1.03 + 0.03 * t / dur)
        text_in(img, lay, t, 0.3, 0.8)
        yield img


CLIPS = [("01_title", c01_title), ("02_four-flats", c02_four_flats), ("03_location", c03_location),
         ("04_below-market-value", c04_value), ("05_proof-of-funds", c05_proof), ("06_close", c06_close)]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    want = sys.argv[1:]
    for name, fn in CLIPS:
        if not want or any(w in name for w in want):
            write(name, fn())
    files = [os.path.join(OUT, n + ".mp4") for n, _ in CLIPS]
    if all(os.path.exists(f) for f in files):
        lst = os.path.join(OUT, "preview.txt")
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
