"""Jake's personal Instagram reel with his voiceover (17 Dec 2026): the approved car sequence (build_reel.py v3) into
631-639 Watford Way. Voice: raw/vo/Co-op 6.m4a, one full take of publish/voiceover_script.md (the close from his second
read at 53.5 s). Word timings: transcript/vo_phrases.json (large-v3). Captions one word at a time (Jake, 17 Dec), each
held until the next word starts, cleared in pauses. Picture cut to the lines, angle to angle every 0.8-2 s. Watford Way
shots from that project's work/ (plates blurred, blue skies, tone-mapped) and raw/ (interiors; listing_edit tone-maps).
No Calibre watermark or outro (personal account). Held with the Watford Way reels until the property goes public.
Run from the project folder; writes edl/vo_reel.json."""
import json
VO = "../raw/vo/Co-op 10.m4a"  # Jake's re-record, 17 Dec ("I wasn't happy with the voiceover quality"); Co-op 7 was silent
WW = "../../2026-12-15_watford-way/"
LIGHT_FALL = "geq=lum='lum(X,Y)*(1-0.4*pow(max(0,(Y/H-0.5)/0.5),1.5))':cb='cb(X,Y)':cr='cr(X,Y)'"
NAT = "eq=contrast=1.03,curves=all='0/0 0.85/0.81 1/0.95'," + LIGHT_FALL
# 27 Dec 2026 (Jake: "Apply the dark look and identity to the Watford Way reels"): dark_b on the car sequence (his
# lifestyle shots), the outline (now at dusk) and the close; the property shots stay natural. The identity lockup
# (brick accent, scripts/property_identity.py) replaces the held MILLHILL word at the end. No Calibre wordmark (personal).
import sys, os  # noqa: E401
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../scripts"))
from looks import LOOKS  # noqa: E402
# fall-off written without functions of two arguments ((|d|+d) = 2*max(0, d)): pow/max inside a shot's geq silently
# failed here on 17 Dec
RAMP = "(abs(Y/H-0.5)+(Y/H-0.5))"
DARK = LOOKS["dark_b"] + f",geq=lum='lum(X,Y)*(1-0.4*{RAMP}*{RAMP})':cb='cb(X,Y)':cr='cr(X,Y)'"
DARK_END = LOOKS["dark_b"] + f",geq=lum='lum(X,Y)*(1-0.7*{RAMP}*{RAMP})':cb='cb(X,Y)':cr='cr(X,Y)'"
LOCK_CLOSE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                          "../../2026-12-15_watford-way/graphics/identity/lockup_close.png"))
END_DARK = ("eq=contrast=1.03,curves=all='0/0 0.85/0.81 1/0.95',"
            "geq=lum='lum(X,Y)*(1-0.6*min(1,T/0.8)*min(1,max(0,(Y/H-0.5)/0.2)))':cb='cb(X,Y)':cr='cr(X,Y)'")
# Jake, 17 Dec: style B, white Cormorant Garamond SemiBold italic, large, soft shadow ("I don't like the font or style"
# of the Montserrat SemiBold version)
CAP = r"{\fnCormorant Garamond SemiBold\i1\fs118\fsp-2}"  # Jake, 17 Dec: "Smaller writing and text characters closer together" (was fs160, spacing 0)  # with listing_edit's soft halo under it: legible over bright windows
words = [w for s in json.load(open("transcript/vo10_phrases.json"))["segments"] for w in s["words"]]
FIX = {"Yiannis": "The|owners", "brought": "bought", "led": "let", "come": "Comment", "neighboring": "neighbouring",
       "comment": "Comment"}  # whisper slips (checked by ear/large-v3)
DROP = {"at"}  # "come at" = "Comment"
PIECES = [  # (VO source a, b, output at): cut in the pauses (energy, 10 ms), pauses tightened; same output layout as v1-v3
    (11.55, 14.9, 0.35), (15.0, 19.3, 5.6), (19.6, 22.3, 10.05),  # 1977 sounds to about 22.3 s
    (22.35, 26.95, 12.85), (29.35, 33.5, 17.9), (35.8, 43.3, 22.45), (47.6, 51.6, 30.15)]
audio, text = [], []
for a, b, at in PIECES:
    audio.append({"file": VO, "a": a, "b": b, "at": at})
    ws = []
    for w in words:
        if not (a - 0.05 <= w["s"] < b):
            continue
        t = w["w"].strip().strip(".,?!").replace(" -", "-")
        if t in DROP and ws and ws[-1][0] == "Comment":
            continue
        if t == "Hill" and ws and ws[-1][0] == "Mill" and a > 45:  # the keyword
            ws[-1] = ("MILLHILL", ws[-1][1], w["e"])
            continue
        if t.startswith("-") and ws:  # "long -standing"
            ws[-1] = (ws[-1][0] + t, ws[-1][1], w["e"])
            continue
        parts = FIX.get(t, t).split("|")
        if len(parts) == 2:
            mid = (w["s"] + w["e"]) / 2
            ws += [(parts[0], w["s"], mid), (parts[1], mid, w["e"])]
        else:
            ws.append((parts[0], w["s"], w["e"]))
    for k, (t, s, e) in enumerate(ws):
        nxt = ws[k + 1][1] if k + 1 < len(ws) else None
        end = nxt if nxt is not None and nxt - e < 0.4 else e + 0.15
        text.append({"from": round(at + s - a, 2), "to": round(at + min(end, b) - a, 2), "y": 0.66, "fade": 0.04,
                     "halo": True, "text": CAP + t})
