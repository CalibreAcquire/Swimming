#!/usr/bin/env python3
"""Assets for the talking-head 'what we've sold' ad (ad_sold in build_vsl.py): the carousel v2 slides without
their page counter, and the end card as a 3.6 s clip with the slow push-in (from build_ig_ad.py)."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_ig_ad as ig

OUT = os.path.join(ig.PROJ, "graphics", "ig_ad")
os.makedirs(OUT, exist_ok=True)
for n in ("02", "03", "06", "07", "09"):
    ig.clean_slide(os.path.join(ig.SLIDES, f"Pin3_Carousel_{n}.png"), os.path.join(OUT, f"slide_{n}.png"))
png = os.path.join(OUT, "end_card_4x5.png")
ig.end_card(png)
n = round(3.6 * ig.FPS)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(ig.FPS), "-i", png, "-f", "lavfi",
                "-i", "anullsrc=r=48000:cl=stereo", "-vf",
                f"scale={ig.W * 2}:{ig.H * 2}:flags=lanczos,zoompan=z='1+0.035*on/{n}':x='iw/2-(iw/zoom/2)':"
                f"y='ih/2-(ih/zoom/2)':d={n}:s={ig.W}x{ig.H}:fps={ig.FPS},setsar=1",
                "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac",
                "-shortest", os.path.join(OUT, "end_card_4x5.mp4")], check=True)
print("ok", OUT)
