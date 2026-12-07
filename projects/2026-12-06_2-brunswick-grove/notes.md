# 2 Brunswick Grove, N11: "Coming soon" reel (6 Dec 2026)

Jake: "Do 1 and 4, Brunswick is coming soon." Footage: Kim's walkthrough from Drive (2Brunswick Grove > 2Brunswick walkthough.mov, 2:41, iPhone 1080x1920 23.976 fps, one take), downloaded to raw/. Facts: Kim's floor plans (same folder). No brochure in Drive yet.

Edit (`edl/build_reel.py` -> `edl/reel.json`, `scripts/listing_edit.py`), the Camberwell property-reel style:
- Front of No. 2 outlined (brand/outlines/2-brunswick-grove-front.json: mid-terrace between the drainpipe and the pier by No. 2A, following the gable and the bay's turret roof; corners checked close up), blue sky, outside darkened by half; title "COMING SOON / Brunswick Grove" in the dark sky above the house (no door number, no glow).
- Nine interior/garden shots on 4-beat cuts of Infinity (bed about -22 LUFS, music only): kitchen island under the roof lights, kitchen to the garden doors, dining area, living room, deck over the garden to the park, two bedrooms, bathroom, shower room. Left out: garden shots with the owners' children's toys, the loft room (cluttered), the hall/stairs.
- Close: the park behind the garden with a blue sky through the bare branches (brand/outlines/2-brunswick-grove-park.json, new outline.py sky "above" key), small faded wordmark, "Register to see it first / calibreacquire.co.uk/register". No outro. Luxury grade (Camberwell LUX_INT / LUX_EXT).
- Cover (edl/make_cover.py): clean, no line, blue sky with the overhead wire removed, house centred, "COMING SOON / Brunswick Grove".
QA v1: 25.6 s, 1080x1920 30 fps, -22.5 LUFS (background level). Every shot checked on a contact sheet; opening and closing frames checked at full size; cover checked in the 3:4 grid crop.
Open: "comment BRUNSWICK" keyword in the caption is new (Jake to confirm or swap).

v2 (6 Dec): title and register line had the caption glow (same commented-out keys as Camberwell); fixed.
v3 (6 Dec, Jake: "this is a single residential house listing, no need for the line"): front without the outline or darkening, blue sky, overhead wire painted out (outline.py sky "close" plus a top strip), shot starts at 1.5 s after the wire leaves the corner. 25.6 s, -22.5 LUFS (music only, background level).
v4 (7 Dec, Jake: "a residential house, not our core offer... the register link isn't suitable here and it's not off market"): closing card now "FOR DETAILS / Comment BRUNSWICK" (no register URL, no early-access line); caption ends "For details or to arrange a viewing, comment BRUNSWICK or send us a message." 25.6 s, -22.5 LUFS (music only, as v3). Closing frame checked. Rule logged in brand/learnings.md.
v5 (7 Dec, Jake: "not keen on the music", then "G is fine" from eight new Mixkit previews in exports/music_previews/): Pop One (Mixkit 664, lounge, 80.75 bpm from 1.533 s), recut to its beat: 3-beat interiors (2.23 s), 4-beat front and park (2.97 s). No lowpass now (no voiceover coming): highpass 60 Hz and gentle compression, music only. 26.0 s, -22.2 LUFS, -9.2 dBFS peak. Same EDL as preview G (checked identical), so the preview render is v5. Opening and closing frames checked.
