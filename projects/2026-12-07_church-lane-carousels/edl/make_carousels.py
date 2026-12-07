"""Instagram carousels for 5 Church Lane and 7 Church Lane, East Finchley N2, marketed separately (7 Dec 2026, Jake:
"Create carousels for 5 and 7 church lane as separate buildings for sale. Two carousels"). House card style as the
72 Camberwell v2 carousels (brand/learnings.md, 7 Dec). Facts: 5-Church-Lane-N2-Brochure.pdf (5 Dec) and
7-Church-Lane-N2-Brochure.pdf (30 Nov). Photos (Drive "5 & 7 Church Lane"): DSC00295 (full-size street photo) and the
"Website images (split)" set (1340x896). No price, rent, yield or return; street name without door numbers (6 Dec rule):
the two are told apart by what they hold. One comment keyword, CHURCHLANE, for both (the reply can send No. 5, No. 7
and the whole). Run from the project folder."""
import os, subprocess, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, os.path.join(REPO, "projects", "2026-12-06_72-camberwell-coming-soon", "edl"))
from make_carousel import F, centred, hairline, falloff, block, wordmark, LABEL, HEAD, BODY, GREY, W, H  # noqa: E402
OUT = os.path.join(PROJ, "publish", "carousel")
PH = os.path.join(PROJ, "raw", "photos")
SOFT = "eq=saturation=0.84:contrast=0.96"


def still(name, cx=0.5, zoom=1.0, cy=0.5, grade=SOFT):
    src = os.path.join(PH, name); w, h = Image.open(src).size
    ch = int(h / zoom); cw = int(ch * 0.8)
    x = int(min(max(cx * w - cw / 2, 0), w - cw)); y = int(min(max(cy * h - ch / 2, 0), h - ch))
    sharpen = ",unsharp=5:5:0.6" if cw < W else ""  # the web-size interiors are upscaled about 1.5x
    tmp = os.path.join(PROJ, "work", "still.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
                    f"crop={cw}:{ch}:{x}:{y},{grade},scale={W}:{H}:flags=lanczos{sharpen}", tmp], check=True)
    return Image.open(tmp).convert("RGB")


def cover(sub, **crop):
    img = falloff(still("DSC00295.jpg", **crop), top=True, frac=0.36, strength=0.55)
    block(ImageDraw.Draw(img), 60, "FOR SALE", "Church Lane, East Finchley", sub, hs=70)
    img = falloff(img, top=False, frac=0.16, strength=0.45); wordmark(img)
    return img


def slide(name, label, head, sub=None, **crop):
    img = falloff(still(name, **crop), top=False, frac=0.45, strength=0.72)
    block(ImageDraw.Draw(img), 950, label, head, sub)
    wordmark(img, width=130, y=1246, op=0.85)
    return img


def cta():
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    centred(d, "FOR SALE", F(LABEL, 24), 470, sp=0.32)
    hairline(d, 520)
    centred(d, "Would you like the full details?", F(HEAD, 64), 560)
    centred(d, "COMMENT", F(LABEL, 22), 710, sp=0.4, fill=GREY)
    centred(d, "CHURCHLANE", F("CormorantGaramond-600.ttf", 86), 764, sp=0.1)
    centred(d, "and we'll send them over.", F(HEAD, 48), 900)
    centred(d, "Subject to contract", F(BODY, 20), 1150, sp=0.1, fill=(140, 140, 140))
    wordmark(img, width=200, y=1215, op=1.0)
    return img


LOC = "EAST FINCHLEY · NORTHERN LINE, ZONE 3"
sets = {
    "no5": [  # 5 Church Lane: barber, studio with courtyard, two-bed flat
        lambda: cover("A SHOP AND TWO FLATS · N2", cx=0.36, zoom=1.3, cy=0.42),
        lambda: slide("cl5-barber.jpg", "THE SHOP", "Let to a barber", "TEN-YEAR LEASE FROM 2024", cx=0.45),
        lambda: slide("cl5-flat5b-dining.jpg", "TWO FLATS", "A studio and a two-bedroom flat", "THE STUDIO HAS ITS OWN COURTYARD", cx=0.55),
        lambda: slide("DSC00295.jpg", "1,282 SQ FT", "Fully let", LOC, cx=0.3, zoom=1.0, cy=0.5),
        cta,
    ],
    "no7": [  # 7 Church Lane: gym with rear yard, three-bed flat with own entrance
        lambda: cover("A COMMERCIAL UNIT AND A FLAT · N2", cx=0.60, zoom=1.3, cy=0.42),
        lambda: slide("cl7-gym.jpg", "THE COMMERCIAL UNIT", "Let to a gym", "TEN-YEAR LEASE FROM 2023 · REAR YARD", cx=0.5),
        lambda: slide("cl7-flat7a-living.jpg", "THREE-BEDROOM FLAT", "With its own entrance", cx=0.45),
        lambda: slide("cl7-flat7a-kitchen.jpg", "1,528 SQ FT", "Fully let", LOC, cx=0.5),
        cta,
    ],
}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, ss in sets.items():
        for i, mk in enumerate(ss, 1):
            p = os.path.join(OUT, f"2026-12-07_church-lane-{name}_carousel_{i:02d}.jpg"); mk().save(p, quality=95); print(p)
