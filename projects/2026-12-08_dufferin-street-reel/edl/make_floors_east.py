"""15-16 Dufferin Street: second half of the floor-by-floor outlines from the other end of the street (8 Dec 2026, Jake:
"We could use the video footage from the other side of the building for a change of scene to keep viewers
interested"). His IMG_7092 (work/block_7092.mp4: steady first 3 s slowed 2x, plates, agent's board and van livery
blurred), tracked with brand/outlines/15-16-dufferin-street-block-east.json; on the moving footage: third floor, fourth
floor, then the whole building with the floor lines and the total. Blue sky over the overcast one, kept blue outside
the line (as the opener).

Floor lines on the reference frame (t = 1.0 s of work/block_7092.mp4): each runs to the street's vanishing point
(1448, 1001), which the roofline and the top of the grey ground floor share; heights taken at the first window column
(x 380): sills of the second-floor windows y 600, of the third-floor windows y 400, the parapet y 235.

Run from the project folder: python3 edl/make_floors_east.py  ->  work/floors_east.mp4 (+ _times.json, _check.jpg)."""
import json, os, subprocess, sys
import numpy as np
import cv2

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from outline import draw, keep_sky, sky_mask, sky_plate  # noqa: E402

SPEC_PATH = os.path.join(ROOT, "brand/outlines/15-16-dufferin-street-block-east.json")
SPEC = json.load(open(SPEC_PATH))
TRACK = json.load(open(os.path.splitext(SPEC_PATH)[0] + ".track.json"))
SRC = os.path.join(ROOT, SPEC["source"])
FPS, W, H = 30, 1080, 1920
VP = np.array([1448.0, 1001.0])
P = [tuple(p) for p in SPEC["points"]]


def floor_line(y380, x_left=307.0, x_right=None):
    """The line through (380, y380) and the vanishing point, between x_left and x_right."""
    s = (VP[1] - y380) / (VP[0] - 380)
    f = lambda x: (x, y380 + s * (x - 380))  # noqa: E731
    return f(x_left), f(x_right)


B1 = floor_line(822 + (380 - 306) * (1001 - 822) / (1448 - 306), 306, 832)  # top of the grey (through (306, 822))
B2 = floor_line(600, 306.5, 831.5)
B3 = floor_line(400, 307, 831)
B4L, _ = floor_line(235, 308, 825)
PARAPET_R = (783, 527)  # where the parapet meets the setback roof at the right party wall (an outline point)
FRONT_R = (825, 556)    # the right party wall at the parapet (an outline point)
ROOF = [p for p in P if p[1] < 480 and p[0] > 310]  # dormer peaks to the chimney, left to right

THIRD = [B3[0], B3[1], FRONT_R, PARAPET_R, B4L]
FOURTH = [B4L, PARAPET_R, (780, 476)] + ROOF[::-1] + [P[0], (308, 200)]
FOURTH = list(dict.fromkeys(FOURTH))  # drop a repeated corner
WHOLE = P

STATES = [("third", 1.8), ("fourth", 1.8), ("summary", 2.4)]
XF = 0.3


def main():
    cap = cv2.VideoCapture(SRC)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    n = min(len(frames), len(TRACK["polys"]), round(sum(d for _, d in STATES) * FPS))
    ref = np.array(TRACK["polys"][TRACK["ref_frame"]], np.float32)
    gr = SPEC.get("grade", {})
    sat, con = gr.get("saturation", 1.0), gr.get("contrast", 1.0)
    plate = sky_plate(H, W, SPEC["sky"])
    width, glow, dim, gamt = 5, 10, 0.5, 0.35
    bounds, t = [], 0
    for name, d in STATES:
        bounds.append((name, t, t + round(d * FPS)))
        t += round(d * FPS)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../work/floors_east.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "14",
                            "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    sheet = []
    xf = round(XF * FPS)
    for i in range(n):
        fr = frames[i]
        m = sky_mask(fr)[..., None]
        fr = np.clip(fr.astype(np.float32) * (1 - m) + plate * m, 0, 255)
        L = (0.114 * fr[..., 0] + 0.587 * fr[..., 1] + 0.299 * fr[..., 2])[..., None]
        fr = np.clip(128 + con * (L + sat * (fr - L) - 128), 0, 255).astype(np.uint8)
        Hm, _ = cv2.findHomography(ref, np.array(TRACK["polys"][i], np.float32))
        mp = lambda poly: cv2.perspectiveTransform(np.array([poly], np.float32), Hm)[0]  # noqa: E731

        def state(name, frac=1.0):
            if name == "summary":
                img = keep_sky(draw(fr, mp(WHOLE), frac, width, glow, dim, gamt), fr, m[..., 0], mp(WHOLE), SPEC)
                img = img.astype(np.float32)
                for ln in (B1, B2, B3, (B4L, FRONT_R)):
                    lay = np.zeros((H, W), np.uint8)
                    cv2.polylines(lay, [(mp(ln) * 4).astype(np.int32).reshape(-1, 1, 2)], False, 255, 3,
                                  cv2.LINE_AA, shift=2)
                    a = (cv2.GaussianBlur(lay, (0, 0), 0.8).astype(np.float32) / 255 * 0.8 * frac)[..., None]
                    img = img * (1 - a) + 255 * a
                return np.clip(img, 0, 255).astype(np.uint8)
            poly = mp(THIRD if name == "third" else FOURTH)
            return keep_sky(draw(fr, poly, frac, width, glow, dim, gamt), fr, m[..., 0], poly, SPEC)

        k = next(j for j, (_, a, b) in enumerate(bounds) if a <= i < b)
        name, a, _ = bounds[k]
        if k == 0:  # the band draws on over 0.6 s as the new angle starts
            fr0 = min(1.0, (i - a + 1) / (0.6 * FPS))
            img = state(name, fr0 * fr0 * (3 - 2 * fr0))
        elif i - a < xf:
            w = (i - a + 1) / (xf + 1)
            w = w * w * (3 - 2 * w)
            img = cv2.addWeighted(state(bounds[k - 1][0]), 1 - w, state(name), w, 0)
        else:
            img = state(name)
        enc.stdin.write(np.ascontiguousarray(img).tobytes())
        if i in (a + 25 for _, a, _ in bounds):
            sheet.append(cv2.resize(img, (360, 640)))
    enc.stdin.close()
    enc.wait()
    times = [(nm, round(a / FPS, 3), round(b / FPS, 3)) for nm, a, b in bounds]
    json.dump(times, open(os.path.splitext(out)[0] + "_times.json", "w"))
    cv2.imwrite(os.path.splitext(out)[0] + "_check.jpg", np.hstack(sheet))
    print(f"work/floors_east.mp4 {n / FPS:.2f} s", times)


if __name__ == "__main__":
    main()
