# 15-16 Dufferin Street, EC1: Instagram reel

8 Dec 2026, Jake: "Can you create a video for Dufferin street. Music, no voiceovers, text overlays explains the property".
Footage: Kim's Drive folder "15Dufferin video" (13 Oct): 15Dufferin slow luxury1.mov (portrait, used) and slow luxury2.mov (landscape, same shots), in raw/ (not in git). Her cut has about 2 s shots; cut points from scene detection (threshold 0.15).
Facts: 15-16-Dufferin-Street-Brochure-Mobile.pdf (28 Nov). Property (Master) item 3076631377: For Sale, Live.
Edit: edl/build_reel.py -> edl/reel.json -> scripts/listing_edit.py. Ten shots (two exterior angles with the title, retail floors, office floors, dusk frontage to close), luxury grade, soft fall-off (geq) behind the words, music Pop One (Mixkit 664) music-only, no outro, keyword DUFFERIN.
QA v1: 23.5 s, -22.1 LUFS (music only, as the other property reels), frames checked at every text line; text kept above the bottom 20%.
v2 (8 Dec, Jake: "This is a reel for Instagram"): mastered to -14 LUFS (v1 was at the -22 LUFS background level used for reels waiting on a voiceover), -2.0 dBTP, 1080x1920 30 fps H.264 + AAC 48 kHz. Reel cover v1 (edl/make_cover.py): clean front, FOR SALE / Dufferin Street, EC1, wordmark, inside the 3:4 grid crop.

