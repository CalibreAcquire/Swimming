"""Instagram carousels for 72 Camberwell Church Street (7 Dec 2026).
v2 (Jake: "I want it luxurious, sophisticated, professional and on brand"): house card style (VIDEO_STYLE.md):
black, white and grey only (no yellow), small spaced Montserrat SemiBold label, fine hairline, Cormorant
Garamond italic headline, generous space, wordmark on every slide. Photos full colour in the reel's luxury
grade (no blanket darkening), only a soft fall-off behind the text; cleaner frames (architectural details,
tidiest rooms). Last slide a black card. Content rules: no price, yield, rent or door number on Instagram.
5 slides, 1080x1350, two sets: A the house, B the HMO. Run from the project folder."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, HERE)
from build_reel import LUX_INT, LUX_EXT  # noqa: E402
W, H = 1080, 1350
OUT = os.path.join(PROJ, "publish", "carousel")
F = lambda n, s: ImageFont.truetype(os.path.join(REPO, "brand", "fonts", n), s)
WHITE, GREY = (255, 255, 255), (200, 200, 200)
LABEL, HEAD, BODY = "Montserrat-600.ttf", "CormorantGaramond-500-Italic.ttf", "Montserrat-500.ttf"


def still(src, t=None, y=None, w=2160, x=None, grade=LUX_INT):
    """4:5 crop (w wide) of a 2160x3840 portrait frame, graded."""
    tmp = os.path.join(PROJ, "work", "carousel", "still.png")
    inp = ["-i", src] if t is None else ["-ss", str(t), "-i", src]
    h = round(w * 1.25)
    cx = (2160 - w) // 2 if x is None else x
    cy = (3840 - h) // 2 if y is None else y
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-frames:v", "1", "-vf",
                    f"{grade},crop={w}:{h}:{cx}:{cy},scale={W}:{H}:flags=lanczos", tmp], check=True)
    return Image.open(tmp).convert("RGB")


def falloff(img, top=True, frac=0.42, strength=0.62):
    """Soft black fall-off behind the text only (top or bottom), nothing elsewhere."""
    y = np.arange(H, dtype=np.float32)[:, None] / H
    a = np.clip(((frac - y) if top else (y - (1 - frac))) / frac, 0, 1) ** 1.6 * strength
    arr = np.array(img).astype(np.float32) * (1 - a[..., None])
    return Image.fromarray(arr.astype(np.uint8))


def centred(d, text, font, top, sp=0.0, fill=WHITE):
    ws = [d.textlength(c, font=font) for c in text]
    tw = sum(ws) + sp * font.size * (len(text) - 1); x = (W - tw) / 2
    oy = d.textbbox((0, 0), text, font=font)[1]
    for c, wd in zip(text, ws):
        d.text((x, top - oy), c, font=font, fill=fill); x += wd + sp * font.size


def hairline(d, y, half=46):
    d.line([(W / 2 - half, y), (W / 2 + half, y)], fill=(255, 255, 255), width=2)


WM = Image.open(os.path.join(REPO, "brand", "logos", "wordmark-white.png")).convert("RGBA"); WM = WM.crop(WM.getbbox())


def wordmark(img, width=150, y=1236, op=0.8):
    wm = WM.resize((width, round(WM.height * width / WM.width)), Image.LANCZOS)
    wm.putalpha(wm.split()[3].point(lambda v: int(v * op)))
    img.paste(wm, ((W - wm.width) // 2, y), wm)


def block(d, top, label, head, sub=None, hs=72):
    """label / hairline / italic headline / optional Montserrat line, centred from `top`."""
    centred(d, label, F(LABEL, 24), top, sp=0.32)
    hairline(d, top + 50)
    centred(d, head, F(HEAD, hs), top + 80)
    if sub:
        centred(d, sub, F(BODY, 26), top + 80 + hs + 30, sp=0.12, fill=(225, 225, 225))


def cover(headline, sub):
    img = falloff(still(FRONT, y=30, grade=LUX_EXT), top=True, frac=0.36, strength=0.5)
    d = ImageDraw.Draw(img)
    block(d, 40, "COMING SOON", headline, sub, hs=76)
    img = falloff(img, top=False, frac=0.16, strength=0.45); wordmark(img)
    return img


def photo(src, t, label, head, sub=None, **crop):
    img = falloff(still(src, t, **crop), top=False, frac=0.45, strength=0.72)
    block(ImageDraw.Draw(img), 950, label, head, sub)
    wordmark(img, width=130, y=1246, op=0.85)  # below the text: a white logo on a white ceiling disappears
    return img


def cta():
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    centred(d, "COMING SOON", F(LABEL, 24), 470, sp=0.32)
    hairline(d, 520)
    centred(d, "Would you like the full details?", F(HEAD, 64), 560)
    centred(d, "COMMENT", F(LABEL, 22), 710, sp=0.4, fill=GREY)
    centred(d, "CAMBERWELL", F("CormorantGaramond-600.ttf", 92), 762, sp=0.12)
    centred(d, "and we'll send them over.", F(HEAD, 48), 900)
    centred(d, "Subject to contract", F(BODY, 20), 1150, sp=0.1, fill=(140, 140, 140))
    wordmark(img, width=200, y=1215, op=1.0)
    return img


R = lambda n: next(os.path.join(PROJ, "raw", f) for f in os.listdir(os.path.join(PROJ, "raw")) if f.startswith(f"IMG_{n}."))
FRONT = os.path.join(PROJ, "work", "cover_raw.png")  # clean front: blue sky, aerial removed, verticals straight (make_cover_clean.py open 3.27 v8)
sets = {
    "A_house": [
        lambda: cover("Camberwell Church Street", "A FOUR-STOREY GEORGIAN HOUSE · SE5"),
        lambda: photo(R(3356), 1.74, "TWO RECEPTION ROOMS", "Joined by opening doors", w=1620, x=300, y=1000),
        lambda: photo(R(3362), 3.09, "LOWER GROUND FLOOR", "The kitchen-diner", w=1900, x=130, y=1440),
        lambda: photo(R(3380), 4.83, "UPPER FLOORS", "Four double bedrooms", "AND TWO BATHROOMS", w=1900, x=260, y=900),
        cta,
    ],
    "B_investor": [
        # Jake, 7 Dec: let as four rooms, can be let as five
        lambda: cover("A four-room HMO", "CAMBERWELL CHURCH STREET · SE5"),
        lambda: photo(R(3393), 1.05, "LET AS FOUR ROOMS", "Can be let as five", "TENANTS IN PLACE OR VACANT", y=900),
        lambda: photo(R(3380), 4.83, "UPPER FLOORS", "Four double bedrooms", "AND TWO BATHROOMS", w=1900, x=260, y=900),
        lambda: photo(R(3356), 1.74, "FREEHOLD", "Four storeys, 2,059 sq ft", w=1620, x=300, y=1000),
        cta,
    ],
}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, ss in sets.items():
        for i, mk in enumerate(ss, 1):
            p = os.path.join(OUT, f"2026-12-07_72-camberwell_carousel-{name}_{i:02d}.jpg")
            mk().save(p, quality=95); print(p)