R = lambda n: WW + f"raw/IMG_{n}.MOV"  # noqa: E731
W = lambda f: WW + "work/" + f  # noqa: E731
shots = [  # (file, in, dur, extra) -- back to back from 0
    ("../work/7148.mp4", 4.5, 1.6, {"move": "none", "grade": DARK}),        # "Heading to Mill Hill": the walk past
    ("../work/7151.mp4", 0.95, 0.8, {"focus": [0.35, 0.5], "grade": DARK}),  # hand to the handle
    ("../work/7150.mp4", 10.6, 1.9, {"move": "none", "grade": DARK}),       # the door opens, in
    ("../work/7151.mp4", 4.8, 0.9, {"grade": DARK}),                      # seated, door shut
    ("../work/7152_blur.mp4", 2.6, 1.4, {"move": "none", "grade": DARK}),   # pulling out
    ("../work/7156.mp4", 0.5, 1.07, {"grade": DARK}),                     # "A freehold parade on Watford Way": the road (outline on "five")
    ("../../../brand/outlines/clips/631-639-watford-way-parade-dusk.mp4", 0.0, 3.0, {"move": "none", "grade": DARK}),  # "five shops…"
    (W("front-sky_blur.mp4"), 2.0, 3.15, {"zoom": 1.2, "focus": [0.9, 0.45]}),  # "the first shop… the betting shop"
    (W("walk-up-sky.mp4"), 0.0, 1.6, {}),                    # "over the years… neighbouring units"
    (W("corner-sky.mp4"), 0.05, 1.75, {}),                   # "…all the way along to the corner"
    (R(3524), 0.3, 1.5, {}),                                 # "six one-bed flats": into a flat
    (R(3530), 1.0, 1.3, {}),                                 # "and two four-beds": the landing
    (R(3535), 0.2, 1.2, {}),                                 # bedroom
    (R(3503), 1.0, 1.25, {}),                                # "all let to long-standing tenants": the suit shop
    (W("rear_blur_long.mp4"), 0.3, 1.95, {}),                # "a freehold investment, with parking at the back"
    (W("rear-talk-kim-sky.mp4"), 6.4, 1.6, {}),              # "planning consent for two residential flats" (pointing)
    (W("rear-talk-p-sky.mp4"), 8.6, 1.3, {"move": "none"}),  # "…at the rear"
    (W("rear-talk-p-sky.mp4"), 10.4, 1.3, {"zoom": 1.12, "focus": [0.5, 0.3]}),  # "scope for more in the loft"
    (W("front-sky_blur.mp4"), 0.4, 1.55, {"zoom": 1.15, "focus": [0.5, 0.15]}),  # "subject to planning": the roof
    (W("C0623_walkin.mp4"), 0.3, 1.8, {"grade": "eq=contrast=1.03,curves=all='0/0 0.85/0.81 1/0.95',"
     "geq=lum='lum(X,Y)*(1-0.5*exp(-((Y/H-0.665)/0.05)*((Y/H-0.665)/0.05)))':cb='cb(X,Y)':cr='cr(X,Y)'"}),  # bright windows: soft dark band behind the word                   # "It's available before its full public launch"
    (W("end_outline_dusk.png"), 0.0, 5.0, {"focus": [0.9, 0.4], "grade": DARK_END}),  # "Comment MILLHILL…" held
]
out = []
for f, a, d, kw in shots:
    s = {"file": f, "in": a, "dur": d, "move": "push", "focus": [0.5, 0.5], "zoom": 1.0, "grade": NAT}
    s.update(kw)
    out.append(s)
total = round(sum(s["dur"] for s in out), 2)
LOGOS = [{"from": round(text[-1]["to"] + 0.3, 2), "to": total + 1.0, "file": LOCK_CLOSE, "width": 1080, "y": 0.70,
          "fade": 0.5}]  # the identity lockup with "Comment MILLHILL", held to the last frame
st = 0.0
bands = []
for sh in out:  # shot over bright shop windows: a soft dark band behind the caption
    if sh["file"].endswith("C0623_walkin.mp4"):
        bands.append({"from": round(st, 2), "to": round(st + sh["dur"], 2), "y": 0.66, "height": 0.12, "strength": 0.55,
                      "fade": 0.05})
    st += sh["dur"]
edl = {"format": "9x16", "fps": 30, "shots": out, "audio": audio, "text": text,
       "music": {"track": 744, "start": 30, "bed": -27}, "logos": LOGOS, "watermark": False, "outro": False}
if __name__ == "__main__":
    json.dump(edl, open("edl/vo_reel.json", "w"), indent=1, ensure_ascii=False)
    print(len(out), "shots,", total, "s;", len(text), "words;", "VO ends", PIECES[-1][2] + PIECES[-1][1] - PIECES[-1][0])
    print(" ".join(t["text"].split("}")[1] for t in text))
