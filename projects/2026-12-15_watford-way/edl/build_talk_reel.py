"""631-639 Watford Way, Mill Hill NW7: talking reel (16 Dec 2026, Jake: "There a lot of talking in the clips, we should make
a third video with that"; "walking into the property and into the property, like we did with 64 High Street").
Sound: Jake and Lee discussing the property on the 15 Dec shoot (IMG_3597 / IMG_3598 in the rear yard), only the clean
factual lines: no tenant names, no lease guesses, no figures. 16 Dec: Jake's own walk-round clips were an internal video
for investors, sent by mistake; deleted with everything made from them (v1 withdrawn). Jake is sending more clips of
him and Lee discussing the property: rebuild the reel from those. Word timings: transcript/talk_words.json
(edl/talk_words.py, large-v3); cut points set in the pauses (energy, 10 ms).
Picture: the walk-up along the parade, Jake and Lee in the rear yard (IMG_3597: plates blurred along the building's
track, scripts/blur_by_track.py --soft; blue sky, brand/outlines/631-639-watford-way-rear-talk-{q,p}.json), the outline
(brand/outlines/631-639-watford-way-parade.json), walking into the suit shop, the barber, into a flat (door, landing,
bedroom, living room), the rear, the outline held for the close. Captions phrase by phrase as the 64 High Street reel (plain Montserrat, centred), kept low
(y 0.70) so they sit over pavement on the exteriors, not over a shopfront. Run from the project folder; writes
edl/talk_reel.json. Held until the off-market period ends."""
import importlib.util, json, os
_spec = importlib.util.spec_from_file_location(
    "ww_reel", os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_reel.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)

R = M.R
OUTLINE = "../../../brand/outlines/clips/631-639-watford-way-parade.mp4"
shots, audio, text = [], [], []
t = 0.0
CAP_Y = 0.70
# the rear yard under a white sky came out washed out with the house exterior grade (Jake, 16 Dec: "It looks a bit
# washed out"): more contrast and colour, highlights pulled down, plus the fall-off under the captions
# v4 (Jake: "It still looks washed out - we look very pale, did you update the whole video?"): every shot now,
# indoors too (the house LUX grades lower saturation and contrast and lift the blacks: skin goes pale)
RICH_X = ("eq=saturation=1.05:contrast=1.1,colorbalance=rs=0.015:bs=-0.01:rh=0.02:gh=0.005:bh=-0.02,"
          "curves=all='0/0 0.3/0.24 0.6/0.48 0.85/0.72 1/0.9'")
REAR = RICH_X + "," + M.FALL
RICH_I = ("eq=saturation=1.0:contrast=1.06,colorbalance=rs=0.015:bs=-0.01:rm=-0.02:bm=0.035:bh=0.01,"
          "curves=all='0/0 0.3/0.27 0.6/0.56 0.85/0.8 1/0.95'," + M.FALL)


def shot(file, src_in, dur, grade=None, move="push", **kw):
    global t
    grade = RICH_I if grade is None else grade
    shots.append(dict(file=file, **{"in": round(src_in, 3)}, dur=round(dur, 3), move=move, grade=grade, **kw))
    t = round(t + dur, 3)


def speech(file, a, b, caps, at=None):
    """file's sound from a to b at output time `at` (default: now); caps = [(source start, text)] phrase captions,
    each held to the next phrase (the last to b)."""
    at = t if at is None else at
    audio.append(dict(file="../raw/" + file, a=a, b=b, at=round(at, 3)))
    for i, (s, txt) in enumerate(caps):
        e = caps[i + 1][0] if i + 1 < len(caps) else b
        text.append({"from": round(at + max(0, s - a), 2), "to": round(at + e - a - 0.04, 2), "text": txt,
                     "y": CAP_Y, "size": 50, "fade": 0.1})
    return round(b - a, 3)


# ---- 1. the walk-up, title over it (music only)
shot("../work/walk-up-sky.mp4", 0.3, 1.0, REAR)  # IMG_3589 from 9.8 s, blue sky  # walking up along the parade (no text: it would sit on the shop windows)
t1 = t
shot("../work/corner-sky.mp4", 0.05, 1.7, REAR)  # plate blurred, blue sky  # round the corner; title over the pavement
text += [dict(M.N, **{"from": t1 + 0.1, "to": t - 0.1, "y": 0.72, "fade": 0.5, "text": M.LABEL + "COMING SOON"}),
         dict(M.N, **{"from": t1 + 0.1, "to": t - 0.1, "y": 0.765, "fade": 0.5, "text": M.SERIF + "Watford Way, Mill Hill"})]
