# Knightsbridge four flats: talking head + graphics (27 Dec 2026)

Jake: "I want to do a short talking head about the four flats to sell in Knightsbridge, a once in a lifetime opportunity to acquire four flats under market value in prime central London. We have to keep them discreet so I need you to create some nice eye catching and engaging video imagery of Knightsbridge and Central London for me to talk in between shots and voiceover." Then: "Build the graphics now and send Kim the shot list".

Facts (from Jake, 13 Dec):
- four flats, Prime Central London
- very discreet
- bulk sale only (all four)
- details after proof of funds
- significantly below market value
- price in the region of £5m: NOT on screen (no price on Instagram)

## Graphics (edl/make_graphics.py → graphics/, 9:16, 30 fps, silent)
Drawn from scratch in the outline style: no footage, maps or anyone else's images. The terrace is generic, not the real building (`scripts/line_art.py`).

| Clip | Length | Content |
|---|---|---|
| 01_title | 5.0 s | terrace draws on; lockup AVAILABLE PRIVATELY / *Knightsbridge* / stone hairline / PRIME CENTRAL LONDON |
| 02_four-flats | 4.5 s | four windows light up one by one; FOUR FLATS / *Sold together, as one purchase* |
| 03_location | 4.5 s | abstract street grid (not a real map) drawing to a glowing point; LOCATION / *Prime Central London* |
| 04_below-market-value | 4.5 s | a line dropping below MARKET VALUE; BELOW MARKET VALUE / *For a buyer who can move quickly* |
| 05_proof-of-funds | 4.5 s | keyhole drawn on, light through it; DETAILS ON PROOF OF FUNDS / *Shared privately, with serious buyers* |
| 06_close | 5.0 s | wordmark + lockup + Comment KNIGHTSBRIDGE, held |

- `graphics/preview.mp4` is all six back to back (28 s).
- Identity: `brand/identities/knightsbridge-four-flats.json`, accent cream stucco #D8C9A8, used only in the lockup.
- Never "off-market" on screen.

## B-roll
- Shot list emailed to Kim (madonna3396@gmail.com), 27 Dec.
- Upload folder: Drive › YouTube › "Knightsbridge - B-roll (Kim)" (19l7WrtMnrFTbnlrDs0QuzfptUeN70fY4), shared with Kim as editor.
- What to film: dusk stucco terraces, porticos, railings, a mews, a garden square, Hyde Park, light trails and cabs, a drive-through, details.
- What to avoid: no door numbers, street signs, shop names, faces or plates.

## Open
- Jake's talking head: not filmed yet.
- Edit plan: talking head cut against Kim's B-roll and these cards; dark_b on B-roll; Jake natural.

## Photoreal renders (27 Dec, Jake: "Can you make more realistic renders?")
- `scripts/street3d.py` builds a generic white-stucco terrace street at dusk in Blender (pip `bpy` 5.3, Cycles on the CPU):
  - porticos, rusticated ground floor, balconies, sash windows with rooms behind (some lit), cornice, mansard, chimneys
  - railings, lamps both sides, a wet road, the terrace repeated opposite and across the end
  - not any real building
- Full 3D animation would take about a day on this machine, so: 1260x2240 stills (`edl/render_stills.sh`, 40 samples, about 5 min each; the windows shot as five stills, 0 to 4 rooms lit). `edl/make_renders.py` then adds slow camera moves, a glow on the lights, vignette and grain, and lays the make_graphics cards and lockups on top.
- Output in `graphics/renders/`:
  - 01_title (street, lockup)
  - 02_four-flats (four rooms light up)
  - 03_location
  - 04_below-market-value (railings)
  - 05_proof-of-funds (door)
  - 06_facade (no text)
  - 07_close (lockup + Comment KNIGHTSBRIDGE)
  - Each texted clip also has `_clean` (no text) for cutting under Jake's voice.
  - `preview.mp4` (32.5 s) and `sheet.jpg`
- Fixes on the way:
  - rooms behind neighbouring windows overlapped and boxed each other's lights in: rooms are now 2 m wide and kept within their floor
  - rustication grooves no longer cross the doors
  - the value card moved off the facade: its text sat on lit windows

## Music options (27 Dec, Jake: "Any music?")
- Three versions of the renders preview, music only, in `exports/` (`edl/music_options.py`), all −14.1 LUFS:
  - A: Vastness (184, from 30 s)
  - B: Hazy After Hours (132, from 20 s)
  - C: Sleepy Cat (135, from 50 s)
- Waiting for Jake's pick.

## Full 3D animation (27 Dec, Jake: "A day is fine")
- `edl/render_anim.sh`: every shot animated in 3D at 1080x1920, 30 fps, 20 samples (adaptive, denoised), about 80 s a frame; 990 frames ≈ 22 h.
- Started about 21:30 UTC, 27 Dec. Frames go to `work/anim/<shot>/`, progress to `work/anim/progress.log`.
- Resumable: rerun the script and it skips frames already rendered.
- Shots:
  - street (5 s, a dolly down the pavement)
  - windows (4.5 s, push in while four rooms light up)
  - portico (4.5 s)
  - railings (4.5 s, tracking)
  - facade (4.5 s, tilt up)
  - close (5 s)
  - end (5 s, a rising crane)
- `make_renders.py` uses a shot's animated frames once all are there, otherwise the still with a 2D move (`--stills` forces the stills).

## Full 3D animation done (28 Dec)
- The machine paused overnight while the session was idle (5 frames in 3 h). After that the turn was kept running.
- Jake chose to finish sooner:
  - the last five shots were cut to 3 s, with their cards coming in at 0.5 s
  - those five were split across four extra cloud sessions (`edl/render_shot_remote.sh`; each pushed its frames as a high-quality mp4 to branch anim-<shot>) plus this machine (portico, and railings frames 68-90)
- All seven clips are animated in 3D in `graphics/renders/` (with `_clean` versions).
- Preview with music, all −14.1/−14.2 LUFS: `exports/2026-12-27_knightsbridge-renders_music-A|B|C_v2.mp4` (24.5 s).
- Music: A, Vastness (184, from 30 s), Jake's choice on 28 Dec. Use it for the final edit with his talking head (bed at −27 LUFS under his voice).
- Branches anim-close, anim-end, anim-facade and anim-railings on origin hold only those intermediate mp4s. Jake OK'd deleting them (28 Dec), but the session's git proxy refuses branch deletion (HTTP 403), so he deletes them on GitHub.
