#!/usr/bin/env python3
"""Draw the property outline on footage: a white line around the building that follows it as the
camera moves (the look of the outlined drone shots Jake already uses: bright white stroke, soft glow,
drawn on at the start of the shot).

    outline.py track <spec.json>     follow the outline through the shot -> track (saved in the spec's folder)
    outline.py render <spec.json>    draw it -> spec["out"] (and a check sheet next to it)
    outline.py grid <video> <t> <out.jpg> [x0 y0 x1 y1]   gridded still for picking the corner points

Spec (one per outlined shot; keep it in brand/outlines/ so every future video can reuse it):
  {
    "name": "fieldgate-street",                       # what the shot shows
    "source": "projects/.../raw/Fieldgate Road Drone video.mov",   # repo-relative
    "start": 17.0, "end": 20.0,                       # the shot (one camera move, no cuts inside)
    "ref": 17.2,                                      # frame the points were picked on
    "points": [[x, y], ...],                          # corners in source pixels, in order round the WHOLE
                                                      # building (front and back: points may sit outside the
                                                      # frame where the building runs out of shot)
    "width": 5, "glow": 10, "glow_amount": 0.35,      # stroke and glow at 1080 wide (scaled to the source)
    "dim": 0.5,                                       # darken everything outside the building (0: off)
    "draw_on": 1.5,                                   # seconds to draw the line on (0: there from the start)
    "out": "brand/outlines/clips/fieldgate-street.mp4",
    "fps": 30,                                        # optional: read the shot at this rate (60 fps 4K)
    "outline": false,                                 # optional: no line or darkening (sky work only)
    "grade": {"saturation": 0.75, "contrast": 0.95},  # optional: tone the footage down (vivid camera colour)
    "sky": {"top": [74, 128, 196], "horizon": [176, 206, 236], "span": 0.3, "clouds": 0.12,
            "erase": [[x0, y0, x1, y1]], "close": 17,     # erase: boxes painted with sky (e.g. an aerial);
            "dim": false, "fill_above": 0.25,         # the new sky stays blue outside the line (default; true darkens it);
            "v_min": 150},                            # v_min: brightness a pixel needs to count as sky (default 170;
                                                      # lower it for a tone-mapped HDR sky, which comes out darker)
                                                      # fill_above: also key every pale pixel above that row (0-1), for
                                                      # cloud patches the flood fill misses (walking shots)
                                                      # close: px, thin lines across the sky (wires) painted over
                                                      # optional: blue sky over an overcast one
    "variants": [                                     # optional: several files from one track, e.g.
      {"out": "....mp4",                              # a 16:9 master and a 9:16 reel crop, each with its
       "crop": [x, y, w, h], "size": [1080, 1920],    # own on-screen text (pos = centre, 0-1 of the frame;
       "texts": [{"text": "SOLD STC", "from": 0.5, "to": 3.0, "pos": [0.5, 0.36], "size": 64}],
       "stabilise": true}                             # optional: lock the building still (handheld shots;
                                                      # leave a margin in the crop for the shake)
    ]                                                 # size in px at 1080; fades and rises in, fades out)
  }

Tracking: features on and around the building (Shi-Tomasi corners, pyramidal Lucas-Kanade, checked
forwards and backwards) give one homography per frame for the building; each corner is then nudged by
the local motion of the features near it, so parallax between the roof and the front doesn't pull the
line off. Tracked outwards from the reference frame in both directions, then every corner is anchored
to its look in the reference frame (template match near the tracked spot, median-smoothed), so slow
drift can't walk a corner off the building. Read both check sheets before using a clip: _check.jpg
(whole frame, start/middle/end) and _corners.jpg (every corner close up, start/middle/end rows). Be
cautious: each corner must sit exactly on the building's corner, down to the street.
"""
import json, os, subprocess, sys

import cv2
import numpy as np

STAB_SIGMA = float(os.environ.get("STAB_SIGMA", 0))  # frames; 0 with the dense refinement measured steadiest (5 Dec)
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rp(p):
    return p if os.path.isabs(p) else os.path.join(REPO, p)


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate", "-of", "csv=p=0", path],
                       capture_output=True, text=True, check=True).stdout.strip().split(",")
    n, d = r[2].split("/")
    w, h = int(r[0]), int(r[1])
    # phone clips are stored landscape with a rotation flag; ffmpeg decodes them upright
    rot = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream_side_data=rotation", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    if rot and abs(int(float(rot.split(",")[0] or 0))) % 180 == 90:
        w, h = h, w
    return w, h, float(n) / float(d)


