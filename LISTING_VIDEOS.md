# Three videos for every new listing (Jake, 27 Dec 2026)

"I want your help making three types of video every time I instruct you on a new property listing."
Make all three for every new listing instruction, on top of anything else asked for. All are 9:16, 1080x1920, 30 fps.
Reference clips: Drive › YouTube › Style References (one subfolder per type). Analyses in `reference/`.

| | Video 1: Casual | Video 2: Narrative | Video 3: Advert |
|---|---|---|---|
| Feel | natural, personal, Jake's day | cinematic story of the building | premium product ad |
| Length | 30–45 s | 30–50 s | 6–15 s |
| Shot length | 0.8–2.6 s | 1–3 s (median ~1.75 s) | 0.4–1 s (hero up to ~1.8 s) |
| Sound | Jake's voiceover + music bed (House 02, 744) | cinematic music; optional short voiceover | one punchy track, cut on the beat |
| Text | one word at a time with his voice (white Cormorant Garamond SemiBold italic, 118 px, tight spacing, soft halo) | none during the montage; name + CTA on the last shot | none until the closing title + CTA |
| Grade | natural on the property; `dark_b` on the hero exterior/outline and Jake's lifestyle shots | `dark_b` throughout (deep blacks, bright practicals, warm highlights, cool shadows), skin natural | `dark_b` beauty shots, clean and high-contrast |
| Where | Jake's personal Instagram (no Calibre watermark, no outro) | Calibre Instagram (+ YouTube Short) | paid Story/Reel ad and organic post |
| Template | `projects/2026-12-16_personal-car-reel/edl/build_vo_reel.py` | `reference/style-02-narrative-analysis.md` | `reference/style-03-advert-analysis.md` |

## Video 1: Casual (the Watford Way personal reel)
- Opens on Jake's day (leaving the house, the car, the drive), then into the property, cut to his voiceover line by line.
- Voiceover script written by me in his tone (factual, first person, about 40 s), approved by him, recorded as one take.
- One clean action per beat; no shots of Jake walking up to or past the camera setting it up; each action shown once;
  angle to angle every 1–2.5 s.
- Ends on the outline or hero shot with the comment keyword held to the last frame.

## Video 2: Narrative (fitness-reel style)
- The building's story in pictures: arrival at golden hour or dusk, street, facade, textures and details, interiors in
  window light, the rear and roofline, back out to the building lit at dusk. Follow the building's history if there is one.
- Alternate wide / mid / close; slow push-ins, low angles, handheld follows, whip-pan or motion-blur cuts every few shots,
  one or two slow-motion moments; repeat one anchor view at the start, middle and end.
- Needs more footage than a walk-through: see the shot list in `reference/style-02-narrative-analysis.md` and send it
  to Jake or the camera operator before the shoot.

## Video 3: Advert (eyewear-ad style)
- Hero view first, 5–8 quick beauty shots, a short cut to black, hero view again with the name and one CTA line.
- One consistent, clean palette; even light; built to be watched twice.

## The look (Jake, 27 Dec 2026)
The dark aesthetic is the brand signature (`reference/look-dark-analysis.md`, `scripts/looks.py` `dark_b`): brand moments,
Video 2 and Video 3. Shots that show the property itself (interiors, condition, the units) stay natural and bright so
buyers can see what they're buying. Ask for footage shot for the look: the hero exterior at dusk with the windows and
street lights on, interiors with lamps on for the mood shots (plus a daylight pass for the information shots), close-ups
of hands and details.

## The property's identity (Jake, 27 Dec 2026: "Go with the brick version")
Calibre stays the brand; each listing gets a light identity used across all three videos, the covers and the carousel:
- a hero image: its outlined building at dusk (`brand/outlines/<slug>-dusk.json`, dark_b);
- a name lockup: status label, the street in Cormorant Garamond italic, a hairline, the area label (never door numbers);
- its comment keyword;
- one accent colour from the building (brick, stone, render), only on the hairline and the area label.
Write `brand/identities/<slug>.json` and run `scripts/property_identity.py` at the start of each listing; the video
title cards and closing shots use the same lockup.

## Same rules for all three
Listing content rules: no "off-market" (use "available before full public launch"), no price, rent or yield on
Instagram, no tenant names, no other companies named on screen or in the caption, plates and door numbers blurred,
blue sky on exteriors (a dramatic dusk sky for Video 2), iPhone footage tone-mapped from HDR first (`scripts/hdr.py`),
no outro on property videos, and everything held until the listing is cleared to go public.
Each gets its own Instagram caption in `publish/`.