## v3 (8 Dec): whole-building outline
- Jake added three clips (IMG_7095, 7098, 7099) "for better angles to outline the whole building". All three are close-ups: none shows the whole building. The only full-facade angle is Kim's landscape wide shot (slow_luxury2 17.47-19.59 s), slowed 1.5x into work/front_wide_slow.mp4 (`ffmpeg -ss 17.47 -t 2.12 -i raw/15Dufferin_slow_luxury2.mov -vf "minterpolate=fps=47.952:mi_mode=mci:mc_mode=aobmc:vsbmc=1,setpts=1.5*PTS,fps=30" -an`).
- Outline spec brand/outlines/15-16-dufferin-street-front.json: grey ground floor with both entrances, six window columns above, dormer floor; sides follow the lean. Tracked 96/96 frames, corners within 1.5 px; check sheets read.
- Opens the reel as a full-width panel (crop 1440x1080 at x 200, work/outline_crop.mp4) over a blurred, darkened frame of the street (work/outline_bg.png), title under it.
- IMG_7099 (retail) used under the retail line. IMG_7095 left out (a parked car's number plate fills the frame), IMG_7098 left out (door number "15").
- Dropped Kim's second front shot (the outline now covers it) and the retail glazing shot. 10 shots, 25.5 s.
- QA: -14.0 LUFS, -2.0 dBTP, no caption overlaps; text clear of the bottom 20%.

## v4 / v5 (8 Dec): whole block
- Jake: "You haven't highlighted the whole building, try the angle from the side". v4 (not sent) outlined Kim's side angle from the 16 end (brand/outlines/15-16-dufferin-street-side.json, slow_luxury2 6.50-7.64 s slowed 2.5x).
- Jake: "There's footage which shows the whole block". His Drive folder had eight more clips I had not pulled (IMG_7092-7094, 7096, 7097, 7100-7102); all now in raw/. IMG_7092 and IMG_7093 show the whole block from each end of the street; 7100-7102 are the ground-floor retail.
- v5 opens on IMG_7093 with 15-16 outlined in the block (brand/outlines/15-16-dufferin-street-block.json, stabilised): grey ground floor, three bays each side of the downpipe, six dormers, top through the dormer tops. work/block_7093.mp4 = IMG_7093 scaled to 1080x1920 at 30 fps with two number plates blurred: `[b]crop=180:100:16:1300,hue=s=0,boxblur=18:3` (van) and `[c]crop=64:32:548:1170,hue=s=0,scale=8:4,scale=64:32:flags=bicubic` (Saab), overlaid at the same offsets.
- Title over the darkened street under the outline. 10 shots, 26.3 s. QA: -14.0 LUFS, -2.0 dBTP, no caption overlaps.

## v6 (8 Dec): tighter outline, cooler exteriors
- Jake: "I want the line drawn more accurately around the building. Some scenes after this show the building that appear very orange/yellow".
- Outline v2 (brand/outlines/15-16-dufferin-street-block.json): the top line now sits on every dormer cap (it cut through the dormer windows), it stops at the chimney on the right party wall instead of rising into the sky, the base is lifted to the shopfront step (it ran into the road on the right), and the right side is on the grey frontage's edge. Checked by drawing the tracked polygon on source frames 0, 24, 60 and 119 and on the _corners sheet.
- Kim's sunlit exteriors (front street level; frontage at dusk) now use NEUTRAL_EXT in edl/build_reel.py (saturation 0.6, red and yellow pulled back) instead of LUX_EXT, so they don't jump to orange after the overcast opener.
- QA: -14.0 LUFS, -2.0 dBTP, no caption overlaps. 26.3 s.

## v7 (8 Dec): closing scene
- Jake: "The last scene always needs work". The end had the CTA over Kim's day-to-night shot (busy, changing background), faded out before the last frame, and showed the door number on the entrance glass.
- Now: the day-to-night shot plays clean (work/end_shot.mp4 = Kim's 60.27-63.17 with the door number blurred, box following the camera: `crop=104:60:282:1395+34*t,boxblur=10:3`), then cuts seamlessly to its last frame held (work/end_night.png) with a slow 5% push-in; the lower half darkens over 0.8 s (END_DARK) and the wordmark, FOR DETAILS and Comment DUFFERIN come in and stay fully readable to the last frame. 11 shots, 29.4 s.
- QA: -14.0 LUFS, -2.0 dBTP, no caption overlaps; frames read across the ending.

## v8 (8 Dec): blue sky, cooler second scene
- Jake: "Make the sky blue in first scene. The building is still orange/yellow in the second scene".
- Block outline spec now has "sky" (clear blue plate over the overcast sky; it dims with the rest outside the line once the outline draws on).
- Second scene (Kim's sunlit front) uses SUN_EXT: colour temperature 8200 K, reds and yellows desaturated 70%, saturation 0.55, gamma 0.95. Measured and read side by side with the opener.
- QA: -14.0 LUFS, -2.0 dBTP, no caption overlaps. 29.4 s.

## v9 (8 Dec): blue sky kept, new music
- Jake: "Actually it's fine. Just make the sky blue. I don't like the music. Remember this as a rule for property listings, if the sky isn't already blue". Rule added to brand/learnings.md.
- outline.py: a replaced sky now stays blue outside the line (keep_sky: a 9 px band round the line is left as drawn); "dim": true in the sky spec darkens it as before.
- Music: House 02 (744) from 30 s, mastered: -14.1 LUFS, -1.0 dBTP. Second scene grade (SUN_EXT) unchanged.

## Music options (8 Dec)
- Jake: "Different music" (after House 02). Four previews on the v9 picture in exports/music_options/ (not in git): A Autofahren (770 from 20 s), B Infinity (440 from 18.25 s), C Moon Walk (609 from 10 s), D Serene View (443 from 14 s). Waiting for his pick; the final goes through edl/build_reel.py.
- Jake liked A (Autofahren) but has used it elsewhere. Four unused Mixkit tracks closest to it in sound (MFCC similarity over 60 s, ids found by matching file length to the house listing, since mixkit.co blocks page reads): E 572, F 1, G 910, H 186, each from 20 s. Previews in exports/music_options/. Waiting for his pick; add the chosen one to brand/music/library.json.

## v10 (8 Dec): floor by floor, Serene View
- Jake: "D is fine" (Serene View, 443 from 14 s) and "Let's do more work to explain the building using different outlines of the building", with the floor figures: ground floor under offer on a lease at £100,000 pa; first vacant; second let at £65,000 pa; third vacant; fourth (top) vacant; ERV £65,000 pa per office floor; £360,000 pa in total, a 9% gross yield.
- edl/make_floors.py -> work/floors.mp4 (11.4 s): continues the opener on its held frame (blue sky kept), outlines each floor in turn, ground to fourth (floor lines measured on the reference frame: fascia top, second- and third-floor window sills, parapet), then the whole building with the floor lines and the total. Text per floor (label + line) from FLOOR_COPY in edl/build_reel.py.
- Dropped the retail columns shot to make room. 11 shots, 38.0 s. QA: -14.1 LUFS, -2.0 dBTP, no caption overlaps.
- Occupancy settled by Jake: only the second floor is let (the 28 Nov post said café and second floor). The Instagram caption still holds back rent and yield (listing caption rule); update it if Jake wants the figures there too.

## v11 (8 Dec): change of angle in the floors
- Jake: "We could use the video footage from the other side of the building for a change of scene to keep viewers interested".
- Ground, first and second floors stay on IMG_7093 (held frame, edl/make_floors.py); the third, fourth and the total move to his IMG_7092 from the other end of the street (edl/make_floors_east.py on work/block_7092.mp4: steady first 3 s slowed 2x; plates, the For Sale board with the agent's name and the van's company livery blurred). Outline spec brand/outlines/15-16-dufferin-street-block-east.json (tracked 180/180 frames, corners read); floor lines run to the street's vanishing point (1448, 1001); blue sky kept blue.
- 12 shots, 38.0 s. QA: -14.1 LUFS, -2.0 dBTP, no caption overlaps.
- To do: the same agent's board is in the IMG_7093 opener (darkened, outside the line, right of the building). Blur it there too on the next revision if Jake wants it gone.

## v12 (8 Dec): music H
- Jake: "You went back to the old music". His "D is fine" meant the fourth of the second set (H, Mixkit 186), not Serene View from the first set. v12 = v11 with Mixkit 186 from 20 s (added to brand/music/library.json): -14.1 LUFS, -1.5 dBTP, level even through the reel.
