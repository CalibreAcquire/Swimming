"""Blur number plates in a moving shot: each plate is followed by template matching from a reference frame
(search ±40 px around its last place), then pixelated (greyscale, 12x4 blocks) with a margin.
Usage: blur_plates.py <in.mp4> <out.mp4> <ref_s> x0,y0,x1,y1[@ref_s] [...]   (boxes at the reference frame; a box
can carry its own reference time). With --adapt the template is refreshed every frame and the search is wider (a
walking camera: the plate grows, turns and crosses the frame); a plate is blurred only while the match stays above
0.45, so one that leaves the frame or is covered is not chased into the background."""
import subprocess, sys
import cv2, numpy as np

ADAPT = "--adapt" in sys.argv
argv = [a for a in sys.argv if a != "--adapt"]
src, dst, ref = argv[1], argv[2], float(argv[3])
boxes, refs = [], []
for b in argv[4:]:
    xy, _, r_ = b.partition("@")
    boxes.append(tuple(int(v) for v in xy.split(",")))
    refs.append(float(r_) if r_ else ref)
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS)
frames = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    frames.append(f)
h, w = frames[0].shape[:2]
PAD = 12  # template context round the plate
SEARCH = 70 if ADAPT else 40


def follow(order, box, r):
    x0, y0, x1, y1 = box
    tx0, ty0 = max(0, x0 - PAD), max(0, y0 - PAD)
    tmpl = cv2.cvtColor(frames[r][ty0:y1 + PAD, tx0:x1 + PAD], cv2.COLOR_BGR2GRAY)
    th, tw = tmpl.shape
    pos, out = (tx0, ty0), {}
    for i in order:
        g = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
        sx0, sy0 = max(0, pos[0] - SEARCH), max(0, pos[1] - SEARCH)
        win = g[sy0:min(h, pos[1] + th + SEARCH), sx0:min(w, pos[0] + tw + SEARCH)]
        if win.shape[0] < th or win.shape[1] < tw:
            break
        res = cv2.matchTemplate(win, tmpl, cv2.TM_CCOEFF_NORMED)
        _, score, _, loc = cv2.minMaxLoc(res)
        if ADAPT and score < 0.45:
            break
        pos = (sx0 + loc[0], sy0 + loc[1])
        out[i] = (pos[0] - tx0, pos[1] - ty0, score)
        if ADAPT:
            tmpl = g[pos[1]:pos[1] + th, pos[0]:pos[0] + tw]
    return out


moves = []
for b, rs in zip(boxes, refs):
    r = int(round(rs * fps))
    m = follow(range(r, len(frames)), b, r)
    m.update(follow(range(r, -1, -1), b, r))
    moves.append(m)
    print("plate", b, f"frames {min(m)}-{max(m)} of {len(frames)}", "lowest match", round(min(v[2] for v in m.values()), 3))
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                       "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium",
                       "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
M = 6
for i, f in enumerate(frames):
    f = f.copy()
    for b, m in zip(boxes, moves):
        if i not in m:
            continue
        dx, dy, _ = m[i]
        x0, y0 = max(0, b[0] + dx - M), max(0, b[1] + dy - M)
        x1, y1 = min(w, b[2] + dx + M), min(h, b[3] + dy + M)
        roi = cv2.cvtColor(cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        small = cv2.resize(roi, (12, 4), interpolation=cv2.INTER_AREA)
        f[y0:y1, x0:x1] = cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    ff.stdin.write(f.tobytes())
ff.stdin.close()
ff.wait()
