"""Instagram carousel for 64 High Street & 1-19 South Street, Brentwood (7 Dec 2026, Jake: "We need a carousel for
64 high street"). Same house card style as the 72 Camberwell v2 carousels (brand/learnings.md, 7 Dec): black, white
and grey only, small spaced label, hairline, Cormorant Garamond italic headline, photos in full colour with a soft
fall-off behind the text, wordmark on every slide, black closing card with the comment keyword (BRENTWOOD, as the
October reels). Photos: Kim's professional set (Drive "64 High St, Brentwood", raw/photos/, not in git).
Facts: the 25 Nov brochure (freehold; three restaurant units, all let; 442.1 m2 / 4,759 sq ft; 64 High Street
Grade II listed, timber-framed, 16th century; corner of High Street and South Street, Brentwood town centre;
Liverpool Street about 35 minutes). No price, rent, yield or return on Instagram; street name without the door
number (brand/learnings.md, 6 Dec). Run from the project folder."""
import os, subprocess, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(PROJ))
CAM = os.path.join(REPO, "projects", "2026-12-06_72-camberwell-coming-soon", "edl")
sys.path.insert(0, CAM)
from make_carousel import F, centred, hairline, falloff, block, wordmark, WM, LABEL, HEAD, BODY, GREY, LUX_INT, LUX_EXT, W, H  # noqa: E402
OUT = os.path.join(PROJ, "publish", "carousel")
PH = os.path.join(PROJ, "raw", "photos")
SOFT = "eq=saturation=0.82:contrast=0.96"  # the photographer's HDR is bright and saturated: calm it to the luxury look


def photo_still(name, cx=0.5, zoom=1.0, cy=0.5, grade=SOFT):
    """4:5 crop of a landscape photo: full height / zoom, centred at (cx, cy) as fractions."""
    src = os.path.join(PH, name); im = Image.open(src); w, h = im.size
    ch = int(h / zoom); cw = int(ch * 0.8)
    x = int(min(max(cx * w - cw / 2, 0), w - cw)); y = int(min(max(cy * h - ch / 2, 0), h - ch))
    tmp = os.path.join(PROJ, "work", "carousel_still.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
                    f"crop={cw}:{ch}:{x}:{y},{grade},scale={W}:{H}:flags=lanczos", tmp], check=True)
    return Image.open(tmp).convert("RGB")


def cover():
    img = falloff(photo_still("DSC00906.jpg", cx=0.49, zoom=1.35, cy=0.42), top=True, frac=0.36, strength=0.55)
    d = ImageDraw.Draw(img)
    block(d, 60, "FOR SALE", "High Street, Brentwood", "A FREEHOLD RESTAURANT INVESTMENT", hs=74)
    img = falloff(img, top=False, frac=0.16, strength=0.45); wordmark(img)
    return img


def slide(name, label, head, sub=None, **crop):
    img = falloff(photo_still(name, **crop), top=False, frac=0.45, strength=0.72)
    block(ImageDraw.Draw(img), 950, label, head, sub)
    wordmark(img, width=130, y=1246, op=0.85)
    return img


def cta():
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    centred(d, "FOR SALE", F(LABEL, 24), 470, sp=0.32)
    hairline(d, 520)
    centred(d, "Would you like the full details?", F(HEAD, 64), 560)
    centred(d, "COMMENT", F(LABEL, 22), 710, sp=0.4, fill=GREY)
    centred(d, "BRENTWOOD", F("CormorantGaramond-600.ttf", 92), 762, sp=0.12)
    centred(d, "and we'll send them over.", F(HEAD, 48), 900)
    centred(d, "Subject to contract", F(BODY, 20), 1150, sp=0.1, fill=(140, 140, 140))
    wordmark(img, width=200, y=1215, op=1.0)
    return img


slides = [
    cover,
    lambda: slide("DSC00882.jpg", "GRADE II LISTED", "A 16th-century timber frame", cx=0.5),
    lambda: slide("DSC00911.jpg", "THREE RESTAURANTS", "All let", "GROUND AND FIRST FLOORS", cx=0.55),
    lambda: slide("DSC00844.jpg", "4,759 SQ FT", "Across three units", "BRENTWOOD TOWN CENTRE", cx=0.5),
    cta,
]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i, mk in enumerate(slides, 1):
        p = os.path.join(OUT, f"2026-12-07_brentwood_carousel_{i:02d}.jpg"); mk().save(p, quality=95); print(p)
