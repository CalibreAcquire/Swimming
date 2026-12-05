#!/usr/bin/env python3
"""Instagram ad (5 Dec 2026): "what we've sold", music only, ends on a Learn more card.

Built from material already approved: the Pin 3 carousel slides (v2, with the wordmark), the outlined
drone shots of 339-343 Commercial Road and 611 Roman Road, and Autofahren (the VSL's track).
Straight cuts, slow push-in on the cards (house style), drone shots framed in the carousel template
(black bar with SOLD, address and price set like the cards).

Usage: build_ig_ad.py [4x5|9x16 ...]   -> exports/2026-11-30_vendor-vsl_ig-ad-sold_<fmt>_v2.mp4
"""
import os, subprocess, sys, tempfile, shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PROJ))
SLIDES = os.path.join(PROJ, "publish", "pin3_carousel_v2")
BR = os.path.join(REPO, "projects", "2026-11-26_brand-reel-rebuild", "raw")
FONTS = os.path.join(REPO, "brand", "fonts")
LOGOS = os.path.join(REPO, "brand", "logos")
MUSIC = os.path.join(REPO, "brand", "music", "cache", "770.mp3")
FPS = 30
W, H = 1080, 1350          # every shot is built at 4:5; the 9:16 version sets it on a taller frame
BAR = (17, 17, 17)
BURGUNDY = (153, 49, 52)
VH = 2 * round(W * 9 / 32)  # 16:9 footage at full width: 608
INK = (17, 17, 17)

# (kind, source, seconds, extra)
SHOTS = [
    ("dronecard", "Pinned Instagram Post.mp4", 2.6, {"start": 182.6, "x": 0.50, "y": 0.5,
                                                 "num": "339–343", "street": "Commercial Road",
                                                 "price": "£3,600,000", "tags": "Three shops and eight flats"}),
    ("slide", "Pin3_Carousel_02.png", 1.7, {}),   # Fabian House
    ("slide", "Pin3_Carousel_04.png", 1.6, {}),   # 189 Kentish Town Road
    ("slide", "Pin3_Carousel_05.png", 1.6, {}),   # 82-84 Seven Sisters Road
    ("drone", "611-613 Roman Road.mp4", 2.6, {"start": 5.0, "x": 0.5, "y": 0.42,
                                              "num": "611", "street": "Roman Road",
                                              "price": "£1,200,000", "tags": "Former bank"}),
    ("slide", "Pin3_Carousel_06.png", 1.6, {}),   # The Deanswift
    ("slide", "Pin3_Carousel_08.png", 1.6, {}),   # 110 High Road, Loughton
    ("slide", "Pin3_Carousel_09.png", 1.7, {}),   # 372 High Road, Woodford Green
    ("end", None, 3.6, {}),
]


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def spaced(d, xy, text, f, fill, sp):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + sp
    return x


def wordmark(col, h):
    w = Image.open(os.path.join(LOGOS, f"wordmark-{col}.png")).convert("RGBA")
    w = w.crop(w.getbbox())
    return w.resize((round(w.width * h / w.height), h), Image.LANCZOS)


def clean_slide(path, out):
    """The carousel slide without its '· 2/10' counter (a video has no pages)."""
    im = Image.open(path).convert("RGB")
    ImageDraw.Draw(im).rectangle([170, 30, 340, 82], fill=BAR)
    im.save(out)


def drone_overlay(x, out):
    """Carousel template over footage: black bar with SOLD, a soft shade, the card's type in white."""
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = np.zeros((H, W), np.uint8)
    top = 600
    for y in range(top, H):
        t = (y - top) / (H - top)
        a[y, :] = int(225 * t * t * (3 - 2 * t))
    o = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), a]), "RGBA")
    d = ImageDraw.Draw(o)
    d.rectangle([0, 0, W, 110], fill=BAR + (255,))
    spaced(d, (81, 41), "SOLD", font("DMSans-600.ttf", 24), (255, 255, 255, 255), 7)
    y = 815
    d.text((78, y), x["num"], font=font("CormorantGaramond-500.ttf", 92), fill="white")
    d.text((78, y + 106), x["street"], font=font("CormorantGaramond-500-Italic.ttf", 64), fill="white")
    d.text((78, y + 198), x["price"], font=font("CormorantGaramond-600.ttf", 84), fill="white")
    lg = wordmark("white", 44)
    o.alpha_composite(lg, (W - 77 - lg.width, 1350 - 80 - lg.height))
    o.save(out)


