# Jake's personal Instagram reel: getting into the car and driving (16 Dec 2026)

Jake: "I want one for my personal instagram too, use the clips of me getting into the car and driving".

## Footage
- His iPhone clips from the Drive inbox ("00 Inbox – To File"), shared by link by Jake on 16 Dec:
  - IMG_7148: walking out across the garden
  - IMG_7150: to the car, getting in (wide)
  - IMG_7151: at the door, getting in (close)
  - IMG_7152: the car driving up to the camera
  - IMG_7153: from behind, driving away
  - IMG_7156: on the road into the sun
- All 4K portrait, 30 fps, SDR. Proxies made with `scripts/hdr.py proxy`:
  - 7148 from 1.5 s, 7 s
  - 7150 from 15 s, 13 s
  - 7151 from 4 s, 5.5 s
  - 7152 from 14 s, 5.5 s
  - 7153 from 0 s, 22 s
  - 7156 whole
- Jake can switch the six back to Restricted in Drive.

## Edit
- `edl/build_reel.py`, rendered by `scripts/listing_edit.py`. 10 shots, cut every 1.2–2.6 s, angle to angle.
- Order: out of the house, garden, to the car, handle, the door opens, stepping in, in, pulling out up to the camera, away, the road into the sun.
- Music only: House 02 (Mixkit 744) from 30 s. No text.
- No Calibre watermark (new `"watermark": false` in listing_edit.py). No outro.
- Natural grade.
- Plates (the car's own plate, EX76 …):
  - 7152: keyframed blur (`edl/blur_growing_plate.py`), because the plate grows as the car approaches.
  - 7153: `scripts/blur_plates.py --adapt`.
  - Frames checked across both.
- `exports/2026-12-16_personal-car_reel_v1.mp4`: 21.2 s, −14.0 LUFS, −1.2 dBTP.

## v2 (17 Dec)
- Jake: "I walk in front of the camera at the start. The clip of me walking past it should be the only intentional clip. I open the car door too many times, it doesn't flow."
- Removed:
  - the opening shot of his coat passing the lens (7148 0–1.5 s)
  - the walk with the bag (7150 3.3 s, a separate take)
  - the close shot of him walking in front of the camera at the door (7151 2.2–3.0 s)
- Now: walk past across the garden → to the driver's door (wide) → hand to the handle (close) → the door opens and he steps in (wide, the only opening) → getting in (close, door already open) → pulling out → away → the road.
- `exports/2026-12-16_personal-car_reel_v2.mp4`: 16.6 s, −14.1 LUFS, −1.2 dBTP. Every cut checked at its first and last frame.

## v3 (17 Dec)
- Jake: "I still put my hand on the door handle twice". In v2 the wide shot ended as his hand reached the handle, the close showed it again, and the wide picked up with his hand still on it.
- Now his hand goes to the handle once, in the close shot (7151 0.95–1.75 s). The wide shot picks up as the door swings open and he steps in (7150 10.6–12.5 s). The close shot then has him seated as the door swings shut (7151 4.8–5.7 s); the clip where he reaches into the door again (3.5–4.6 s) is out.
- `exports/2026-12-16_personal-car_reel_v3.mp4`: 15.0 s, −14.1 LUFS, −1.2 dBTP.

## Voiceover version (17 Dec)
- Script: publish/voiceover_script.md (Jake liked it; the history and investment lines are his, in the same tone).
- Captions: one word at a time as he speaks (Jake, 17 Dec), not sentences.
- His recording: "Co-op 6.m4a" in the Drive inbox (1Rw3y15FefEGxYaIztiX4mpAqPSMcmpPh), private. Waiting for link sharing.

## Voiceover reel v1 (17 Dec)
- Voice: raw/vo/Co-op 6.m4a (Jake's single take of publish/voiceover_script.md). Link-shared via a one-off Make scenario, downloaded, link sharing switched off again, scenarios deleted (standing permission, now in CLAUDE.md).
- `edl/build_vo_reel.py`: the approved car sequence (walk past, handle, door, seated, pulling out, the road) into Watford Way:
  - outline on "five shops"
  - the betting-shop end on "1977"
  - walk-up and corner on "all the way along to the corner"
  - flat walk-in and suit shop on the flats and tenants
  - rear, Kim's angle and the phone angle on the planning and loft lines
  - Kim's walk-in on "available before its full public launch"
  - the outline held with "MILLHILL" to the last frame
- The close is from his second read (53.5 s; the first trailed off at "the full").
- One word on screen at a time (Montserrat SemiBold 92, y 0.66). Whisper fixes: "Yiannis" → "The owners", "brought" → "bought", "led" → "let", "come at" → "Comment".
- Music House 02 (744) at −27 under the voice. No watermark, no outro.
- QA:
  - "1977" was clipped to "1970" at the first cut; the piece now runs to 22.4 s.
  - The render was re-transcribed: every line is whole. The loft line reads as "and the lot" with the music under it; the raw reads "in the loft" cleanly.
  - −14.1 LUFS, −1.7 dBTP.
- `exports/2026-12-17_personal-watford-way_reel_v1.mp4`: 36.9 s. Held with the Watford Way reels until the property goes public.
- v2 (17 Dec, Jake: "I don't like the font or style"; picked B of four options): one-word captions in white Cormorant Garamond SemiBold italic 160 px with the soft halo; soft dark band behind the words on Kim's shop-window shot. `exports/2026-12-17_personal-watford-way_reel_v2.mp4`, 36.9 s, −14.1 LUFS, −1.7 dBTP.
- Found: commas inside a geq expression in a shot grade (pow(a,b), max(a,b)) silently stop it working in listing_edit; LIGHT_FALL in this reel had no effect. Write geq without commas.
- v3 (17 Dec, Jake: "Smaller writing and text characters closer together"): captions 118 px (was 160), letter spacing -2. `exports/2026-12-17_personal-watford-way_reel_v3.mp4`, 36.9 s.
- v4 (17 Dec, Jake: "I wasn't happy with the voiceover quality"):
  - Re-recorded as "Co-op 10.m4a" (a single clean take of all six lines). "Co-op 7.m4a" was silent (−91 dB, 40 KB); Jake was asked to re-record.
  - Link-shared, downloaded and unshared each time via one-off Make scenarios, all deleted afterwards.
  - Cut in the pauses, same picture layout.
  - The re-transcribed render has every word whole.
  - `exports/2026-12-17_personal-watford-way_reel_v4.mp4`: 36.9 s, −14.1 LUFS, −1.9 dBTP.
