#!/usr/bin/env python3
"""Knightsbridge renders preview with music, three options (27 Dec 2026, Jake: "Any music?"). Music-led (no voice
yet): the bed is the master at -14 LUFS, -1.5 dBTP, fade in 0.3 s, fade out over the last 2 s. Tracks from
brand/music (Mixkit free licence), chilled and cinematic per brand/learnings.md (no house on listings)."""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../scripts"))
import voice  # noqa: E402

VIDEO = os.path.join(HERE, "../graphics/renders/preview.mp4")
OUT = os.path.join(HERE, "../exports")
VERSION = int(sys.argv[1]) if len(sys.argv) > 1 else 1  # v2: the fully animated 3D shots (28 Dec)
OPTIONS = [("A", 184, 30.0, "Vastness: slow, spacious, cinematic"),
           ("B", 132, 20.0, "Hazy After Hours: late-night electronica"),
           ("C", 135, 50.0, "Sleepy Cat: chilled downtempo")]


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    d = dur(VIDEO)
    for tag, tid, start, _ in OPTIONS:
        src = voice.music_file(tid)
        lufs = voice.integrated_lufs(src, start, d)
        gain = -14.0 - lufs
        out = os.path.join(OUT, f"2026-12-27_knightsbridge-renders_music-{tag}_v{VERSION}.mp4")
        af = (f"atrim=start={start}:duration={d},asetpts=PTS-STARTPTS,volume={gain:.2f}dB,"
              f"afade=t=in:d=0.3,afade=t=out:st={d - 2.0:.2f}:d=2.0,alimiter=limit=0.84:level=false,"
              "aresample=48000")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO, "-i", src, "-filter_complex", f"[1:a]{af}[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest",
                        out], check=True)
        print(tag, tid, f"{lufs:.1f} -> -14 LUFS", out)
