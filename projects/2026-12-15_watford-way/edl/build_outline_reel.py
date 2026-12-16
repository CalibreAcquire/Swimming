"""631-639 Watford Way, Mill Hill NW7: outline reel (15 Dec 2026). The whole parade outlined, from the corner suit
shop to the betting shop (Jake, 15 Dec; the pharmacy next door is not in the sale): brand/outlines/
631-639-watford-way-parade.json on IMG_3491 (plates blurred, scripts/blur_plates.py), blue sky kept blue outside the line.
The first 2 s of the take at half speed (later the camera pans and the right-hand line leaves the frame), the street close-up, three quick interiors, the rear yard and the outline held for the close (frame at 1.7 s, line complete). Same facts, style, music and rules as
edl/build_reel.py (no door numbers, price, rent, yield or tenant names; no text over another business's shopfront).
Held until the off-market period ends. Run from the project folder; writes edl/outline_reel.json."""
import importlib.util, json, os
_spec = importlib.util.spec_from_file_location(  # this project's build_reel.py (grades, fall-offs, text styles)
    "ww_reel", os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_reel.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)

FPS = M.FPS
R = M.R
shots = [  # (file, in, out, grade)
    ("../../../brand/outlines/clips/631-639-watford-way-parade.mp4", 0.0, 4.0, M.LUX_EXT + "," + M.FALL),
    ("../work/front-sky_blur.mp4", 0.2, 2.8, M.LUX_EXT + "," + M.FALL),
    (R(3503), 1.0, 3.4, M.LUX_INT + "," + M.FALL),
    (R(3582), 1.0, 3.4, M.LUX_INT + "," + M.FALL),
    (R(3528), 1.0, 3.4, M.LUX_INT + "," + M.FALL),
    ("../work/rear-sky.mp4", 0.2, 3.0, M.LUX_EXT + "," + M.FALL),
    ("../work/end_outline.png", 0.0, 3.6, M.LUX_EXT + "," + M.END_DARK),
]
out = [{"file": f, "in": a, "dur": round(round((b - a) * FPS) / FPS, 4), "move": "none", "focus": [0.5, 0.5],
        "zoom": 1.0, "grade": g} for f, a, b, g in shots]
out[-1].update({"move": "push", "focus": [0.9, 0.4]})  # push to the right: the party-wall line stays in frame
st = [0.0]
for s in out:
    st.append(round(st[-1] + s["dur"], 4))
total, close = st[-1], st[-2]
N, LABEL, SERIF, SMALL = M.N, M.LABEL, M.SERIF, M.SMALL


def line(i, label, serif, j=None, y=0.77, t0=0.25):
    j = i if j is None else j
    return dict(N, **{"from": st[i] + t0, "to": st[j + 1] - 0.1, "y": y, "fade": 0.5,
                      "text": LABEL + label + r"\N" + SMALL + serif})


text = [dict(N, **{"from": 1.6, "to": st[1] - 0.1, "y": 0.72, "fade": 0.7, "text": LABEL + "COMING SOON"}),  # after the draw-on
        dict(N, **{"from": 1.6, "to": st[1] - 0.1, "y": 0.765, "fade": 0.7, "text": SERIF + "Watford Way, Mill Hill"}),
        line(1, "ONE FREEHOLD PARADE", "Five shops, eight flats above", t0=0.15),
        line(2, "FIVE SHOPS · FULLY LET", "Long-standing tenants", 3),
        line(4, "EIGHT FLATS ABOVE", "Six one-bed, two four-bed"),
        line(5, "REAR PARKING · PLANNING GRANTED", "For two studio flats"),
        dict(N, **{"from": close + 0.7, "to": total + 1.0, "y": 0.74, "fade": 0.6,  # held to the last frame
                   "text": LABEL + r"FOR DETAILS\N" + SMALL + "Comment MILLHILL"})]
edl = dict(M.edl, shots=out, text=text,
           logos=[{"from": close + 0.5, "to": total + 1.0, "file": "wordmark-white.png", "width": 240, "y": 0.665,
                   "opacity": 0.75, "fade": 0.8}])
if __name__ == "__main__":
    json.dump(edl, open("edl/outline_reel.json", "w"), indent=1, ensure_ascii=False)
    print(f"{len(out)} shots, {total:.2f} s")
