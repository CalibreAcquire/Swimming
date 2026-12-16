#!/usr/bin/env python3
"""Listing video renderer: many short clips on one timeline, in the premium listing style
(Jake, 27 Oct 2026): hard cuts every 1-3 s, slow push-ins, plain white Montserrat text
centred on screen (no bold, no colour), a music bed, the logo watermark and the outro.

calibre_edit.py is built around one talking-head source; listings mix the Q&A clips,
walk-ups and Kim's property footage, so they use this instead.

Usage: listing_edit.py <edl.json> <out.mp4> [--draft]

EDL keys (times in OUTPUT seconds unless noted; paths relative to the EDL):
  format        "9x16" (1080x1920) or "16x9" (1920x1080)
  fps           output frame rate (default 30)
  shots         [{"file" (video, or a .png/.jpg still), "in": source s, "dur": s, "move": "push"|"pull"|"none",
                  "zoom": start zoom (1.0), "focus": [fx, fy] 0-1 point to zoom into,
                  "grade": this shot's own filter, e.g. darker under a title or logo,
                  "fit": {"bg": image, "width": px, "y": 0-1 centre, "radius": px} shows a landscape
                  shot whole, as a rounded panel on a background image (e.g. a drone shot whose
                  outline is too wide for a 9:16 crop); the push-in happens inside the panel}]
                  played back to back; their total is the video length (before the outro)
  audio         [{"file", "a": source s, "b": source s, "at": output s, "gain": dB}]  speech
                  and ambience laid on the timeline; speech clips are levelled to each other.
                  Leave it empty for a music-only reel
  text          [{"from", "to", "text", "size": px (default 50), "y": 0-1 (default 0.5),
                  "fade": s (default 0.12), "halo": false (no glow or shadow: Jake's style for socials),
                  "shadow": px (with halo false: a thin crisp drop shadow, no blur)}]
                  "\\N" breaks a line; captions and titles both use this
  music         {"track", "start", "bed", "duck"}  as voice.mix_music
  music_led     true for a reel without speech: the audio clips stay at their set gains (ambience)
                and the music isn't ducked; the mix is still mastered to -14 LUFS
  bands         [{"from", "to", "y": 0-1 centre, "height": 0-1, "strength": 0-1, "fade": s}] soft dark
                horizontal bands under the text (no glow on the letters), fading with it
  logos         [{"from", "to", "file" (in brand/logos), "width": px, "y": 0-1 centre, "opacity": 0-1,
                  "fade": s}] logo images
                centred on screen (e.g. the wordmark over the closing shot); the corner
                watermark hides while one is showing
  grade         ffmpeg filter for colour (default none: location footage keeps its own colour)
  outro         true (default): Jake's outro for the format, from brand/outros
  watermark     false: no corner monogram (Jake's personal Instagram, 16 Dec 2026)
"""
import json, os, shutil, subprocess, sys, tempfile

import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice  # noqa: E402
from hdr import tonemap_filter  # noqa: E402  (iPhone HDR/HLG to SDR: without it the footage is pale and washed out)
import calibre_edit as ce  # noqa: E402

SR = 48000
SIZES = {"9x16": (1080, 1920), "16x9": (1920, 1080)}


def run(cmd):
    subprocess.run(cmd, check=True)


