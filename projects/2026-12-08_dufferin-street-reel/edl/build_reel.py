"""15-16 Dufferin Street, EC1: Instagram reel (8 Dec 2026, Jake: "Can you create a video for Dufferin street. Music, no
voiceovers, text overlays explains the property"). Footage: Kim's "15Dufferin slow luxury1.mov" (portrait 1080x1920,
23.976 fps, her own cut of about 2 s shots; cut points found by scene detection). Facts: 15-16-Dufferin-Street-Brochure-
Mobile.pdf (28 Nov): freehold, 7,765 sq ft over lower ground, ground and four upper floors; retail at ground and lower
ground; four self-contained office floors; refurbished (lift ground to fourth, air conditioning, engineered oak, timber
feature walls); full-height glazing; Barbican 0.3 mi, Old Street 0.4 mi, Moorgate 0.5 mi. No price, rent, yield or
income on Instagram; no door number. Keyword DUFFERIN (as the 28 Nov post). Property reel style: music only (Pop One),
label + Cormorant line, no glow, thin shadow, soft fall-off behind the words (no band), small wordmark, no outro.
Run from the project folder; writes edl/reel.json."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../2026-12-06_72-camberwell-coming-soon/edl"))
from build_reel import LUX_INT, LUX_EXT  # noqa: E402  (the luxury grade Jake approved; importing writes nothing)
SRC = "../raw/15Dufferin_slow_luxury1.mov"
FPS = 30
# v6 (Jake: "Some scenes after this show the building that appear very orange/yellow"): Kim's sunlit exteriors get a
# cooler, less saturated grade than LUX_EXT (the opener is overcast and neutral, so they jumped to orange after it).
from build_reel import CURVE  # noqa: E402
NEUTRAL_EXT = ("eq=saturation=0.6:contrast=0.94:gamma=1.0,"
               "colorbalance=rs=-0.03:bs=0.03:rm=-0.04:gm=-0.005:bm=0.04:rh=-0.03:bh=0.03," + CURVE)
FALL = ("geq=lum='lum(X,Y)*(1-0.62*pow(max(0,(Y/H-0.52)/0.48),1.5))':cb='cb(X,Y)':cr='cr(X,Y)'")  # darker toward the bottom
# v5 (Jake: "There's footage which shows the whole block"): opens on his IMG_7093, the whole block from along the
# street, with 15-16 outlined in it (brand/outlines/15-16-dufferin-street-block.json; portrait, so full frame, no
# panel; number plates blurred in work/block_7093.mp4).
# v4 (Jake: "You haven't highlighted the whole building, try the angle from the side"): the outline is now drawn on
# Kim's side angle from the 16 end (brand/outlines/15-16-dufferin-street-side.json; work/outline_side_crop.mp4 over
# work/outline_side_bg.png), which shows the full length and height of the frontage.
# v3 (Jake: "They might be better angles to outline the whole building"): opens on the whole-building outline
# (brand/outlines/15-16-dufferin-street-front.json, on Kim's landscape wide shot; cropped to the building in
# work/outline_crop.mp4 and shown whole as a panel over a blurred, darkened frame of the street, work/outline_bg.png).
# Jake's new clips: IMG_7099 (retail, ground floor) used; IMG_7095 shows a parked car's number plate and IMG_7098 the
# door number, so both stay out.
OUTLINE = "../../../brand/outlines/clips/15-16-dufferin-street-block.mp4"  # v4: ../work/outline_side_crop.mp4  # v3: ../work/outline_crop.mp4 (front)
NEW = "../raw/IMG_7099.MOV"
shots = [  # (in, out, grade, note); each inside one of Kim's shots (cuts at 2.21 13.01 15.14 17.43 19.64 26.44 29.40 ...)
    (0.0, 4.0, LUX_EXT, "15-16 outlined within the whole block; title", OUTLINE),
    (0.05, 2.17, NEUTRAL_EXT, "front, street level"),
    (13.05, 15.10, LUX_INT + "," + FALL, "retail, ground floor from the stair"),
    (0.40, 3.40, LUX_INT + "," + FALL, "retail, ground floor (Jake's clip)", NEW),
    (26.48, 29.30, LUX_INT + "," + FALL, "retail, columns and timber walls"),
    (47.42, 50.10, LUX_INT + "," + FALL, "office floor, timber feature wall"),
    (43.92, 45.71, LUX_INT + "," + FALL, "office, sash windows"),
    (63.31, 65.53, LUX_INT + "," + FALL, "office, column and lighting"),
    (67.77, 70.40, LUX_INT, "office with furniture"),
    (60.27, 63.20, NEUTRAL_EXT + "," + FALL.replace("0.62", "0.78").replace("0.52", "0.45"), "frontage; close (stronger fall-off under the words)"),
]
out = [{"file": (x[0] if x else SRC), "in": a, "dur": round(round((b - a) * FPS) / FPS, 4), "move": "none",
        "focus": [0.5, 0.5], "zoom": 1.0, "grade": g} for a, b, g, _, *x in shots]
# v3/v4 showed a landscape outline as a panel: out[0]["fit"] = {"bg": "../work/outline_side_bg.png", "width": 1080, "y": 0.40, "radius": 0}
st = [0.0]
for s in out: st.append(round(st[-1] + s["dur"], 4))
total, close = st[-1], st[-2]
LABEL = r"{\fnMontserrat SemiBold\fs40\fsp6}"
SERIF = r"{\fnCormorant Garamond Medium\fs104\fsp0}"
SMALL = r"{\fnCormorant Garamond Medium\fs84\fsp0}"
N = {"halo": False, "shadow": 2}


def line(i, label, serif, j=None, y=0.77):  # over shot i (to the end of shot j)
    j = i if j is None else j
    return dict(N, **{"from": st[i] + 0.25, "to": st[j + 1] - 0.1, "y": y, "fade": 0.5,
                      "text": LABEL + label + r"\N" + SMALL + serif})


text = [dict(N, **{"from": 0.3, "to": st[1] - 0.1, "y": 0.70, "fade": 0.8, "text": LABEL + "FOR SALE"}),
        dict(N, **{"from": 0.3, "to": st[1] - 0.1, "y": 0.745, "fade": 0.8, "text": SERIF + "Dufferin Street, EC1"}),
        line(1, "FREEHOLD · 7,765 SQ FT", "Lower ground to fourth floor"),
        line(2, "GROUND & LOWER GROUND", "Retail with full-height glazing", 3),
        line(5, "FIRST TO FOURTH FLOORS", "Four self-contained offices"),
        line(6, "CITY FRINGE", "Barbican, Old Street, Moorgate"),
        line(7, "REFURBISHED THROUGHOUT", "Lift, air conditioning, oak floors", 8),
        dict(N, **{"from": close + 0.9, "to": total - 0.05, "y": 0.755, "fade": 0.6,  # clear of the bottom 20% (Reels UI)
                   "text": LABEL + r"FOR DETAILS\N" + SMALL + "Comment DUFFERIN"})]
edl = {"format": "9x16", "fps": FPS, "shots": out, "audio": [],
       "music": {"track": 664, "start": 1.533, "bed": -17, "master": True,  # v2 (Jake: "This is a reel for Instagram"): mastered to -14 LUFS
                 "filter": "highpass=f=60,acompressor=threshold=-24dB:ratio=2:attack=200:release=1200"},
       "music_led": True, "text": text,
       "logos": [{"from": close + 0.1, "to": total, "file": "wordmark-white.png", "width": 240, "y": 0.69,
                  "opacity": 0.75, "fade": 0.8}],
       "outro": False}  # Jake, 6 Dec: no outro on property videos
if __name__ == "__main__":
    json.dump(edl, open("edl/reel.json", "w"), indent=1, ensure_ascii=False)
    print(f"{len(out)} shots, {total:.2f} s")
