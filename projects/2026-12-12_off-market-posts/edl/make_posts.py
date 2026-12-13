"""Off-market Instagram posts (12 Dec 2026, Jake: "create 'off market' Instagram posts for all our current off market
listings. The idea is for people to comment for more details. In line with our branding - simple, elegant and
sophisticated").

One 1080x1350 post per listing, a black typographic card in the house style (VIDEO_STYLE.md cards): small spaced
Montserrat SemiBold label, fine hairline, Cormorant Garamond italic headline, quiet Montserrat lines in grey, a fine
inset frame, the comment keyword in Cormorant, wordmark at the foot. Black, white and grey only.

Discreet by design: area and postcode district only, no street, door number or photo of the building, so a post never
identifies an off-market (or strictly confidential) property. No price, rent, yield or return on Instagram.
Facts from Property (Master) on monday.com (12 Dec) and the listings' own details (Old Spotted Dog confidential
details; Base Apartments vendor note). Run from the project folder: python3 edl/make_posts.py"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PROJ))
OUT = os.path.join(PROJ, "publish", "posts")
W, H = 1080, 1350
F = lambda n, s: ImageFont.truetype(os.path.join(REPO, "brand", "fonts", n), s)  # noqa: E731
WHITE, LIGHT, GREY, DIM = (255, 255, 255), (225, 225, 225), (170, 170, 170), (120, 120, 120)
LABEL, HEAD, BODY, KEY = ("Montserrat-600.ttf", "CormorantGaramond-500-Italic.ttf", "Montserrat-500.ttf",
                          "CormorantGaramond-600.ttf")
WM = Image.open(os.path.join(REPO, "brand", "logos", "wordmark-white.png")).convert("RGBA")
WM = WM.crop(WM.getbbox())

# (file slug, area label, headline lines, fact lines, comment keyword); Property (Master) item in the comment
POSTS = [
    ("wood-green", "WOOD GREEN · N22", ["A block of six flats"], ["6 FLATS · 6 PARKING SPACES"],
     "WOODGREEN"),  # 449 High Road (3342760676)
    ("nw10", "NORTH WEST LONDON · NW10", ["Three freehold", "residential blocks"],
     ["13 FLATS · FULLY LET", "AVAILABLE TOGETHER OR INDIVIDUALLY"], "NW10"),  # 8, 14 & 29 Greenhill Road
    ("buckinghamshire", "BUCKINGHAMSHIRE", ["A Grade II listed", "market-town hotel"],
     ["43 BEDROOMS · FREEHOLD", "BAR, RESTAURANT AND FUNCTION ROOM"], "HOTEL"),  # The Bell Hotel, Winslow
    ("islington", "ISLINGTON · N1", ["A freehold ground", "rent investment"],
     ["MODERN BUILDING", "14 FLATS AND A COMMERCIAL UNIT"], "ISLINGTON"),  # Base Apartments, New North Road
    ("bayswater", "BAYSWATER · W2", ["A freehold building", "of six flats"], ["4,975 SQ FT"],
     "BAYSWATER"),  # 17 Clanricarde Gardens (street not to be named: Landstones)
    ("east-yorkshire", "EAST YORKSHIRE", ["A poultry farm"], ["FREEHOLD · VACANT POSSESSION"],
     "FARM"),  # Foston Lane Poultry Farm
    ("mill-hill", "MILL HILL · NW7", ["A parade of five shops", "with eight flats above"],
     ["FREEHOLD · FULLY LET · 7,185 SQ FT"], "MILLHILL"),  # 631-639 Watford Way
    ("camberwell", "CAMBERWELL · SE5", ["A Georgian HMO"],
     ["FOUR STOREYS · FREEHOLD", "LET AS FOUR ROOMS, CAN BE FIVE"], "CAMBERWELL"),  # 72 Camberwell Church Street
    ("brixton-hill", "BRIXTON HILL · SW2", ["A shop with", "eight flats above"],
     ["FREEHOLD · VACANT POSSESSION"], "BRIXTON"),  # 64 Morrish Road
    ("forest-gate", "FOREST GATE · E7", ["A Grade II listed", "former pub"],
     ["RESOLUTION TO GRANT PLANNING FOR", "22 FLATS AND 14 SERVICED APARTMENTS"], "FORESTGATE"),  # Old Spotted Dog
    # Jake, 13 Dec: four flats, Knightsbridge, very discreet, bulk sale only, details after proof of funds
    # (price in the region of £5m and "below market value" kept off Instagram: no prices on Instagram)
    ("knightsbridge", "KNIGHTSBRIDGE · PRIME CENTRAL LONDON", ["Four flats,", "sold together"],
     ["AVAILABLE AS ONE LOT ONLY", "DETAILS ON PROOF OF FUNDS"], "KNIGHTSBRIDGE"),
]


def centred(d, text, font, top, sp=0.0, fill=WHITE, feat=None):
    """Text centred on the page from `top` (its ink top), with optional letter spacing (fraction of size).
    feat: OpenType features, e.g. ["lnum"] for lining figures in Cormorant (its default figures are old-style)."""
    if feat:  # set as one run so the feature applies; spacing per character as below would drop it
        tw = d.textlength(text, font=font, features=feat) + sp * font.size * (len(text) - 1)
        x = (W - tw) / 2
        oy = d.textbbox((0, 0), text, font=font, features=feat)[1]
        for c in text:
            d.text((x, top - oy), c, font=font, fill=fill, features=feat)
            x += d.textlength(c, font=font, features=feat) + sp * font.size
        return tw
    ws = [d.textlength(c, font=font) for c in text]
    tw = sum(ws) + sp * font.size * (len(text) - 1)
    x = (W - tw) / 2
    oy = d.textbbox((0, 0), text, font=font)[1]
    for c, wd in zip(text, ws):
        d.text((x, top - oy), c, font=font, fill=fill)
        x += wd + sp * font.size
    return tw


def hairline(d, y, half=46, fill=WHITE):
    d.line([(W / 2 - half, y), (W / 2 + half, y)], fill=fill, width=2)


def post(area, head, facts, key):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([44, 44, W - 45, H - 45], outline=(58, 58, 58), width=1)  # fine inset frame
    centred(d, "OFF MARKET", F(LABEL, 26), 150, sp=0.42)
    hairline(d, 204)
    # the property: area, headline, facts, centred as a group in the upper half
    hs, gap = 84, 96
    block_h = 60 + gap * len(head) + 34 + 46 * len(facts) - 22  # area line to the last fact line
    y0 = round((204 + 840) / 2 - block_h / 2)  # centred between the two hairlines
    centred(d, area, F(LABEL, 22), y0, sp=0.34, fill=GREY)
    y = y0 + 60
    for ln in head:
        centred(d, ln, F(HEAD, hs), y)
        y += gap
    y += 34
    for ln in facts:
        centred(d, ln, F(BODY, 24), y, sp=0.14, fill=LIGHT)
        y += 46
    # the ask
    hairline(d, 840, half=30, fill=DIM)
    centred(d, "COMMENT", F(LABEL, 20), 880, sp=0.42, fill=GREY)
    centred(d, key, F(KEY, 96 if len(key) <= 10 else 84), 925, sp=0.1, feat=["lnum"])
    centred(d, "for the full details", F(HEAD, 46), 1050, fill=LIGHT)
    centred(d, "Subject to contract", F(BODY, 18), 1168, sp=0.1, fill=DIM)
    wm = WM.resize((170, round(WM.height * 170 / WM.width)), Image.LANCZOS)
    img.paste(wm, ((W - wm.width) // 2, 1222), wm)
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for slug, area, head, facts, key in POSTS:
        p = os.path.join(OUT, f"2026-12-12_off-market_{slug}.jpg")
        post(area, head, facts, key).save(p, quality=95)
        print(p)