def ass_time(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def text_ass(edl, W, H):
    """Plain white Montserrat, centred, soft shadow; a gentle fade in and out."""
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: T,Montserrat Medium,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,0,2,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for t in edl.get("text", []):
        size = t.get("size", 54 if W < H else 50)
        y = t.get("y", 0.5) * H
        fd = round(t.get("fade", 0.12) * 1000)  # Jake, 6 Dec: status text fades in and out slowly (0.8 s)
        pos = rf"\an5\pos({W / 2:.0f},{y:.0f})\fs{size}\fad({fd},{fd})"
        if t.get("halo", True):
            # a soft dark halo under the text (no box), so it reads on white walls and bright sky
            halo = rf"{{{pos}\bord6\3c&H000000&\3a&H88&\1a&HFF&\shad0\blur10}}"
            ev.append(f"Dialogue: 0,{ass_time(t['from'])},{ass_time(t['to'])},T,,0,0,0,,{halo}{t['text']}\n")
        # "halo": false = no glow or shadow at all (Jake, 5 Dec); darken the shot under it instead
        tags = rf"{{{pos}\bord0\shad1\4a&HA0&\blur0.4}}" if t.get("halo", True) else rf"{{{pos}\bord0\shad0\blur0.4}}"
        if not t.get("halo", True) and t.get("shadow"):  # a thin, crisp drop shadow (not a glow): readable on white walls
            tags = rf"{{{pos}\bord0\shad{t['shadow']}\4c&H000000&\4a&H70&\blur0}}"
        ev.append(f"Dialogue: 1,{ass_time(t['from'])},{ass_time(t['to'])},T,,0,0,0,,{tags}{t['text']}\n")
    return head + "".join(ev)


def render_shot(edl, i, s, base, tmp, W, H, fps, draft):
    out = os.path.join(tmp, f"shot{i:03d}.mp4")
    src = os.path.join(base, s["file"])
    dur = s["dur"]
    z0 = s.get("zoom", 1.0)
    move = s.get("move", "push")
    z1 = z0 + (0.05 if move == "push" else -0.05 if move == "pull" else 0)
    if move == "pull":
        z0, z1 = z0 + 0.05, z0
    fx, fy = s.get("focus", [0.5, 0.45])
    grade = s.get("grade") or edl.get("grade") or "null"  # a shot's own grade (e.g. darker under a title)
    # cover the frame at SS x the output size, framed on the focus point (a landscape render too), then
    # zoompan down to the output. Zooming at the output size moved in whole pixels: two frames still, then a
    # jump, which reads as jitter (Jake, 4 Nov). At 3x the steps are a third of a pixel, so the push is smooth.
    SS = 3
    n = max(round(dur * fps) - 1, 1)
    tm = tonemap_filter(src)  # HDR (iPhone HLG) sources are tone-mapped to SDR before anything else
    vf = (f"fps={fps},{tm}{grade},scale={W * SS}:{H * SS}:force_original_aspect_ratio=increase:flags=bicubic,"
          f"crop={W * SS}:{H * SS}:x='(iw-{W * SS})*{fx}':y='(ih-{H * SS})*{fy}',"
          f"zoompan=z='{z0}+({z1}-{z0})*min(on/{n},1)':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}'"
          f":d=1:s={W}x{H}:fps={fps},setsar=1,format=yuv420p")
    if s.get("fit"):
        return render_fit_shot(edl, i, s, base, tmp, W, H, fps, draft, z0, z1, fx, fy, grade)
    # a still (render, photo) loops for the shot's length; the push-in gives it the same movement
    inp = (["-loop", "1", "-framerate", str(fps), "-i", src] if src.lower().endswith((".png", ".jpg", ".jpeg"))
           else ["-ss", f"{s['in']:.3f}", "-i", src])
    run(["ffmpeg", "-v", "error", "-y", *inp, "-t", f"{dur:.3f}", "-an",
         "-vf", vf, "-frames:v", str(round(dur * fps)), "-r", str(fps),
         "-c:v", "libx264", "-preset", "ultrafast" if draft else "medium", "-crf", "14", out])
    return out


def render_fit_shot(edl, i, s, base, tmp, W, H, fps, draft, z0, z1, fx, fy, grade):
    """A landscape shot shown whole: a rounded panel with a soft shadow on a background image."""
    from PIL import Image, ImageDraw, ImageFilter
    f = s["fit"]
    pw = int(f.get("width", W - 80)) // 2 * 2
    src = os.path.join(base, s["file"])
    sw, sh = ce.probe_size(src)
    ph = int(round(pw * sh / sw)) // 2 * 2
    px, py = (W - pw) // 2, int(f.get("y", 0.5) * H - ph / 2)
    r = int(f.get("radius", 26))
    bg = Image.open(os.path.join(base, f["bg"])).convert("RGB").resize((W, H))
    sh_ = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh_).rounded_rectangle([px, py + 14, px + pw, py + ph + 14], r, fill=150)
    sh_ = sh_.filter(ImageFilter.GaussianBlur(26))
    bg = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), bg, sh_)
    bgp = os.path.join(tmp, f"fitbg{i:03d}.png")
    bg.save(bgp)
    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], r, fill=255)
    mp = os.path.join(tmp, f"fitmask{i:03d}.png")
    mask.save(mp)
    out = os.path.join(tmp, f"shot{i:03d}.mp4")
    dur = s["dur"]
    SS = 3
    n = max(round(dur * fps) - 1, 1)
    fc = (f"[1:v]fps={fps},{tonemap_filter(src)}{grade},scale={pw * SS}:{ph * SS}:flags=bicubic,"
          f"zoompan=z='{z0}+({z1}-{z0})*min(on/{n},1)':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}'"
          f":d=1:s={pw}x{ph}:fps={fps},format=rgba[v];[2:v]format=gray[m];[v][m]alphamerge[vm];"
          f"[0:v]fps={fps},format=rgba[b];[b][vm]overlay={px}:{py}:shortest=1,setsar=1,format=yuv420p[o]")
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(fps), "-i", bgp,
         "-ss", f"{s['in']:.3f}", "-i", os.path.join(base, s["file"]), "-loop", "1", "-i", mp,
         "-t", f"{dur:.3f}", "-filter_complex", fc, "-map", "[o]", "-an",
         "-frames:v", str(round(dur * fps)), "-r", str(fps),
         "-c:v", "libx264", "-preset", "ultrafast" if draft else "medium", "-crf", "14", out])
    return out


