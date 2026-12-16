#!/usr/bin/env python3
"""Blur number plates using an outline.py track instead of following each plate: the facade quad's motion
(a homography per frame) carries every plate box with the building, so plates stay blurred while people walk in
front of them or the camera pans (16 Dec 2026, Watford Way rear yard). Cars parked against the building sit close
to its plane; give boxes a little margin for parallax.

Usage: blur_by_track.py <in.mp4> <track.json> <out.mp4> x0,y0,x1,y1[@t] [...] [--margin 8] [--soft]
  --soft: a heavy, feathered Gaussian blur instead of grey blocks. Use it where people walk in front of the
  plates: on a coat or hair it barely shows, where the blocks stand out.
  boxes are in the reference frame's pixels, or at time t (seconds into the clip) when "@t" is given
  (for a plate out of shot at the reference frame). in.mp4 must be the clip the track was made on."""
import json, subprocess, sys
import cv2, numpy as np

args = [a for a in sys.argv[1:]]
margin = 8
soft = "--soft" in args
args = [a for a in args if a != "--soft"]
if "--margin" in args:
    i = args.index("--margin"); margin = int(args[i + 1]); del args[i:i + 2]
src, trk, dst = args[:3]
tr = json.load(open(trk))
polys = [np.array(p, np.float32) for p in tr["polys"]]
ref = tr["ref_frame"]
fps = tr["fps"]
# homography from the reference frame to each frame, from the facade quad (first four points)
H = [cv2.getPerspectiveTransform(polys[ref][:4], p[:4]) for p in polys]
boxes = []
for b in args[3:]:
    xy, _, t = b.partition("@")
    x0, y0, x1, y1 = map(float, xy.split(","))
    c = np.array([[[x0, y0]], [[x1, y0]], [[x1, y1]], [[x0, y1]]], np.float32)
    if t:  # given at another time: carry it back to the reference frame
        c = cv2.perspectiveTransform(c, np.linalg.inv(H[int(round(float(t) * fps))]))
    boxes.append(c)
cap = cv2.VideoCapture(src)
W, Hh = int(cap.get(3)), int(cap.get(4))
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{Hh}", "-r",
                       str(fps), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p",
                       dst], stdin=subprocess.PIPE)
i = 0
while True:
    ok, f = cap.read()
    if not ok:
        break
    h = H[min(i, len(H) - 1)]
    for c in boxes:
        q = cv2.perspectiveTransform(c, h).reshape(-1, 2)
        x0, y0 = np.floor(q.min(0) - margin).astype(int)
        x1, y1 = np.ceil(q.max(0) + margin).astype(int)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(Hh, y1)
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        if soft:  # feathered: full blur inside the box, easing out over the margin
            P = margin * 2
            X0, Y0, X1, Y1 = max(0, x0 - P), max(0, y0 - P), min(W, x1 + P), min(Hh, y1 + P)
            reg = f[Y0:Y1, X0:X1].astype(np.float32)
            sig = max(4.0, (y1 - y0) / 2.5)
            bl = cv2.GaussianBlur(reg, (0, 0), sig)
            m = np.zeros(reg.shape[:2], np.float32)
            m[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = 1
            m = cv2.GaussianBlur(m, (0, 0), margin / 2)[..., None]
            m = np.clip(m * 1.6, 0, 1)
            f[Y0:Y1, X0:X1] = (reg * (1 - m) + bl * m).astype(np.uint8)
            continue
        roi = cv2.cvtColor(cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        small = cv2.resize(roi, (12, 4), interpolation=cv2.INTER_AREA)
        f[y0:y1, x0:x1] = cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    ff.stdin.write(f.tobytes())
    i += 1
ff.stdin.close()
ff.wait()
print(f"{i} frames, {len(boxes)} plates, track frames {len(H)}")
