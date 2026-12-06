"""72 Camberwell Church Street: coming-soon reel WITH Jake's voiceover (v8, 6 Dec 2026).
VO: raw/voiceover/Co-op 3.m4a (phone, 82 s). Takes (transcript/vo_phrases.json, word times from large-v3):
  one read of the whole script; the "Upstairs..." line and the CTA retaken at the end. v9 (Jake: "there's five
  double bedrooms - use that take"): the 65.5 take ("five double bedrooms and two bathrooms set over four
  floors"), then the last CTA read (75.4).
Chunks (source s) joined with 0.45 s pauses, cleaned with voice.py "full" (Jake's preset), laid from 0.6 s.
Shots follow the words; captions are phrases of the VO in plain white Montserrat on a soft band low in frame;
title over the opening, CTA card ("comment CAMBERWELL", as Jake says) over the outlined close.
Look, outline, music (Infinity bed under the voice) and no outro as v7. Run from the project folder."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../scripts"))
import voice  # noqa: E402

SRC = "raw/voiceover/Co-op 3.m4a"
# v12 (Jake: "use what I say - four bedrooms; one of the reception rooms can be used as a bedroom, which we
# can include in the write-up"): the last clean take, "Upstairs there are four double bedrooms and two
# bathrooms set over two floors", then its CTA. (v9-v11 used the five-bedrooms take / a join.)
CHUNKS = [(10.90, 26.00), (30.35, 35.50), (36.10, 44.20), (46.40, 51.60), (71.74, 75.33), (75.33, 77.80)]
GAPS = [0.45, 0.45, 0.45, 0.45, 0.45]  # pause after each chunk but the last
GAP, AT = 0.45, 0.60
# output time of each chunk start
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


os.makedirs("work", exist_ok=True)
if not os.path.exists("work/vo_full.wav"):
    fc = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b - a - 0.015:.3f}:d=0.015[c{i}];"
                 + (f"aevalsrc=0:d={max(GAPS[i], 0.001)}:s=48000:c=stereo[g{i}];" if i < len(CHUNKS) - 1 else "")
                 for i, (a, b) in enumerate(CHUNKS))
    order = "".join(f"[c{i}]" + (f"[g{i}]" if i < len(CHUNKS) - 1 else "") for i in range(len(CHUNKS)))
    n = len(CHUNKS) * 2 - 1
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex",
                    fc + f"{order}concat=n={n}:v=0:a=1,aformat=sample_rates=48000:channel_layouts=stereo[o]",
                    "-map", "[o]", "work/vo_edit.wav"], check=True)
    voice.process("work/vo_edit.wav", "work/vo_full.wav", preset="full")

# captions (as spoken, figures as numerals), source start of each phrase
CAPS = [(11.04, "Coming soon: a four-storey Georgian house"), (13.52, "in Camberwell, South East London."),
        (15.46, "The house is permitted for a five-bedroom HMO,"), (18.26, "sold with the tenants or vacant possession."),
        (20.62, "Estimated rental value: £1,000 to £1,100"), (24.52, "a room per calendar month."),
        (30.46, "As well as being an investment opportunity,"), (32.80, "it could be turned back into a single residential house."),
        (36.20, "Downstairs: two reception rooms,"), (38.12, "joined by opening doors,"), (39.76, "a separate WC"),
        (40.76, "and garden to the rear with private access,"), (43.16, "useful for bikes."),
        (46.50, "In the basement: a kitchen-diner,"), (49.24, "separate utility area and a storage cupboard."),
        (71.84, "Upstairs: four double bedrooms"), (73.42, "and two bathrooms over two floors.")]
CAP_END = {43.16: 44.0, 49.24: 51.5, 73.42: 75.25, 24.52: 25.9, 32.80: 35.3, 13.52: 15.2}

BEAT_SHOTS = [  # (file, in, dur, grade) ; durations fit the words (see notes.md)
    ("../work/open_outline_9x16.mp4", 0.0, 5.0, "EXT"),   # title + "Coming soon ... London"
    ("IMG_3388.MOV", 2.2, 2.6, "INT"),                    # HMO: stairs and landing
    ("IMG_3380.MOV", 2.0, 2.7, "INT"),                    # bedroom
    ("IMG_3383.MOV", 1.0, 2.7, "INT"),                    # rental value: top-floor bedroom
    ("IMG_3385.MOV", 1.0, 2.7, "INT"),                    # bathroom
    ("IMG_3393.MOV", 1.5, 2.9, "INT"),                    # single house: hall, timber floor
    ("IMG_3357.MOV", 1.0, 2.9, "INT"),                    # front room, bay window
    ("IMG_3358.MOV", 1.6, 2.4, "INT"),                    # downstairs: reception rooms
    ("IMG_3356.MOV", 5.0, 1.5, "INT"),                    # joined by opening doors
    ("IMG_3369.MOV", 1.0, 1.1, "INT"),                    # separate WC
    ("../work/garden_sky_9x16.mp4", 0.0, 3.6, "INT"),  # v14: blue sky, no aerial (outline.py, no line)                    # garden to the rear
    ("IMG_3366.mov", 4.2, 2.0, "INT"),                    # basement: kitchen-diner
    ("IMG_3363.MOV", 0.7, 1.8, "INT"),                    # kitchen
    ("IMG_3364.MOV", 1.0, 1.85, "INT"),                   # dining end
    ("IMG_3382.MOV", 3.0, 1.9, "INT"),                    # upstairs: bedroom
    ("IMG_3370.MOV", 1.2, 2.3, "INT"),                   # bathroom
    ("../work/close_outline_9x16.mp4", 0.0, 4.0, "EXT"),  # CTA: comment CAMBERWELL
]
sys.path.insert(0, "edl")
from build_reel import LUX_INT, LUX_EXT  # noqa: E402  (the v6 look)

shots = [{"file": f if f.startswith("..") else f"../raw/{f}", "in": a, "dur": d, "move": "none",
          "focus": [0.5, 0.5], "zoom": 1.0, "grade": LUX_EXT if g == "EXT" else LUX_INT}
         for f, a, d, g in BEAT_SHOTS]
total = round(sum(s["dur"] for s in shots), 3)
close = total - shots[-1]["dur"]
LABEL = r"{\fnMontserrat SemiBold\fs40\fsp6}"
SERIF = r"{\fnCormorant Garamond Medium\fs118\fsp0}"
CAP = r"{\fnMontserrat Medium\fs58\fsp0}"
# v10 (Jake: "don't include the address, just the door number"; "no highlighted text": no bands)
# v11 (Jake: "keep Camberwell Church Street, remove the door number")
text = [{"from": 0.25, "to": 4.9, "y": 0.343, "fade": 0.8, "halo": False, "shadow": 2, "text": LABEL + "COMING SOON"},
        {"from": 0.25, "to": 4.9, "y": 0.388, "fade": 0.8, "halo": False, "shadow": 2, "text": SERIF + "Camberwell"},
        {"from": 0.25, "to": 4.9, "y": 0.436, "fade": 0.8, "halo": False, "shadow": 2, "text": SERIF + "Church Street"}]
for k, (s0, words) in enumerate(CAPS):
    a = out_t(s0)
    b = out_t(CAP_END[s0]) if s0 in CAP_END else out_t(CAPS[k + 1][0]) - 0.05
    # v12: below the outline, inside the safe zone. v17: the v12 edit had put this comment mid-line and
    # commented out halo/shadow/size, so v12-v16 captions had the dark glow back; restored
    text.append({"from": a, "to": b, "y": 0.785, "fade": 0.12, "halo": False, "shadow": 2, "size": 58,
                 "text": CAP + words})
text.append({"from": close + 0.4, "to": total - 0.05, "y": 0.765, "fade": 0.6, "halo": False, "shadow": 2,
             # below the house, on the darkened street
             "text": LABEL + r"FOR EARLY DETAILS\N{\fnCormorant Garamond Medium\fs84\fsp0}Comment CAMBERWELL"})
edl = {
    "format": "9x16", "fps": 30, "shots": shots,
    "audio": [{"file": "../work/vo_full.wav", "a": 0, "b": round(vo_end - AT + 0.3, 3), "at": AT, "gain": 0}],
    "music": {"track": 440, "start": 18.25, "bed": -29,
              "filter": "lowpass=f=4500,highpass=f=90,acompressor=threshold=-30dB:ratio=3:attack=300:release=1500"},
    "text": text,
    "logos": [{"from": close + 0.1, "to": total, "file": "wordmark-white.png", "width": 240, "y": 0.39,
               "opacity": 0.75, "fade": 0.8}],
    "outro": False,
}
json.dump(edl, open("edl/reel_vo.json", "w"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots, {total:.2f} s; voice {AT:.2f}-{vo_end:.2f} s; CTA card from {close:.2f}")
for (a, b), s in zip(CHUNKS, starts):
    print(f"  chunk {a}-{b} -> {s:.2f}-{s + b - a:.2f}")
