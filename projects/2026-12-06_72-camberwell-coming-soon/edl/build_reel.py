"""72 Camberwell Church Street: "Coming soon" reel, early release (6 Dec 2026).
Format: brand/formats/under_offer_reel.md with the status "COMING SOON". Music only, chilled
(Jake, 5 Nov: listing reels chilled, not house): Serene View (443, 117.5 bpm, beat 0.5106 s,
on the beat from 4.11 s). 6-beat opening with the status and address, 4-beat shots (v3, Jake: "slower will work better"; was 2-beat), 6-beat close
on the wordmark and the register link.
6 Dec v2 (Jake: opening far too dark; outline the building): the two street shots carry the
outline (brand/outlines/72-camberwell-church-street-open/close.json: outside darkened by half, the
building at its own brightness); no darkening grade; lighter bands under the text.
Footage: Kim's 2 Dec shoot (iPhone 4K portrait). Let as a five-room HMO: bedrooms with the tenants'
belongings and desks are left out (as on Hornsey Road); the shared rooms, stairs, a bathroom,
the garden and the tidiest top-floor bedroom are used. Text: Cormorant Garamond for socials (Jake,
6 Dec), small spaced Montserrat label, no glow (halo off, the shot darkened instead), slow fades.
Listing rules: no "off-market"; registration line only. Run from the project folder."""
import json

BEAT, FPS = 60 / 112.3, 30  # v5: Infinity (440), 112.3 bpm, on the beat from 18.25 s
DARK = "eq=brightness=-0.10:contrast=0.94:saturation=0.9,vignette=angle=PI/3.2"
# v6 (Jake: "more luxurious and less vibrant"): softer contrast, lifted shadows, highlights rolled off,
# colour down; interiors also lose the tungsten yellow (cleaner whites, still warm)
CURVE = "curves=all='0/0.035 0.25/0.25 0.75/0.74 1/0.96'"
LUX_INT = ("eq=saturation=0.72:contrast=0.92:gamma=1.03,"
           "colorbalance=rs=0.015:bs=-0.01:rm=-0.02:bm=0.035:bh=0.01," + CURVE)
LUX_EXT = ("eq=saturation=0.8:contrast=0.93:gamma=1.02,"  # the outlined clips already carry saturation 0.9
           "colorbalance=rs=0.015:bs=-0.01:rh=0.02:gh=0.005:bh=-0.02," + CURVE)
TONE = LUX_INT
shots = [  # (file, in, beats, move, focus, zoom, grade)
    ("../work/open_outline_9x16.mp4", 0.0, 6, "none", [0.5, 0.5], 1.0, LUX_EXT),  # No. 72 outlined (outline.py)
    ("IMG_3358.MOV", 1.6, 4, "none", [0.5, 0.5], 1.0, None),     # reception room
    ("IMG_3357.MOV", 1.0, 4, "none", [0.5, 0.5], 1.0, None),     # front room, bay window, fireplace
    ("IMG_3363.MOV", 0.7, 4, "none", [0.5, 0.5], 1.0, None),     # kitchen
    ("IMG_3366.mov", 4.2, 4, "none", [0.5, 0.5], 1.0, None),     # lower ground kitchen and dining
    ("IMG_3388.MOV", 2.2, 4, "none", [0.5, 0.5], 1.0, None),     # stairs and landing
    ("IMG_3380.MOV", 2.0, 4, "none", [0.5, 0.5], 1.0, None),     # top-floor bedroom
    ("IMG_3370.MOV", 1.2, 4, "none", [0.5, 0.5], 1.0, None),     # bathroom
    ("IMG_3360.MOV", 1.2, 4, "none", [0.5, 0.5], 1.0, None),     # rear garden
    ("../work/close_outline_9x16.mp4", 0.0, 6, "none", [0.5, 0.5], 1.0, LUX_EXT),  # frontage outlined, close
]
out, t = [], 0
for f, a, beats, move, focus, zoom, grade in shots:
    t0 = round(t * BEAT * FPS) / FPS
    t += beats
    t1 = round(t * BEAT * FPS) / FPS
    sh = {"file": f if f.startswith("..") else f"../raw/{f}", "in": a, "dur": round(t1 - t0, 4), "move": move, "focus": focus, "zoom": zoom,
          "grade": grade or TONE}
    out.append(sh)
total = sum(s["dur"] for s in out)
close = total - out[-1]["dur"]
LABEL = r"{\fnMontserrat SemiBold\fs40\fsp6}"
SERIF = r"{\fnCormorant Garamond Medium\fs118\fsp0}"
edl = {
    "format": "9x16", "fps": 30, "shots": out, "audio": [],
    # v5 (Jake: Infinity, "even quieter as I'll include the voiceover on top"): a soft background bed at
    # -29 LUFS, not mastered up to -14; the voiceover will sit at -14 on top of it
    "music": {"track": 440, "start": 18.25, "bed": -29, "master": False,
              "filter": "lowpass=f=4500,highpass=f=90,acompressor=threshold=-30dB:ratio=3:attack=300:release=1500"},
    "music_led": True,
    # v5 (Jake: address lines closer together): each line placed on its own, 0.048 of the height apart
    # (was the font's own line gap, 0.063)
    "text": [{"from": 0.25, "to": out[0]["dur"] - 0.05, "y": 0.343, "fade": 0.8, "halo": False,
              "text": LABEL + r"COMING SOON"},
             {"from": 0.25, "to": out[0]["dur"] - 0.05, "y": 0.388, "fade": 0.8, "halo": False,
              "text": SERIF + r"72 Camberwell"},
             {"from": 0.25, "to": out[0]["dur"] - 0.05, "y": 0.436, "fade": 0.8, "halo": False,
              "text": SERIF + r"Church Street"},
             {"from": close + 0.9, "to": total - 0.05, "y": 0.47, "fade": 0.6, "halo": False,
              "text": LABEL + r"REGISTER TO SEE IT FIRST\N{\fnMontserrat Medium\fs40\fsp2}calibreacquire.co.uk/register"}],
    "bands": [{"from": 0.25, "to": out[0]["dur"] - 0.05, "y": 0.40, "height": 0.28, "strength": 0.35},
              {"from": close + 0.1, "to": total - 0.05, "y": 0.42, "height": 0.28, "strength": 0.35}],
    # v4 (Jake: "much smaller logo on the last shot, a bit faded"): 560 -> 240 px wide, 75% opacity, 0.8 s fade
    "logos": [{"from": close + 0.1, "to": total, "file": "wordmark-white.png", "width": 240, "y": 0.41,
               "opacity": 0.75, "fade": 0.8}],
    "outro": False,  # Jake, 6 Dec: no outro on property videos
}
if __name__ == "__main__":  # other builds import LUX_INT/LUX_EXT from here: never write their reel.json
    json.dump(edl, open("edl/reel.json", "w"), indent=1)
    print(f"{len(out)} shots, {total:.2f} s")