def frames(path, start, end, W, H, fps=None):
    """Decoded frames (BGR) of [start, end) as a list (at 'fps' if given: 60 fps 4K is read at 30)."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", path, "-t", f"{end - start:.3f}"]
                         + (["-vf", f"fps={fps}"] if fps else []) +
                         ["-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    out, size = [], W * H * 3
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        out.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    p.wait()
    return out


def region_mask(poly, shape, grow=0.25):
    """The building and a margin round it: where features count."""
    m = np.zeros(shape[:2], np.uint8)
    c = poly.mean(0)
    big = c + (poly - c) * (1 + grow)
    cv2.fillPoly(m, [big.astype(np.int32)], 255)
    return m


def step(g0, g1, poly):
    """Move the outline from frame g0 to g1 (greyscale)."""
    m = region_mask(poly, g0.shape)
    p0 = cv2.goodFeaturesToTrack(g0, 1500, 0.005, 6, mask=m, blockSize=7)
    if p0 is None or len(p0) < 12:
        return poly, 0
    lk = dict(winSize=(31, 31), maxLevel=4, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))
    p1, s1, _ = cv2.calcOpticalFlowPyrLK(g0, g1, p0, None, **lk)
    pb, s2, _ = cv2.calcOpticalFlowPyrLK(g1, g0, p1, None, **lk)
    ok = (s1[:, 0] == 1) & (s2[:, 0] == 1) & (np.linalg.norm((p0 - pb)[:, 0], axis=1) < 0.7)
    a, b = p0[ok, 0], p1[ok, 0]
    if len(a) < 12:
        return poly, len(a)
    Hm, inl = cv2.findHomography(a, b, cv2.RANSAC, 2.0)
    if Hm is None:
        return poly, len(a)
    moved = cv2.perspectiveTransform(poly.reshape(-1, 1, 2), Hm).reshape(-1, 2)
    # local correction: what the homography misses near each corner (parallax), from the nearest features
    pred = cv2.perspectiveTransform(a.reshape(-1, 1, 2), Hm).reshape(-1, 2)
    res = b - pred
    good = np.linalg.norm(res, axis=1) < 6
    a2, res2 = a[good], res[good]
    out = moved.copy()
    if len(a2) >= 8:
        diag = np.hypot(*g0.shape[:2][::-1])
        R = 0.08 * diag
        for i, v in enumerate(poly):
            d = np.linalg.norm(a2 - v, axis=1)
            near = d < R
            if near.sum() >= 5:
                w = np.exp(-(d[near] / (R / 2)) ** 2)
                out[i] += (res2[near] * w[:, None]).sum(0) / w.sum()
    return out, int(inl.sum())


def anchor(g, P, r, half=36, search=40, min_score=0.7):
    """Correct each corner by template matching against the reference frame, then smooth the
    corrections over time. Corners outside the frame or on plain surfaces are left to the tracking."""
    H, W = g[0].shape
    corr = np.zeros_like(P)
    found = np.zeros(P.shape[:2], bool)
    for v in range(P.shape[1]):
        x, y = np.round(P[r, v]).astype(int)
        if not (half <= x < W - half and half <= y < H - half):
            continue
        tpl = g[r][y - half:y + half + 1, x - half:x + half + 1]
        if tpl.std() < 10:
            continue
        for i in range(len(g)):
            px, py = np.round(P[i, v]).astype(int)
            x0, y0 = px - half - search, py - half - search
            x1, y1 = px + half + search + 1, py + half + search + 1
            if x0 < 0 or y0 < 0 or x1 > W or y1 > H:
                continue
            res = cv2.matchTemplate(g[i][y0:y1, x0:x1], tpl, cv2.TM_CCOEFF_NORMED)
            _, sc, _, loc = cv2.minMaxLoc(res)
            if sc < min_score:
                continue
            # sub-pixel peak
            lx, ly = loc
            dx = dy = 0.0
            if 0 < lx < res.shape[1] - 1:
                a, b, c = res[ly, lx - 1], res[ly, lx], res[ly, lx + 1]
                dx = 0.5 * (a - c) / (a - 2 * b + c + 1e-9)
            if 0 < ly < res.shape[0] - 1:
                a, b, c = res[ly - 1, lx], res[ly, lx], res[ly + 1, lx]
                dy = 0.5 * (a - c) / (a - 2 * b + c + 1e-9)
            corr[i, v] = [lx + dx - search + (px - P[i, v, 0]), ly + dy - search + (py - P[i, v, 1])]
            found[i, v] = True
    out = P.copy()
    for v in range(P.shape[1]):
        f = found[:, v]
        if f.sum() < len(g) * 0.5:
            continue
        idx = np.arange(len(g))
        cx = np.interp(idx, idx[f], corr[f, v, 0])
        cy = np.interp(idx, idx[f], corr[f, v, 1])
        k = 7  # median over 7 frames: one bad match can't pull the line
        cxm = np.array([np.median(cx[max(0, i - k // 2):i + k // 2 + 1]) for i in idx])
        cym = np.array([np.median(cy[max(0, i - k // 2):i + k // 2 + 1]) for i in idx])
        out[:, v, 0] += cxm
        out[:, v, 1] += cym
        print(f"  corner {v}: anchored in {f.sum()}/{len(g)} frames, largest correction "
              f"{np.hypot(cxm, cym).max():.1f} px")
    return out


def track(spec_path):
    spec = json.load(open(spec_path))
    src = rp(spec["source"])
    W, H, fps = probe(src)
    fps = spec.get("fps", fps)
    fr = frames(src, spec["start"], spec["end"], W, H, spec.get("fps"))
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in fr]
    r = min(len(g) - 1, max(0, round((spec["ref"] - spec["start"]) * fps)))
    polys = [None] * len(g)
    polys[r] = np.array(spec["points"], np.float32)
    support = [0] * len(g)
    for i in range(r + 1, len(g)):
        polys[i], support[i] = step(g[i - 1], g[i], polys[i - 1])
    for i in range(r - 1, -1, -1):
        polys[i], support[i] = step(g[i + 1], g[i], polys[i + 1])
    P = np.stack(polys)
    # anchor each corner to how it looks in the reference frame (Jake, 5 Dec: the street corner drifted
    # up off the plinth): match a patch round the corner near where the tracking puts it
    P = anchor(g, P, r)
    # light smoothing over time (removes sub-pixel shimmer, keeps the move)
    k = np.array([1, 2, 3, 2, 1], np.float32) / 9
    Ps = P.copy()
    for t in range(len(P)):
        idx = np.clip(np.arange(t - 2, t + 3), 0, len(P) - 1)
        Ps[t] = (P[idx] * k[:, None, None]).sum(0)
    out = os.path.splitext(spec_path)[0] + ".track.json"
    json.dump({"fps": fps, "size": [W, H], "start": spec["start"], "ref_frame": r,
               "polys": np.round(Ps, 2).tolist(), "support": support}, open(out, "w"))
    weak = [i for i, s in enumerate(support) if i != r and s < 40]
    print(f"tracked {len(g)} frames at {fps:g} fps, ref frame {r}; weakest support {min(s for i, s in enumerate(support) if i != r)}"
          + (f"; CHECK frames {weak[:10]}" if weak else ""))
    return out


def draw(frame, poly, frac, width, glow, dim=0.0, glow_amt=0.55):
    """White outline with a soft glow, drawn on to 'frac' of its length; everything outside the
    building darkened by 'dim' (0-1), fading in with the line."""
    if dim > 0 and frac > 0:
        m = np.zeros(frame.shape[:2], np.uint8)
        cv2.fillPoly(m, [(poly * 4).astype(np.int32).reshape(-1, 1, 2)], 255, cv2.LINE_AA, shift=2)
        m = cv2.GaussianBlur(m, (0, 0), max(1.0, width * 0.4)).astype(np.float32) / 255
        k = 1 - dim * frac * (1 - m)
        frame = np.clip(frame.astype(np.float32) * k[..., None], 0, 255).astype(np.uint8)
    pts = np.vstack([poly, poly[:1]])
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    total, want = seg.sum(), seg.sum() * frac
    path, acc = [pts[0]], 0.0
    for i, L in enumerate(seg):
        if acc + L >= want:
            path.append(pts[i] + (pts[i + 1] - pts[i]) * ((want - acc) / max(L, 1e-6)))
            break
        path.append(pts[i + 1])
        acc += L
    if frac <= 0 or len(path) < 2:
        return frame
    S = 4  # sub-pixel precision for cv2's fixed-point drawing
    line = np.zeros(frame.shape[:2], np.uint8)
    pl = (np.array(path) * S).astype(np.int32).reshape(-1, 1, 2)
    cv2.polylines(line, [pl], frac >= 1, 255, width, cv2.LINE_AA, shift=2)
    halo = cv2.GaussianBlur(line, (0, 0), glow / 2.5).astype(np.float32) / 255
    halo = np.clip(halo * 1.6, 0, 1) * glow_amt
    core = line.astype(np.float32) / 255
    # a faint dark edge under the glow keeps the line readable on pale walls
    shade = np.clip(cv2.GaussianBlur(line, (0, 0), width * 0.9).astype(np.float32) / 255 * 1.4, 0, 1) * 0.22
    f = frame.astype(np.float32)
    f *= (1 - shade)[..., None]
    a = np.maximum(core, halo)[..., None]
    f = f * (1 - a) + 255 * a
    return np.clip(f, 0, 255).astype(np.uint8)


def corner_strip(img, poly, half=70, size=150):
    """Close-ups of every on-screen corner (start, middle and end rows): read before using a clip."""
    H, W = img.shape[:2]
    tiles = []
    for v, (x, y) in enumerate(poly):
        x, y = int(round(x)), int(round(y))
        if not (0 <= x < W and 0 <= y < H):
            continue
        pad = cv2.copyMakeBorder(img, half, half, half, half, cv2.BORDER_CONSTANT)
        t = cv2.resize(pad[y:y + 2 * half, x:x + 2 * half], (size, size))
        cv2.putText(t, str(v), (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        tiles.append(t)
    return np.hstack(tiles + [np.zeros((size, size * (len(poly) - len(tiles)), 3), np.uint8)] if len(tiles) < len(poly) else tiles)


def perspective_stab(fr, tr, n):
    """Each frame matched straight to the reference frame (no chaining, so no drift) with a homography
    of the whole street frontage: removes the shift, tilt and the top-to-bottom wobble of handheld
    footage. The building's plane is held exactly; trees and the street (other planes) can still move."""
    r = tr["ref_frame"]
    g = lambda i: cv2.cvtColor(fr[i], cv2.COLOR_BGR2GRAY)
    g0 = g(r)
    H0, W0 = g0.shape
    poly = np.array(tr["polys"][r], np.float32)
    ytop, ybot = poly[:, 1].min(), poly[:, 1].max()
    m = np.zeros_like(g0)
    m[int(ytop):int(ybot), :] = 255  # the frontage band, full width (the terrace is one plane)
    p0 = cv2.goodFeaturesToTrack(g0, 3000, 0.004, 8, mask=m, blockSize=7)
    lk = dict(winSize=(41, 41), maxLevel=5, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 40, 0.005))
    Hs = []
    t_half = cv2.resize(g0, None, fx=0.5, fy=0.5).astype(np.float32)
    m_half = np.zeros(t_half.shape, np.uint8)
    cv2.fillPoly(m_half, [(poly * 0.5).astype(np.int32)], 255)
    m_half = cv2.erode(m_half, np.ones((15, 15), np.uint8))  # the building only, clear of its edges
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5)
    ecc_ok = 0
    for i in range(n):
        gi = g(i)
        # start the search from the outline's motion so big moves converge
        M, _ = cv2.estimateAffinePartial2D(poly, np.array(tr["polys"][i], np.float32))
        guess = cv2.transform(p0, M)
        p1, s1, _ = cv2.calcOpticalFlowPyrLK(g0, gi, p0, guess.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **lk)
        pb, s2, _ = cv2.calcOpticalFlowPyrLK(gi, g0, p1, p0.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **lk)
        ok = (s1[:, 0] == 1) & (s2[:, 0] == 1) & (np.linalg.norm((p0 - pb)[:, 0], axis=1) < 0.5)
        Hm, inl = cv2.findHomography(p1[ok], p0[ok], cv2.RANSAC, 1.0)
        # refine with a dense (ECC) match of the building itself against the reference, at half size:
        # sub-pixel, so the last trace of jitter goes
        try:
            Sh = np.diag([0.5, 0.5, 1.0])
            Wr = (Sh @ np.linalg.inv(Hm) @ np.linalg.inv(Sh)).astype(np.float32)
            _, Wr = cv2.findTransformECC(t_half, cv2.resize(gi, None, fx=0.5, fy=0.5).astype(np.float32), Wr,
                                         cv2.MOTION_HOMOGRAPHY, crit, m_half, 5)
            Hm = np.linalg.inv(np.linalg.inv(Sh) @ Wr.astype(np.float64) @ Sh)
            ecc_ok += 1
        except cv2.error:
            pass
        Hs.append(Hm)
    # smoothing of the result: the frame corners' paths, sigma 3 frames (removes the last jitter)
    C = np.array([[0, 0], [W0, 0], [W0, H0], [0, H0]], np.float32).reshape(-1, 1, 2)
    paths = np.stack([cv2.perspectiveTransform(C, Hm).reshape(-1, 2) for Hm in Hs])
    sm = paths.copy()
    for c in range(4):
        for d in range(2):
            sm[:, c, d] = cv2.GaussianBlur(paths[:, c, d].reshape(-1, 1).astype(np.float64), (1, 0), max(STAB_SIGMA, 0.1),
                                           borderType=cv2.BORDER_REPLICATE).ravel()
    sig = STAB_SIGMA
    if sig <= 0:
        sm = paths
    out = [cv2.getPerspectiveTransform(C.reshape(-1, 2), sm[i].astype(np.float32)) for i in range(n)]
    shift = np.abs(paths - paths[r]).max()
    print(f"  perspective stabilise: largest correction {shift:.1f} px, dense refinement on {ecc_ok}/{n} frames")
    return out


