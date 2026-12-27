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
