#!/usr/bin/env python3
"""Animated line drawings in the outline style (thin white line, light glow, drawn on) for when there is no footage
or the property must stay discreet (27 Dec 2026, Knightsbridge: "We have to keep them discreet").
Everything is drawn here from scratch: no stock footage, maps or other people's images.

  line_art.py terrace <out.mp4> [--dur 4] [--bays 5] [--accent R,G,B]
      a generic white-stucco Belgravia/Knightsbridge terrace: porticoes on columns, tall sash windows with
      balconettes, cornice and parapet, mansard with dormers. Not any real building.
  line_art.py grid <out.mp4> [--dur 4]
      an abstract street grid (not a real map) drawing on towards a single glowing point.

9:16, 1080x1920, 30 fps, black background (dark aesthetic). The line draws on over the first 70% of the clip,
then the camera pushes in slowly."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1080, 1920, 30


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def terrace(bays=5):
    """Polylines for a stucco terrace, centred, 4 floors + mansard. Units: px at 1080 wide."""
    L = []
    bw = 860 / bays
    x0 = (W - 860) / 2
    ground, top = 1500, 640
    floors = [1500, 1270, 1060, 880, 740]  # floor lines: ground, 1st, 2nd, 3rd, cornice
    # outer walls, cornice, parapet
    L.append([(x0, ground), (x0, top), (x0 + 860, top), (x0 + 860, ground)])
    L.append([(x0 - 14, floors[4]), (x0 + 874, floors[4])])
    L.append([(x0 - 14, floors[4] - 12), (x0 + 874, floors[4] - 12)])
    L.append([(x0, top), (x0, top - 40), (x0 + 860, top - 40), (x0 + 860, top)])
    # mansard roof
    L.append([(x0 + 10, top - 40), (x0 + 40, top - 190), (x0 + 820, top - 190), (x0 + 850, top - 40)])
    for f in floors[1:4]:  # string courses
        L.append([(x0, f), (x0 + 860, f)])
    L.append([(x0 - 30, ground), (x0 + 890, ground)])  # pavement
    for b in range(bays):
        bx = x0 + b * bw
        cx = bx + bw / 2
        ww = bw * 0.38
        # ground floor: a portico on two columns at the left of each bay, a window at the right
        px0, px1 = bx + bw * 0.08, bx + bw * 0.5
        L.append([(px0, ground), (px0, 1330), (px1, 1330), (px1, ground)])          # columns
        L.append([(px0 - 8, 1330), (px1 + 8, 1330), (px1 + 8, 1312), (px0 - 8, 1312), (px0 - 8, 1330)])  # entablature
        L.append(rect(px0 + 16, 1352, px1 - 16, ground - 6))                       # door
        L.append([((px0 + px1) / 2, 1352), ((px0 + px1) / 2, ground - 6)])
        L.append([(px0 + 16, ground - 12), (px0 + 16, ground)])                    # steps
        L.append(rect(bx + bw * 0.6, 1350, bx + bw * 0.9, 1450))                   # ground window
        # first floor: tall window with a balcony across the bay
        L.append(rect(cx - ww / 2, 1110, cx + ww / 2, 1250))
        L.append([(cx - ww / 2, 1180), (cx + ww / 2, 1180)])
        L.append([(cx, 1110), (cx, 1250)])
        L.append([(bx + 6, 1250), (bx + bw - 6, 1250), (bx + bw - 6, 1220), (bx + 6, 1220), (bx + 6, 1250)])  # balcony
        for k in range(1, 8):
            xk = bx + 6 + (bw - 12) * k / 8
            L.append([(xk, 1220), (xk, 1250)])
        L.append([(cx - ww / 2 - 8, 1098), (cx + ww / 2 + 8, 1098)])               # cornice over the window
        # second and third floors: sashes, smaller as they rise
        for yt, yb in ((920, 1040), (780, 862)):
            w2 = ww * (0.9 if yt == 920 else 0.75)
            L.append(rect(cx - w2 / 2, yt, cx + w2 / 2, yb))
            L.append([(cx - w2 / 2, (yt + yb) / 2), (cx + w2 / 2, (yt + yb) / 2)])
        # dormer in the mansard
        L.append([(cx - 34, top - 52), (cx - 34, top - 150), (cx, top - 176), (cx + 34, top - 150), (cx + 34, top - 52)])
        L.append(rect(cx - 20, top - 140, cx + 20, top - 62))
        # chimney between bays
        if b:
            L.append([(bx - 16, top - 190), (bx - 16, top - 250), (bx + 16, top - 250), (bx + 16, top - 190)])
    # railings along the front
    for k in range(int(860 / 18) + 1):
        xk = x0 + k * 18
        L.append([(xk, ground), (xk, ground - 40)])
    L.append([(x0, ground - 40), (x0 + 860, ground - 40)])
    return L


def grid():
    rng = np.random.default_rng(7)
    L = []
    cx, cy = W * 0.56, H * 0.46
    for i in range(-7, 8):  # two families of streets at slight angles, not a real map
        a, b = math.radians(-8), math.radians(74)
        off = i * 120 + rng.uniform(-30, 30)
        for ang in (a, b):
            dx, dy = math.cos(ang), math.sin(ang)
            nx, ny = -dy, dx
            p = (cx + nx * off, cy + ny * off)
            L.append([(p[0] - dx * 1400, p[1] - dy * 1400), (p[0] + dx * 1400, p[1] + dy * 1400)])
    L.sort(key=lambda pl: min(math.hypot((pl[0][0] + pl[1][0]) / 2 - cx, (pl[0][1] + pl[1][1]) / 2 - cy), 9e9))
    return L


def length(pl):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pl, pl[1:]))


def draw_partial(d, lines, frac, width, fill):
    total = sum(length(p) for p in lines)
    budget = total * frac
    for pl in lines:
        for a, b in zip(pl, pl[1:]):
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            if budget <= 0:
                return
            if seg <= budget:
                d.line([a, b], fill=fill, width=width)
                budget -= seg
            else:
                t = budget / seg
                d.line([a, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)], fill=fill, width=width)
                return


def render(kind, out, dur=4.0, bays=5, accent=None, point=False):
    lines = terrace(bays) if kind == "terrace" else grid()
    n = int(dur * FPS)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / (n - 1)
        frac = min(1.0, (t / 0.7)) ** 0.8
        line = Image.new("L", (W, H), 0)
        draw_partial(ImageDraw.Draw(line), lines, frac, 4, 255)
        glow = line.filter(ImageFilter.GaussianBlur(10)).point(lambda v: min(255, int(v * 1.6)))
        img = np.zeros((H, W, 3), np.float32)
        col = np.array(accent or (255, 255, 255), np.float32) / 255
        g = np.asarray(glow, np.float32)[..., None] / 255 * 0.45
        l = np.asarray(line, np.float32)[..., None] / 255
        img = np.clip(g * col * 255 + l * 255 * (1 - g) + g * 255 * 0.0, 0, 255)
        if point and kind == "grid":  # a glowing point at the centre once the grid is drawn
            a = max(0.0, (t - 0.55) / 0.3)
            if a > 0:
                pt = Image.new("L", (W, H), 0)
                ImageDraw.Draw(pt).ellipse([W * 0.56 - 10, H * 0.46 - 10, W * 0.56 + 10, H * 0.46 + 10], fill=255)
                pg = np.asarray(pt.filter(ImageFilter.GaussianBlur(18)), np.float32)[..., None] / 255
                pc = np.asarray(pt, np.float32)[..., None] / 255
                img = np.clip(img + (pg * 2.2 + pc) * 255 * min(1, a) * col, 0, 255)
        frame = Image.fromarray(img.astype(np.uint8))
        z = 1.0 + 0.06 * max(0.0, (t - 0.5) / 0.5)  # slow push-in once drawn
        if z > 1.0:
            cw, ch = int(W / z), int(H / z)
            frame = frame.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.LANCZOS)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = {k: a[i + 1] for i, k in enumerate(a) if k.startswith("--") and i + 1 < len(a)}
    acc = tuple(int(v) for v in opt["--accent"].split(",")) if "--accent" in opt else None
    render(a[0], a[1], float(opt.get("--dur", 4)), int(opt.get("--bays", 5)), acc, point=True)
    print("wrote", a[1])