def sky_mask_trees(img, above):
    """Sky seen through bare branches (a park, a garden): every bright, colourless pixel above the horizon
    row 'above' (0-1 of the height), not only those joined to the top edge, softly keyed so the twigs keep
    their edges. Use only where nothing pale (render, parapets) stands above the horizon."""
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    v, sat = hsv[..., 2], hsv[..., 1]
    m = np.clip((v - 150) / 50, 0, 1) * np.clip((60 - sat) / 30, 0, 1)
    ramp = np.clip((above * h - np.arange(h)[:, None]) / (0.02 * h), 0, 1)
    return cv2.GaussianBlur((m * ramp).astype(np.float32), (0, 0), 1.2)


def sky_mask(img, k=4, grad_max=6.0, v_min=170):
    """The sky: bright, colourless, smooth pixels joined to the top edge (flood fill stops at the roofline's
    hard edges, so pale parapets, chimneys and aerials stay). Worked out at 1/k size, feathered, 0-1."""
    h, w = img.shape[:2]
    sm = cv2.resize(img, (w // k, h // k), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)
    g = cv2.GaussianBlur(cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.0)
    grad = cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
    ok = ((hsv[..., 2] > v_min) & (hsv[..., 1] < 45) & (grad < grad_max * 4)).astype(np.uint8)
    n, lab = cv2.connectedComponents(ok, connectivity=4)
    keep = np.unique(lab[0][ok[0] > 0])
    m = np.isin(lab, keep[keep > 0]).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    # the flood stops a pixel or two short of every edge (the gradient is high there): grow it back over
    # pixels that are still sky-coloured, so no grey rim is left round the roofline and chimneys
    # brighter than the sky's own darkest values, so thin poles and aerials (a touch darker) stay
    floor = np.percentile(hsv[..., 2][m > 0], 5) if (m > 0).any() else v_min
    skyish = ((hsv[..., 2] >= floor - 6) & (hsv[..., 1] < 50)).astype(np.uint8) * 255
    for _ in range(2):
        m = cv2.bitwise_or(m, cv2.bitwise_and(cv2.dilate(m, np.ones((3, 3), np.uint8)), skyish))
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), 2.0 * k / 4)


