"""72 Camberwell Church Street: investor reel (HMO angle), 6 Dec 2026 (Jake: "do 1", the investor reel from the
footage we have). Same look as the coming-soon reel v17 (outlined street shots with blue sky and no aerial,
luxury grade, Infinity bed, captions without glow, no outro), built from Jake's existing voiceover:
  "Coming soon is this four-storey Georgian house in Camberwell, South East London. The house is permitted
   for a five-bedroom HMO, which can be sold with the tenants or vacant possession. The estimated rental value
   is £1,000 to £1,100 a room per calendar month." / "Upstairs there are four double bedrooms and two
   bathrooms set over two floors." / "For early details, comment the word Camberwell."
Shots: the rooms an HMO buyer looks at (stairs, bedrooms, shared kitchen-diner, bathroom).
Run from the project folder; writes edl/reel_investor.json."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../scripts"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice  # noqa: E402
from build_reel import LUX_INT, LUX_EXT  # noqa: E402

SRC = "raw/voiceover/Co-op 3.m4a"
CHUNKS = [(10.90, 26.00), (71.74, 75.33), (75.33, 77.80)]  # the same clean takes as reel v17
GAPS = [0.45, 0.45]
AT = 0.60
starts, t = [], AT
for k, (a, b) in enumerate(CHUNKS):
    starts.append(t)
    t += (b - a) + (GAPS[k] if k < len(GAPS) else 0)
vo_end = t


def out_t(src):
    for (a, b), s in zip(CHUNKS, starts):
        if a - 0.05 <= src <= b + 0.05:
            return round(s + src - a, 3)
    raise SystemExit(f"{src} not in a chunk")


VO = "work/vo_investor.wav"
if not os.path.exists(VO):
    fc = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b - a - 0.015:.3f}:d=0.015[c{i}];"
                 + (f"aevalsrc=0:d={GAPS[i]}:s=48000:c=stereo[g{i}];" if i < len(CHUNKS) - 1 else "")
                 for i, (a, b) in enumerate(CHUNKS))
    order = "".join(f"[c{i}]" + (f"[g{i}]" if i < len(CHUNKS) - 1 else "") for i in range(len(CHUNKS)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex",
                    fc + f"{order}concat=n={len(CHUNKS) * 2 - 1}:v=0:a=1,aformat=sample_rates=48000:channel_layouts=stereo[o]",
                    "-map", "[o]", "work/vo_investor_edit.wav"], check=True)
    voice.process("work/vo_investor_edit.wav", VO, preset="full")

CAPS = [(11.04, "Coming soon: a four-storey Georgian house"), (13.52, "in Camberwell, South East London."),
        (15.46, "The house is permitted for a five-bedroom HMO,"), (18.26, "sold with the tenants or vacant possession."),
        (20.62, "Estimated rental value: £1,000 to £1,100"), (24.52, "a room per calendar month."),
        (71.84, "Upstairs: four double bedrooms"), (73.42, "and two bathrooms over two floors.")]
CAP_END = {13.52: 15.2, 24.52: 25.9, 73.42: 75.25}

SHOTS = [  # (file, in, dur, grade)
    ("../work/open_outline_9x16.mp4", 0.0, 5.0, LUX_EXT),   # title + "Coming soon ... London"
    ("IMG_3388.MOV", 2.2, 2.8, LUX_INT),                     # "permitted for a five-bedroom HMO": stairs and landing
    ("IMG_3380.MOV", 2.0, 2.6, LUX_INT),                     # "tenants or vacant possession": bedroom
    ("IMG_3383.MOV", 1.0, 2.7, LUX_INT),                     # "estimated rental value": bedroom
    ("IMG_3366.mov", 4.2, 2.6, LUX_INT),                     # shared kitchen-diner
    ("IMG_3385.MOV", 1.0, 2.3, LUX_INT),                     # "upstairs ... bathrooms"
    ("IMG_3382.MOV", 3.0, 2.0, LUX_INT),                     # bedroom
    ("../work/close_outline_9x16.mp4", 0.0, 4.0, LUX_EXT),  # CTA: comment CAMBERWELL
]
shots = [{"file": f if f.startswith("..") else f"../raw/{f}", "in": a, "dur": d, "move": "none",
          "focus": [0.5, 0.5], "zoom": 1.0, "grade": g} for f, a, d, g in SHOTS]
total = round(sum(s["dur"] for s in shots), 3)
close = total - shots[-1]["dur"]
LABEL = r"{\fnMontserrat SemiBold\fs40\fsp6}"
SERIF = r"{\fnCormorant Garamond Medium\fs118\fsp0}"
CAP = r"{\fnMontserrat Medium\fs58\fsp0}"
NOGLOW = {"halo": False, "shadow": 2}
# v2 (Jake, 7 Dec): let as four rooms, can be five; the VO says "permitted for five"
text = [dict(NOGLOW, **{"from": 0.25, "to": 4.9, "y": 0.343, "fade": 0.8, "text": LABEL + "HMO · COMING SOON"}),
        dict(NOGLOW, **{"from": 0.25, "to": 4.9, "y": 0.388, "fade": 0.8, "text": SERIF + "Camberwell"}),
        dict(NOGLOW, **{"from": 0.25, "to": 4.9, "y": 0.436, "fade": 0.8, "text": SERIF + "Church Street"})]
for k, (s0, words) in enumerate(CAPS):
    a = out_t(s0)
    b = out_t(CAP_END[s0]) if s0 in CAP_END else out_t(CAPS[k + 1][0]) - 0.05
    text.append(dict(NOGLOW, **{"from": a, "to": b, "y": 0.785, "fade": 0.12, "size": 58, "text": CAP + words}))
text.append(dict(NOGLOW, **{"from": close + 0.4, "to": total - 0.05, "y": 0.765, "fade": 0.6,
                            "text": LABEL + r"FOR EARLY DETAILS\N{\fnCormorant Garamond Medium\fs84\fsp0}Comment CAMBERWELL"}))
edl = {
    "format": "9x16", "fps": 30, "shots": shots,
    "audio": [{"file": "../" + VO, "a": 0, "b": round(vo_end - AT + 0.3, 3), "at": AT, "gain": 0}],
    "music": {"track": 440, "start": 18.25, "bed": -29,
              "filter": "lowpass=f=4500,highpass=f=90,acompressor=threshold=-30dB:ratio=3:attack=300:release=1500"},
    "text": text,
    "logos": [{"from": close + 0.1, "to": total, "file": "wordmark-white.png", "width": 240, "y": 0.39,
               "opacity": 0.75, "fade": 0.8}],
    "outro": False,
}
json.dump(edl, open("edl/reel_investor.json", "w"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots, {total:.2f} s; voice {AT:.2f}-{vo_end:.2f} s; CTA card from {close:.2f}")
