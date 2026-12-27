# 631-639 Watford Way, Mill Hill NW7: listing videos (from 15 Dec 2026)

Jake, 15 Dec: "I've just added lots of video clips to drive, put them into the new listing - 631-639 Watford Way. Create the videos for me. Tell me if you want me to record a talking head to add".

## Footage

- 76 iPhone clips from today's shoot: IMG_3486 to IMG_3598 (two different files both named IMG_3597.mov), plus IMG_7158 and IMG_7160. About 4.65 GB in all.
- Uploaded to Drive "00 Inbox – To File" between 19:10 and 20:07. On 15 Dec they were moved into the listing folder: Drive › 631-639 Watford Way, NW7 3JR › "Video clips – 15 Dec 2026" (folder 1qhTRuOr6unjcrxlGmuKktLEM3-WeUvnL).
- The move was done by a one-off Make scenario, 9217330 ("One-off: file Watford Way video clips…"). It ran once and is now deactivated.
- The listing folder is shared "anyone with the link" (and with Lee as writer), so the clips now carry that access too.
- Left in the inbox, not Watford Way:
  - 189 Kentish Town Road PDFs and the Flat A to D folders
  - screen recordings
  - C0411.MP4 (the 30 Nov VSL camera original)
- Getting the clips here: Jake's Drive files are private and the plain download link returned a sign-in page. A download through the listing folder's link sharing was refused by the session's permission check. It needs Jake's go-ahead, or a Drive API token (CLAUDE.md: OAuth playground, drive.readonly, via request_credential for www.googleapis.com).

## Facts (Property (Master) item 3399715376, 15 Dec)

- Parade of five adjoining buildings on Watford Way (A41), Mill Hill NW7 3JR.
- Each building has a shop on the ground floor with flats or maisonettes above: five shops, six one-bed flats and two 3-4 bed maisonettes, over ground, first and second floors.
- About 7,185 sq ft. Freehold, fully let.
- Planning permission for two studio flats at the rear.
- Status: Coming Soon. "Strictly off-market and confidential" (Email Summary).
- Kept off screen and out of Instagram copy:
  - the asking price (£3,000,000)
  - the rent (£208,300 pa)
  - the tenants' names, including the betting shop (no naming other companies)

## Plan (once the footage is in)

1. Instagram reels, 9:16, music only, house property style:
   - Reel A: the parade and the street (outline round all five buildings).
   - Reel B: inside (flats and maisonettes, shops if filmed).
   - Possibly Reel C: the floor-by-floor or building-by-building outline sequence, as on Dufferin Street.
2. YouTube listing video, structured as hook → location and building breakdown → deal status → register CTA, with no self-introduction, calculator CTA or share prompt (CLAUDE.md, listing videos). A talking head from Jake makes this one much stronger (see the hand-back).
3. Off-market rules: never say "off-market" on YouTube or Instagram listing videos; use "available before full public launch". The off-market Instagram post (MILLHILL, 20 Dec) stays discreet: no street.

