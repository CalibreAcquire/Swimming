"""631-639 Watford Way, Mill Hill NW7: main Instagram reel (15 Dec 2026, Jake: "Create the videos for me").
Footage: the 15 Dec iPhone shoot (raw/, 4K portrait 60 fps). Exteriors with a blue sky over the overcast one
(brand/outlines/631-639-watford-way-{front,rear}-sky.json -> work/{front,rear}-sky.mp4; number plates blurred in work/front-sky_blur.mp4 and
in work/rear_blur.mp4). Facts: Property (Master) item 3399715376 and Jake's answers (notes.md): five shops (the corner
suit shop to the betting shop), six one-bed flats and two four-bed flats, about 7,185 sq ft over ground, first and
second floors, freehold, fully let, long-standing tenants, rear parking, planning permission for two studio flats at
the rear. No price, rent, yield or tenant names; no text over another business's shopfront.
Held until the off-market period ends (Jake, 15 Dec). House property-reel style as Dufferin Street: label + Cormorant
line, no glow, thin shadow, soft fall-off behind the words, small wordmark, no outro, music only (Mixkit 186).
Run from the project folder; writes edl/reel.json."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../2026-12-06_72-camberwell-coming-soon/edl"))
from build_reel import LUX_INT, LUX_EXT  # noqa: E402
# 16 Dec: not the house LUX grades here. The iPhone shot HDR (now tone-mapped, scripts/hdr.py); on top of that the LUX
# grades (lower saturation and contrast, lifted blacks) made it pale and washed out (Jake). A natural grade instead:
LUX_EXT = "eq=contrast=1.03,curves=all='0/0 0.85/0.81 1/0.95'"
LUX_INT = "eq=contrast=1.02,curves=all='0/0 0.9/0.87 1/0.97'"
FPS = 30
FALL = ("geq=lum='lum(X,Y)*(1-0.62*pow(max(0,(Y/H-0.52)/0.48),1.5))':cb='cb(X,Y)':cr='cr(X,Y)'")
END_DARK = ("geq=lum='lum(X,Y)*(1-0.80*min(1,T/0.8)*min(1,max(0,(Y/H-0.50)/0.18)))'"
            ":cb='128+(cb(X,Y)-128)*(1-0.5*min(1,T/0.8)*min(1,max(0,(Y/H-0.50)/0.18)))'"
            ":cr='128+(cr(X,Y)-128)*(1-0.5*min(1,T/0.8)*min(1,max(0,(Y/H-0.50)/0.18)))'")  # eases in over 0.8 s
R = lambda n: f"../raw/IMG_{n}.MOV"  # noqa: E731
# 27 Dec 2026 (Jake: "Apply the dark look and identity to the Watford Way reels"): the brand dark look (scripts/looks.py
# dark_b) on the brand moments (the opening exterior, now at dusk, and the close); the property shots stay natural.
# The identity lockup (scripts/property_identity.py, brick accent) replaces the opening title and the closing CTA.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../scripts"))
from looks import LOOKS  # noqa: E402
DARK = LOOKS["dark_b"]
DUSK = LOOKS["dusk"]  # the front, turned to dusk under its dusk sky
ID = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../graphics/identity")
LOCK_OPEN, LOCK_CLOSE = os.path.join(ID, "lockup_open.png"), os.path.join(ID, "lockup_close.png")
shots = [  # (file, in, out, grade, note)
    ("../work/front-dusk_blur.mp4", 0.2, 4.2, DUSK + "," + FALL, "front of the parade at dusk; identity lockup"),
    (R(3503), 1.0, 3.6, LUX_INT + "," + FALL, "suit shop"),
    (R(3582), 1.0, 3.6, LUX_INT + "," + FALL, "barber"),
    (R(3528), 1.0, 3.6, LUX_INT + "," + FALL, "four-bed flat, living room"),
    (R(3526), 1.0, 3.3, LUX_INT + "," + FALL, "kitchen"),
    (R(3532), 1.0, 3.3, LUX_INT + "," + FALL, "bedroom"),
    (R(3553), 1.0, 3.4, LUX_INT + "," + FALL, "one-bed flat, living room"),
    (R(3561), 1.0, 3.0, LUX_INT + "," + FALL, "bathroom"),
    ("../work/rear-sky.mp4", 0.2, 3.0, LUX_EXT + "," + FALL, "rear yard: parking and the studio planning"),
    ("../work/end_front_dusk.png", 0.0, 3.4, DUSK + "," + END_DARK, "close: the front at dusk held; lockup + CTA"),
]
out = [{"file": f, "in": a, "dur": round(round((b - a) * FPS) / FPS, 4), "move": "none", "focus": [0.5, 0.5],
        "zoom": 1.0, "grade": g} for f, a, b, g, _ in shots]
out[-1].update({"move": "push", "focus": [0.5, 0.4]})
st = [0.0]
for s in out:
    st.append(round(st[-1] + s["dur"], 4))
total, close = st[-1], st[-2]
LABEL = r"{\fnMontserrat SemiBold\fs40\fsp6}"
SERIF = r"{\fnCormorant Garamond Medium\fs104\fsp0}"
SMALL = r"{\fnCormorant Garamond Medium\fs84\fsp0}"
N = {"halo": False, "shadow": 2}


def line(i, label, serif, j=None, y=0.77):  # over shot i (to the end of shot j)
    j = i if j is None else j
    return dict(N, **{"from": st[i] + 0.25, "to": st[j + 1] - 0.1, "y": y, "fade": 0.5,
                      "text": LABEL + label + r"\N" + SMALL + serif})


text = [
        line(1, "FIVE BUILDINGS · FREEHOLD", "Shops with flats above"),
        line(2, "FIVE SHOPS · FULLY LET", "Long-standing tenants"),
        line(3, "EIGHT FLATS ABOVE", "Six one-bed, two four-bed", 5),
        line(6, "7,185 SQ FT", "Over three floors", 7),
        line(8, "REAR PARKING · PLANNING GRANTED", "For two studio flats"),
        ]
edl = {"format": "9x16", "fps": FPS, "shots": out, "audio": [],
       "music": {"track": 186, "start": 20, "bed": -17, "master": True,
                 "filter": "highpass=f=60,acompressor=threshold=-24dB:ratio=2:attack=200:release=1200"},
       "music_led": True, "text": text,
       "logos": [{"from": 0.3, "to": st[1] - 0.1, "file": LOCK_OPEN, "width": 1080, "y": 0.74, "fade": 0.6},
                 {"from": close + 0.5, "to": total + 1.0, "file": "wordmark-white.png", "width": 220, "y": 0.62,
                  "opacity": 0.75, "fade": 0.8},
                 {"from": close + 0.8, "to": total + 1.0, "file": LOCK_CLOSE, "width": 1080, "y": 0.76, "fade": 0.6}],
       "outro": False}  # no outro on property videos
if __name__ == "__main__":
    json.dump(edl, open("edl/reel.json", "w"), indent=1, ensure_ascii=False)
    print(f"{len(out)} shots, {total:.2f} s")
