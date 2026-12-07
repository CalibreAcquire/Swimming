"""Instagram Story for Church Lane, East Finchley (7 Dec 2026, Jake: "Give me a story for Church Lane"). Same layout
as the 72 Camberwell Story v2a Jake took: full bleed, title in the sky, the request line low over the road, space for
the link sticker under "TAP THE LINK BELOW". Both buildings in frame (DSC00295, 9:16 at full height). No door numbers,
no figures. Run from the project folder."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, os.path.join(REPO, "projects", "2026-12-06_72-camberwell-coming-soon", "edl"))
from make_carousel import F, centred, WM, LABEL, HEAD  # noqa: E402
W, H = 1080, 1920
src = os.path.join(PROJ, "raw", "photos", "DSC00295.jpg"); w, h = Image.open(src).size
cw = int(h * 9 / 16); cx = int(0.45 * w - cw / 2)  # both shopfronts as fully as a full-height 9:16 crop allows
tmp = os.path.join(PROJ, "work", "story.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
                f"crop={cw}:{h}:{cx}:0,eq=saturation=0.84:contrast=0.96,scale={W}:{H}:flags=lanczos", tmp], check=True)
base = np.array(Image.open(tmp).convert("RGB")).astype(np.float32)
y = np.arange(H, dtype=np.float32)[:, None] / H
a = np.maximum(np.clip((0.2 - y) / 0.2, 0, 1) ** 1.5 * 0.35, np.clip((y - 0.70) / 0.30, 0, 1) ** 1.3 * 0.65)
img = Image.fromarray((base * (1 - a[..., None])).astype(np.uint8)); d = ImageDraw.Draw(img)
centred(d, "FOR SALE", F(LABEL, 24), 150, sp=0.32)
d.line([(W / 2 - 46, 196), (W / 2 + 46, 196)], fill=(255, 255, 255), width=2)
centred(d, "Church Lane, East Finchley", F(HEAD, 70), 218)
centred(d, "TWO MIXED-USE FREEHOLDS · N2", F("Montserrat-500.ttf", 24), 318, sp=0.12, fill=(235, 235, 235))
wm = WM.resize((140, round(WM.height * 140 / WM.width)), Image.LANCZOS)
wm.putalpha(wm.split()[3].point(lambda v: int(v * 0.85))); img.paste(wm, ((W - wm.width) // 2, 1440), wm)
centred(d, "Would you like the full details?", F(HEAD, 58), 1530)
centred(d, "TAP THE LINK BELOW", F(LABEL, 22), 1622, sp=0.36, fill=(225, 225, 225))
out = os.path.join(PROJ, "publish", "story", "2026-12-07_church-lane_story_v1.jpg"); os.makedirs(os.path.dirname(out), exist_ok=True)
img.save(out, quality=95); print(out)
