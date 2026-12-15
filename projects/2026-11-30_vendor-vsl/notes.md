# Vendor VSL v3.1 (30 Nov 2026)

Type: VSL (landing page / ads). Script: `script/Vendor_VSL_v3.1_Teleprompter_Main.txt` (read) and
`script/Calibre_Acquire_Vendor_VSL_Script_v3.pdf` (cues, cut list, editor notes). Graphics: Jake's pack, Drive
"Vendor VSL v3 – Graphics pack (shoot Sat 28 Nov)", copied to `graphics/pack/` (not in git).
Footage: Drive 00 Inbox – To File › C0411S03.MP4 (1.6 GB, 25:16, 1280x720 25 fps): the camera's **proxy**; the full clip is C0411.MP4 (PRIVATE/M4ROOT/CLIP). v1 is cut from the proxy; the EDLs re-render unchanged from the full clip. Both link-shared on 30 Nov with
Jake's OK; Jake to set them back to Restricted.

## Build
- `edl/takes.md`: every take choice and why.
- `edl/build_vsl.py` writes, per cut, a selects spec, runs `scripts/selects.py` (strings the chosen takes together in
  any order: FAQ 4's "£180.75" line comes from the first read, the rest from the third) and writes the EDL.
- Render: `calibre_edit.py render edl/<cut>.json exports/...` (new in calibre_edit: "graphic" inserts, "overlays",
  "tail", 4x5 format).

## Decisions
- Look (v3): house style, sample H (`lux_light`), Jake's choice on 1 Dec after three rounds of samples (v1/v2 were in
  the warm style; Jake: "it feels like you haven't followed our style"). White-balance grade, slow push-ins, phrase
  captions fading in (Montserrat, Cormorant italic for key words, white), no pops. Every card is Jake's pack
  (white, burgundy, Cormorant), as the script's editor notes ask. Captions and watermark hidden over full-screen cards.
- No outro: the script's end card (Anim_End_Card) closes every 16:9 cut, after the proof roll.
- Music: Autofahren (770) in v3 (v1/v2: Serene View, 443), bed -30 LUFS under speech, lifted under the proof roll.
- B-roll: 339-343 Commercial Road (outlined drone shot from the pinned Instagram post) and 611 Roman Road (drone,
  outlined) as each is named. Woodford Green (TOGC RAW.mp4) is not shared, so its deal card carries that beat.
- Ad cuts H2 and H3: hooks weren't filmed separately, the proof reads 6b/6c are the same words.

## Open
- Spoken slip: "an ongoing concern" (should be "a going concern"). Captions and graphic say "a going concern". Jake: keep it (30 Nov).
- Proxy footage: resolved. Jake uploaded C0411.MP4 (4K original, 27.6 GB, pulled through the Drive API); v3 is cut from it
  (selects downscaled to 2560x1440, CRF 12).
- Not filmed: X1 keyword, IG-1, buyer reel B1-B5.

## v3 exports (1 Dec 2026) and QA
| Cut | File | Length | Loudness | True peak | Black frames |
|---|---|---|---|---|---|
| Page 16:9 | `exports/2026-11-30_vendor-vsl_page_v3.mp4` | 4:24 | -14.0 LUFS | -1.8 dBTP | 0 |
| Follow-up 16:9 | `exports/2026-11-30_vendor-vsl_followup_v3.mp4` | 4:25 | -14.1 | -1.5 | 0 |
| Thank-you 16:9 | `exports/2026-11-30_vendor-vsl_thankyou_v3.mp4` | 4:09 | -14.0 | -1.1 | 0 |
| Ad H1 4:5 | `exports/2026-11-30_vendor-vsl_ad-h1_v3.mp4` | 0:43 | -14.0 | -1.9 | 0 |
| Ad H2 4:5 | `exports/2026-11-30_vendor-vsl_ad-h2_v3.mp4` | 0:39 | -14.0 | -1.9 | 0 |
| Ad H3 4:5 | `exports/2026-11-30_vendor-vsl_ad-h3_v3.mp4` | 0:43 | -14.0 | -1.8 | 0 |

- Music 16-19 dB under the voice on every cut; no caption overlaps (qa.py).
- Contact sheets checked: FAQ cards, 9A "Request your valuation report below" pointer and 9B contact card clear of
  the captions, 4:5 framing keeps Jake centred, proof roll figures match the graphics pack, end card on every cut.
- Content rules: no portal or company names, no fee, no "off-market" (not a listing video).

