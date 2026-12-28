# Learnings: Jake's corrections and preferences

Read at the start of every job. Newest at the bottom of each section. Where this
file and CLAUDE.md disagree, ask Jake once, then record the answer here.

## Copy (titles, descriptions, captions)
- The "transacted over £Xm" line: Jake says £80m in some videos and £30m in others. Use whatever
  the video says. YouTube only (video, description), never on Instagram. (22 Oct 2026)
- No emojis anywhere: they make copy look AI-written. (22 Oct 2026)
- No long dashes (—) and no neat three-part slogans ("Same X. Different Y. Different Z.").
  Use commas and full stops. (22 Oct 2026)
- Reuse Jake's own phrasing from the video wherever possible. (22 Oct 2026)
- Instagram: @calibreacquire (company), @jake_s_benson (Jake). Website calibreacquire.co.uk.

## Publishing
- Don't cut extra or shorter reels from videos that are already done to fill the schedule; keep
  the reels as made. More reels come from new videos. (23 Oct 2026)
- Dubai/Binghatti: location shoots couldn't be arranged. Dubai content is a talking head on what's
  available and the market from what we know (diary: Wed 4 Nov, Dubai). Every Dubai post uses
  "comment DUBAI". (23 Oct 2026)
- Keep the monday.com "Content & Filming (Master)" board updated for every video (status, dates,
  notes, group). Jake asked for this on 22 Oct 2026; see CLAUDE.md environment notes.
- Jake is happy to upload and post while travelling (Dubai, 29 Oct-8 Nov 2026). Don't hold posts
  back for trips; pick slots around his shoots and calls and give the local time too. (22 Oct 2026)
- Jake can't plan content ahead: for every finished video, put each post (YouTube, reels,
  Story) in his Outlook diary as its own event with the file name, steps and caption to
  paste. He saves the exports himself. (22 Oct 2026)
- Every reel also goes up as a YouTube Short the same day: original export file, the
  full video as Related video, a plain title and short description. Put them in the same
  diary event as the reel. (22 Oct 2026)
- Every reel gets a 1080x1920 cover (`scripts/make_cover.py`): frame of Jake, stacked
  headline in the caption style over his chest, black monogram. Used as the Instagram
  cover and the Shorts thumbnail. (22 Oct 2026)
- Post a calculator (comment SEND) reel when Jake is around to reply, not just before
  he's away. (22 Oct 2026)

## Transcription
- "if it were **let**", not "there"/"rent": whisper mishears it. Check against the script. (22 Oct 2026)
- Whole-file transcription hides false starts ("I'm Jake, found— I'm Jake, the founder…").
  Always run `scripts/find_retakes.py` on the raw and again on the render. (22 Oct 2026)

## Cutting
- Cut audible breaths before the first word of a phrase. Jake spotted a big one at
  0:38 on video 01; the renderer now trims them automatically. (22 Oct 2026)

## B-roll
- Vertical (9:16) clips cropped into 16:9 only work for wide shots (rooms, exteriors); a
  person walking becomes a close-up of their back. Use those shots in the reels. (22 Oct 2026)
- Check B-roll for other companies' names or logos (e.g. a tenant's sign) and burned-in text
  before using it. (22 Oct 2026)
- Footage filmed weeks before posting: check any "this month" / deal-status lines are still
  true before publishing. (22 Oct 2026)

## Audio
- Voice preset `deep` (deeper, fuller): Jake chose it over clean/studio/pitch-shifted.
  No pitch shift. (22 Oct 2026)
- "The sound echoes, can we make it fuller" (Craig video): preset `full` is now the default. Stronger
  dereverb plus late-reverb suppression, more body in the EQ, gentle compression. Heavy compression
  and ffmpeg loudnorm's dynamic mode both lift the room echo back up between words, so the chain
  now ends with plain gain plus a limiter. Measure the echo tail on every new room. (22 Oct 2026)
- Strong echo suppression sounded robotic to Jake. He chose the gentle setting (Option A, about
  2.5 dB less echo). Don't push suppression harder; test any change on a short A/B clip first,
  before rendering whole videos. (22 Oct 2026)
