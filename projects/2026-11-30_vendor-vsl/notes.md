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