## Final audit (1-2 Dec 2026), after Jake heard a breath and a clipped sentence in the first 30 s
Found: a heavy breath at 0:10 (take started 0.7 s before the voice), "to win your instruction" losing its
last syllable, "la-ter" clipped, eight more breaths at take starts, caption casing ("home counties", "A fee", "no").
Fixed in the tools (calibre_edit edge snapping, soft words kept, quick "a" kept; selects.py cache safety) and
in build_vsl.py (key words keep the script's casing). New checks: breath_check INHALE/CLIP, speech_check.
v4 and v5 dropped soft words ("I read", "A standard sale"); v6 follow-up used a truncated VAD cache; all superseded.

| Cut | File | Length | Loudness | Peak | Black | Breath/clip | Script match |
|---|---|---|---|---|---|---|---|
| Page | `exports/2026-11-30_vendor-vsl_page_v6.mp4` | 4:31 | -14.0 | -1.7 | 0 | clean | clean (whisper noise only) |
| Follow-up | `exports/2026-11-30_vendor-vsl_followup_v7.mp4` | 4:28 | -14.1 | -1.7 | 0 | clean | clean |
| Thank-you | `exports/2026-11-30_vendor-vsl_thankyou_v7.mp4` | 4:13 | -14.1 | -1.7 | 0 | clean | clean |
| Ad H1 | `exports/2026-11-30_vendor-vsl_ad-h1_v7.mp4` | 0:44 | -14.0 | -1.9 | 0 | clean | clean |
| Ad H2 | `exports/2026-11-30_vendor-vsl_ad-h2_v7.mp4` | 0:40 | -14.0 | -1.7 | 0 | clean | clean |
| Ad H3 | `exports/2026-11-30_vendor-vsl_ad-h3_v8.mp4` | 0:44 | -14.1 | -1.9 | 0 | clean | clean |

Every flagged script difference was re-listened in a short clip: the rest are whisper mishearings over music,
Jake's own paraphrase ("I would always suggest"), or "an ongoing concern" (kept, Jake 30 Nov).

## 4 Dec 2026: 611 Roman Road side by side (16:9 cuts)
Jake: the Roman Road shot "only shows the top of one of the buildings": the drone clip is portrait (1080x1920) and was
cropped to fill 16:9. Now shown beside him: Jake re-centred on the left, the clip full height on the right (608 px),
white hairline between, captions centred under Jake (calibre_edit broll `"side": true`). The 4:5 ad H2 already shows
the whole building and is unchanged. Selects rebuilt from the same specs (maps and transcripts identical) with the
audited analysis caches restored, so every cut point is as audited.

| Cut | File | Length | Loudness | Peak | Black |
|---|---|---|---|---|---|
| Page | `exports/2026-11-30_vendor-vsl_page_v7.mp4` | 4:31 | -14.0 | -1.7 | 0 |
| Follow-up | `exports/2026-11-30_vendor-vsl_followup_v8.mp4` | 4:28 | -14.1 | -1.7 | 0 |
| Thank-you | `exports/2026-11-30_vendor-vsl_thankyou_v8.mp4` | 4:13 | -14.1 | -1.7 | 0 |

Same lengths and segment counts as the audited versions; split-screen frames checked on all three. Superseded:
page_v6, followup_v7, thankyou_v7. Ads unchanged: ad-h1_v7, ad-h2_v7, ad-h3_v8.

## Instagram ad "What we've sold" (5 Dec 2026)
- Built from approved material only: Pin 3 carousel v2 slides (page counter removed), the outlined drone shots of Commercial Road and Roman Road in the carousel template, Autofahren from brand/music. `edl/build_ig_ad.py`.
- 4:5 and 9:16, 18.6 s, 30 fps. Loudness -14.4 LUFS, -1.2 dBTP (dense master: +4.8 dB into a limiter at 0.85).
- QA: frames checked on every shot; figures match the carousel; 9:16 key text inside 269-1248 px (Reels/Stories safe zone); no £30m line, no portals, no emoji.
- Copy and Learn more page plan: publish/ig_ad_sold.md.
- Talking-head version (Jake asked for his voice on it): `ad_sold` / `ad_sold_tall` in build_vsl.py, pieces SH1 (H1), S6 (proof from '339', start moved to 481.85 in the pause: 481.35 sat inside "like"/"339"), SDS (Deanswift, FAQ 2), SRB (registered buyers). 44.6 s + 3.6 s end card. -14.1 LUFS, -1.8 dBTP, music 17 dB under voice, no caption overlaps. Speech check: only figure formats, "ongoing concern" (known slip) and two soft words whisper missed ("for", "it"); levels show both voiced in the render.
- v2 (Jake: the Commercial Road drone looked pixelated): it is 1920x1080, so cropping it to fill 4:5 blew it up 2.2x. Now shown at full width (1080x608, a downscale): above Jake in the talking-head ad (new `"stack": true` B-roll option in calibre_edit, `stack_y` sets Jake's panel), and under the SOLD bar with the address and price below it in the music-only ad. Roman Road is portrait 1080x1920, so its 4:5 crop is not enlarged. All v2: -14.1 / -14.4 LUFS, captions clear.
- 5 Dec, Jake: "the videos look stretched". Cause: calibre_edit's base_window cut a 9:16 window for every non-16:9 format, so every 4:5 render (ad_h1 v6, ad_h2 v6, ad_h3 v7, talking ad v1-v2) was stretched 1.42x wide. Fixed (window now takes the output's own shape); re-rendered as talking v3, ad-h1 v7, ad-h2 v7, ad-h3 v8 (work/run_aspect_fix.sh). 9:16 and 16:9 renders were never affected. The music-only ad was built separately and is correct.

- 15 Dec 2026: work/selects_page.mkv, selects_followup.mkv and selects_thankyou.mkv (10 GB) deleted to free disk for Watford Way; rebuild them with edl/build_vsl.py (selects.py) from raw/ before any re-render.