- Music used on video 01: "Autofahren" (YouTube), "House 02" (reels), from brand/music. (22 Oct 2026)

## Graphics
- White cards with yellow text looked cheap: no yellow on cards. Cards = small spaced
  label, fine hairline, Cormorant Garamond italic headline, black/white only. (22 Oct 2026)
- Look Jake wants: luxurious, engaging, authentic, professional. (22 Oct 2026)

## Shooting (advice given to Jake)
- Video 01 was 720p from a camera mic. 4K and the wireless mic make punch-ins, reels and
  audio noticeably better.

## Style
- Jake retracted the style rules in the 22 Oct 2026 CLAUDE.md brief (DM Sans/Jost,
  black/white/grey only, straight cuts, SRT-only YouTube, minimal reel captions, intro
  sting, end card). **Keep the original style in `VIDEO_STYLE.md`**: stacked word-by-word
  captions burned in on YouTube and reels, #FFDE59 key words, Montserrat + Cormorant
  Garamond, zooms, black/white cards, music beds. (22 Oct 2026)
- Past-sale figures Jake says on camera (e.g. £3.65m where the board shows £3.6m) stay as spoken when the gap is small; don't hold the video for them (23 Oct 2026).
- Pauses: Jake notices pauses over about half a second as awkward (reel, 23 Oct 2026). Every EDL uses `silence_db: auto` so pauses are measured against the room's noise floor.
- Repeats: whisper can merge a repeated line into one long word. Check any word over 1.6 s and re-transcribe that span with large-v3 before rendering (23 Oct 2026).
- Hidden repeats: whisper leaves a repeated line out of the transcript ("which is a 10.7%" said twice at 1:49 in the listing). The plan now warns about kept sound with no words. Act on every such warning before rendering (23 Oct 2026).
- Office talking head looked dull. Jake chose grade B (25 Oct 2026): `curves=master='0/0 0.12/0.09 0.45/0.52 0.8/0.86 1/1',eq=saturation=1.12,colorbalance=rm=0.035:gm=0.005:bm=-0.035:rh=0.01:bh=-0.02`. Use it as `grade` on office footage. The old default desaturated and cooled the picture. Show lighting or look changes as a short A/B/C test clip before rendering.
- Listings: put property photos over most of the building description, with push, pull and pan moves, and `broll_shade: 0.45` so captions read on white rooms (25 Oct 2026).
- Never use the line "Everything will remain confidential" (Jake, 26 Oct 2026). If it's in a script, leave it out of the edit, captions, cards and copy; end the valuation CTA on the URL.
- Dividend tax: "up to 2%" is wrong, so a take that says it gets cut rather than kept (Jake approved the cut, 26 Oct 2026).
- Office grade, update (26 Oct 2026): the 25 Oct warm grade looked orange on the Budget video. Jake chose the neutral version: `curves=master='0/0 0.12/0.09 0.45/0.52 0.8/0.86 1/1',eq=saturation=1.04,colorbalance=rm=-0.01:bm=0.015:rh=-0.01:bh=0.01` (same brightness, white wall reads white). Use this as `grade` on office footage from now on, not the warm one above.
- Deep breaths: Jake heard a long pause and deep breath at 6:05 of the Budget video and a few others (26 Oct 2026). Whisper had stretched the first word of each take back over the breath. Run `scripts/breath_check.py` on every EDL before rendering and trim each take to start just before the voice.
- After changing word timings or take starts, diff the new .srt's words against the previous version before sending (v3 of the Budget video lost "On" and "If" when a moved word start passed its end, 26 Oct 2026).
- Colour, 26 Oct 2026: both earlier office grades still looked orange/yellow to Jake. Default is now no adjustment at all; don't set a `grade` in EDLs. Jake is choosing a look from the test clips in `looks/` (see `looks/README.md`); once he picks, that becomes the default. This replaces the two grade entries above. Don't re-render already delivered videos for this.
- Colour, decided 26 Oct 2026: Jake chose look 1, white balance only (`colorchannelmixer=rr=0.973:bb=1.028`, now `DEFAULT_GRADE`). Nothing else: no brightness, contrast or saturation changes. The numbers make the office wall neutral; on location, measure a white or grey surface and set the gains in that EDL's `grade`.
- Outros, 27 Oct 2026: add Jake's outro to the end of every video, the 16:9 one on YouTube/long form and the 9:16 one on reels and Shorts (`brand/outros/`, added automatically by `calibre_edit.py`).
- Listing videos, 27 Oct 2026: slick, premium look. Short clips (1-3 s), plain white Montserrat text centred on screen, not too big, no bold or coloured text (`scripts/listing_edit.py`). Covers in the same plain style. Portrait only when the footage is vertical.
- Listing captions, 27 Oct 2026: a teaser, not the full details. Hold back price, rent and yield; end with "Comment <TOWN> and we'll send you the full pack" (e.g. BRENTWOOD). YouTube Shorts point to the register page instead (no comment-keyword reply there).
- Listing covers, 27 Oct 2026: Jake chose a cinematic frame (golden-hour walk-up) with a premium layout: small spaced label (BRENTWOOD · ESSEX), a fine rule, the address in Cormorant Garamond (not bold), one quiet Montserrat line, soft gradient behind. Template: projects/2026-10-27_64-high-street-brentwood/edl/make_covers.py.
- Walk-up shots past other shops (e.g. Gail's in Brentwood) are intentional and fine (Jake, 28 Oct 2026). Just don't put "for sale" text over another business's shopfront.
- YouTube Short tags, 28 Oct 2026: every Short in a diary reminder gets a "Tags to copy and paste (Show more > Tags)" line after its description: 10-15 tags specific to that Short's topic. On launch day, Short 1 uses the same tags as the YouTube video.
- TikTok, 28 Oct 2026: every portrait video (reels and Shorts) also goes on TikTok. Each reminder gets a TikTok step: upload the same original file (never one saved from Instagram, which is watermarked), the same cover, and the Instagram caption (it works there as written: same comment keyword, same hashtags). Content rules for Instagram apply to TikTok too (no £30 million line, listing wording).
- Outros on videos rendered before 27 Oct (Jake, 28 Oct 2026): append them with `scripts/add_outro.py` (keeps the delivered edit and grade, writes the next version), and update every diary reminder to the new file names. The YouTube .srt doesn't change (the outro has no speech).
- Time-sensitive reels (e.g. "before the Budget") go to TikTok only while they're still true; skip them afterwards.
- Covers, 30 Oct 2026: every reel of the same property or video gets its own cover, so the Instagram grid never shows the same cover twice (Brentwood: cover A on the reel, cover B on the teaser). Never use a cover that shows other businesses' shopfronts.
- Covers, 3 Nov 2026: a different headline isn't enough. Reels from the same video need a visibly different picture on the grid (e.g. the property photos or drone shot instead of the same frame of Jake). `make_cover.py` now takes a still photo as well as a video.
- Dubai campaign, 3 Nov 2026: Binghatti signed off co-branding, so the developer and building names (e.g. Binghatti Ghost) can go on screen and in copy. Every Dubai post ends "comment DUBAI"; Shorts point to the register page. Prices on screen come from the live feed date: put a "check the price first" line in the posting reminder.
- Drive folders, 3 Nov 2026: always page through a folder listing to the end (the ghost visit folder had 25 clips; I used 5 from the first page).
- Dubai/developer content, 3 Nov 2026: residential footage is fine, but put the emphasis and figures on the shops and offices as an investment (towers, unit counts, residents above, shops directly below). Keep commercial figures over renders or communal areas, never over an apartment.
- Dubai footage, 3 Nov 2026: the visit footage can stand for the Binghatti developments in the area generally; on-screen text and copy can be area-wide (e.g. "10 Binghatti developments in Al Jaddaf") rather than tied to the building filmed.
- Jitter, 4 Nov 2026: slow push-ins must be zoomed on an oversampled frame (listing_edit.py now zoompans at 3x). Zooming at the output size moves in whole pixels (two frames still, then a jump), which Jake saw as jitter. Check a push-in with frame-to-frame differences: no frame should be static.
- Walk-out endings, 4 Nov 2026: keep the from-behind shot short (cut as he reaches the doors, about 1.2 s) and the head-on walk to camera about 6 s; it dragged at 2.2 s + 6.8 s.
- Downloads, 4 Nov 2026: Jake could not download a 193 MB YouTube master (139 MB worked). Keep delivered YouTube files under about 130 MB: 2-pass x264 at 3.5 to 4 Mbps for 1080p talking heads (YouTube re-encodes anyway).
- Looking at camera, 4 Nov 2026: in the walk-through footage Jake should never look back at the camera (IMG_6716, the lift lobby, is out). Only the deliberate head-on walk to camera at the end. Check every clip of Jake frame by frame for a turn before using it.
- Sound, 5 Nov 2026: Dubai and other location reels without speech are music only. No on-location sound (room tone, street, footsteps) under the music. build_series2.py has AMBIENCE = False; listing_edit.py lays the music on silence when the EDL's audio list is empty. Music for the Dubai and listing reels: chilled (downtempo, chillout, atmospheric), not house; Jake found the house tracks (744, 770) too much on 5 Nov.
- Script editor notes vs house style, 15 Nov 2026: the YouTube scripts' "Editor notes for Claude Code" table asks for the website look (white graphics, burgundy #993134, DM Sans, white lower thirds, yellow Garamond reels). Jake chose to keep the current house style (VIDEO_STYLE.md: black/white cards, Montserrat word-by-word captions). Take the graphic CONTENT (funnel, bars, timeline, figures) from the script notes, the LOOK from VIDEO_STYLE.md.
- Companies House, 15 Nov 2026: Jake is fine with naming Companies House on screen and in copy (a public register, not a data source in the content-rule sense). Still never name portals or data providers.
- Mic dropouts, 15 Nov 2026: the wireless mic cut out 3:48 into Fabian House (C0396S03) and the rest had no sound; the camera records only the mic, so it meant a re-film. Check every upload's audio level across the whole file straight after download (15 s RMS steps), and tell Jake at once. Ask for the full-size C0xxx.MP4 (PRIVATE/M4ROOT/CLIP) rather than the S03 proxy (SUB) when sound or picture quality matters. At ingest, any file named C0xxxS03.MP4 is the proxy (1280x720, 6 Mbps): say so straight away and ask for the full clip before editing, not afterwards (Vendor VSL, 30 Nov 2026: I called the proxy "recorded at 720p").
- New video style, 17 Nov 2026: Jake saved a reference (screen recording of an Instagram ad) and asked for it on his next video. Written up in `STYLE_WARM.md`, built into `calibre_edit.py` as `"look": "warm"`. Take the look only, never the reference's content. Start with Fabian House (the next edit); the set itself (warm lamps behind, shallow depth of field) gives most of the look, so suggest it for new shoots.
- Diary reminders, 23 Nov 2026: the reminder must open with the actual writing to copy and paste, no links: each block under a plain heading (YOUTUBE TITLE:, YOUTUBE DESCRIPTION:, YOUTUBE TAGS:, PINNED COMMENT:, INSTAGRAM CAPTION:, STORY LINK STICKER TEXT:, SHORT TITLE/DESCRIPTION/TAGS:), blank lines between. Short numbered steps with file names go at the bottom. No Drive URLs, and don't point him to a Doc.
- YouTube A/B tests, 23 Nov 2026: YouTube Studio's A/B Testing takes a title with each thumbnail, so every publish pack and launch reminder gives three title + thumbnail PAIRS (slot 1, 2, 3), each title saying something different from its own thumbnail.
- Reel files, 23 Nov 2026 (Jake): don't save reels, covers or other short videos to Drive. Give them to him in the chat each time he asks for them. Keep the export in the project so it can be sent again (re-render from the EDL if the container was reset).
- Under-offer reels, 25 Nov 2026: Jake wants a short music-only "under offer / sold" reel every time a property is agreed. Format in `brand/formats/under_offer_reel.md`; offer it whenever a deal is agreed.
- Drone footage suppliers, 26 Nov 2026: Mode Photo (Loughton; Skye Don) shot the outlined drone videos of past deals (Feb 2026, Dropbox, since deleted). Mark Steele (Steele London) does property photos and some drone; Kim does listing media; Craig Mitchell Photography works through Lee. Look in Jake's email for Mode Photo first when an older drone clip is needed.
- Style, 30 Nov 2026 (Vendor VSL): Jake said the warm-style cut "feels like you haven't followed our style" and chose the house style: stacked word-by-word captions with yellow key words and figures, wide/tight punch-ins and zoom pops, natural grade. "Our style" = `VIDEO_STYLE.md`. The warm look is only for videos where he asks for it.
- Style, 1 Dec 2026 (Vendor VSL, after three rounds of samples): Jake chose "luxurious" sample H: house framing without pops (wide/tight 1.06 every 8 s, slow push-in at each section), captions white only, each phrase shown whole with a short fade-in, plain words in Montserrat Medium and key words and figures in Cormorant italic, low in frame clear of the mic, Autofahren. EDL style `lux_light` in `projects/2026-11-30_vendor-vsl/edl/build_vsl.py`. When a style is in doubt, send 3 short samples (about 25 s) before rendering a whole video (Jake's request, 30 Nov).
- Breaths and clipped endings, 1 Dec 2026 (Vendor VSL): Jake heard a heavy breath and a sentence cut short in the first 30 s ("to win your instruction" lost its last syllable). Whisper's word times start takes on the breath and end words early, and a quiet breath sits above the pause threshold, so the plan warnings missed both. Now fixed in `calibre_edit.py` (edge snapping); before handing back any cut run `breath_check.py` (INHALE/CLIP), `speech_check.py` on the plan and the render, and proofread key-word casing ("Home Counties", "a fee", not "home counties", "A fee").
- Portrait B-roll, 4 Dec 2026 (Vendor VSL): the 611 Roman Road drone clip is portrait (9:16); filling the 16:9 frame with it showed only the roofline. On 16:9 cuts, portrait footage goes beside Jake (split screen: Jake re-centred on the left, the clip full height on the right, white hairline between): broll `"side": true` in `calibre_edit.py`. Probe every B-roll clip's orientation before placing it, and look at the rendered frame.
- Logo, 4 Dec 2026 (Vendor VSL carousel): Jake: "You haven't used our logo in the carousel." Every slide, card and post carries the Calibre Acquire wordmark from `brand/logos/` (black on white, white on photos), never the name typed out in a font. Check designer packs for this before sending them on.

## Property outlines (5 Dec 2026)
- Residential house listings (not the core offer: Jake, 7 Dec, 2 Brunswick Grove): no register link or "registered buyers see it first / before full public launch" line in the video or caption, nothing that reads as off-market; CTA is "for details or to arrange a viewing, comment <KEYWORD> or send us a message". Keep the core-offer register CTA for investment and commercial buildings.
- Outlines are for investment and commercial buildings. A single residential house listing gets no line (Jake, 6 Dec: 2 Brunswick Grove): clean front, blue sky, no darkening.
- Outline the whole building, front and back (rear roof edge and rear walls), not only the front elevation.
- Line drawn on slowly (1.5 s, 5 Dec).
- Status text on an outline ("SOLD STC" then "AGREED OFF MARKET") is NOT a standing rule: only for properties that are sold STC and agreed off market. Ask Jake each time whether a video gets status text, and which words (5 Dec 2026).
- Outline sides must follow the building's real edges: when the camera looks up, verticals lean (6 Dec: Hornsey Road's left line went straight down while the building leaned). Measure the lean on window jambs and set the corners from it. Even a small lean shows (72 Camberwell, 6 Dec: 0.6 deg read as diagonal): take each side's top and bottom from features on that line (a parapet joint, the gap between quoin columns), never draw a straight vertical by default.
- Socials (reels, covers): status text and cover headlines in Cormorant Garamond (6 Dec); a small spaced label above can stay in Montserrat. YouTube (16:9) unchanged.
- Property footage look (6 Dec, 72 Camberwell): "more luxurious and less vibrant": colour down (saturation ~0.72), softer contrast, lifted shadows, highlights rolled off, tungsten yellow taken out of interiors. Filters in projects/2026-12-06_72-camberwell-coming-soon/edl/build_reel.py (LUX_INT, LUX_EXT); use them on property reels.
- Property reels, 6 Dec: no highlighted text (no dark bands behind words; a thin crisp shadow is fine for legibility); street name on screen and in public copy, but no door number (e.g. "COMING SOON / Camberwell Church Street"; Jake changed this the same day from door number only).
- Property reel covers (6 Dec): straight-on and centred on the building, verticals corrected so the facade stands square ("wonky" otherwise); clean and luxurious: no outline line on the cover, natural light (blue sky if overcast), soft grade, small spaced label + Cormorant headline, small faded wordmark.
- No outro on property videos (listings, coming soon, sold/under offer reels): Jake, 6 Dec. EDL "outro": false.
- Straight top line on building outlines (6 Dec): one line from the top-left corner to the top-right corner, each set on the building's own roofline at that corner (where the parapet steps up, the right corner goes on the higher part), not stepping round roof structures and not levelled through them.
- Closing wordmark on property reels: small (about 240 px wide on 1080) and a little faded (75% opacity), fading in (6 Dec).
- Property reels: slower pace, about 2 s per shot (four beats), not 1 s (6 Dec, 72 Camberwell).
- Status text fades in and out slowly (about 0.8 s each way), 6 Dec.
- On-screen text style (5 Dec): centred on the building, no glow or shadow, letters close together. Over a light wall use near-black (#111); white only where the background is dark.
- Handheld footage for reels: stabilise it (outline.py `"stabilise": "perspective"`); the 9:16 crop magnifies shake.
- Be cautious with the line: every corner exactly on the building's corner, down to the street (5 Dec: the bottom-left corner sat on top of the plinth). Read the _corners.jpg close-ups for every outline before sending.
- Thin line (thinner again, 5 Dec: 5 px at 1080 wide) with little glow, and darken the footage outside the line. `scripts/outline.py` defaults do this.

## Editor process (6 Dec 2026)
- Never put a # comment in the middle of a dict line in an EDL builder (a sed edit did this): everything after the # is dropped silently. v12-v16 of the Camberwell reel and v1 of Brunswick Grove lost "halo": False that way and showed the caption glow Jake had removed. After editing a builder, print the generated text entries and check halo/shadow/size.
- Instagram carousels (Jake, 7 Dec 2026, 72 Camberwell: "luxurious, sophisticated, professional and on brand"): house card style, not the listing-suite yellow: black, white and grey only; small spaced Montserrat SemiBold label, hairline, Cormorant Garamond italic headline, short Montserrat line; photos in full colour with a soft fall-off behind the text only (no blanket darkening); pick the cleanest frames and crop out tenants' clutter; wordmark small on every slide; last slide a black card with the comment keyword. Builder: projects/2026-12-06_72-camberwell-coming-soon/edl/make_carousel.py.
- Editor process (7 Dec 2026): after editing a build script, run it with its errors visible (never `>/dev/null 2>&1`) and check the output changed; a mid-line comment broke two scripts again and the old slides were nearly resent.
- ManyChat DMs (Jake, 7 Dec 2026): no first-name field (we don't know it); open with "Hi, thanks for your interest in ...".
- Property reels (8 Dec, Dufferin Street): sunlit exterior footage must not look orange or yellow. Pull saturation and warmth back on bright brick (Dufferin's NEUTRAL_EXT: saturation 0.6, red/yellow down) and match exteriors to each other across the reel.
- Outlines (8 Dec): the line must sit ON the roof edge: check the tracked polygon against dormer caps and the base at full resolution on several frames, not just the check sheet; never let the base run into the road or the top cross a window.
- Footage from Jake: list the whole Drive folder and pull every new clip before working (8 Dec: eight clips were missed, including the two whole-block angles).
- Closing scenes (8 Dec, Jake: "The last scene always needs work"): give every reel a deliberate ending. A calm, clean shot (or its last frame held with a slow push-in), the area under the CTA darkened smoothly (ease it in, no jump at the cut), wordmark + label + CTA held at least 2.5 s and fully readable to the very last frame (no fade-out), never over a background that changes (time-lapse, cuts, busy glazing). Check the end frames and blur any door number.
- Blue sky on every property listing (Jake, 8 Dec: "Remember this as a rule for property listings, if the sky isn't already blue"): when a listing's footage has an overcast or white sky, replace it with a clear blue one (outline.py spec "sky"; for shots without an outline use "outline": false). With an outline the new sky stays blue outside the line, not darkened (outline.py default since 8 Dec; "dim": true darkens it).
- Music (8 Dec, Dufferin Street): Jake didn't like Pop One (664) on a commercial listing; it stays a residential choice. Commercial/City listings: House 02 (744) from 30 s.
- Floor-by-floor outlines (8 Dec, Dufferin Street): to explain a mixed-use building, hold the outlined frame and light each floor in turn (ground up), with "FLOOR · USE" over status and rent ("Let at £65,000 pa", "Vacant · ERV £65,000 pa", "Under offer at £100,000 pa"), then the whole building with the floor lines and the total ("ONCE FULLY LET / £360,000 pa · 9% gross yield"). Figures on screen only as Jake supplies them. Template: projects/2026-12-08_dufferin-street-reel/edl/make_floors.py.
- Property outlines: trace every chimney on the outline tightly round the whole stack (including a sloped top), working from a 4-5x zoom of the reference frame, not the plain grid. Never run the line through the middle of a stack (Jake, 16 Dec 2026, Watford Way: "the lines around the chimney need work"). Keep the whole outline inside the frame for the full shot: if the camera pans an edge out, use the part of the take where it is in, slowed down if needed.
- Internal clips (16 Dec 2026, Watford Way): a walk-round with Jake talking to camera and pointing was an internal video for investors, sent by mistake, and had to be deleted. When a listing's footage includes Jake narrating a walk-round on his own (not him and Lee discussing it for the camera), check with him before using it in anything public.
- Grading listing footage (16 Dec 2026, Watford Way talking reel, three rounds): the house LUX grades (lower saturation and contrast, lifted blacks) made bright overcast shots look washed out and people pale ("It looks a bit washed out", "we look very pale"); a strong grade (saturation 1.05, contrast 1.1, heavy highlight pull, strong fall-off) was "too heavily edited". What he accepted: close to the camera's own colour, contrast 1.02-1.03, highlights held back a little with curves, a light fall-off (0.35) under the captions (NAT_X / RICH_I in projects/2026-12-15_watford-way/edl/build_talk_reel.py). Apply the grade to the whole video, never to some shots only, and check whether a sky is already blue before replacing it.- iPhone HDR (16 Dec 2026, Watford Way): Jake's and Lee's iPhones record HDR (HEVC 10-bit, BT.2020, HLG). Converted without tone mapping it looks pale, flat and washed out ("We all still look white and washed out"), and no grade fixes it: four rounds of grading went from washed out to "too heavily edited" before the cause was found. Run `scripts/hdr.py check` on every new batch of footage; make every proxy with `hdr.py proxy`; listing_edit.py tone-maps HDR shots itself. Then a natural grade only.
- Angles (16 Dec 2026, Jake: "I like it when we go from angle to angle to keep the viewer engaged"): when a conversation or walk was filmed from more than one camera (Kim's camera and a phone), sync them by sound and cut between the angles every 1.5–3 s, mixing in cutaways of what is being talked about. Never hold one angle for long.
- Jake's own self-filmed clips (17 Dec 2026, personal car reel): cut out every moment where he walks up to, past or in front of the lens setting the camera up; only the planned walk-past stays ("The clip of me walking past it should be the only intentional clip"). Show each action once: when two angles cover the same action (opening a car door), match the action across the cut instead of showing it twice ("I open the car door too many times, it doesn't flow"). Check it frame by frame at 0.1 s around each cut: a hand reaching for the same handle at the end of one shot and again at the start of the next still reads as twice ("I still put my hand on the door handle twice").
- Jake's personal Instagram (17 Dec 2026, approved v3 of the car reel, "Remember all this for future videos"): his own lifestyle reels go out with no Calibre watermark (listing_edit.py `"watermark": false`), no outro, music-led (House 02, 744), natural grade, number plates blurred (his own car too), cuts every 1.2-2.6 s, one clean action per beat. Template: projects/2026-12-16_personal-car-reel/edl/build_reel.py. When the reel features a listing, the listing's rules still apply (held until it goes public, no "off-market", no price/rent/yield, no tenant names).
- Captions on Jake's personal Instagram (17 Dec 2026): one word on screen at a time, following his voice word by word, never a phrase or sentence ("I want just one word shown on screen as the transcript as I talk, not sentences"). Word timings from a large-v3 word-level transcript of his voiceover; each word held until the next starts (short gaps closed, a pause over 0.4 s leaves the screen clear). Style (Jake chose B of four, 17 Dec 2026, after "I don't like the font or style" of Montserrat SemiBold): white Cormorant Garamond SemiBold italic, 118 px at 1080 wide, letters tightened (\\fsp-2; Jake: "Smaller writing and text characters closer together", 160 px was too big), sentence case, centred at y 0.66, with listing_edit's soft dark halo ("halo": true). Over very bright backgrounds (shop windows) add a soft dark band in that shot's grade (geq exp band at the caption row; write it without commas inside geq expressions, which silently break the filter).
- Three videos per listing (27 Dec 2026, Jake: "I want your help making three types of video every time I instruct you on a new property listing"): Video 1 casual (like the Watford Way personal reel), Video 2 cinematic narrative (his fitness-reel reference), Video 3 short advert (his eyewear-ad reference). Playbook: LISTING_VIDEOS.md. When a new listing comes in, plan all three from the start and send the Video 2 shot list before the shoot.
- Dark aesthetic (27 Dec 2026, Jake: "I like the dark aesthetic like this for our videos, it will suit our brand"; reference in Drive › YouTube › Style References › Brand look - Dark aesthetic, analysis reference/look-dark-analysis.md): low-key, deep blacks with bright practical lights, warm highlights and cool shadows, restrained colour, hands and textures, small quiet serif text. Agreed split (27 Dec 2026): the dark look (scripts/looks.py dark_b) is the brand signature for brand moments (hero exteriors at dusk, the outline, openings and closings), all of Video 2 and Video 3, and Jake's lifestyle shots; shots that show the property itself (interiors, condition, the units) stay natural and bright. Finished videos are not re-graded unless he asks. Skin stays natural. Best results need footage shot for it (dusk/evening, lamps on, main lights off).
- Property identity (27 Dec 2026, Jake: "Go with the brick version"): Calibre stays the main brand; each listing gets a hero image (its outline at dusk), a name lockup (status / street in Cormorant italic / hairline / area label, no door numbers), its keyword, and one accent colour from the building on the hairline and area label only. Template: scripts/property_identity.py with brand/identities/<slug>.json. Make it at the start of every new listing.
- Dusk heroes (27 Dec 2026): a replaced dusk sky over a daylight facade looks wrong unless the facade is darkened to match; use looks.py "dusk" on those exteriors (dark_b on outline clips, whose outside is already dimmed). In geq grades keep the brightness factor ≥ 0: below 0 it wraps to white.
- Music, Knightsbridge renders (28 Dec 2026): Jake chose Vastness (184, from 30 s): slow, cinematic chill for prime and discreet listings and 3D/dusk imagery.
