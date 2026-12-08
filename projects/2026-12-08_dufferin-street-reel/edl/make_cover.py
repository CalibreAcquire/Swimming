"""Reel cover for 15-16 Dufferin Street (8 Dec 2026): the clean front from Kim's footage in the reel's grade, soft
fall-off over the street, FOR SALE label over "Dufferin Street, EC1" in Cormorant Garamond (no glow), small wordmark.
Text inside the profile grid's 3:4 crop (y 240-1680). Run from the project folder."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, os.path.join(REPO, "projects", "2026-12-06_72-camberwell-coming-soon", "edl"))
from make_carousel import F, centred, WM, LABEL, HEAD, LUX_EXT  # noqa: E402
T = float(sys.argv[1]) if len(sys.argv) > 1 else 18.2
OUT = os.path.join(PROJ, "thumbnails", "2026-12-08_dufferin-street_reel-cover_v1.jpg")
tmp = os.path.join(PROJ, "work", "cover.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(T), "-i", os.path.join(PROJ, "raw", "15Dufferin_slow_luxury1.mov"),
                "-frames:v", "1", "-vf", LUX_EXT, tmp], check=True)
im = np.array(Image.open(tmp).convert("RGB")).astype(np.float32); H, W = im.shape[:2]
y = np.arange(H, dtype=np.float32)[:, None] / H
a = np.clip((y - 0.55) / 0.45, 0, 1) ** 1.4 * 0.6
img = Image.fromarray((im * (1 - a[..., None])).astype(np.uint8)); d = ImageDraw.Draw(img)
centred(d, "FOR SALE", F(LABEL, 30), 1330, sp=0.32)
d.line([(W / 2 - 50, 1386), (W / 2 + 50, 1386)], fill=(255, 255, 255), width=2)
centred(d, "Dufferin Street, EC1", F(HEAD, 92), 1414)
wm = WM.resize((190, round(WM.height * 190 / WM.width)), Image.LANCZOS)
wm.putalpha(wm.split()[3].point(lambda v: int(v * 0.85))); img.paste(wm, ((W - wm.width) // 2, 1580), wm)
img.save(OUT, quality=95); print(OUT)