def render_audio(edl, base, tmp, total):
    """Each clip cleaned (high-pass, light denoise), speech levelled to -20 LUFS, laid on the
    timeline with short fades, then the music bed and the -14 LUFS master (voice.py)."""
    parts = []
    for i, a in enumerate(edl.get("audio", [])):
        raw = os.path.join(tmp, f"a{i:02d}.wav")
        d = a["b"] - a["a"]
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a['a']:.3f}", "-t", f"{d:.3f}",
             "-i", os.path.join(base, a["file"]), "-map", "0:a:0", "-ac", "2", "-ar", str(SR),
             "-af", "highpass=f=90,afftdn=nf=-28", raw])
        if a.get("gain") is None:  # speech: level each clip so Jake and Lee match
            g = -20 - voice.integrated_lufs(raw)
        else:
            g = a["gain"]
        fade = min(0.03, d / 4)
        parts.append((raw, a["at"], g, d, fade))
    if not parts:  # music only (Jake, 5 Nov: no on-location sound on the Dubai reels)
        silent = os.path.join(tmp, "voice.wav")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo",
             "-t", f"{total:.3f}", silent])
        if not edl.get("music"):
            return silent
        mixed = os.path.join(tmp, "mix.wav")
        voice.mix_music(silent, mixed, dict(edl["music"], duck=1))
        return mixed
    ins, fc = [], []
    for k, (raw, at, g, d, fade) in enumerate(parts):
        ins += ["-i", raw]
        fc.append(f"[{k}:a]volume={g:.2f}dB,afade=t=in:d={fade},afade=t=out:st={d - fade:.3f}:d={fade},"
                  f"adelay={int(at * 1000)}|{int(at * 1000)}[p{k}]")
    fc.append("".join(f"[p{k}]" for k in range(len(parts))) +
              f"amix=inputs={len(parts)}:normalize=0:duration=longest,apad,atrim=0:{total:.3f}[m]")
    lay = os.path.join(tmp, "laid.wav")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[m]",
         "-ar", str(SR), lay])
    if edl.get("music_led"):  # no speech: keep the ambience where it was laid, music on top, no ducking
        mixed = os.path.join(tmp, "mix.wav")
        voice.mix_music(lay, mixed, dict(edl["music"], duck=1))
        return mixed
    vo = os.path.join(tmp, "voice.wav")
    voice.loudnorm(lay, vo, "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160:makeup=2")
    if edl.get("music"):
        mixed = os.path.join(tmp, "mix.wav")
        voice.mix_music(vo, mixed, edl["music"])
        return mixed
    return vo


