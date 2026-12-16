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
