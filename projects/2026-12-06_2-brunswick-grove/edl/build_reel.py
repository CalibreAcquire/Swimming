"""2 Brunswick Grove, N11: "Coming soon" reel (6 Dec 2026, Jake: "Brunswick is coming soon").
Footage: Kim's walkthrough (raw/2Brunswick walkthough.mov, 2:41, iPhone 1080x1920, 23.976 fps), one take.
Facts: Kim's floor plans in Drive (2Brunswick Grove > Floor): kitchen/dining room 8.47 x 5.59 m, living room,
two bedrooms and a bathroom on each of the first and second floors, rear garden 7.73 x 22.67 m backing onto
the park. Nothing numeric on screen (no brochure yet; floor plan sizes carry no warranty).
House style for property reels (brand/learnings.md, 6 Dec): front with a blue sky (no outline: Jake, 6 Dec, a single
residential house; brand/outlines/2-brunswick-grove-front.json), luxury grade, music bed, slow 4-beat cuts, title "COMING SOON / Brunswick Grove"
(street name, no door number, Cormorant Garamond, no glow), small faded wordmark and the register line on the
close, no outro. Shots without the owners' clutter (kids' garden toys, loft room) left out.
Run from the project folder."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../2026-12-06_72-camberwell-coming-soon/edl"))
from build_reel import LUX_INT, LUX_EXT  # noqa: E402  (the Camberwell look Jake approved)

# Music: Infinity (440) to v4. Music previews (7 Dec, Jake "not keen on the music"): env TRACK, BPM, START,
# BEATS (per interior shot), OPEN (beats on the front and park shots), BED (LUFS), OUT (EDL path).
# v5 (Jake, 7 Dec: "G is fine"): Pop One (Mixkit 664), 80.75 bpm from 1.533 s, 3-beat interiors, 4-beat front and park.
TRACK, BPM, START = int(os.environ.get("TRACK", 664)), float(os.environ.get("BPM", 80.750)), float(os.environ.get("START", 1.533))
NB, NO = int(os.environ.get("BEATS", 3)), int(os.environ.get("OPEN", 4))
BEAT, FPS = 60 / BPM, 30  # on the beat from START
W = "../raw/2Brunswick walkthough.mov"
shots = [  # (file, in, beats, grade)
    ("../work/front_sky_9x16.mp4", 0.0, NO, LUX_EXT),  # front, blue sky, no outline (single house); title
    (W, 19.6, NB, LUX_INT),     # kitchen island under the roof lights
    (W, 25.4, NB, LUX_INT),     # kitchen to the garden doors
    (W, 87.6, NB, LUX_INT),     # dining area
    (W, 91.6, NB, LUX_INT),     # living room
    (W, 44.4, NB, LUX_EXT),     # deck looking over the garden to the park
    (W, 104.6, NB, LUX_INT),    # bedroom
    (W, 112.2, NB, LUX_INT),    # bedroom
    (W, 120.6, NB, LUX_INT),    # bathroom
    (W, 145.6, NB, LUX_INT),    # shower room
    ("../work/park_sky_9x16.mp4", 0.0, NO, LUX_EXT),  # the park behind the garden, blue sky; wordmark, register
]
out, t = [], 0
for f, a, beats, grade in shots:
    t0 = round(t * BEAT * FPS) / FPS
    t += beats
    t1 = round(t * BEAT * FPS) / FPS
    out.append({"file": f, "in": a, "dur": round(t1 - t0, 4), "move": "none", "focus": [0.5, 0.5], "zoom": 1.0,
                "grade": grade})
total = round(sum(s["dur"] for s in out), 3)
close = total - out[-1]["dur"]
LABEL = r"{\fnMontserrat SemiBold\fs40\fsp6}"
SERIF = r"{\fnCormorant Garamond Medium\fs118\fsp0}"
edl = {
    "format": "9x16", "fps": 30, "shots": out, "audio": [],
    "music": {"track": 440, "start": 18.25, "bed": -8, "master": False,  # about -20 LUFS after the softening
              "filter": "lowpass=f=4500,highpass=f=90,acompressor=threshold=-30dB:ratio=3:attack=300:release=1500"}
             if TRACK == 440 else  # previews: a music-only reel at its own level, no muffling
             {"track": TRACK, "start": START, "bed": float(os.environ.get("BED", -17)), "master": False,
              "filter": "highpass=f=60,acompressor=threshold=-24dB:ratio=2:attack=200:release=1200"},
    "music_led": True,
    "text": [{"from": 0.25, "to": out[0]["dur"] - 0.05, "y": 0.105, "fade": 0.8, "halo": False, "shadow": 2,  # in the sky above the house
              "text": LABEL + "COMING SOON"},
             {"from": 0.25, "to": out[0]["dur"] - 0.05, "y": 0.15, "fade": 0.8, "halo": False, "shadow": 2,
              "text": SERIF + "Brunswick Grove"},
             {"from": close + 0.9, "to": total - 0.05, "y": 0.545, "fade": 0.6, "halo": False, "shadow": 2,  # open sky below the branches
              "text": LABEL + r"FOR DETAILS\N{\fnCormorant Garamond Medium\fs84\fsp0}Comment BRUNSWICK"}],
    # v4 (Jake, 7 Dec): a residential house, not the core offer: no register line, no early-access framing
    "logos": [{"from": close + 0.1, "to": total, "file": "wordmark-white.png", "width": 240, "y": 0.475,
               "opacity": 0.75, "fade": 0.8}],
    "outro": False,
}
json.dump(edl, open(os.environ.get("OUT", "edl/reel.json"), "w"), indent=1)
print(f"{len(out)} shots, {total:.2f} s")
