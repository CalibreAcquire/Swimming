"""697-699 High Road, Seven Kings: Instagram reel (7 Dec 2026, Jake: "Pull the new brochure for 697-699 High Road.
Create a video for Instagram"). No footage exists: built from the photographs in the new brochure
(697-699 High Road - Investment Brochure (Dec 2026).pdf, images extracted to raw/pdfimg/), slow push-ins.
Facts from that brochure only (the April slides in Drive, leased / 12 rooms / £2.75m, are out of date):
freehold public house, 11 en-suite guest rooms above (C1 hotel use), vacant possession, 8,278 sq ft,
Seven Kings station (Elizabeth line) about 0.2 miles. No price on Instagram; no door number on screen.
Property reel style (brand/learnings.md): music only (Pop One, Jake's latest pick), 3-beat cuts, title in the sky,
Montserrat label over Cormorant Garamond, no glow, thin shadow, small faded wordmark on the close, no outro.
Run from the project folder; writes edl/reel.json."""
import json, os
BPM, START, FPS = 80.750, 1.533, 30
BEAT = 60 / BPM
P = "../raw/pdfimg/"
SOFT = "eq=saturation=0.86:contrast=0.97"
shots = [  # (file, beats, focus, zoom, move)
    (P + "img-024.jpg", 4, [0.5, 0.62], 1.0, "push"),   # aerial, portrait: the building on the High Road; title
    (P + "img-000.jpg", 3, [0.40, 0.55], 1.0, "push"),  # frontage
    (P + "img-008.jpg", 3, [0.45, 0.5], 1.0, "push"),   # main bar
    (P + "img-009.jpg", 3, [0.5, 0.5], 1.0, "push"),    # the length of the bar
    (P + "img-010.jpg", 3, [0.55, 0.5], 1.0, "push"),   # bar seating
    (P + "img-017.jpg", 3, [0.4, 0.5], 1.0, "push"),    # food and bar area
    (P + "img-016.jpg", 3, [0.45, 0.55], 1.0, "push"),  # guest room
    (P + "img-014.jpg", 3, [0.5, 0.55], 1.0, "push"),   # guest room, bay window
    (P + "img-011.jpg", 3, [0.5, 0.5], 1.0, "push"),    # sitting room
    (P + "img-019.jpg", 4, [0.38, 0.55], 1.0, "push"),  # the building from above the High Road; close
]
# fact lines sit low on bright interiors: a soft fall-off is baked into those stills (no band behind the words)
from PIL import Image
import numpy as np
os.makedirs("work/stills", exist_ok=True)


def shaded(f, frac=0.5, strength=0.72, top=False):
    im = np.array(Image.open(os.path.join("edl", f)).convert("RGB")).astype(np.float32); h = im.shape[0]
    y = np.arange(h, dtype=np.float32)[:, None] / h
    a = np.clip(((frac - y) if top else (y - (1 - frac))) / frac, 0, 1) ** 1.5 * strength
    o = "work/stills/" + os.path.basename(f); Image.fromarray((im * (1 - a[..., None])).astype(np.uint8)).save(o, quality=95)
    return "../" + o


FACT = {1, 3, 6, 8}  # shots carrying a fact line
shots = [(shaded(f) if i in FACT else f, b, fo, z, m) for i, (f, b, fo, z, m) in enumerate(shots)]
f, b, fo, z, m = shots[-1]; shots[-1] = (shaded(f, frac=0.35, strength=0.55, top=True), b, fo, z, m)  # close: words in the sky
out, t = [], 0
for f, beats, focus, zoom, move in shots:
    t0 = round(t * BEAT * FPS) / FPS; t += beats; t1 = round(t * BEAT * FPS) / FPS
    out.append({"file": f, "in": 0, "dur": round(t1 - t0, 4), "move": move, "focus": focus, "zoom": zoom, "grade": SOFT})
starts = [0]
for s in out: starts.append(round(starts[-1] + s["dur"], 4))
total = starts[-1]; close = starts[-2]
LABEL = r"{\fnMontserrat SemiBold\fs40\fsp6}"
SERIF = r"{\fnCormorant Garamond Medium\fs104\fsp0}"
SMALL = r"{\fnCormorant Garamond Medium\fs84\fsp0}"
N = {"halo": False, "shadow": 2}


def line(i, label, serif, y=0.76):  # a fact line over shot i, fading in and out with it
    return dict(N, **{"from": starts[i] + 0.25, "to": starts[i + 1] - 0.1, "y": y, "fade": 0.5,
                      "text": LABEL + label + r"\N" + SMALL + serif})


text = [dict(N, **{"from": 0.25, "to": starts[1] - 0.05, "y": 0.105, "fade": 0.8, "text": LABEL + "FOR SALE"}),
        dict(N, **{"from": 0.25, "to": starts[1] - 0.05, "y": 0.15, "fade": 0.8, "text": SERIF + "High Road, Seven Kings"}),
        line(1, "FREEHOLD", "A public house"),
        line(3, "GROUND FLOOR", "5,588 sq ft of bar and dining"),
        line(6, "UPPER FLOORS", "11 en-suite guest rooms"),
        line(8, "VACANT POSSESSION", "8,278 sq ft in total"),
        dict(N, **{"from": close + 0.9, "to": total - 0.05, "y": 0.155, "fade": 0.6,  # in the sky over the roofs
                   "text": LABEL + r"FOR DETAILS\N" + SMALL + "Comment SEVENKINGS"})]
edl = {
    "format": "9x16", "fps": FPS, "shots": out, "audio": [],
    "music": {"track": 664, "start": START, "bed": -17, "master": False,
              "filter": "highpass=f=60,acompressor=threshold=-24dB:ratio=2:attack=200:release=1200"},
    "music_led": True, "text": text,
    "logos": [{"from": close + 0.1, "to": total, "file": "wordmark-white.png", "width": 240, "y": 0.075,
               "opacity": 0.75, "fade": 0.8}],
    "outro": False,  # Jake, 6 Dec: no outro on property videos
}
if __name__ == "__main__":
    json.dump(edl, open("edl/reel.json", "w"), indent=1, ensure_ascii=False)
    print(f"{len(out)} shots, {total:.2f} s")
