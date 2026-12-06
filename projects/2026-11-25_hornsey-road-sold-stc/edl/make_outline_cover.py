#!/usr/bin/env python3
"""Cover for the outlined Hornsey Road reel (6 Dec 2026): the stabilised, outlined frame with no text
on it (2.8 s, between SOLD STC and OFF-MARKET), the status and address set on the white first floor
in the reel's text style (near-black, centred, no glow, close letter spacing), small white monogram.
Text kept inside the 3:4 area Instagram shows on the profile grid."""
import os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PROJ))
SRC = os.path.join(PROJ, "exports", "2026-11-25_hornsey-road_agreed-outline_9x16_v9.mp4")
OUT = os.path.join(PROJ, "thumbnails", "2026-11-25_hornsey-road_outline-cover_v2.jpg")
F = lambda n, s: ImageFont.truetype(os.path.join(REPO, "brand", "fonts", n), s)
INK = (17, 17, 17)

png = tempfile.mktemp(suffix=".png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2.8", "-i", SRC, "-frames:v", "1", png], check=True)
im = Image.open(png).convert("RGB")
W, H = im.size
d = ImageDraw.Draw(im)


def line(text, font, top, sp=0.05, fill=INK):
    """One centred line whose glyph tops sit at 'top'."""
    ws = [d.textlength(c, font=font) for c in text]
    tw = sum(ws) + sp * font.size * (len(text) - 1)
    x = (W - tw) / 2
    oy = d.textbbox((0, 0), text, font=font)[1]
    for c, w in zip(text, ws):
        d.text((x, top - oy), c, font=font, fill=fill)
        x += w + sp * font.size
    return x - (W - tw) / 2, (W - tw) / 2


# the white first floor: sill band to y~850, a dish at x 670-725 down to y~905, windows from y~965,
# so a small label left of the dish and the headline in the clear band below it (card layout)
# Jake, 6 Dec: Cormorant Garamond for socials (headline); the small label stays in Montserrat (card style)
print("label", line("OFF-MARKET", F("Montserrat-500.ttf", 24), 866, sp=0.16))
print("head ", line("SOLD STC", F("CormorantGaramond-500.ttf", 70), 906, sp=0.04))
mono = Image.open(os.path.join(REPO, "brand", "logos", "monogram-white.png")).convert("RGBA")
mono = mono.crop(mono.getbbox())
mono = mono.resize((round(mono.width * 50 / mono.height), 50), Image.LANCZOS)
im.paste(mono, ((W - mono.width) // 2, 70), mono)  # in the sky, above the outline
im.save(OUT, quality=95)
print(OUT)
