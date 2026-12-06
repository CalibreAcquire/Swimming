# 72 Camberwell Church Street: "Coming soon" reel (6 Dec 2026)

Jake: "a 'coming soon' reel for 72 Camberwell Church Street as an early release".
Footage: Kim's 2 Dec shoot from Drive (72 Camberwell Church Street > Video clips (Kim)), 36 iPhone 4K portrait clips, plus the 14 listing photos. Facts: the brochure.

Edit (`edl/build_reel.py` -> `edl/reel.json`, `scripts/listing_edit.py`): format brand/formats/under_offer_reel.md with the status "COMING SOON". Music only, chilled: Serene View (443, 117.5 bpm), cuts every two beats from 4.11 s. 12 shots: frontage (No. 72, red door) with "COMING SOON / 72 Camberwell Church Street" (small Montserrat label, Cormorant Garamond address: Jake's choice for socials), reception, front room, kitchen, lower ground kitchen/dining, hall, stairs and landing, top-floor bedroom, bathroom, front room, garden, frontage with the wordmark and "Register to see it first / calibreacquire.co.uk/register". Text without glow (new `"halo": false`), with a soft dark band under it (new `bands` in listing_edit), 0.8 s fades.
Left out: bedrooms with the tenants' belongings, desks and screens (let as five rooms), the dining table with laptops (3355), street shots with cars passing (3397, 3398).
Listing rules: no "off-market"; "before full public launch" in the caption; no price on screen.

QA v1: 16.33 s + outro = 20.9 s, 1080x1920 30 fps, -14.0 LUFS, -2.0 dBTP. Every shot checked on a contact sheet; opening and closing text checked at full size.

v2 (6 Dec, Jake: "the opening image is far too dark", "outline the building as discussed"): both street shots outlined with `scripts/outline.py` (specs `brand/outlines/72-camberwell-church-street-open.json` and `-close.json`; No. 72 from the party wall between the quoin strips to the outer edge of the entrance pier, pavement to the parapet; corners checked close up at start, middle and end). Outside the building darkened by half (the outline look), the building at its own brightness; the darkening grade and vignette are gone and the text bands are lighter (0.35). No stabilisation on these: the shots are deliberate sideways moves, and locking them stretches the frame edges. outline.py now reads phone clips' rotation. QA: -14.0 LUFS, 16.33 s + outro.

v3 (6 Dec, Jake: "slower will work better"): cuts every four beats (about 2 s, was 2 beats), eight interior shots (dropped the hall, and the second front-room angle). 22.47 s + outro, -14.0 LUFS, -2.0 dBTP. Shots checked on a contact sheet.

v4 (6 Dec, Jake: much smaller logo on the last shot, a bit faded): wordmark 560 -> 240 px wide, 75% opacity, fades in over 0.8 s (listing_edit logos now take "opacity" and "fade"). -14.0 LUFS.

v5 (6 Dec): music Infinity (Mixkit 440, Arulo; added to brand/music/library.json, same free licence) after Jake turned down the library and previewed new tracks (exports/music_previews/). Background bed for the voiceover: softened (lowpass 4.5 kHz, gentle compression), -29 LUFS bed, measured -30.4 LUFS, not mastered up to -14 (new voice.mix_music options "filter" and "master": false). Cuts on Infinity's beat (112.3 bpm): 6-beat opening and close (3.2 s, outlined shots lengthened to match), 4-beat interiors (2.14 s). Address lines placed separately, 0.048 H apart (tighter). 23.5 s + outro. The outro's own sound is at -14, so it will jump up after the quiet bed until the voiceover goes on (the final mix is mastered to -14 with the voice).

v6 (6 Dec, Jake: "more luxurious and less vibrant"): luxury grade on every shot (edl/build_reel.py LUX_INT / LUX_EXT): saturation down to about 0.72, contrast 0.92, shadows lifted, highlights rolled off; interiors also lose the tungsten yellow (cleaner whites, still warm). Tested on stills first (work/grade_test*.jpg).

v7 (6 Dec, Jake): opening outline top is one straight line along the front parapet (like the close); no outro on property videos (learnings, CLAUDE.md, under-offer format updated). 23.5 s.
