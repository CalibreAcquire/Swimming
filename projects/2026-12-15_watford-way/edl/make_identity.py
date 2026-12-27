"""631-639 Watford Way: property identity mock-ups (27 Dec 2026, Jake agreed: Calibre-led branding with a light identity
per property: a name lockup, a hero image (the outlined building at dusk) and its keyword; optional single accent colour
taken from the building).

Usage: make_identity.py <hero.png> <out_dir>
Writes, for accent "none" and "brick": title card (1080x1920 video frame), reel cover (1080x1920) and carousel cover
(1080x1350), plus a comparison sheet."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../brand/fonts")
LOGOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../brand/logos")
F = lambda name, size: ImageFont.truetype(os.path.join(FONTS, name), size)  # noqa: E731
WHITE = (255, 255, 255)
BRICK = (176, 92, 66)  # Watford Way's brick, lifted a little to read on black

P = {"area": "MILL HILL", "num": "631–639", "street": "Watford Way", "keyword": "MILLHILL", "status": "COMING SOON"}


def spaced(d, xy, text, font, fill, spacing, anchor="mm"):
    """Letter-spaced text centred on xy."""
    widths = [d.textlength(c, font=font) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = xy[0] - total / 2
    for c, w in zip(text, widths):
        d.text((x, xy[1]), c, font=font, fill=fill, anchor="lm")
        x += w + spacing


def fall(img, top, strength=0.85):
    """Darken the image smoothly from `top` (0-1) to the bottom, so the lockup sits on near-black."""
    w, h = img.size
    grad = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, (y / h - top) / (1 - top))
        grad.putpixel((0, y), int(255 * strength * min(1, t * 1.6) ** 1.2))
    grad = grad.resize((w, h))
    black = Image.new("RGB", (w, h), (0, 0, 0))
    return Image.composite(black, img, grad)


def lockup(img, cy, accent, scale=1.0, label=True, keyword=False, status=True):
    d = ImageDraw.Draw(img)
    W = img.size[0]
    acc = BRICK if accent == "brick" else WHITE
    y = cy
    if status:
        spaced(d, (W / 2, y), P["status"], F("Montserrat-600.ttf", int(30 * scale)), WHITE, int(9 * scale))
        y += int(64 * scale)
    # no door numbers on screen (listing rule): the street is the name, the area the label
    y += int(20 * scale)
    d.text((W / 2, y), P["street"], font=F("CormorantGaramond-500-Italic.ttf", int(138 * scale)), fill=WHITE, anchor="mm")
    y += int(96 * scale)
    lw = int(150 * scale)
    d.line([(W / 2 - lw / 2, y), (W / 2 + lw / 2, y)], fill=acc, width=max(2, int(3 * scale)))
    y += int(46 * scale)
    if label:
        spaced(d, (W / 2, y), P["area"], F("Montserrat-600.ttf", int(30 * scale)), acc, int(11 * scale))
        y += int(50 * scale)
    if keyword:
        y += int(30 * scale)
        d.text((W / 2, y), "Comment " + P["keyword"], font=F("CormorantGaramond-500.ttf", int(64 * scale)), fill=WHITE,
               anchor="mm")
        y += int(60 * scale)
    return y


def wordmark(img, cy, width=230, opacity=0.8):
    wm = Image.open(os.path.join(LOGOS, "wordmark-white.png")).convert("RGBA")
    wm = wm.resize((width, int(wm.size[1] * width / wm.size[0])), Image.LANCZOS)
    a = wm.split()[3].point(lambda v: int(v * opacity))
    wm.putalpha(a)
    img.paste(wm, (int((img.size[0] - width) / 2), int(cy - wm.size[1] / 2)), wm)


def monogram(img, margin=48, size=70, opacity=0.6):
    m = Image.open(os.path.join(LOGOS, "monogram-white.png")).convert("RGBA")
    m = m.resize((size, int(m.size[1] * size / m.size[0])), Image.LANCZOS)
    m.putalpha(m.split()[3].point(lambda v: int(v * opacity)))
    img.paste(m, (img.size[0] - size - margin, margin), m)


def make(hero, out, accent):
    H = Image.open(hero).convert("RGB")
    # 1. title card: the video frame with the lockup in the lower third (where reel titles sit), monogram top right
    t = fall(H.copy(), 0.55, 0.8)
    lockup(t, int(1920 * 0.70), accent, scale=0.9)
    monogram(t)
    t.save(f"{out}/title-card_{accent}.png")
    # 2. reel cover: hero building, lockup, keyword, wordmark
    c = fall(H.copy(), 0.48, 0.92)
    y = lockup(c, int(1920 * 0.64), accent, scale=1.0, keyword=True)
    wordmark(c, min(1920 * 0.93, y + 120))
    c.save(f"{out}/reel-cover_{accent}.png")
    # 3. carousel cover (4:5): crop round the building, lockup at the bottom, wordmark
    w, h = H.size
    ch = int(w * 1350 / 1080)
    top = int(h * 0.13)
    k = H.crop((0, top, w, top + ch)).resize((1080, 1350), Image.LANCZOS)
    k = fall(k, 0.5, 0.92)
    y = lockup(k, int(1350 * 0.69), accent, scale=0.82, status=True)
    wordmark(k, min(1350 * 0.94, y + 80), width=200)
    k.save(f"{out}/carousel-cover_{accent}.png")


if __name__ == "__main__":
    hero, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for a in ("none", "brick"):
        make(hero, out, a)
    print("written to", out)
