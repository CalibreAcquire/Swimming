#!/usr/bin/env python3
"""HDR iPhone footage to SDR (16 Dec 2026). iPhones record HDR by default: HEVC 10-bit, BT.2020, HLG
(color_transfer arib-std-b67). Converted without tone mapping it comes out pale, flat and washed out, and no grade
fixes that (Watford Way: four rounds of "washed out" / "too heavily edited" before the cause was found). Every
renderer and proxy step must tone-map first: listing_edit.py does it per shot automatically; make proxies with this.

  hdr.py check <video> …                      print each file's transfer (hlg / pq / sdr)
  hdr.py proxy <in> <out> [--ss s] [--t s] [--speed 0.5] [--size 1080x1920] [--fps 30]
                                              tone-mapped SDR proxy (H.264, crf 12) for outline.py, blur_plates.py …
In Python: from hdr import tonemap_filter; vf = tonemap_filter(path) + "…" (empty string for SDR sources)."""
import subprocess, sys

_TAIL = ("format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
         "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
CHAINS = {
    "arib-std-b67": "zscale=tin=arib-std-b67:pin=bt2020:min=bt2020nc:t=linear:npl=203," + _TAIL,  # HLG (iPhone)
    "smpte2084": "zscale=tin=smpte2084:pin=bt2020:min=bt2020nc:t=linear:npl=203," + _TAIL,       # PQ / HDR10
}


def transfer(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=color_transfer", "-of", "csv=p=0", path], capture_output=True, text=True)
    return r.stdout.strip().split(",")[0] if r.returncode == 0 else ""


def tonemap_filter(path, sep=","):
    """The tone-mapping chain for an HDR source (with a trailing separator), or "" for SDR or a still."""
    if path.lower().endswith((".png", ".jpg", ".jpeg")):
        return ""
    c = CHAINS.get(transfer(path))
    return c + sep if c else ""


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("check", "proxy"):
        sys.exit(__doc__)
    if a[0] == "check":
        for p in a[1:]:
            t = transfer(p)
            print(f"{p}: {'hlg' if t == 'arib-std-b67' else 'pq' if t == 'smpte2084' else 'sdr'} ({t or '-'})")
        return
    src, dst = a[1], a[2]
    opt = {k: a[i + 1] for i, k in enumerate(a) if k.startswith("--")}
    w, h = opt.get("--size", "1080x1920").split("x")
    speed = float(opt.get("--speed", 1))
    vf = tonemap_filter(src) + (f"setpts={1 / speed}*PTS," if speed != 1 else "") + f"scale={w}:{h},fps={opt.get('--fps', 30)}"
    cmd = ["ffmpeg", "-v", "error", "-y"]
    if "--ss" in opt:
        cmd += ["-ss", opt["--ss"]]
    if "--t" in opt:
        cmd += ["-t", opt["--t"]]
    cmd += ["-i", src, "-an", "-vf", vf, "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", dst]
    subprocess.run(cmd, check=True)
    print("wrote", dst)


if __name__ == "__main__":
    main()
