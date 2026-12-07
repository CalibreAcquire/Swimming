"""Story v2 for 72 Camberwell Church Street (7 Dec 2026, Jake: "I don't like the story" — v1 was the house framed
on black). Full bleed on the clean front (work/cover_graded.png: blue sky, aerial removed, verticals
straight, luxury grade; the cover Jake approved), house card typography, no yellow:
title in the sky above the roof, the request line low over the road (an all-low layout was tried: the title
crowded the railings and pavement).
Space for Jake's link sticker under "TAP THE LINK BELOW", clear of the reply bar. Run from the project folder."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from make_carousel import F, centred, WM, LABEL, HEAD, BODY  # noqa: E402
W, H = 1080, 1920
OUTD = os.path.join(PROJ, "publish", "story")
base = np.array(Image.open(os.path.join(PROJ, "work", "cover_graded.png")).convert("RGB")).astype(np.float32)
y = np.arange(H, dtype=np.float32)[:, None] / H


def shade(top_frac=0.0, top_s=0.0, bot_from=0.74, bot_s=0.62):
    a = np.zeros((H, 1), np.float32)
    if top_frac: a = np.maximum(a, np.clip((top_frac - y) / top_frac, 0, 1) ** 1.5 * top_s)
    a = np.maximum(a, np.clip((y - bot_from) / (1 - bot_from), 0, 1) ** 1.3 * bot_s)
    return Image.fromarray((base * (1 - a[..., None])).astype(np.uint8))


def hl(d, yy, half=46): d.line([(W / 2 - half, yy), (W / 2 + half, yy)], fill=(255, 255, 255), width=2)


def wordmark(img, yy, width=140, op=0.85):
    wm = WM.resize((width, round(WM.height * width / WM.width)), Image.LANCZOS)
    wm.putalpha(wm.split()[3].point(lambda v: int(v * op))); img.paste(wm, ((W - wm.width) // 2, yy), wm)


def request(d, top):
    centred(d, "Would you like the full details?", F(HEAD, 58), top)
    centred(d, "TAP THE LINK BELOW", F(LABEL, 22), top + 92, sp=0.36, fill=(225, 225, 225))


# a: title in the sky
img = shade(top_frac=0.2, top_s=0.35, bot_from=0.72, bot_s=0.65); d = ImageDraw.Draw(img)
centred(d, "COMING SOON", F(LABEL, 24), 150, sp=0.32); hl(d, 196)
centred(d, "Camberwell Church Street", F(HEAD, 74), 218)  # clear of the chimneys (from y 292)
wordmark(img, 1440); request(d, 1530)
img.save(os.path.join(OUTD, "2026-12-07_72-camberwell_story_v2a.jpg"), quality=95)
print("ok")
