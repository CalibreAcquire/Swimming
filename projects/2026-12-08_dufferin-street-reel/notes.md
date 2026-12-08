# 15-16 Dufferin Street, EC1: Instagram reel

8 Dec 2026, Jake: "Can you create a video for Dufferin street. Music, no voiceovers, text overlays explains the property".
Footage: Kim's Drive folder "15Dufferin video" (13 Oct): 15Dufferin slow luxury1.mov (portrait, used) and slow luxury2.mov (landscape, same shots), in raw/ (not in git). Her cut has about 2 s shots; cut points from scene detection (threshold 0.15).
Facts: 15-16-Dufferin-Street-Brochure-Mobile.pdf (28 Nov). Property (Master) item 3076631377: For Sale, Live.
Edit: edl/build_reel.py -> edl/reel.json -> scripts/listing_edit.py. Ten shots (two exterior angles with the title, retail floors, office floors, dusk frontage to close), luxury grade, soft fall-off (geq) behind the words, music Pop One (Mixkit 664) music-only, no outro, keyword DUFFERIN.
QA v1: 23.5 s, -22.1 LUFS (music only, as the other property reels), frames checked at every text line; text kept above the bottom 20%.
v2 (8 Dec, Jake: "This is a reel for Instagram"): mastered to -14 LUFS (v1 was at the -22 LUFS background level used for reels waiting on a voiceover), -2.0 dBTP, 1080x1920 30 fps H.264 + AAC 48 kHz. Reel cover v1 (edl/make_cover.py): clean front, FOR SALE / Dufferin Street, EC1, wordmark, inside the 3:4 grid crop.
