"""Blur number plates in a moving shot: each plate is followed by template matching from a reference frame
(search ±40 px around its last place), then pixelated (greyscale, 12x4 blocks) with a margin.
Usage: blur_plates.py <in.mp4> <out.mp4> <ref_s> x0,y0,x1,y1 [x0,y0,x1,y1 ...]   (boxes at the reference frame)"""
import subprocess, sys
import cv2, numpy as np

src, dst, ref = sys.argv[1], sys.argv[2], float(sys.argv[3])
boxes = [tuple(int(v) for v in b.split(",")) for b in sys.argv[4:]]
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS)
frames = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    frames.append(f)
h, w = frames[0].shape[:2]
r = int(round(ref * fps))
PAD = 12  # template context round the plate


def follow(order, box):
    x0, y0, x1, y1 = box
    tx0, ty0 = max(0, x0 - PAD), max(0, y0 - PAD)
    tmpl = cv2.cvtColor(frames[r][ty0:y1 + PAD, tx0:x1 + PAD], cv2.COLOR_BGR2GRAY)
    th, tw = tmpl.shape
    pos, out = (tx0, ty0), {}
    for i in order:
        g = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
        sx0, sy0 = max(0, pos[0] - 40), max(0, pos[1] - 40)
        win = g[sy0:min(h, pos[1] + th + 40), sx0:min(w, pos[0] + tw + 40)]
        res = cv2.matchTemplate(win, tmpl, cv2.TM_CCOEFF_NORMED)
        _, score, _, loc = cv2.minMaxLoc(res)
        pos = (sx0 + loc[0], sy0 + loc[1])
        out[i] = (pos[0] - tx0, pos[1] - ty0, score)
    return out


moves = []
for b in boxes:
    m = follow(range(r, len(frames)), b)
    m.update(follow(range(r, -1, -1), b))
    moves.append(m)
    print("plate", b, "lowest match", round(min(v[2] for v in m.values()), 3))
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                       "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium",
                       "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
M = 6
for i, f in enumerate(frames):
    f = f.copy()
    for b, m in zip(boxes, moves):
        dx, dy, _ = m[i]
        x0, y0 = max(0, b[0] + dx - M), max(0, b[1] + dy - M)
        x1, y1 = min(w, b[2] + dx + M), min(h, b[3] + dy + M)
        roi = cv2.cvtColor(cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        small = cv2.resize(roi, (12, 4), interpolation=cv2.INTER_AREA)
        f[y0:y1, x0:x1] = cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    ff.stdin.write(f.tobytes())
ff.stdin.close()
ff.wait()
