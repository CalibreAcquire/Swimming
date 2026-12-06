# 479 Hornsey Road: "Sold subject to contract" reel (25 Nov 2026)

First reel in the under-offer format (`brand/formats/under_offer_reel.md`, Jake's idea from a
reference he saved 25 Nov). Status wording: "Sold subject to contract" (Jake, 25 Nov).

Footage: Kim's 28 Aug shoot, from her Drive folders (link sharing switched on with Jake's OK, 25 Nov):
portrait edits p_* (original/portrait), gimbal DJI_* and phone IMG_* (original/Other), photos DSC* (submit-479 Hornsey).
Left out: interior photos with tenants' belongings (bedrooms, living rooms) and phone shots with people at the door.
Used interiors: shop (DSC09756), kitchen (DSC09781), bathroom (DSC09774).

Edit (`edl/build_reel.py` -> `edl/reel.json`, rendered with `scripts/listing_edit.py`): 14 shots cut on the beat of
House 02 (744, 123 bpm, from 15.929 s), 4-beat opening with "SOLD SUBJECT TO CONTRACT / 479 Hornsey Road",
2-beat shots, 4-beat close on the Calibre Acquire wordmark; opening and closing shots slightly darkened under the text.
No voice, no captions, no prices. Outro added.

QA (v1): 15.6 s + outro = 20.2 s, 1080x1920 30 fps, -14.0 LUFS, -2.0 dBTP. Frames checked per shot.
Copy: publish/copy.md (facts from the 479 Hornsey Road check sheet: shop + three 2-bed and one 1-bed flats, fully let).

## Outlined clip with status text (5 Dec 2026)
- `scripts/outline.py render brand/outlines/479-hornsey-road.json`: gimbal shot DJI_124208, 0-5.5 s (ends before a car crosses the shopfront), front elevation outlined, outside darkened. Text (Jake): "SOLD STC" 0.6-2.8 s, then "AGREED OFF MARKET" 3.1-5.35 s, Montserrat SemiBold spaced caps, fade and rise.
- v2 (Jake: colours too vibrant): grade saturation 0.72, contrast 0.94 on the footage (spec "grade"). Jake is working from the 16:9; the 9:16 crop magnifies the handheld shake.
- exports/2026-11-25_hornsey-road_agreed-outline_16x9_v1.mp4 (1920x1080, text right of the building) and _9x16_v1.mp4 (1080x1920 crop on the building, text over the upper brick floors on a soft dark band). Silent: B-roll for an edit or a reel with music.
- "Off market" in a sold announcement: section 8 bars it in listing videos (for sale); this is a completed-deal status, written as Jake asked.
- Reel v3 (Jake: "I need it for a reel"; the 9:16 v1/v2 crop showed the handheld shake): `"stabilise": true` locks the building to the reference frame (similarity from the tracked outline, smoothed), crop 1181x2100 from 4K so the shifted edges never show. Building wander across the shot 50 px -> 2-3 px. Graded as v2. exports/2026-11-25_hornsey-road_agreed-outline_9x16_v3.mp4.
- Reel v8 / 16:9 v4 (Jake: still shakes; text centred, no glow, letters closer): perspective stabilisation matched straight to the reference frame plus a dense sub-pixel match of the facade (frame-to-frame jitter 0.2 px -> 0.01 px), line drawn after stabilising. Text centred on the building, near-black (#111: the centre is the white-painted floor), no shadow, spacing 0.05; reel 46 px, 16:9 28 px.
- Reel v9 / 16:9 v5 (6 Dec, Jake: left line went diagonal; text "OFF-MARKET", no AGREED; slow fades): outline is now four corners whose sides follow the building's lean (left edge leans right towards the top, about 6 px per 100 px, measured on window jambs). Text "SOLD STC" 0.3-2.7 s then "OFF-MARKET" 2.9-5.45 s, 0.8 s fades.
- Cover (6 Dec): thumbnails/2026-11-25_hornsey-road_outline-cover_v1.jpg from edl/make_outline_cover.py: the stabilised outlined frame at 2.8 s (no text), small "OFF-MARKET" label over "SOLD STC" in near-black on the white first floor (card layout: the dish and windows leave only a narrow clear band), white monogram in the sky. Checked in the 3:4 profile-grid crop.
- Reel v10 (6 Dec, Jake: Cormorant Garamond for socials): text in Cormorant Garamond 500, 56 px, centred on the clear band of the white floor (y 0.483, below the dish, above the windows). Cover v2 matches.