def render(edl_path, out, draft=False):
    edl = json.load(open(edl_path))
    base = os.path.dirname(os.path.abspath(edl_path))
    fmt = edl.get("format", "9x16")
    W, H = SIZES[fmt]
    fps = edl.get("fps", 30)
    shots = edl["shots"]
    total = sum(s["dur"] for s in shots)
    tmp = tempfile.mkdtemp(prefix="listing_")
    try:
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
            files = list(ex.map(lambda x: render_shot(edl, x[0], x[1], base, tmp, W, H, fps, draft),
                                enumerate(shots)))
            audio = ex.submit(render_audio, edl, base, tmp, total).result()
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
        video = os.path.join(tmp, "video.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])
        ass = os.path.join(tmp, "text.ass")
        open(ass, "w").write(text_ass(edl, W, H))
        shutil.copy(ass, os.path.splitext(out)[0] + ".ass")
        wm = 64 if fmt == "9x16" else 72
        m = 56 if fmt == "9x16" else 48
        logos = edl.get("logos", [])
        hide = "+".join(f"between(t,{g['from']:.3f},{g['to']:.3f})" for g in logos) or "0"
        # soft dark bands under text (not a glow round the letters: Jake, 5 Dec): a horizontal band
        # whose darkness falls off smoothly, faded in and out with the text it sits under
        bands = edl.get("bands", [])
        band_ins, bchain, cur = [], "", "0:v"
        for k, b in enumerate(bands):
            bh = round(b.get("height", 0.3) * H)
            yy = np.linspace(-1, 1, bh)
            alpha = (np.exp(-(yy / 0.5) ** 2) * b.get("strength", 0.5) * 255).astype(np.uint8)
            img = np.zeros((bh, W, 4), np.uint8)
            img[..., 3] = alpha[:, None]
            bp = os.path.join(tmp, f"band{k}.png")
            Image.fromarray(img, "RGBA").save(bp)
            band_ins += ["-loop", "1", "-t", f"{total:.3f}", "-i", bp]
            fd = b.get("fade", 0.8)
            idx = 3 + len(edl.get("logos", [])) + k
            bchain += (f"[{idx}:v]format=rgba,fade=t=in:st={b['from']:.3f}:d={fd}:alpha=1,"
                       f"fade=t=out:st={b['to'] - fd:.3f}:d={fd}:alpha=1[bd{k}];"
                       f"[{cur}][bd{k}]overlay=0:{b.get('y', 0.5) * H - bh / 2:.0f}:eof_action=pass[bv{k}];")
            cur = f"bv{k}"
        fc = (bchain + f"[{cur}]subtitles={ass}:fontsdir={ce.FONTS}[s];"
              f"[2:v]scale={wm}:-1,format=rgba,colorchannelmixer=aa=0.6[wm];"
              f"[s][wm]overlay={W - wm - m}:{m}:enable='{'0' if edl.get('watermark') is False else f'eq(0,{hide})'}'[l0];")
        ins = ["-i", video, "-i", audio, "-i", os.path.join(ce.LOGOS, "monogram-white.png")]
        for k, g in enumerate(logos):
            ins += ["-loop", "1", "-t", f"{total:.3f}", "-i", os.path.join(ce.LOGOS, g["file"])]
            y = g.get("y", 0.5) * H
            # "opacity" 0-1 (Jake, 6 Dec: the closing wordmark smaller and a bit faded), fades in and out
            op, fd = g.get("opacity", 1.0), g.get("fade", 0.0)
            fx = (f",fade=t=in:st={g['from']:.3f}:d={fd}:alpha=1,fade=t=out:st={g['to'] - fd:.3f}:d={fd}:alpha=1"
                  if fd else "")
            fc += (f"[{3 + k}:v]scale={g.get('width', 420)}:-1,format=rgba,colorchannelmixer=aa={op}{fx}[lg{k}];"
                   f"[l{k}][lg{k}]overlay=(W-w)/2:{y:.0f}-h/2:enable='between(t,{g['from']:.3f},{g['to']:.3f})'[l{k + 1}];")
        ins += band_ins
        fc += (f"[l{len(logos)}]trim=duration={total:.3f},setpts=PTS-STARTPTS[v];"
               f"[1:a]atrim=duration={total:.3f},asetpts=PTS-STARTPTS[a]")
        if edl.get("outro", True):
            o = 3 + len(logos) + len(bands)
            ins += ["-i", ce.outro_clip(fmt, fps)]
            fc += f";[v][a][{o}:v][{o}:a]concat=n=2:v=1:a=1[vo][ao]"
            maps = ["-map", "[vo]", "-map", "[ao]"]
        else:
            maps = ["-map", "[v]", "-map", "[a]"]
        run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, *maps,
             "-c:v", "libx264", "-preset", "veryfast" if draft else "slow", "-crf", "20" if draft else "17",
             "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(fps),
             "-c:a", "aac", "-b:a", "320k", "-ar", str(SR), "-movflags", "+faststart", out])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"rendered {out}  {total:.1f}s + outro" if edl.get("outro", True) else f"rendered {out}  {total:.1f}s")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    render(a[0], a[1], draft="--draft" in sys.argv)