## Jake's answers (15 Dec)
- In the sale: the corner suit shop through to the betting shop. The pharmacy is not included. Five shops: the suit shop spans more than one unit, plus the barber and the betting shop. The outline runs from the corner to the betting shop's far side.
- Make the reels and hold them; they don't go out until the off-market period ends. The discreet MILLHILL post still goes on 20 Dec.
- Homes: six one-bedroom flats and two four-bedroom flats (monday says "two 3-4 bed maisonettes": Jake's wording wins).
- Fine to show: rear parking, and long-standing tenants (without names).

## Delivered (15 Dec) — held, not for posting until the off-market period ends
- `exports/2026-12-15_watford-way_reel_v2.mp4` (27.0 s): street with a blue sky → suit shop → barber → four-bed flat (living room, kitchen, bedroom) → one-bed flat → rear yard → the front held with "Comment MILLHILL". Built by `edl/build_reel.py`. v1 had a legible number plate on the opening shot; v2 blurs it (`work/front-sky_blur.mp4`) and darkens the close a little more behind the wordmark.
- `exports/2026-12-15_watford-way_outline-reel_v2.mp4` (19.6 s): the whole parade outlined from the corner suit shop to the betting shop's party wall (pharmacy left out), on IMG_3491 with a blue sky kept blue outside the line → suit shop → barber → flat → rear yard → the outline held with "Comment MILLHILL". Built by `edl/build_outline_reel.py`; outline spec `brand/outlines/631-639-watford-way-parade.json` (reusable). v1's closing push cropped the right-hand line; v2 pushes towards the right.
- Plates: `scripts/blur_plates.py` follows each plate by template matching and pixelates it (front shot, IMG_3491); the rear yard's three plates are blurred in `work/rear_blur.mp4`.
- On screen: COMING SOON, Watford Way, Mill Hill; five buildings, freehold; five shops, fully let, long-standing tenants; eight flats above (six one-bed, two four-bed); 7,185 sq ft over three floors; rear parking, planning granted for two studio flats. No door numbers, price, rent, yield, tenant names or "off-market". No text over a shopfront.
- QA: both −14.2 LUFS, −1.4/−1.6 dBTP, music only; frames checked at every shot and the last frame (CTA fully readable to the end); safe zone clear (text between 0.66 and 0.80 of the height).
- Still to do once Jake says they can go public: covers, Instagram captions (`publish/copy.md`), diary slots. YouTube listing video waits on Jake's talking head.

## Jake, 16 Dec: "The lines around the chimney need work"
- Outline retraced round all three stacks (corner chimney, the stack on the second gable, the party-wall stack with its sloped top) from 4-5x zooms; the right edge now runs down the far side of the party-wall stack and the white pier.
- The take pans so the right-hand line left the frame after about 2 s: the opener is now IMG_3491's first 2 s at half speed (4 s), and the closing still is taken at 1.7 s with the line complete. The street close-up (front-sky) carries "ONE FREEHOLD PARADE / Five shops, eight flats above".
- `exports/2026-12-15_watford-way_outline-reel_v3.mp4` (20.2 s): −14.2 LUFS, −1.6 dBTP, chimneys checked close up at 2.0 and 3.9 s, every shot and the last frame checked. Still held.

## Jake, 16 Dec: monday, the talking reel, walking in
- monday (Property (Master) item 3399715376): Summary and Email Summary now say "flats above … six one-bed flats and two four-bed flats" (was "flats or maisonettes … two 3-4 bed maisonettes").
- All clips transcribed (`transcript/clips.json`, edl/transcribe_all.py). Talking: IMG_3597 / IMG_3598, Jake and Lee in the rear yard. The rest is chatter between takes.
- A talking reel v1 was built; it leaned on Jake's own walk-round (IMG_7158, IMG_7160).
- Jake, 16 Dec: those two clips ("me talking and pointing") are an internal video for investors, sent by mistake: "please delete that". Deleted: raw/IMG_7158.MOV and raw/IMG_7160.MOV, their proxies, blurred and blue-sky versions in work/, the talk reel v1 export, their transcripts and the two rear-walk outline specs. Nothing else used them (the main and outline reels never did). Drive copies permanently deleted (not just trashed) at his request, 16 Dec, via a one-off Make scenario (since deleted); git history rewritten so the transcripts are gone from the branch.
- Jake is sending more clips of him and Lee discussing the property; `edl/build_talk_reel.py` keeps the walk-up, outline, shops (IMG_3597), flat walk-in, tenants (IMG_3598), rear and close, ready for the new lines.
- From IMG_3597 / IMG_3598, left out: tenant names, the lease guesses, "Barbershop, I'm not sure. We'll cut that out", the income take (IMG_3597_b, a false start; no figures on Instagram).
- Plate blurring and blue sky as before: IMG_3590 (scripts/blur_plates.py), rear yard long version (IMG_3520, 5.7 s, brand/outlines/631-639-watford-way-rear-sky-long.json).

## Talking reel v2 (16 Dec): Jake and Lee only
- `exports/2026-12-15_watford-way_talk-reel_v2.mp4` (41.2 s), `edl/build_talk_reel.py`.
- Sound: IMG_3597 ("Tell me about the commercial" / "Now the commercial…"; the planning and the loft) and IMG_3598 ("Tenants are good…").
- Picture:
  - Jake and Lee in sync in the rear yard: IMG_3597 segments. Plates blurred along the building's own track (`scripts/blur_by_track.py --soft`, new: a soft feathered blur, as people walk in front of the cars). Blue sky.
  - The outline, walking into the suit shop and a flat, the rear extension, the close.
- Re-transcribed render: every word present, nothing clipped ("Now" checked on the raw). −14.1 LUFS, −1.9 dBTP.
- Asked Jake for an opening line, a flats line over the walk-in, a closing CTA and a street-to-flat walk-in clip (see the hand-back).
- v3 (16 Dec, Jake: "It looks a bit washed out" on the rear yard): the rear-yard shots get a richer grade (REAR: more contrast and colour, highlights pulled down, fall-off under the captions). `exports/2026-12-15_watford-way_talk-reel_v3.mp4`, 41.2 s, −14.1 LUFS, −1.9 dBTP.
- v4 (16 Dec, Jake: "It still looks washed out - we look very pale, did you update the whole video?"): only the rear-yard shots had the new grade in v3. Now every shot: RICH_X outside, RICH_I inside (both in edl/build_talk_reel.py), no LUX grades left in this reel. Blue sky on the two walk-up shots (brand/outlines/631-639-watford-way-{walk-up,corner}-sky.json; no fill_above there, it keyed the shop sign's white letters). The plain rear shot (IMG_3520) keeps its own sky: it was already blue with clouds, and the replacement made it look paler. `exports/2026-12-15_watford-way_talk-reel_v4.mp4`, 41.2 s, −14.1 LUFS, −1.9 dBTP.
- v5 (16 Dec, Jake: "It looks too heavily edited, please adjust the filters"): a natural grade on every shot: close to the camera's colour, contrast 1.03 outside / 1.02 inside, highlights held back a little, light fall-off (0.35) under the captions. `exports/2026-12-15_watford-way_talk-reel_v5.mp4`, 41.2 s, −14.1 LUFS, −1.9 dBTP. Captions checked for legibility on the pale concrete.

## The real cause of "washed out" (16 Dec)
- Jake, after v5: "We all still look white and washed out". The iPhone footage is HDR (HEVC 10-bit, BT.2020, HLG). It was being converted to SDR without tone mapping, which makes it pale and flat whatever the grade. Four rounds of grading had treated the symptom.
- Fixed at the source:
  - `scripts/hdr.py` (check, proxy) tone-maps HLG/PQ to SDR (zscale, hable, npl 203).
  - `listing_edit.py` tone-maps every HDR shot it reads itself.
  - Every working clip was rebuilt from the camera originals by `edl/make_sources.sh` (proxies, plate blurs, blue skies, the outline).
  - The outline specs lost their extra desaturating grade.
  - A tone-mapped sky is darker, so outline.py's sky threshold is now set per spec (`v_min` 150). Without it, dark blotches showed in the parade sky.
- Grades: natural (contrast 1.02–1.03, highlights held back a little) in all three reels: `build_reel.py` overrides the house LUX grades, and the outline and talking reels follow.
- New exports:
  - `exports/2026-12-15_watford-way_reel_v3.mp4` (27.0 s, −14.2 LUFS, −1.4 dBTP)
  - `exports/2026-12-15_watford-way_outline-reel_v4.mp4` (20.2 s, −14.2 LUFS, −1.6 dBTP)
  - `exports/2026-12-15_watford-way_talk-reel_v6.mp4` (41.2 s, −14.1 LUFS, −1.9 dBTP)
- Frames checked across all three: natural skin, blue skies, no blotches, plates blurred. All still held.

## Kim's camera footage (16 Dec) and talking reel v7
- Drive › 631-639 Watford Way › "Camera footage (Kim)": C0617 (walk along the parade, round the corner, 73 s), C0618 (round the corner, 10 s), C0619 (the front, static, 40 s), C0620 / C0623 (walking into the suit shop), C0625 (the rear-yard conversation from a second camera, 102 s). Sony 4K 50 fps, SDR (no tone mapping needed). In raw/kim/. Transcripts: transcript/kim.json (only chatter between takes; C0625's own sound is faint, the phone's IMG_3597 stays the sound).
- C0625 synced to IMG_3597 by sound: C0625 = IMG_3597 + 2.89 s.
- v7 (Jake: "I like it when we go from angle to angle"):
  - The rear-yard conversation cuts between the phone's wide angle, Kim's angle (brand/outlines/631-639-watford-way-rear-talk-kim.json: plates blurred along the track, blue sky) and the extension, every 1.2–3.6 s.
  - Kim's shot of Jake walking into the suit shop (C0623) follows the opening title. No text on it: it's a shopfront.
- `exports/2026-12-15_watford-way_talk-reel_v7.mp4`: 43.5 s, −14.0 LUFS, −1.9 dBTP, 21 shots.
- The car clips for Jake's personal reel (IMG_7148, IMG_7150–7153, IMG_7156 in the Drive inbox) are still private: waiting for Jake to turn link sharing on.

## Property identity mock-ups (27 Dec)
- Jake agreed: Calibre-led branding with a light identity per property (a name lockup, a hero image, its keyword; optional accent colour from the building).
- `edl/make_identity.py` builds a title card, a reel cover and a carousel cover, each in two versions: white, or brick accent (#B05C42 on the hairline and the area label).
- Hero image: the parade outline at dusk (`brand/outlines/631-639-watford-way-parade-dusk.json`, dark_b grade).
- Lockup: COMING SOON / *Watford Way* / hairline / MILL HILL. No door numbers on screen.
- Files in `graphics/identity/`. Waiting for Jake to choose.
- Jake chose the brick version. Template moved to `scripts/property_identity.py`; spec `brand/identities/631-639-watford-way.json`; final files `graphics/identity/{title-card,reel-cover,carousel-cover}.png` (hero frame `graphics/identity/hero.png`).

## Dark look + identity applied (27 Dec, Jake: "Apply the dark look and identity to the Watford Way reels")
- Fresh container: all footage re-downloaded from Drive (folders link-shared then unshared via one-off Make scenarios), every working clip rebuilt by `edl/make_sources.sh` + new `edl/make_sources2.sh` (Kim's angles, dusk heroes, Jake's car clips).
- Brand moments in the dark look:
  - the front at dusk (new `brand/outlines/631-639-watford-way-front-dusk.json`, `looks.py` new `dusk` grade: exposure down, cool shadows, lit shopfronts kept)
  - the outline at dusk (`parade-dusk`, `dark_b`)
  - the car sequence and road in the personal reel (`dark_b`)
  - the talk reel's opening walk-up (`dark_b`; its blue daytime sky stays)
- Property and conversation shots stay natural.
- The identity lockup (brick accent) replaces the opening titles and the closing CTA. It's a transparent overlay from `scripts/property_identity.py` (`lockup_open.png`, `lockup_close.png`), with the Calibre wordmark above it on the Calibre reels. The personal reel has no wordmark.
- Exports:
  - `exports/2026-12-15_watford-way_reel_v4.mp4` (27.0 s)
  - `exports/2026-12-15_watford-way_outline-reel_v5.mp4` (20.2 s)
  - `exports/2026-12-15_watford-way_talk-reel_v8.mp4` (43.5 s)
  - `../2026-12-16_personal-car-reel/exports/2026-12-17_personal-watford-way_reel_v5.mp4` (36.9 s)
  - All −14.0 to −14.2 LUFS, ≤ −1.4 dBTP, no caption overlaps. All held.
- Found: a geq darkening factor that goes below 0 wraps to white (a white strip on the personal reel's last frame); keep factors ≥ 0.
