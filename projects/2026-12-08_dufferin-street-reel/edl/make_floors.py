"""15-16 Dufferin Street: floor-by-floor outlines (8 Dec 2026, Jake: "Let's do more work to explain the building using
different outlines of the building"). Continues the whole-block opener (brand/outlines/15-16-dufferin-street-block.json,
stabilised 9:16 variant, blue sky): the same frame held, each floor outlined in turn with the rest darkened, then the
whole building with the floor lines. Text is added by edl/build_reel.py (listing_edit), timed from FLOORS below.

Floor lines measured on the reference frame of work/block_7093.mp4 (t = 1.0 s), in source pixels: grey fascia top
(ground/first), the sills of the second- and third-floor windows, the parapet under the dormers (third/fourth); the
sides and top are the block outline's own points. Mapped to the stabilised output by its crop [24, 42, 1032, 1835].

Run from the project folder: python3 edl/make_floors.py  ->  work/floors.mp4 (1080x1920, 30 fps)."""
import json, os, subprocess, sys
import numpy as np
import cv2

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from outline import draw, keep_sky  # noqa: E402

SPEC = json.load(open(os.path.join(ROOT, "brand/outlines/15-16-dufferin-street-block.json")))
CLIP = os.path.join(ROOT, "brand/outlines/clips/15-16-dufferin-street-block.mp4")
FPS, W, H = 30, 1080, 1920
X0, Y0, CW = 24, 42, 1032  # the stabilised variant's crop
K = W / CW

P = SPEC["points"]  # clockwise from the top-left dormer: top line, right side, base, left side
TOP = P[0:8]                     # (275,486) ... (780,188): dormer tops to the chimney
RIGHT = [P[7], P[8], P[9], P[10]]  # (780,188) (783,520) (776,905) (775,1202)
BASE = [P[10], P[11]]            # (775,1202) -> (198,1134)
LEFT = [P[11], P[12], P[13], P[14]]  # (198,1134) (198,940) (207,700) (213,557)


def side_x(side, y):
    """x of a side polyline at height y (sides run roughly vertically)."""
    s = sorted(side, key=lambda p: p[1])
    ys, xs = [p[1] for p in s], [p[0] for p in s]
    return float(np.interp(y, ys, xs))


def line(yl, yr):
    """A floor line from the left side to the right side, by its heights at the two sides."""
    return [(side_x(LEFT, yl), yl), (side_x(RIGHT, yr), yr)]


# floor lines (left height, right height), measured as described above
B1 = line(937, 855)   # top of the grey ground floor
B2 = line(792, 615)   # sills of the second-floor windows
B3 = line(664, 417)   # sills of the third-floor windows
B4 = line(555, 205)   # parapet under the dormers


def band(lower, upper):
    """Polygon between two floor lines (left-bottom, right-bottom, right-top, left-top)."""
    return [lower[0], lower[1], upper[1], upper[0]]


FLOORS = [  # (name, polygon in source pixels) bottom to top
    ("ground", [BASE[1], BASE[0], B1[1], B1[0]]),
    ("first", band(B1, B2)),
    ("second", band(B2, B3)),
    ("third", band(B3, B4)),
    ("fourth", [B4[0], B4[1]] + [tuple(p) for p in TOP[::-1]]),
]
WHOLE = [tuple(p) for p in P]

HOLD = 1.7     # seconds per floor
XF = 0.3       # crossfade between floors
LEAD = 0.35    # the whole outline held at the start (where the opener ends)
END = 2.6      # whole building with floor lines at the end
TIMES = []     # (name, from, to) for the text, written next to the clip


def to_out(poly):
    return np.array([((x - X0) * K, (y - Y0) * K) for x, y in poly], np.float32)


def main():
    cap = cv2.VideoCapture(CLIP)
    ok, base = cap.read()  # frame 0: blue sky, no line yet, building where the opener holds it
    assert ok and base.shape[:2] == (H, W), base.shape
    width, glow, dim, gamt = 5, 10, 0.5, 0.35
    # the replaced blue sky stays blue (as in the opener): the sky is the blue joined to the top edge
    hsv = cv2.cvtColor(base, cv2.COLOR_BGR2HSV)
    blue = ((hsv[..., 0] > 95) & (hsv[..., 0] < 125) & (hsv[..., 1] > 40)).astype(np.uint8)
    n, lab = cv2.connectedComponents(blue)
    top = set(np.unique(lab[0][blue[0] > 0]))
    skym = np.isin(lab, list(top - {0})).astype(np.float32)
    skym = cv2.GaussianBlur(skym, (0, 0), 1.0)

    def drawn(poly):
        return keep_sky(draw(base, to_out(poly), 1.0, width, glow, dim, gamt), base, skym, to_out(poly), SPEC)

    # v11 (Jake: "use the video footage from the other side of the building for a change of scene"): this angle
    # shows the ground, first and second floors; the third, fourth and the total go to edl/make_floors_east.py
    shown = [f for f in FLOORS if f[0] in ("ground", "first", "second")]
    states = [drawn(WHOLE)]
    for _, poly in shown:
        states.append(drawn(poly))
    # the end: whole building, floor lines thinner and softer inside it
    end = drawn(WHOLE).astype(np.float32)
    for ln in (B1, B2, B3, B4):
        lay = np.zeros((H, W), np.uint8)
        cv2.polylines(lay, [(to_out(ln) * 4).astype(np.int32).reshape(-1, 1, 2)], False, 255, 3, cv2.LINE_AA, shift=2)
        a = (cv2.GaussianBlur(lay, (0, 0), 0.8).astype(np.float32) / 255 * 0.8)[..., None]
        end = end * (1 - a) + 255 * a
    durs = [LEAD] + [HOLD] * len(shown)
    names = ["whole"] + [f[0] for f in shown]
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../work/floors.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "14",
                            "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    t0 = 0.0
    xf = round(XF * FPS)
    for k, (st, d) in enumerate(zip(states, durs)):
        n = round(d * FPS)
        for i in range(n):
            f = st
            if k > 0 and i < xf:  # crossfade from the previous state
                a = (i + 1) / (xf + 1)
                a = a * a * (3 - 2 * a)
                f = cv2.addWeighted(states[k - 1], 1 - a, st, a, 0)
            enc.stdin.write(np.ascontiguousarray(f).tobytes())
        TIMES.append((names[k], round(t0, 3), round(t0 + n / FPS, 3)))
        t0 += n / FPS
    enc.stdin.close()
    enc.wait()
    json.dump(TIMES, open(os.path.splitext(out)[0] + "_times.json", "w"))
    # check sheet: every state, for reading before use
    sheet = np.hstack([cv2.resize(s, (360, 640)) for s in states])
    cv2.imwrite(os.path.splitext(out)[0] + "_check.jpg", sheet)
    print(f"work/floors.mp4 {t0:.2f} s", TIMES)


if __name__ == "__main__":
    main()
