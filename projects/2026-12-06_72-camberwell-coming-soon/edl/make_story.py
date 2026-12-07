"""Instagram Story for 72 Camberwell Church Street (7 Dec 2026, Jake: "give me a story, and I'll include the link
for people to request details"). 1080x1920, house card style (as the v2 carousels): black ground, the clean front
of the house framed like a print, small spaced label, hairline, Cormorant Garamond italic headline, no yellow,
wordmark. Space left for Jake's link sticker under "Tap the link below", above the reply bar.
Text kept out of the top 200 px (progress bar, profile). Run from the project folder."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from make_carousel import F, centred, hairline, WM, LABEL, HEAD, BODY, GREY, LUX_EXT  # noqa: E402
W, H = 1080, 1920
OUT = os.path.join(PROJ, "publish", "story", "2026-12-07_72-camberwell_story_v1.jpg")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
FRONT = os.path.join(PROJ, "work", "cover_raw.png")
PW, Y0, Y1 = 900, 450, 2850  # framed photo width; source rows (sky over the chimneys to the pavement)
tmp = os.path.join(PROJ, "work", "carousel", "story_front.png")
ph = round(PW * (Y1 - Y0) / 2160)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", FRONT, "-vf",
                f"{LUX_EXT},crop=2160:{Y1 - Y0}:0:{Y0},scale={PW}:{ph}:flags=lanczos", tmp], check=True)
photo = Image.open(tmp).convert("RGB")
a = np.clip((np.arange(ph, dtype=np.float32)[:, None] / ph - 0.82) / 0.18, 0, 1) ** 1.5 * 0.55  # soft fall-off under the wordmark
photo = Image.fromarray((np.array(photo).astype(np.float32) * (1 - a[..., None])).astype(np.uint8))
img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
centred(d, "COMING SOON", F(LABEL, 24), 200, sp=0.32)
hairline(d, 250)
centred(d, "Camberwell Church Street", F(HEAD, 76), 282)
centred(d, "A FOUR-STOREY GEORGIAN HOUSE · SE5", F(BODY, 24), 388, sp=0.12, fill=(225, 225, 225))
PY = 456
img.paste(photo, ((W - PW) // 2, PY))
wm = WM.resize((130, round(WM.height * 130 / WM.width)), Image.LANCZOS)
wm.putalpha(wm.split()[3].point(lambda v: int(v * 0.85)))
img.paste(wm, ((W - wm.width) // 2, PY + ph - wm.height - 34), wm)
y = PY + ph + 56
centred(d, "Would you like the full details?", F(HEAD, 56), y)
centred(d, "TAP THE LINK BELOW", F(LABEL, 22), y + 96, sp=0.36, fill=GREY)
img.save(OUT, quality=95); print(OUT, "photo", PY, PY + ph, "sticker space from", y + 150)
