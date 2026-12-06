"""Clean cover for the 2 Brunswick Grove coming-soon reel (property cover rules, brand/learnings.md 6 Dec):
no outline, blue sky, luxury grade, house straight-on and centred, small spaced label + Cormorant headline
(street name, no door number), small faded wordmark; text inside the 3:4 grid crop."""
import os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, os.path.join(REPO, "scripts")); sys.path.insert(0, os.path.join(REPO, "projects", "2026-12-06_72-camberwell-coming-soon", "edl"))
import outline as ol  # noqa: E402
from build_reel import LUX_EXT  # noqa: E402
T = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
OUT = os.path.join(PROJ, "thumbnails", "2026-12-06_2-brunswick-grove_coming-soon-cover_v1.jpg")
raw = os.path.join(PROJ, "work", "cover_raw.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{T}", "-i", os.path.join(PROJ, "raw", "2Brunswick walkthough.mov"),
                "-frames:v", "1", raw], check=True)
im = cv2.imread(raw); h, w = im.shape[:2]
m = ol.sky_mask(im)
# close thin gaps in the sky (the overhead wire), keep anything wider than ~16 px (finials, chimneys)
m = cv2.morphologyEx((m * 255).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.5)[..., None]
im = np.clip(im * (1 - m) + ol.sky_plate(h, w, {"span": 0.3}) * m, 0, 255).astype(np.uint8)
# centre the house (it sits right of centre in every frame: tracked centre x 607-631 of 1080)
z = 1.08; cw, ch = int(w / z), int(h / z); cx = max(0, min(w - cw, 620 - cw // 2)); cy = (h - ch) // 2 - 60
im = cv2.resize(im[cy:cy + ch, cx:cx + cw], (w, h), interpolation=cv2.INTER_CUBIC)
cv2.imwrite(raw, im)
graded = os.path.join(PROJ, "work", "cover_graded.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-vf", LUX_EXT, graded], check=True)
img = Image.open(graded).convert("RGB"); W, H = img.size
a = np.clip((np.arange(H)[:, None] / H - 0.62) / 0.38, 0, 1) ** 1.4 * 0.5
img = Image.fromarray((np.array(img).astype(np.float32) * (1 - a[..., None])).astype(np.uint8)); d = ImageDraw.Draw(img)
F = lambda n, s: ImageFont.truetype(os.path.join(REPO, "brand", "fonts", n), s)


def line(text, font, top, sp, fill=(255, 255, 255)):
    ws = [d.textlength(c, font=font) for c in text]
    tw = sum(ws) + sp * font.size * (len(text) - 1); x = (W - tw) / 2
    oy = d.textbbox((0, 0), text, font=font)[1]
    for c, wd in zip(text, ws):
        d.text((x, top - oy), c, font=font, fill=fill); x += wd + sp * font.size


line("COMING SOON", F("Montserrat-500.ttf", 30), 1452, 0.22)
line("Brunswick Grove", F("CormorantGaramond-500.ttf", 92), 1500, 0.0)
wm = Image.open(os.path.join(REPO, "brand", "logos", "wordmark-white.png")).convert("RGBA"); wm = wm.crop(wm.getbbox())
wm = wm.resize((200, round(wm.height * 200 / wm.width)), Image.LANCZOS)
wm.putalpha(wm.split()[3].point(lambda v: int(v * 0.8)))
img.paste(wm, ((W - wm.width) // 2, 1745), wm)
img.save(OUT, quality=95); print(OUT)