def keep_sky(img, base, skym, poly, spec):
    """A replaced sky stays blue outside the line instead of being darkened with the rest (Jake, 8 Dec: "Just
    make the sky blue"; sky "dim": false to darken it as before). A band round the line is left as drawn so the
    line and its glow are never cut."""
    if skym is None or not spec.get("sky") or spec["sky"].get("dim", False) is not False:
        return img
    h, w = img.shape[:2]
    band = np.zeros((h, w), np.uint8)
    cv2.polylines(band, [poly.astype(np.int32)], True, 255, 1)
    band = cv2.dilate(band, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))  # the line itself (5 px at 1080)
    inside = np.zeros((h, w), np.uint8)
    cv2.fillPoly(inside, [poly.astype(np.int32)], 255)
    keep = cv2.GaussianBlur(((band == 0) & (inside == 0)).astype(np.float32), (0, 0), 1.2)
    wgt = (skym * keep)[..., None]
    return np.clip(img.astype(np.float32) * (1 - wgt) + base.astype(np.float32) * wgt, 0, 255).astype(np.uint8)


def sky_plate(h, w, spec, seed=7):
    """A clear blue sky: deeper at the top, paler at the horizon, faint soft cloud."""
    top = np.array(spec.get("top", [74, 128, 196])[::-1], np.float32)       # RGB in the spec
    hor = np.array(spec.get("horizon", [176, 206, 236])[::-1], np.float32)
    span = spec.get("span", 0.3) * h
    t = np.clip(np.arange(h, dtype=np.float32) / span, 0, 1)[:, None, None]
    plate = top * (1 - t) + hor * t
    plate = np.repeat(plate, w, axis=1)
    c = spec.get("clouds", 0.12)
    if c:
        rng = np.random.default_rng(seed)
        nz = cv2.resize(rng.random((h // 64 + 2, w // 64 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        nz = cv2.GaussianBlur(nz, (0, 0), w / 30)
        nz = np.clip((nz - nz.mean()) / (nz.std() + 1e-6) * 0.5 + 0.2, 0, 1)
        plate = plate * (1 - c * nz[..., None]) + 245 * c * nz[..., None]
    return plate


def text_layer(t, Wo, Ho):
    """One line of on-screen text as an RGBA layer at the output size. Jake (5 Dec): centred, no glow
    or shadow, letters close together (spacing 0.05); "colour" [r, g, b] (default white)."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    k = min(Wo, Ho) / 1080
    f = ImageFont.truetype(os.path.join(REPO, "brand", "fonts", t.get("font", "Montserrat-600.ttf")),
                           round(t.get("size", 64) * k))
    sp = t.get("spacing", 0.05) * f.size
    txt = t["text"]
    d0 = ImageDraw.Draw(Image.new("L", (8, 8)))
    widths = [d0.textlength(ch, font=f) for ch in txt]
    tw = sum(widths) + sp * (len(txt) - 1)
    asc, desc = f.getmetrics()
    x0 = t["pos"][0] * Wo - tw / 2
    y0 = t["pos"][1] * Ho - (asc + desc) / 2
    im = Image.new("RGBA", (Wo, Ho), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = x0
    for ch, w in zip(txt, widths):
        d.text((x, y0), ch, font=f, fill=(255, 255, 255, 255))
        x += w + sp
    a = np.array(im)[..., 3].astype(np.float32) / 255
    sh = np.array(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10 * k)),
                  np.float32) / 255 * t.get("shadow", 0)
    if t.get("backing"):  # soft dark band behind the words, for text over a busy facade
        b = Image.new("L", (Wo, Ho), 0)
        px, py = 0.9 * f.size, 0.75 * f.size
        ImageDraw.Draw(b).rectangle([x0 - px, y0 - py * 0.4, x0 + tw + px, y0 + asc + desc + py * 0.4], fill=255)
        b = np.array(b.filter(ImageFilter.GaussianBlur(0.7 * f.size)), np.float32) / 255 * t["backing"]
        sh = np.maximum(sh, b)
    if x0 < 0 or x0 + tw > Wo:
        print(f"WARNING: '{txt}' runs off the frame ({x0:.0f} to {x0 + tw:.0f} of {Wo})")
    return a, sh


def render(spec_path):
    """Draw the outline, then write each variant (crop / size / on-screen text) the spec asks for."""
    spec = json.load(open(spec_path))
    tp = os.path.splitext(spec_path)[0] + ".track.json"
    if not os.path.exists(tp):
        track(spec_path)
    tr = json.load(open(tp))
    src = rp(spec["source"])
    W, H, fps = probe(src)
    fps = spec.get("fps", fps)
    fr = frames(src, spec["start"], spec["end"], W, H, spec.get("fps"))
    k = min(W, H) / 1080  # line weights are for a 1080-wide reel / 1080p frame
    width = max(2, round(spec.get("width", 5) * k))
    glow = spec.get("glow", 10) * k
    dim, gamt = spec.get("dim", 0.5), spec.get("glow_amount", 0.35)
    don = spec.get("draw_on", 1.5)
    variants = spec.get("variants") or [{"out": spec["out"]}]
    encs, layers = [], []
    for v in variants:
        x0, y0, cw, ch = v.get("crop", [0, 0, W, H])
        Wo, Ho = v.get("size", [cw, ch])
        v["_geom"] = (x0, y0, cw, ch, Wo, Ho)
        out = rp(v["out"])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        encs.append(subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                                      "-s", f"{Wo}x{Ho}", "-r", f"{fps:g}", "-i", "-", "-c:v", "libx264",
                                      "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p",
                                      "-movflags", "+faststart", out], stdin=subprocess.PIPE))
        layers.append([(t, *text_layer(t, Wo, Ho)) for t in v.get("texts", [])])
    sheet = [[] for _ in variants]
    corner_rows = []
    n = min(len(fr), len(tr["polys"]))
    stab = None
    if any(v.get("stabilise") for v in variants):
        # per-frame similarity (outline -> reference outline), its parameters smoothed over time so
        # tracking noise can't add jitter of its own
        ref = np.array(tr["polys"][tr["ref_frame"]], np.float32)
        prm = []
        for i in range(n):
            M, _ = cv2.estimateAffinePartial2D(np.array(tr["polys"][i], np.float32), ref)
            prm.append([M[0, 2], M[1, 2], np.arctan2(M[1, 0], M[0, 0]), np.hypot(M[0, 0], M[1, 0])])
        prm = np.array(prm)
        sm = np.empty_like(prm)
        for c in range(4):
            med = np.array([np.median(prm[max(0, i - 3):i + 4, c]) for i in range(n)])
            sm[:, c] = cv2.GaussianBlur(med.reshape(-1, 1).astype(np.float64), (1, 0), 2.5,
                                        borderType=cv2.BORDER_REPLICATE).ravel()
        stab = [np.array([[sc * np.cos(an), -sc * np.sin(an), tx], [sc * np.sin(an), sc * np.cos(an), ty]])
                for tx, ty, an, sc in sm]
    if any(v.get("stabilise") == "perspective" for v in variants):
        stab = perspective_stab(fr, tr, n)
    gr = spec.get("grade", {})
    sat, con = gr.get("saturation", 1.0), gr.get("contrast", 1.0)
    for i in range(n):
        t = i / fps
        frac = 1.0 if don <= 0 else min(1.0, t / don)
        frac = frac * frac * (3 - 2 * frac)  # eased
        if spec.get("sky"):  # replace an overcast sky (Jake, 6 Dec: "add a blue sky")
            if i == 0:
                plate = sky_plate(H, W, spec["sky"])
            m = (sky_mask(fr[i], v_min=spec["sky"].get("v_min", 170)) if not spec["sky"].get("above")
                 else sky_mask_trees(fr[i], spec["sky"]["above"]))  # v_min: lower for a darker (tone-mapped HDR) sky
            if spec["sky"].get("fill_above"):  # also every bright, pale pixel above this row (0-1): patches the
                hsv = cv2.cvtColor(fr[i], cv2.COLOR_BGR2HSV).astype(np.float32)  # flood fill missed (a gap of
                hh = fr[i].shape[0]                                              # pale blue between clouds)
                extra = np.clip((hsv[..., 2] - 150) / 30, 0, 1) * np.clip((80 - hsv[..., 1]) / 20, 0, 1)
                extra *= np.clip((spec["sky"]["fill_above"] * hh - np.arange(hh)[:, None]) / (0.02 * hh), 0, 1)
                m = np.maximum(m, cv2.GaussianBlur(extra.astype(np.float32), (0, 0), 1.5))
            if spec["sky"].get("close"):  # paint over thin things crossing the sky (an overhead wire)
                kk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (spec["sky"]["close"],) * 2)
                pk = spec["sky"]["close"]  # pad so a wire running off the frame edge closes too
                mp = cv2.copyMakeBorder((m * 255).astype(np.uint8), pk, pk, pk, pk, cv2.BORDER_REPLICATE)
                mp = cv2.morphologyEx(mp, cv2.MORPH_CLOSE, kk)[pk:-pk, pk:-pk]
                m = cv2.GaussianBlur(mp.astype(np.float32) / 255, (0, 0), 1.5)
            # "erase": boxes (reference-frame pixels) painted with sky too, e.g. a TV aerial above the roof
            # (Jake, 6 Dec); each box moves with the building (similarity from the reference outline)
            if spec["sky"].get("erase"):
                M, _ = cv2.estimateAffinePartial2D(np.array(tr["polys"][tr["ref_frame"]], np.float32),
                                                   np.array(tr["polys"][min(i, len(tr["polys"]) - 1)], np.float32))
                em = np.zeros(m.shape, np.uint8)
                for x0, y0, x1, y1 in spec["sky"]["erase"]:
                    q = cv2.transform(np.array([[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]], np.float32), M)[0]
                    cv2.fillConvexPoly(em, (q * 4).astype(np.int32), 255, cv2.LINE_AA, shift=2)
                m = np.maximum(m, cv2.GaussianBlur(em.astype(np.float32) / 255, (0, 0), 2.0))
            m = m[..., None]
            fr[i] = np.clip(fr[i].astype(np.float32) * (1 - m) + plate * m, 0, 255).astype(np.uint8)
            skym = m[..., 0]
        else:
            skym = None
        if sat != 1.0 or con != 1.0:  # footage only: the line and text stay pure white
            f = fr[i].astype(np.float32)
            L = (0.114 * f[..., 0] + 0.587 * f[..., 1] + 0.299 * f[..., 2])[..., None]
            f = L + sat * (f - L)
            f = 128 + con * (f - 128)
            fr[i] = np.clip(f, 0, 255).astype(np.uint8)
        if spec.get("outline", True):
            img = draw(fr[i], np.array(tr["polys"][i], np.float32), frac, width, glow, dim, gamt)
            img = keep_sky(img, fr[i], skym, np.array(tr["polys"][i], np.float32), spec)
        else:  # tracking only (e.g. to keep a sky "erase" box on an aerial), no line drawn
            img = fr[i]
        if i in (0, n // 2, n - 1):
            corner_rows.append(corner_strip(img, np.array(tr["polys"][i], np.float32)))
        for j, v in enumerate(variants):
            x0, y0, cw, ch, Wo, Ho = v["_geom"]
            src_img = img
            if v.get("stabilise"):  # hold the building where it is in the reference frame (tripod-steady):
                # the footage is warped onto the reference frame, then the line is drawn at the
                # reference outline, so neither the building nor the line can move; crop inside the
                # frame so the moved edges never show
                M = stab[i]
                if M.shape == (3, 3):
                    src_img = cv2.warpPerspective(fr[i], M, (W, H), flags=cv2.INTER_CUBIC,
                                                  borderMode=cv2.BORDER_REPLICATE)
                else:
                    src_img = cv2.warpAffine(fr[i], M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                base_img = src_img
                src_img = draw(src_img, np.array(tr["polys"][tr["ref_frame"]], np.float32), frac, width, glow,
                               dim, gamt)
                if skym is not None:
                    wm = (cv2.warpPerspective(skym, M, (W, H), flags=cv2.INTER_LINEAR) if M.shape == (3, 3)
                          else cv2.warpAffine(skym, M, (W, H), flags=cv2.INTER_LINEAR))
                    src_img = keep_sky(src_img, base_img, wm, np.array(tr["polys"][tr["ref_frame"]], np.float32), spec)
            o = src_img[y0:y0 + ch, x0:x0 + cw]
            if (Wo, Ho) != (cw, ch):
                o = cv2.resize(o, (Wo, Ho), interpolation=cv2.INTER_AREA)
            if layers[j]:
                o = o.astype(np.float32)
                for tx, a, sh in layers[j]:
                    fade = tx.get("fade", 0.35)
                    al = min(1, max(0, (t - tx["from"]) / fade), max(0, (tx["to"] - t) / fade))
                    if al <= 0:
                        continue
                    al = al * al * (3 - 2 * al)
                    rise = round((1 - al) * 14 * min(Wo, Ho) / 1080) if t < tx["from"] + fade else 0
                    A, S_ = np.roll(a, rise, 0), np.roll(sh, rise, 0)
                    o *= (1 - S_ * al)[..., None]
                    col = np.array(tx.get("colour", [255, 255, 255])[::-1], np.float32)  # RGB in the spec
                    o = o * (1 - (A * al)[..., None]) + col * (A * al)[..., None]
                o = np.clip(o, 0, 255).astype(np.uint8)
            encs[j].stdin.write(np.ascontiguousarray(o).tobytes())
            marks = [min(n - 1, round(don * fps) + 1), n // 2, n - 1] + \
                    [min(n - 1, round(((tx["from"] + tx["to"]) / 2) * fps)) for tx in v.get("texts", [])]
            if i in marks:
                sheet[j].append(cv2.resize(o, (Wo * 600 // Ho, 600)))
    for e in encs:
        e.stdin.close()
        e.wait()
    base = rp(variants[0]["out"])
    cv2.imwrite(os.path.splitext(base)[0] + "_corners.jpg", np.vstack(corner_rows))
    for j, v in enumerate(variants):
        out = rp(v["out"])
        cv2.imwrite(os.path.splitext(out)[0] + "_check.jpg", np.hstack(sheet[j]))
        print(f"rendered {out}  {n / fps:.2f}s  check sheet {os.path.splitext(out)[0]}_check.jpg")
    print(f"corners {os.path.splitext(base)[0]}_corners.jpg")


def grid(video, t, out, crop=None):
    W, H, _ = probe(video)
    f = frames(video, float(t), float(t) + 0.1, W, H)[0].copy()
    x0, y0, x1, y1 = crop or (0, 0, W, H)
    c = f[y0:y1, x0:x1].copy()
    for x in range((x0 // 50 + 1) * 50, x1, 50):
        cv2.line(c, (x - x0, 0), (x - x0, y1 - y0), (0, 0, 255) if x % 100 == 0 else (150, 150, 255), 1)
        if x % 100 == 0:
            cv2.putText(c, str(x), (x - x0 + 2, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2)
    for y in range((y0 // 50 + 1) * 50, y1, 50):
        cv2.line(c, (0, y - y0), (x1 - x0, y - y0), (0, 0, 255) if y % 100 == 0 else (150, 150, 255), 1)
        if y % 100 == 0:
            cv2.putText(c, str(y), (2, y - y0 - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2)
    cv2.imwrite(out, c)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "track":
        track(sys.argv[2])
    elif cmd == "render":
        render(sys.argv[2])
    elif cmd == "grid":
        grid(sys.argv[2], sys.argv[3], sys.argv[4], [int(v) for v in sys.argv[5:9]] if len(sys.argv) > 8 else None)
    else:
        print(__doc__)