# ---- 2. the question, then the shops: the outline being drawn, walking into the suit shop, the barber, the front
d = speech("IMG_3597.mov", 2.0, 12.2, [(2.0, "Tell me about the commercial"), (3.55, "Now the commercial,"),
                                       (4.24, "we've got three of the units"), (5.78, "that are occupied by a clothing store,"),
                                       (9.55, "barbers,"), (10.5, "and then the bookmakers at the end")])
shot("../work/rear-talk-q-sky.mp4", 0.0, 1.55, REAR, move="none")  # Jake and Lee in the rear yard (plates blurred, blue sky)
shot(OUTLINE, 0.0, 4.0, REAR, move="none")         # "Now the commercial…" over the whole parade
shot(R(3507), 0.5, 2.0)                                                # walking into the suit shop
shot(R(3582), 1.0, 0.95)                                               # the barber
shot("../work/front-sky_blur.mp4", 2.4, d - 1.55 - 4.0 - 2.0 - 0.95, REAR, focus=[0.8, 0.5])
# ---- 3. into a flat: the door, the landing, a bedroom, the living room (a flats line in Jake's voice goes here)
a0 = t
shot(R(3524), 0.3, 2.0)
shot(R(3530), 1.0, 1.6)
shot(R(3535), 0.2, 1.6)
shot(R(3553), 1.0, 1.6)
speech("IMG_3598.MOV", 12.95, 17.76, [(12.95, "Tenants are good,"), (14.04, "long-term tenants,"),
                                      (15.94, "paying close to the market rate")], at=a0 + 0.9)
# ---- 4. the rear: planning and the loft, Jake and Lee in sync, cutaways to the rear extension
RT = "../work/rear-talk-p-sky.mp4"  # IMG_3597 from 37.6 s (plates blurred by the building's track, blue sky)
d = speech("IMG_3597.mov", 37.66, 55.53, [
    (37.66, "And then it's got planning consent"), (40.0, "to convert the existing extension"),
    (42.55, "of the commercial shop,"), (44.3, "and then add a brand new unit here as well"),
    (46.6, "Exactly, planning for two more units"), (47.81, "And potential to add residential"),
    (51.4, "in the loft, potentially?"), (52.87, "Yeah, it appears so,"), (54.23, "there's a precedent surrounding")])
shot(RT, 0.06, 3.34, REAR, move="none")
shot("../work/rear_blur_long.mp4", 0.3, 3.2, REAR)  # the rear and its extension (IMG_3520: its own sky is already blue, kept)
shot(RT, 6.6, 3.6, REAR)
shot(RT, 10.2, 4.1, REAR, zoom=1.12, focus=[0.5, 0.3])            # the loft question: in on the roofline
shot(RT, 14.3, d - 3.34 - 3.2 - 3.6 - 4.1, REAR, move="none")
# ---- 6. close: the outline held, CTA to the last frame
close = t
shot("../work/end_outline.png", 0.0, 3.6, RICH_X + "," + M.END_DARK, focus=[0.9, 0.4])
text.append(dict(M.N, **{"from": close + 0.7, "to": t + 1.0, "y": 0.74, "fade": 0.6,
                         "text": M.LABEL + r"FOR DETAILS\N" + M.SMALL + "Comment MILLHILL"}))
edl = {"format": "9x16", "fps": 30, "shots": shots, "audio": audio, "text": text,
       "music": {"track": 186, "start": 20, "bed": -27},
       "logos": [{"from": close + 0.5, "to": t + 1.0, "file": "wordmark-white.png", "width": 240, "y": 0.665,
                  "opacity": 0.75, "fade": 0.8}],
       "outro": False}
if __name__ == "__main__":
    json.dump(edl, open("edl/talk_reel.json", "w"), indent=1, ensure_ascii=False)
    print(f"{len(shots)} shots, {t:.2f} s, {len(audio)} speech pieces")
