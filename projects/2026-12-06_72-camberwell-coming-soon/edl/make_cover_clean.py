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
# v7 (Jake: "a more straight-on, central shot"): the moment the house is centred in the frame
SHOT, T, VER = (sys.argv[1], float(sys.argv[2]), sys.argv[3]) if len(sys.argv) > 3 else ("open", 3.27, "v7")
OUT = os.path.join(PROJ, "thumbnails", f"2026-12-06_72-camberwell_coming-soon-cover_{VER}.jpg")
spec = json.load(open(os.path.join(REPO, "brand", "outlines", f"72-camberwell-church-street-{SHOT}.json")))
track = json.load(open(os.path.join(REPO, "brand", "outlines", f"72-camberwell-church-street-{SHOT}.track.json")))
raw = os.path.join(PROJ, "work", "cover_raw.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{T:.3f}", "-i", os.path.join(REPO, spec["source"]),
                "-frames:v", "1", raw], check=True)
im = cv2.imread(raw); h, w = im.shape[:2]
m = ol.sky_mask(im)
em = np.zeros(m.shape, np.uint8)
k = min(len(track["polys"]) - 1, max(0, round((T - spec["start"]) * track["fps"])))
M, _ = cv2.estimateAffinePartial2D(np.array(track["polys"][track["ref_frame"]], np.float32),
                                   np.array(track["polys"][k], np.float32))  # erase boxes follow the house
for x0, y0, x1, y1 in spec["sky"]["erase"]:
    q = cv2.transform(np.array([[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]], np.float32), M)[0]
    cv2.fillConvexPoly(em, q.astype(np.int32), 255)
m = np.maximum(m, cv2.GaussianBlur(em.astype(np.float32) / 255, (0, 0), 2.0))[..., None]
im = np.clip(im * (1 - m) + ol.sky_plate(h, w, spec["sky"]) * m, 0, 255).astype(np.uint8)
# v8 (Jake: "it looks wonky"): straighten the perspective. Window centres measured at 3.27 s: the right
# column stands upright (1352 -> 1351), the left one drifts 28 px left from the second-floor window to the
# arched window (890 -> 862); a homography stands both columns upright, then a slight crop hides the edges
RECT = {"src": [[890, 1250], [1352, 1250], [1351, 2160], [862, 2160]],
        "dst": [[876, 1250], [1352, 1250], [1352, 2160], [876, 2160]], "zoom": 1.1}
if SHOT == "open" and abs(T - 3.27) < 0.01:
    Hm = cv2.getPerspectiveTransform(np.float32(RECT["src"]), np.float32(RECT["dst"]))
    im = cv2.warpPerspective(im, Hm, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    z = RECT["zoom"]; cw, ch = int(w / z), int(h / z); cx = 1090 - cw // 2  # centred on the house (track: 1081 at 3.27 s, +~9 after the warp)
    cx = max(0, min(w - cw, cx)); cy = (h - ch) // 2 - 120  # up a little: the warp smears the bottom rows
    im = cv2.resize(im[cy:cy + ch, cx:cx + cw], (w, h), interpolation=cv2.INTER_CUBIC)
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


line("COMING SOON", F("Montserrat-500.ttf", 30), 1490, 0.22)
line("Camberwell Church Street", F("CormorantGaramond-500.ttf", 82), 1538, 0.0)
wm = Image.open(os.path.join(REPO, "brand", "logos", "wordmark-white.png")).convert("RGBA"); wm = wm.crop(wm.getbbox())
wm = wm.resize((200, round(wm.height * 200 / wm.width)), Image.LANCZOS)
wm.putalpha(wm.split()[3].point(lambda v: int(v * 0.8)))
img.paste(wm, ((W - wm.width) // 2, 1745), wm)
img.save(OUT, quality=95); print(OUT)
