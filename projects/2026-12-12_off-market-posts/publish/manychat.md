# ManyChat: comment automations for the off-market posts (12 Dec 2026)

I can't build these: there's no ManyChat connector, and ManyChat's API can't create comment automations. Build them in the ManyChat app (Automation > New Automation), one per keyword, in the order below. WOODGREEN first, because that post is already live. CAMBERWELL already exists; just check it still fires.

## Stories (added 13 Dec)

Every post has a matching Story (publish/stories/) that says "Reply <KEYWORD>". In each automation, add a second trigger: Instagram > "User replies to your Story", "Any Story", message contains the keyword. The same DM then works for comments and Story replies.

## The same setup for every keyword

1. **Trigger:** Instagram > "User comments on your Post or Reel".
   - Post: "Any post or reel". The posts go up over the next few weeks and each keyword is unique, so they can all be set up now.
   - "Comment contains" > the keyword. Add the lower-case version as well (e.g. WOODGREEN, woodgreen).
2. **Public reply** (optional, on): "Sent you a message." ManyChat rotates a few versions if you add them: "Check your DMs." / "Just sent it over."
3. **Message 1:** the opening DM below, with one button, "Send me the details". Instagram only lets the next message through once they tap.
4. **Message 2:** the details, below.
   - Where there's no document to send, Message 2 collects email and phone. Add a "User Input" step for email, then one for phone, and save them to the contact's Email and Phone fields.
5. **Notify you:** add "Notify admin" (or the Live Chat tag "Off-market enquiry") so you see who asked, then reply yourself where a pack needs sending.

No first name in any message, because Instagram often doesn't give us one. No price, rent or yield in the DMs either: that goes in the pack or the reply.

## WOODGREEN: 449 High Road, Wood Green (live now)

**Message 1:**

> Hi, thanks for your interest in the block of six flats in Wood Green, N22. It's off market, so we share the details directly. Tap below and I'll send them over.
>
> [Send me the details]

**Message 2:**

> Here are the full details: https://drive.google.com/file/d/1yrni9VRvM9WvMVAsFd_YL293LTfmEm4a/view
>
> If you'd like to arrange a viewing or talk it through, call us on 0207 183 1060 or reply here.

Check first that the brochure link is shared as "anyone with the link". It's the Oct 26 brochure on Property (Master).

## NW10: 8, 14 and 29 Greenhill Road (confidential, collect details)

**Message 1:**

> Hi, thanks for your interest in the three freehold blocks in NW10. They're off market and confidential, so we share the details directly. Tap below and I'll send them over.
>
> [Send me the details]

**Message 2:**

> What's the best email and phone number to send them to?

Then the email and phone inputs, then:

> Thank you. We'll send the details over shortly.

You send the brochure yourself.

## HOTEL: The Bell, Winslow (confidential, collect details)

**Message 1:**

> Hi, thanks for your interest in the Grade II listed hotel in Buckinghamshire. It's off market and confidential, so we share the details directly. Tap below and I'll send them over.
>
> [Send me the details]

**Message 2:** as NW10 (email, phone, "We'll send the details over shortly"). You send the details pack; all viewings go through Alan Downer.

## MILLHILL: 631-639 Watford Way (no brochure yet, collect details)

**Message 1:**

> Hi, thanks for your interest in the parade of five shops with eight flats in Mill Hill, NW7. It's off market, so we share the details directly. Tap below and I'll send them over.
>
> [Send me the details]

**Message 2:** as NW10. Once the brochure is ready (photos on 15 Dec), swap Message 2 for the link.

## CAMBERWELL: 72 Camberwell Church Street

Already set up. Check it sends calibreacquire.co.uk/72-camberwell-church-street.

## ISLINGTON: Base Apartments (no brochure, collect details)

**Message 1:**

> Hi, thanks for your interest in the freehold ground rent investment in Islington, N1. It's off market, so we share the details directly. Tap below and I'll send them over.
>
> [Send me the details]

**Message 2:** as NW10.

## FARM: Foston Lane Poultry Farm

**Message 1:**

> Hi, thanks for your interest in the poultry farm in East Yorkshire. It's off market, so we share the details directly. Tap below and I'll send them over.
>
> [Send me the details]

**Message 2:**

> Here are the details: calibreacquire.co.uk/foston-lane
>
> Enter your name and email on the page and the brochure comes straight to your inbox. To talk it through, call us on 0207 183 1060 or reply here.

## BAYSWATER: 17 Clanricarde Gardens (confidential, no documents)

**Message 1:**

> Hi, thanks for your interest in the freehold building of six flats in Bayswater, W2. It's off market and confidential, so we share the details directly. Tap below and we'll be in touch.
>
> [Send me the details]

**Message 2:** as NW10. No documents go out (Landstones' request). You call or email with the outline, and full details only once there's real interest.

## BRIXTON: 64 Morrish Road (other agent's instruction, collect details)

**Message 1:**

> Hi, thanks for your interest in the shop with eight flats above in Brixton Hill, SW2. It's off market, so we share the details directly. Tap below and I'll send them over.
>
> [Send me the details]

**Message 2:** as NW10. You send the details yourself (LDN Investments are sole agents).

## FORESTGATE: The Old Spotted Dog (confidential, collect details)

**Message 1:**

> Hi, thanks for your interest in the Grade II listed former pub in Forest Gate, E7. It's off market and confidential, so we share the details directly. Tap below and I'll send them over.
>
> [Send me the details]

**Message 2:** as NW10. You send the confidential details PDF yourself.

## KNIGHTSBRIDGE: four flats, Prime Central London (proof of funds first)

**Message 1:**

> Hi, thanks for your interest in the four flats in Knightsbridge. They're off market and offered very discreetly, as one lot only. Tap below and we'll take it from there.
>
> [Send me the details]

**Message 2:**

> Full details are shared once we've seen proof of funds, as the seller needs a buyer who can proceed quickly. What's the best email and phone number to reach you on?

Then the email and phone inputs, then:

> Thank you. We'll be in touch shortly about proof of funds and next steps.

Nothing is sent automatically. You follow up and send the details once funds are proven.

## Optional: log every enquiry on monday

The existing Make scenario "Instagram SELL comments (ManyChat) → Leads (Master) + alert Jake" shows the pattern: a ManyChat "External Request" step posts to a Make webhook. I can build the same for these keywords (keyword, username, email, phone → Enquiries on monday, plus an alert to you). You'd then add one External Request step to each automation.
