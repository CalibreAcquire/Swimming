"""Instagram carousels for 72 Camberwell Church Street (7 Dec 2026, Jake: "Give me Instagram carousels").
calibre-listing-suite format: 5 slides, 1080x1350, one idea per slide, photo darkened evenly, Garamond Bold
headline (#FFDE59 on the opening slide), italic subtitle, spaced-caps location line, wordmark on every slide
(brand/learnings.md), last slide "Would you like the full details? / Comment / CAMBERWELL / and we'll send them over."
No price, yield or return on Instagram. Coming soon (early release), street name without the door number.
Stills: the reel footage (4K iPhone) in the reel's luxury grade; the front is the clean cover frame (blue sky,
aerial removed, verticals straightened: edl/make_cover_clean.py open 3.27 v8 -> work/cover_raw.png).
Two sets: A "house" and B "investor" (HMO). Run from the project folder."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, HERE)
from build_reel import LUX_INT, LUX_EXT  # noqa: E402
W, H = 1080, 1350
OUT = os.path.join(PROJ, "publish", "carousel")
F = lambda n, s: ImageFont.truetype(os.path.join(REPO, "brand", "fonts", n), s)
YEL, WHITE = (255, 222, 89), (255, 255, 255)


def still(src, t=None, y=None, grade=LUX_INT, dark=0.45):
    """4:5 crop of a 2160-wide portrait frame, graded, darkened evenly."""
    tmp = os.path.join(PROJ, "work", "carousel", "still.png")
    inp = ["-i", src] if t is None else ["-ss", str(t), "-i", src]
    crop = f"crop=2160:2700:0:{'(ih-2700)/2' if y is None else y}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-frames:v", "1", "-vf",
                    f"{grade},{crop},scale={W}:{H}:flags=lanczos", tmp], check=True)
    a = np.array(Image.open(tmp).convert("RGB")).astype(np.float32) * (1 - dark)
    return Image.fromarray(a.astype(np.uint8))


def centred(d, text, font, top, sp=0.0, fill=WHITE):
    ws = [d.textlength(c, font=font) for c in text]
    tw = sum(ws) + sp * font.size * (len(text) - 1); x = (W - tw) / 2
    oy = d.textbbox((0, 0), text, font=font)[1]
    for c, wd in zip(text, ws):
        d.text((x, top - oy), c, font=font, fill=fill); x += wd + sp * font.size


WM = Image.open(os.path.join(REPO, "brand", "logos", "wordmark-white.png")).convert("RGBA"); WM = WM.crop(WM.getbbox())


def wordmark(img, width=190, y=1220, op=0.85):
    wm = WM.resize((width, round(WM.height * width / WM.width)), Image.LANCZOS)
    wm.putalpha(wm.split()[3].point(lambda v: int(v * op)))
    img.paste(wm, ((W - wm.width) // 2, y), wm)


def slide(img, head, sub=None, loc=None, head_fill=WHITE, top=520):
    d = ImageDraw.Draw(img)
    hf = F("EBGaramond-700.ttf", 104 if len(head) < 16 else 88)
    centred(d, head, hf, top, fill=head_fill)
    y = top + hf.size + 28
    if sub:
        centred(d, sub, F("CormorantGaramond-500-Italic.ttf", 52), y); y += 80
    if loc:
        d.line([(W / 2 - 40, y + 6), (W / 2 + 40, y + 6)], fill=(255, 255, 255), width=2); y += 36
        centred(d, loc, F("Montserrat-500.ttf", 26), y, sp=0.28)
    wordmark(img)
    return img


def cta(img):
    d = ImageDraw.Draw(img)
    centred(d, "Would you like the full details?", F("CormorantGaramond-500-Italic.ttf", 58), 470)
    centred(d, "COMMENT", F("Montserrat-500.ttf", 30), 590, sp=0.3)
    centred(d, "CAMBERWELL", F("EBGaramond-700.ttf", 112), 650, fill=YEL)
    centred(d, "and we'll send them over.", F("CormorantGaramond-500-Italic.ttf", 52), 810)
    wordmark(img)
    return img


R = lambda n: next(os.path.join(PROJ, "raw", f) for f in os.listdir(os.path.join(PROJ, "raw")) if f.startswith(f"IMG_{n}."))
FRONT = os.path.join(PROJ, "work", "cover_raw.png")
LOC = "CAMBERWELL CHURCH STREET · SE5"
sets = {
    "A_house": [
        lambda: slide(still(FRONT, y=FRONT_Y, grade=LUX_EXT, dark=0.3), "Coming soon", "A four-storey Georgian house", LOC, YEL, top=30),
        lambda: slide(still(R(3357), 1.0), "Two reception rooms", "joined by opening doors"),
        lambda: slide(still(R(3366), 4.2), "Kitchen-diner", "on the lower ground floor"),
        lambda: slide(still(R(3383), 1.0), "Four double bedrooms", "and two bathrooms upstairs"),
        lambda: cta(still(R(3360), 1.2, dark=0.5)),
    ],
    "B_investor": [
        lambda: slide(still(FRONT, y=FRONT_Y, grade=LUX_EXT, dark=0.3), "Coming soon", "A five-room HMO", LOC, YEL, top=30),
        lambda: slide(still(R(3388), 2.2), "Let as five rooms", "tenants in place or vacant possession"),
        lambda: slide(still(R(3382), 3.0), "Freehold", "four floors, 2,059 sq ft"),
        lambda: slide(still(R(3358), 1.6), "Two reception rooms", "one can be a fifth bedroom"),
        lambda: cta(still(R(3366), 4.2, dark=0.5)),
    ],
}
FRONT_Y = int(os.environ.get("FRONT_Y", 80))  # sky above the house holds the title
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, ss in sets.items():
        for i, mk in enumerate(ss, 1):
            p = os.path.join(OUT, f"2026-12-07_72-camberwell_carousel-{name}_{i:02d}.jpg")
            mk().save(p, quality=95); print(p)
