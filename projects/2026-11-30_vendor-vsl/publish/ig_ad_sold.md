# Instagram ad: "What we've sold" (5 Dec 2026)

Two versions. Run the talking-head one first: same copy, same Learn more page. Use the music-only one as a second ad in the same ad set and let Meta show the better performer.

## A. Talking head (Jake on camera), 48 s
- Feed (4:5): exports/2026-11-30_vendor-vsl_ig-ad-talking_4x5_v2.mp4
- Stories and Reels (9:16): exports/2026-11-30_vendor-vsl_ig-ad-talking_9x16_v2.mp4
- Lines from the Vendor VSL (30 Nov): the Fabian House hook and letter line; Commercial Road, Roman Road, Woodford Green and the £82,000 VAT saving; the Deanswift; "Our registered buyers get it first for three weeks...". Each sale cuts to its drone shot or carousel card. Ends on the Learn more card.
- Spoken slip kept, as in the VSL: "an ongoing concern" (caption says "a going concern").
- Rebuild: edl/build_vsl.py ad_sold ad_sold_tall, then calibre_edit render; the 9:16 is ad_sold_tall set 150 px down on 1080x1920.

## B. Music only, 18.6 s

Files
- Feed (4:5, 1080x1350): exports/2026-11-30_vendor-vsl_ig-ad-sold_4x5_v2.mp4
- Stories and Reels (9:16, 1080x1920): exports/2026-11-30_vendor-vsl_ig-ad-sold_9x16_v2.mp4
- 18.6 s, music only (Autofahren), -14.4 LUFS, -1.2 dBTP. Rebuild: edl/build_ig_ad.py

Running order: 339-343 Commercial Road (drone) > Fabian House > 189 Kentish Town Road > 82-84 Seven Sisters Road > 611 Roman Road (drone) > The Deanswift > 110 High Road, Loughton > 372 High Road, Woodford Green > end card ("Everything we've sold, and what's for sale" / Buying? / Selling? / Learn more).

## Ad copy (paste into Ads Manager)

Primary text:

Eight buildings we've sold, from £410,000 to £4,775,000.

Most sold with tenants in place. A derelict pub exchanged within a week. One buyer saved £82,000 in VAT.

Buying? See what's for sale now and register to see new buildings first.
Selling? Watch how we'd sell yours.

Headline: Everything we've sold, and what's for sale

Description: calibreacquire.co.uk

Call to action button: Learn More

Website URL (until the sold page exists): https://www.calibreacquire.co.uk/listings?utm_source=instagram&utm_medium=paid&utm_campaign=sold-ad

## Learn more page (build in the Wix Editor before the ad runs)

Best: a new page, calibreacquire.co.uk/sold, then point the ad's URL at it (same UTM tags). In order:
1. Headline "Everything we've sold" and a grid of the eight sales (the carousel slides in publish/pin3_carousel_v2 work as the tiles) plus the three already on /listings.
2. "For sale now": button to /listings, and the register form or a button to /register ("Apply to join the list").
3. "Selling a building?": the landing-page VSL (exports/2026-11-30_vendor-vsl_page_v7.mp4, cover publish/website/vsl_cover_1920x1080.jpg) and a "Get my free report" button to /valuation-report.

Quicker option: add sections 1 and 3 to the bottom of /listings and keep the URL above.

Not posted. Nothing goes live without Jake's yes.