def drone_card(x, out):
    """The carousel card with landscape footage full width under the bar (16:9 drone footage is never
    blown up to fill 4:5: Jake, 5 Dec 2026, it looked pixelated). Transparent where the footage shows."""
    o = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(o)
    d.rectangle([0, 0, W, 110], fill=BAR + (255,))
    spaced(d, (81, 41), "SOLD", font("DMSans-600.ttf", 24), (255, 255, 255, 255), 7)
    d.rectangle([0, 110, W, 110 + VH - 1], fill=(0, 0, 0, 0))
    y = 110 + VH + 50
    d.text((78, y), x["num"], font=font("CormorantGaramond-500.ttf", 92), fill=INK)
    d.text((78, y + 106), x["street"], font=font("CormorantGaramond-500-Italic.ttf", 64), fill=BURGUNDY)
    d.text((78, y + 208), x["price"], font=font("CormorantGaramond-600.ttf", 84), fill=BURGUNDY)
    d.text((80, 1258), "calibreacquire.co.uk", font=font("DMSans-400.ttf", 24), fill=(90, 90, 90, 255))
    lg = wordmark("black", 58)
    o.alpha_composite(lg, (1003 - lg.width, 1258 - lg.height // 2 + 10))
    o.save(out)


def end_card(out):
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 110], fill=BAR)
    spaced(d, (81, 41), "CALIBRE ACQUIRE", font("DMSans-600.ttf", 24), "white", 7)
    hd, it = font("CormorantGaramond-500.ttf", 112), font("CormorantGaramond-500-Italic.ttf", 112)
    d.text((76, 300), "Everything", font=hd, fill=INK)
    d.text((76, 418), "we've sold,", font=hd, fill=INK)
    d.text((76, 536), "and what's for sale", font=it, fill=BURGUNDY)
    body = font("DMSans-400.ttf", 36)
    d.text((80, 740), "Buying? See what's available and", font=body, fill=INK)
    d.text((80, 788), "register to see new buildings first.", font=body, fill=INK)
    d.text((80, 862), "Selling? Watch how we'd sell yours.", font=body, fill=INK)
    # the button the ad's own Learn more bar points to
    b = font("DMSans-600.ttf", 34)
    label = "Learn more  →"
    tw = d.textlength(label, font=b)
    d.rectangle([80, 960, 80 + tw + 72, 1040], fill=INK)
    d.text((116, 979), label, font=b, fill="white")
    d.text((80, 1258), "calibreacquire.co.uk", font=font("DMSans-400.ttf", 24), fill=(90, 90, 90))
    lg = wordmark("black", 58)
    im.paste(lg, (1003 - lg.width, 1258 - lg.height // 2 + 10), lg)
    im.save(out)


def run(cmd):
    subprocess.run(cmd, check=True)


def shot_clip(i, kind, src, dur, x, tmp):
    n = round(dur * FPS)
    out = os.path.join(tmp, f"s{i:02d}.mp4")
    enc = ["-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", "14",
           "-pix_fmt", "yuv420p", "-an", out]
    push = (f"scale={W * 2}:{H * 2}:flags=lanczos,zoompan=z='1+0.035*on/{n}':x='iw/2-(iw/zoom/2)':"
            f"y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},setsar=1")
    if kind in ("slide", "end"):
        png = os.path.join(tmp, f"card{i:02d}.png")
        clean_slide(os.path.join(SLIDES, src), png) if kind == "slide" else end_card(png)
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", png, "-vf", push] + enc)
    elif kind == "dronecard":
        ov = os.path.join(tmp, f"ov{i:02d}.png")
        drone_card(x, ov)
        fit = (f"scale={W}:{VH}:force_original_aspect_ratio=increase:flags=lanczos,"
               f"crop={W}:{VH}:(iw-{W})*{x['x']}:(ih-{VH})*{x['y']},fps={FPS},setsar=1,pad={W}:{H}:0:110:color=white")
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(x["start"]), "-i", os.path.join(BR, src), "-i", ov,
             "-filter_complex", f"[0:v]{fit}[v];[v][1:v]overlay=0:0,format=yuv420p"] + enc)
    else:
        ov = os.path.join(tmp, f"ov{i:02d}.png")
        drone_overlay(x, ov)
        fit = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
               f"crop={W}:{H}:(iw-{W})*{x['x']}:(ih-{H})*{x['y']},fps={FPS},setsar=1")
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(x["start"]), "-i", os.path.join(BR, src), "-i", ov,
             "-filter_complex", f"[0:v]{fit}[v];[v][1:v]overlay=0:0,format=yuv420p"] + enc)
    return out


def build(fmt):
    tmp = tempfile.mkdtemp(prefix="igad_")
    try:
        clips = [shot_clip(i, k, s, d, x, tmp) for i, (k, s, d, x) in enumerate(SHOTS)]
        total = sum(d for _, _, d, _ in SHOTS)
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
        if fmt == "4x5":
            vf = "null"
        else:  # 9:16: the 4:5 frame set high (clear of the Reels caption area), on black
            vf = ("pad=1080:1920:0:150:color=0x111111,"
                  "null")
        out = os.path.join(PROJ, "exports", f"2026-11-30_vendor-vsl_ig-ad-sold_{fmt}_v2.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
             "-ss", "32", "-i", MUSIC,
             "-filter_complex",
             f"[0:v]{vf},format=yuv420p[v];"
             f"[1:a]atrim=duration={total:.2f},afade=t=in:d=0.3,afade=t=out:st={total - 1.2:.2f}:d=1.2,"
             f"volume=4.8dB,alimiter=limit=0.85:attack=3:release=80:level=false,aresample=48000[a]",
             "-map", "[v]", "-map", "[a]", "-r", str(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", "17",
             "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
             "-movflags", "+faststart", "-t", f"{total:.2f}", out])
        print(f"{out}  {total:.1f}s")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    for f in sys.argv[1:] or ["4x5", "9x16"]:
        build(f)
