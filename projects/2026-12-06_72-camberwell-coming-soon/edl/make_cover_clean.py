"""Clean cover for the Camberwell coming-soon reel (Jake, 6 Dec: "no line, just really clean and luxurious"):
the raw opening frame (IMG_3396 at 1.5 s, the outline's reference frame) with the blue sky (aerial removed) and
the reel's luxury grade, no outline, no darkening; a gentle fall-off at the bottom so the white text reads,
"COMING SOON" (Montserrat label) over "Camberwell Church Street" (Cormorant Garamond), no glow, no door number;
small faded wordmark. Text inside the 3:4 grid crop."""
import os, subprocess, sys, json
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(REPO, "scripts"))
from build_reel import LUX_EXT  # noqa: E402
import outline as ol  # noqa: E402
OUT = os.path.join(PROJ, "thumbnails", "2026-12-06_72-camberwell_coming-soon-cover_v6.jpg")
spec = json.load(open(os.path.join(REPO, "brand", "outlines", "72-camberwell-church-street-open.json")))
raw = os.path.join(PROJ, "work", "cover_raw.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", os.path.join(PROJ, "raw", "IMG_3396.MOV"),
                "-frames:v", "1", raw], check=True)
im = cv2.imread(raw); h, w = im.shape[:2]
m = ol.sky_mask(im)
em = np.zeros(m.shape, np.uint8)
for x0, y0, x1, y1 in spec["sky"]["erase"]:
    cv2.rectangle(em, (x0, y0), (x1, y1), 255, -1)
m = np.maximum(m, cv2.GaussianBlur(em.astype(np.float32) / 255, (0, 0), 2.0))[..., None]
im = np.clip(im * (1 - m) + ol.sky_plate(h, w, spec["sky"]) * m, 0, 255).astype(np.uint8)
cv2.imwrite(raw, im)
graded = os.path.join(PROJ, "work", "cover_graded.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-vf", f"{LUX_EXT},scale=1080:1920:flags=lanczos", graded], check=True)
img = Image.open(graded).convert("RGB"); W, H = img.size
# gentle fall-off over the lower third (the road), so white text reads without a band or glow
a = np.zeros((H, W), np.float32); y = np.arange(H)[:, None] / H
a[:] = np.clip((y - 0.62) / 0.38, 0, 1) ** 1.4 * 0.55
arr = np.array(img).astype(np.float32) * (1 - a[..., None])
img = Image.fromarray(arr.astype(np.uint8)); d = ImageDraw.Draw(img)
F = lambda n, s: ImageFont.truetype(os.path.join(REPO, "brand", "fonts", n), s)


def line(text, font, top, sp, fill=(255, 255, 255)):
    ws = [d.textlength(c, font=font) for c in text]
    tw = sum(ws) + sp * font.size * (len(text) - 1); x = (W - tw) / 2
    oy = d.textbbox((0, 0), text, font=font)[1]
    for c, wd in zip(text, ws):
        d.text((x, top - oy), c, font=font, fill=fill); x += wd + sp * font.size


line("COMING SOON", F("Montserrat-500.ttf", 30), 1452, 0.22)
line("Camberwell Church Street", F("CormorantGaramond-500.ttf", 82), 1500, 0.0)
wm = Image.open(os.path.join(REPO, "brand", "logos", "wordmark-white.png")).convert("RGBA"); wm = wm.crop(wm.getbbox())
wm = wm.resize((200, round(wm.height * 200 / wm.width)), Image.LANCZOS)
wm.putalpha(wm.split()[3].point(lambda v: int(v * 0.8)))
img.paste(wm, ((W - wm.width) // 2, 1745), wm)
img.save(OUT, quality=95); print(OUT)
