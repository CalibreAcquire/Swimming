"""IMG_7152: the car drives up to the camera, so its front plate grows from about 170 to 700 px wide and neither
blur_plates.py (fixed box) nor colour detection follows it. The plate's box is set by hand at keyframes (frame:
x0,x1,y_centre, read off frames of work/7152.mp4) and interpolated between them, then pixelated with a margin."""
import subprocess
import cv2, numpy as np
KEYS = [(0, 410, 580, 1033), (60, 412, 600, 1026), (100, 392, 682, 1033), (120, 358, 743, 1053),
        (135, 338, 790, 1033), (150, 290, 857, 1046), (164, 236, 938, 1066)]
src, dst = "work/7152.mp4", "work/7152_blur.mp4"
cap = cv2.VideoCapture(src)
W, H, fps = int(cap.get(3)), int(cap.get(4)), cap.get(5)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps),
                       "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", dst],
                      stdin=subprocess.PIPE)
fs = [k[0] for k in KEYS]
n = 0
while True:
    ok, f = cap.read()
    if not ok:
        break
    x0, x1, yc = (np.interp(n, fs, [k[i] for k in KEYS]) for i in (1, 2, 3))
    w = x1 - x0
    h = w / 4.4
    mg = 0.14 * w
    X0, X1 = int(max(0, x0 - mg)), int(min(W, x1 + mg))
    Y0, Y1 = int(max(0, yc - h / 2 - mg)), int(min(H, yc + h / 2 + mg))
    roi = cv2.cvtColor(cv2.cvtColor(f[Y0:Y1, X0:X1], cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    f[Y0:Y1, X0:X1] = cv2.resize(cv2.resize(roi, (12, 4), interpolation=cv2.INTER_AREA), (X1 - X0, Y1 - Y0))
    ff.stdin.write(f.tobytes())
    n += 1
ff.stdin.close()
ff.wait()
print(n, "frames")
