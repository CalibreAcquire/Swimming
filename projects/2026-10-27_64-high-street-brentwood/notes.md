# 64 High Street, Brentwood — listing video

Drive: "64 High St, Brentwood" (1BsjNCwgIMIQsITK439y56S0wAlbWTE0Z). Jake's 9 iPhone clips (4K portrait,
29.97/30 fps; three were uploaded twice, kept once), Kim's 20 property clips (portrait, 4K 60 fps and
1080x1920), 21 photos, 3 floor plans. Facts from the brochure (64-High-Street-Brentwood-Brochure.pdf):
freehold, three restaurant units, all let, guide price £700,000 (offers in the region of), passing
rent £57,400 pa, gross yield 8.20%, 442.1 m² / 4,759 sq ft, 64 High Street Grade II listed.

Units vs footage: Spanish = Las Tapas, 64 High Street (Kim "shop3", clips 6, 7, 14-19); Italian = Doci,
first floor 119 South Street (Kim "shop2", 3-5, 11-13); Indian = ground floor 119 South Street, the blue
paint (Kim "shop1", 0-2, 8-10). Numbers are from work/kim_clips.png.

Jake's brief (27 Oct): short clips, slick premium look, no bold or coloured text, plain easy-to-read
font, not too big, middle of the screen. He may add voiceover later.

## Edit (edl/reel.json, built by work/build_reel.py, rendered by scripts/listing_edit.py)
- All footage is vertical, so the master is 9:16 (reels/Shorts). 30 fps.
- Opening: walk-up from three angles (6648 front, 6653 side, 6655 behind) + Las Tapas frontage,
  titles "64 High Street / Brentwood", "Freehold / Three restaurants, all let".
- Q&A: 6633 + 6636 (what it is), 6638 + 6639 (layout), 6645 (condition; 6641 was a false start, cut).
  Kim's footage cut in as Lee names each restaurant. "Lovely" and "Perfect" after Lee's answers cut.
- Close: "Guide price £700,000 / £57,400 a year · 8.20% gross yield", then "Now available for sale /
  calibreacquire.co.uk/register". Outro.
- Captions: phrase by phrase, Montserrat Medium 54 px white, centred, soft dark halo (no box).
  Whisper corrections: "three-hole" = freehold, "60,000 people" = £60,000 p.a. (Lee says "just under
  £60,000 p.a."; the brochure figure £57,400 is on the closing card).
- Music: 770 "Autofahren" (deep house) at −27 LUFS, ducked. Speech clips levelled to each other,
  walk-up ambience low. Colour: none (location footage keeps its own colour).
- No "off-market" wording.

## QA v1
−14.1 LUFS, −1.5 dBTP, music 21 dB under voice. 52.9 s + 4.6 s outro. Black only in the outro.

## Jake's feedback on v1 (27 Oct)
- "Let's just do portrait, don't worry about YouTube for this." No 16:9 version.
- "There wasn't any sound." Checked the export: AAC stereo 48 kHz, sound throughout (−14.1 LUFS; the
  first 5 s are music and street sound only, speech from 0:06; a transcription of the export reads the
  Q&A back correctly; mono fold-down fine). Asked Jake to check the player's mute / the phone's silent switch.

## Final (27 Oct)
Jake approved v1 as the final ("This is fine, give me the final version"). Cover: Las Tapas frontage,
"64 High Street / Brentwood" and "Freehold · three restaurants · all let" in the plain listing style,
soft dark band behind the text. Posting Fri 30 Oct 09:40 UK. Caption leaves out Lee's "fully
repairing and insuring" (not in the brochure; lease terms are "available on request").
Caption changed to a teaser (Jake, 27 Oct): no price, rent or yield; comment BRENTWOOD for the full pack. Diary event and Drive pack updated.
Cover: Jake chose A (golden-hour walk-up, premium layout from edl/make_covers.py), 27 Oct. The first plain cover (_reel-cover_v1.jpg) is not used.

## Reel 2: teaser (28 Oct)
Jake asked for another version. Built a music-led teaser (edl/build_reel2.py, edl/reel2.json): no Q&A,
the golden-hour walk-up, Las Tapas / the Italian / the Indian inside and out, plain centred lines
("A freehold restaurant investment", "Three restaurants", "All let", "Now available for sale",
"Comment BRENTWOOD for the full pack"). 20.6 s + outro. New listing_edit.py option `music_led`
(ambience stays at its set level, no ducking). v1 had the side-on walk past another business's
shopfront under "Now available for sale"; v2 drops that shot. −14.1 LUFS, −1.4 dBTP.
v3 (28 Oct): Jake: the walk past Gail's was aesthetic and intentional. Shot restored with no text on it; 'Now available for sale' moved to the next shot. 22.0 s + outro, −14.0 LUFS.

## Instagram carousel (7 Dec)
Jake: "We need a carousel for 64 high street". 5 slides in the house card style used for 72 Camberwell (edl/make_carousel.py -> publish/carousel/, caption in publish/carousel/captions.md). Kim's 21 photos downloaded to raw/photos/ (Drive, link-shared). Photos calmed slightly (saturation 0.82, contrast 0.96). Facts from the 25 Nov brochure; no price, rent or yield; "High Street, Brentwood" without the door number. Keyword BRENTWOOD (as the October reels).
