"""Cover for the Camberwell coming-soon reel (6 Dec 2026): the outlined opening frame (blue sky, house
outlined, outside darkened) with the reel's luxury grade, the status and street on the dark road below the house (the sky band is too shallow)
(Jake's social style: small spaced Montserrat label, Cormorant Garamond headline, no glow, no door number),
inside the 3:4 area Instagram shows on the profile grid; small white wordmark low in the frame."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, HERE)
from build_reel import LUX_EXT  # noqa: E402
OUT = os.path.join(PROJ, "thumbnails", "2026-12-06_72-camberwell_coming-soon-cover_v5.jpg")
F = lambda n, s: ImageFont.truetype(os.path.join(REPO, "brand", "fonts", n), s)
png = os.path.join(PROJ, "work", "cover_frame.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "3.0", "-i", os.path.join(PROJ, "work", "open_outline_9x16.mp4"),
                "-frames:v", "1", "-vf", LUX_EXT, png], check=True)
im = Image.open(png).convert("RGB"); W, H = im.size; d = ImageDraw.Draw(im)


def line(text, font, top, sp, fill=(255, 255, 255)):
    ws = [d.textlength(c, font=font) for c in text]
    tw = sum(ws) + sp * font.size * (len(text) - 1); x = (W - tw) / 2
    oy = d.textbbox((0, 0), text, font=font)[1]
    for c, w in zip(text, ws):
        d.text((x, top - oy), c, font=font, fill=fill); x += w + sp * font.size
    return tw


line("COMING SOON", F("Montserrat-500.ttf", 32), 1418, 0.2)
print("headline width", round(line("Camberwell Church Street", F("CormorantGaramond-500.ttf", 84), 1468, 0.0)))
wm = Image.open(os.path.join(REPO, "brand", "logos", "wordmark-white.png")).convert("RGBA"); wm = wm.crop(wm.getbbox())
wm = wm.resize((220, round(wm.height * 220 / wm.width)), Image.LANCZOS)
a = wm.split()[3].point(lambda v: int(v * 0.8)); wm.putalpha(a)
im.paste(wm, ((W - wm.width) // 2, 1730), wm)  # below the grid crop (240-1680)
im.save(OUT, quality=95); print(OUT)
