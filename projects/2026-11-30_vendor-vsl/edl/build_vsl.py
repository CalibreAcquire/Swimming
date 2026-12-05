#!/usr/bin/env python3
"""Vendor VSL v3.1 (filmed 30 Nov 2026, C0411S03): builds the selects files and EDLs for every cut.

    python3 build_vsl.py [cut ...]      cuts: page followup thankyou ad_h1 ad_h2 ad_h3 (default: all)

Takes chosen in takes.md. Every range is in SOURCE seconds; scripts/selects.py strings them
together (some lines come from earlier takes), and the graphics are placed by source time
and mapped onto the selects timeline. Graphics are Jake's pack (graphics/pack, README there).
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "../../.."))
G = "../graphics/pack/VSL_16x9/"
IG = "../graphics/ig_ad/"
BR = "../../2026-11-26_brand-reel-rebuild/raw/"

# ---------------------------------------------------------------- takes (source seconds)
BLOCKS = {
    # hook H1: first sentence from take 3 (take 2 says "sold a Fabian House"), last line from
    # take 2 (take 3 says "received" for "replied"). The cut sits under the hook animation.
    "H1": [(57.75, 65.10, "H1 take 3"), (47.40, 50.85, "H1 take 2, last line")],
    "T2": [(133.10, 149.95, "take 2, third read")],
    "T3": [(173.70, 185.25, "take 3, second read")],
    "T4": [(248.25, 268.80, "take 4, second read")],
    "T5": [(312.80, 320.85, "take 5, first read")],
    "T6": [(479.95, 506.90, "takes 6a-6c, last read")],
    "T7": [(716.80, 750.45, "plan, third read (to registered buyers)"),
           (797.45, 817.35, "plan, last read (open market to Monday)"),
           (823.15, 834.35, "plan, last read (funding to the rest)")],
    "FAQ": [(1186.55, 1190.15, "FAQ intro, third read"),
            (1199.90, 1207.35, "FAQ 1"),
            (1208.25, 1228.30, "FAQ 2"),
            (1229.05, 1248.10, "FAQ 3"),
            (1250.00, 1255.80, "FAQ 4 question and fee"),
            (945.65, 958.60, "FAQ 4 costs, first read (only read with the 75p)"),
            (1273.40, 1278.60, "FAQ 5"),
            (1279.25, 1284.45, "FAQ 6"),
            (1286.10, 1292.50, "FAQ 7"),
            (1294.55, 1296.90, "FAQ 7 end, after the restart"),
            (1297.45, 1303.30, "FAQ 8"),
            (1303.40, 1306.75, "FAQ 9")],
    "9A": [(1317.60, 1334.25, "ending 9A, first read")],
    "9B": [(1484.55, 1500.90, "ending 9B, last read")],
    # ad hooks H2 and H3 were not filmed: the proof takes 6b and 6c say the same lines
    "H2": [(488.40, 495.60, "6b as hook H2")],
    # style samples (30 Nov): the first sentence of take 2 and proof 6a only
    "T2a": [(133.10, 142.80, "take 2, first sentence")],
    "T6a": [(479.95, 488.35, "proof 6a")],
    "H3": [(496.10, 506.90, "6c as hook H3")],
    # Instagram ad "what we've sold" with Jake on camera (5 Dec): the hook, the proof without its lead-in,
    # the Deanswift from FAQ 2 and the registered-buyers line from the plan
    "SH1": [(57.75, 65.10, "H1 take 3"), (47.40, 50.85, "H1 take 2, last line")],
    "S6": [(481.85, 506.90, "proof 6a-6c, last read, from '339'")],
    "SDS": [(1212.75, 1219.75, "FAQ 2, the Deanswift, third read")],
    "SRB": [(743.85, 750.30, "plan, third read: registered buyers")],
}

# ---------------------------------------------------------------- captions (as spoken)
CAPS = {
    "H1": "We sold | Fabian House | on Cannon Street Road | for £4,775,000. | Two shops | and nine flats. | "
          "The owner | hadn't planned to sell | until they replied | to one of our letters.",
    "T2": "If you own | a mixed-use building, | a block of flats | or a commercial property | in London | "
          "or the Home Counties, | and you're thinking | about selling, | now or later on, | this is how | "
          "we'd sell it. | I'll cover | who sees it first, | what it costs, | how quickly it sells | "
          "and the one thing | we don't do | to win your instruction.",
    "T3": "I'm Jake, | the founder | of Calibre Acquire. | We're based in London. | I've worked in property | "
          "for 14 years, | and we sell | mixed-use buildings, | blocks of flats | and commercial property, | "
          "often with the tenants | still in place.",
    "T4": "Most owners | who get in touch | are on the fence. | Often the building's | in their own name | "
          "and taxed heavily, | or it's earning less | since mortgage rates | went up. | They want to know | "
          "what it's worth, | without it sitting | on the open market | for months | while the price | "
          "comes down. | It's a big decision, | and nobody knows | when the prices | will move, | so it helps | "
          "to know where you stand | before you decide | anything.",
    "T5": "Our job | is to put your building | in front of buyers | who are ready to buy, | at a price | "
          "the evidence supports, | with as little | disruption | as possible.",
    "T6": "Here's what | that looks like. | 339 to 343 | Commercial Road. | Three shops | and eight flats. | "
          "Sold for £3,600,000. | 611 Roman Road, | a former bank | in Mile End. | Sold for £1,200,000 | "
          "to a buyer | who found it | on Instagram. | 372 High Road | in Woodford Green, | a freehold opticians. | "
          "Sold for £410,000. | We sold it | as a going concern, | which saved the buyer | £82,000 in VAT.",
    "T7": "Here's how it works. | First, | we value it | on the income, | the condition, | the location | "
          "and what similar buildings | have actually sold for. | If the evidence | doesn't support a number, | "
          "we won't quote it, | even if | another agent does. | That's the one thing | we won't do | "
          "to win an instruction. | Then you instruct us | online | and do a quick | identity check, | "
          "which the law requires. | We arrange the photos, | floorplan, | video and brochure, | all included, | "
          "and you approve them | before anyone | sees them. | Our registered buyers | get it first | "
          "for three weeks. | These are investors | who have already told us | exactly what they want. | "
          "If you'd rather | go straight | to the open market, | we can do that too. | If there's no offer | "
          "by then, | we go wider | with social media adverts, | letters to owners | of similar buildings | "
          "nearby, | the major | property platforms | and a relaunch | to our full database. | "
          "You get an update | every Monday | with viewings, | feedback | and the response | to our letters. | "
          "We check | every buyer's funding | before the offer | reaches you, | and once you | agree a sale, | "
          "we work with | both solicitors | through to completion. | You approve | the brochure | "
          "and decide on the offers. | We do the rest.",
    "FAQ": "A few questions | come up | on almost every call. | Do I need the building | empty to sell it? | "
           "No. | A lot of what we sell | is let, | and plenty of buyers | prefer that, | because the income's | "
           "already there. | How quickly | can it sell? | It depends whether | speed or price | matters more to you. | "
           "The Deanswift, | a derelict pub | on Deancross Street, | was priced | to sell quickly, | "
           "and it exchanged | within a week | at £1,250,000. | This isn't typical, | and it usually means | "
           "accepting less. | A standard sale | takes four to eight weeks | to agree, | and completes | "
           "two to three months later. | What should I | tell my tenants? | We'd always suggest | "
           "being honest with them. | News of a sale | travels, | and it's better | they hear it from you. | "
           "You can always be frank | that whoever buys | the building | will most likely | want to keep them, | "
           "because a building | with good tenants | already in place | is what most buyers | are looking for. | "
           "We arrange | every viewing | around them. | What does it cost? | Our fee is paid | "
           "when the sale completes, | out of the proceeds | through your solicitor. | The only upfront costs | "
           "are the identity checks | and an EPC | if you need one, | and £180.75 | including VAT | "
           "for a For Sale board | if you'd like one. | If it doesn't sell, | you don't pay us a fee. | "
           "Am I tied in? | You can ask us | to stop marketing | at any time. | There's no | withdrawal fee. | "
           "Do you buy | buildings yourselves? | No, | we act for you, | the owner, | and our job | "
           "is to find you | the right buyer. | It's already | with another agent. | Can you help? | "
           "Just let us know | before you sign anything, | as you may well | still be tied to them, | "
           "and we'll work out | the best way | forward together. | What if I only want | to know what it's worth? | "
           "That's fine. | A lot of owners | start there, | and it doesn't | commit you | to anything. | "
           "Which areas | do you cover? | London | and the Home Counties.",
    "9A": "If you'd like to know | what your building | is worth, | fill in the form | on this page, | "
          "and our team | will send you | a personalised report | within 48 hours. | There's no obligation, | "
          "and if you're not | ready to sell yet, | that's completely fine. | I read every one | myself, | "
          "and if you'd like | to talk it through, | now or later, | I'm happy to help.",
    "9B": "Hopefully the report | has given you | a clear idea | of what your building | could be worth. | "
          "If you'd like | a more accurate figure, | I'm happy | to come and see it, | because the condition, | "
          "the leases | and the tenants | all affect the price. | There's no obligation. | "
          "Just reply | to this message | whenever you're ready, | and we'll find a time | that suits you.",
    "T2a": "If you own | a mixed-use building, | a block of flats | or a commercial property | in London | "
           "or the Home Counties, | and you're thinking | about selling, | now or later on, | this is how | "
           "we'd sell it.",
    "T6a": "Here's what | that looks like. | 339 to 343 | Commercial Road. | Three shops | and eight flats. | "
           "Sold for £3,600,000.",
    "H2": "611 Roman Road, | a former bank | in Mile End. | Sold for £1,200,000 | to a buyer | who found it | "
          "on Instagram.",
    "H3": "372 High Road | in Woodford Green, | a freehold opticians. | Sold for £410,000. | We sold it | "
          "as a going concern, | which saved the buyer | £82,000 in VAT.",
}
CAPS["SH1"] = CAPS["H1"]
CAPS["S6"] = CAPS["T6"].replace("Here's what | that looks like. | ", "")
CAPS["SDS"] = ("The Deanswift, | a derelict pub | on Deancross Street, | was priced | to sell quickly, | "
               "and it exchanged | within a week | at £1,250,000.")
CAPS["SRB"] = ("Our registered buyers | get it first | for three weeks. | These are investors | "
               "who have already told us | exactly what they want.")

# ---------------------------------------------------------------- graphics (source seconds)
# full-screen: (from, to, file)  -- "to" is where the talking head comes back
# FAQ cards run at least ~1.6 s on screen (the question text takes 0.8 s to appear), into the answer if needed
GFX = {
    "H1": [(47.55, 135.6, G + "Anim_Hook_One_Letter_One_Sale.mp4")],  # 6.5 s: runs on into take 2's first words
    "T6": [(484.55, 488.45, G + "Anim_Deal_02_339-343_Commercial_Road.mp4"),
           (492.25, 496.10, G + "Anim_Deal_06_611_Roman_Road.mp4"),
           (496.10, 502.10, G + "Anim_Deal_08_372_High_Road_Woodford_Green.mp4"),
           (502.10, 506.85, G + "Anim_H3_VAT_Saving_82000.mp4")],
    "T7": [(718.05, 727.95, G + "Anim_Valuation_Income_Condition_Location_Evidence.mp4"),
           (732.80, 736.90, G + "Anim_Process_Step_2_of_7.mp4"),
           (737.55, 738.12, G + "Brochure_0_of_4.png"), (738.12, 738.74, G + "Brochure_1_of_4.png"),
           (738.74, 739.40, G + "Brochure_2_of_4.png"), (739.40, 740.18, G + "Brochure_3_of_4.png"),
           (740.18, 743.55, G + "Brochure_4_of_4.png"),
           (743.90, 800.50, G + "Anim_Registered_Buyers_First_3_Weeks.mp4"),  # covers the open-market line
           (801.40, 811.40, G + "Anim_Wider_Launch.mp4"),
           (812.35, 817.30, G + "Anim_Monday_Update.mp4"),
           (823.20, 830.40, G + "Anim_Offer_Checks_to_Completion.mp4")],
    "FAQ": [(1199.95, 1202.10, G + "Anim_FAQ_01.mp4"),
            (1208.30, 1210.30, G + "Anim_FAQ_02.mp4"),
            (1212.80, 1228.00, G + "Anim_Quick_Sale_vs_Standard.mp4"),
            (1229.10, 1231.10, G + "Anim_FAQ_03.mp4"),
            (1250.05, 1252.05, G + "Anim_FAQ_04.mp4"),
            (1252.05, 958.45, G + "Anim_What_It_Costs.mp4"),  # spans the cut to the first read
            (1273.45, 1275.45, G + "Anim_FAQ_05.mp4"),
            (1279.30, 1281.30, G + "Anim_FAQ_06.mp4"),
            (1286.15, 1288.90, G + "Anim_FAQ_07.mp4"),
            (1297.50, 1299.50, G + "Anim_FAQ_08.mp4"),
            (1303.45, 1305.45, G + "Anim_FAQ_09.mp4")],
    "H2": [(492.25, 495.60, G + "Anim_Deal_06_611_Roman_Road.mp4")],
    "T6a": [(484.55, 488.35, G + "Anim_Deal_02_339-343_Commercial_Road.mp4")],
    "H3": [(496.10, 502.10, G + "Anim_Deal_08_372_High_Road_Woodford_Green.mp4"),
           (502.10, 506.85, G + "Anim_H3_VAT_Saving_82000.mp4")],
    # the ad's 4:5 carousel slides (full frame on 4:5; the 16:9 pack art would sit small on white)
    "SH1": [(63.15, 65.10, IG + "slide_02.png")],
    "S6": [(484.55, 488.45, IG + "slide_03.png"), (492.25, 496.10, IG + "slide_07.png"),
           (496.10, 502.10, IG + "slide_09.png")],
    "SDS": [(1215.39, 1219.75, IG + "slide_06.png")],
}
# B-roll of the buildings as they're named: (from, to, file, start in clip, focus)
BROLL = {
    "T6": [(481.35, 484.55, BR + "Pinned Instagram Post.mp4", 182.6, [0.5, 0.5]),   # 339-343 Commercial Road
           (488.45, 492.25, BR + "611-613 Roman Road.mp4", 5.0, [0.5, 0.5], "side")],  # 611 Roman Road: portrait
                                                                                       # drone, beside Jake (4 Dec)
    "H2": [(488.40, 492.25, BR + "611-613 Roman Road.mp4", 5.0, [0.5, 0.42])],
    "T6a": [(481.35, 484.55, BR + "Pinned Instagram Post.mp4", 182.6, [0.5, 0.5])],
    "S6": [(481.85, 484.55, BR + "Pinned Instagram Post.mp4", 182.6, [0.5, 0.5], "stack"),  # 16:9 drone above
                                                                                          # Jake (5 Dec)
           (488.45, 492.25, BR + "611-613 Roman Road.mp4", 5.0, [0.5, 0.42])],
}
# transparent overlays: (from, to, file, {format: dy}); the pack's lower thirds and pointers sit on the caption
# line, so they are lifted clear of it (on 4:5 the art is scaled to the width and sits below the captions)
OVER = {
    "H1": [(57.9, 61.0, G + "LT_02_Fabian_House.png", {"16x9": -330, "4x5": -360})],
    "SH1": [(57.9, 61.0, G + "LT_02_Fabian_House.png", {"4x5": -360})],
    "T3": [(173.85, 177.0, G + "LT_01_Jake_Benson.png", {"16x9": -330})],
    "9A": [(1320.25, 1334.2, G + "Overlay_9A_Request_Report.png", {"16x9": -790, "4x5": -1160})],  # top of frame
    "9B": [(1497.35, 1500.85, G + "Overlay_9B_Contact.png", {"16x9": -330})],
}
TAIL = [{"file": G + "Anim_Proof_Roll_All_8_Sales.mp4", "dur": 13.8},
        {"file": G + "Anim_End_Card.mp4", "dur": 3.0}]

# ---------------------------------------------------------------- house style (Jake, 30 Nov: "our style")
# caption markup: [KEY] = Montserrat Black caps in yellow, *soft* = Cormorant italic (VIDEO_STYLE.md)
MARK = [("£4,775,000", "[£4,775,000]"), ("nine flats", "[NINE FLATS]"), ("replied", "*replied*"),
        ("we'd sell it.", "we'd [SELL IT.]"), ("who sees it first", "who sees it [FIRST]"),
        ("what it costs", "what it [COSTS]"), ("how quickly it sells", "how [QUICKLY] it sells"),
        ("the one thing", "the [ONE THING]"), ("for 14 years", "for [14 YEARS]"), ("tenants |", "*tenants* |"),
        ("on the fence", "on the [FENCE]"), ("and taxed heavily", "and [TAXED HEAVILY]"),
        ("earning less", "*earning less*"), ("for months", "for [MONTHS]"), ("comes down.", "*comes down.*"),
        ("It's a big decision,", "It's a [BIG DECISION,]"), ("where you stand", "*where you stand*"),
        ("ready to buy,", "[READY TO BUY,]"), ("the evidence supports", "the [EVIDENCE] supports"),
        ("| disruption |", "| [DISRUPTION] |"), ("339 to 343", "[339 TO 343]"), ("Three shops", "[THREE SHOPS]"),
        ("£3,600,000", "[£3,600,000]"), ("611 Roman Road,", "[611] Roman Road,"), ("a former bank", "a former *bank*"),
        ("£1,200,000", "[£1,200,000]"), ("on Instagram.", "on [INSTAGRAM.]"), ("372 High Road", "[372] High Road"),
        ("£410,000", "[£410,000]"), ("£82,000 in VAT", "[£82,000] in VAT"), ("| First, |", "| [FIRST,] |"),
        ("on the income,", "on the [INCOME,]"), ("the condition,", "the [CONDITION,]"),
        ("the location |", "the [LOCATION] |"), ("we won't quote it,", "we [WON'T] quote it,"),
        ("| online |", "| [ONLINE] |"), ("all included,", "[ALL INCLUDED,]"), ("for three weeks.", "for [THREE WEEKS.]"),
        ("we go wider", "we go [WIDER]"), ("every Monday", "every [MONDAY]"),
        ("every buyer's funding", "every buyer's [FUNDING]"), ("through to completion.", "through to [COMPLETION.]"),
        ("We do the rest.", "We do [THE REST.]"), ("| No. |", "| [NO.] |"), ("is let,", "is [LET,]"),
        ("speed or price", "[SPEED] or [PRICE]"), ("within a week", "within [A WEEK]"), ("£1,250,000", "[£1,250,000]"),
        ("accepting less.", "*accepting less.*"), ("takes four to eight weeks", "takes [FOUR TO EIGHT WEEKS]"),
        ("two to three months later.", "[TWO TO THREE MONTHS] later."),
        ("being honest with them.", "being [HONEST] with them."), ("want to keep them,", "want to [KEEP THEM,]"),
        ("when the sale completes,", "when the sale [COMPLETES,]"), ("£180.75", "[£180.75]"),
        ("you don't pay us a fee.", "you don't pay us [A FEE.]"), ("at any time.", "at [ANY TIME.]"),
        ("withdrawal fee.", "[WITHDRAWAL FEE.]"), ("the right buyer.", "the [RIGHT BUYER.]"),
        ("before you sign anything,", "before you [SIGN] anything,"), ("That's fine.", "That's [FINE.]"),
        ("| London | and the Home Counties.", "| [LONDON] | and the [HOME COUNTIES.]"),
        ("fill in the form", "[FILL IN THE FORM]"), ("within 48 hours.", "within [48 HOURS.]"),
        ("There's no obligation", "There's [NO OBLIGATION]"), ("completely fine.", "*completely fine.*"),
        ("I'm happy to help.", "I'm *happy to help.*"), ("a more accurate figure,", "a more [ACCURATE] figure,"),
        ("all affect the price.", "all affect [THE PRICE.]"), ("| Just reply |", "| Just [REPLY] |")]


def house(text, keep_case=False):
    """keep_case: brackets keep the script's own casing ("Home Counties", "a fee", "No.") instead of caps"""
    import re as _re
    for a, b in MARK:
        if keep_case:
            b = _re.sub(r"\[([^\]]*)\]", lambda mo: "[" + a[a.lower().index(mo.group(1).lower()):][:len(mo.group(1))] + "]", b)
        text = text.replace(a, b)
    return text


# zoom pops on key lines (source time of the word): the hook figure, the promise, the ask
POPS = [61.27, 142.17, 317.85, 1201.87, 1320.32]

# three takes on the house style for Jake to choose from before the full render (30 Nov)
STYLES = {
    "house": dict(zoom={"wide": 1.0, "tight": 1.28, "every": 5.0}, max_gap=0.35, pops=True, mark=True),
    "punchy": dict(zoom={"wide": 1.0, "tight": 1.32, "every": 3.0}, max_gap=0.25, pops=True, mark=True,
                   push=True),
    "calm": dict(zoom={"wide": 1.0, "tight": 1.15, "every": 7.0}, max_gap=0.4, pops=False, mark="figures"),
    # second round (Jake: "more options, more sleek and professional")
    # D: the house stack, smaller, each phrase shown whole, only figures in yellow, slow push-ins, no pops
    "sleek": dict(zoom={"wide": 1.0, "tight": 1.12, "every": 6.0}, max_gap=0.35, pops=False, mark="figures",
                  push=True, music=770, edl=dict(caption_scale=0.78, reveal="phrase")),
    # E: serif key words (Cormorant italic, white) to match the graphics pack, no yellow
    "serif": dict(zoom={"wide": 1.0, "tight": 1.12, "every": 6.0}, max_gap=0.35, pops=False, mark="serif",
                  push=True, music=443, edl=dict(caption_scale=0.8, italic_scale=1.35, key_colour="white",
                                                 reveal="phrase")),
    # F: minimal, cinematic: small white phrase captions low in frame, wide framing, long holds
    "minimal": dict(zoom={"wide": 1.0, "tight": 1.08, "every": 8.0}, max_gap=0.4, pops=False, mark="plain",
                    push=True, music=443, edl=dict(caption_scale=0.62, key_colour="white", reveal="phrase",
                                                   caption_base=1048)),
    # third round (Jake: "luxurious"): white only, serif emphasis, soft fades, steady camera, slow push-ins
    # G: all serif, Cormorant italic throughout, figures larger
    "lux_serif": dict(zoom={"wide": 1.0, "tight": 1.06, "every": 8.0}, max_gap=0.4, pops=False, mark="lux",
                      push=True, music=184, edl=dict(
                          reveal="phrase", caption_fade=True, key_colour="white", caption_base=1048,
                          caption_map={"bold": "italic", "italic": "italic", "key": "card_italic"},
                          caption_sizes={"italic": 74, "card_italic": 104})),
    # H: light sans (Montserrat Medium) with Cormorant italic for the key words and figures
    "lux_light": dict(zoom={"wide": 1.0, "tight": 1.06, "every": 8.0}, max_gap=0.4, pops=False, mark="lux",
                      push=True, music=770, edl=dict(
                          reveal="phrase", caption_fade=True, key_colour="white", caption_base=1048,
                          caption_map={"bold": "card_plain", "italic": "italic", "key": "card_italic"},
                          caption_sizes={"card_plain": 54, "italic": 70, "card_italic": 100})),
    # I: letter-spaced small capitals (like the labels on your cards) with Cormorant italic emphasis
    "lux_label": dict(zoom={"wide": 1.0, "tight": 1.06, "every": 8.0}, max_gap=0.4, pops=False, mark="lux",
                      push=True, music=443, edl=dict(
                          reveal="phrase", caption_fade=True, key_colour="white", caption_base=1048,
                          caption_map={"bold": "card_label", "italic": "italic", "key": "card_italic"},
                          caption_sizes={"card_label": 40, "italic": 70, "card_italic": 98})),
}
SAMPLE = ["H1", "T2a", "T6a"]

CUTS = {
    "sample_a": dict(blocks=SAMPLE, tail=[], style="house", selects="sample"),
    "sample_b": dict(blocks=SAMPLE, tail=[], style="punchy", selects="sample"),
    "sample_c": dict(blocks=SAMPLE, tail=[], style="calm", selects="sample"),
    "sample_d": dict(blocks=SAMPLE, tail=[], style="sleek", selects="sample"),
    "sample_e": dict(blocks=SAMPLE, tail=[], style="serif", selects="sample"),
    "sample_f": dict(blocks=SAMPLE, tail=[], style="minimal", selects="sample"),
    "sample_g": dict(blocks=SAMPLE, tail=[], style="lux_serif", selects="sample"),
    "sample_h": dict(blocks=SAMPLE, tail=[], style="lux_light", selects="sample"),
    "sample_i": dict(blocks=SAMPLE, tail=[], style="lux_label", selects="sample"),
    # Jake chose sample H ("lux_light") on 1 Dec 2026
    "page":     dict(blocks=["H1", "T2", "T3", "T4", "T5", "T6", "T7", "FAQ", "9A"], tail=TAIL, style="lux_light"),
    "followup": dict(blocks=["H1", "T2", "T3", "T4", "T5", "T6", "T7", "FAQ", "9B"], tail=TAIL, style="lux_light"),
    "thankyou": dict(blocks=["H1", "T2", "T3", "T4", "T5", "T6", "T7", "FAQ"], tail=TAIL, style="lux_light"),
    "ad_h1":    dict(blocks=["H1", "T2", "9A"], fmt="4x5", tail=TAIL[1:], style="lux_light"),
    "ad_h2":    dict(blocks=["H2", "T2", "9A"], fmt="4x5", tail=TAIL[1:], style="lux_light"),
    "ad_h3":    dict(blocks=["H3", "T2", "9A"], fmt="4x5", tail=TAIL[1:], style="lux_light"),
    # Instagram ad "what we've sold" (5 Dec): Jake on camera, ends on the Learn more card. Feed 4:5; the
    # 9:16 is the same cut with captions higher (clear of the Reels/Stories UI) set on a taller frame.
    "ad_sold":  dict(blocks=["SH1", "S6", "SDS", "SRB"], fmt="4x5", selects="ad_sold", style="lux_light",
                     tail=[{"file": IG + "end_card_4x5.mp4", "dur": 3.6}], bed=-27),
    "ad_sold_tall": dict(blocks=["SH1", "S6", "SDS", "SRB"], fmt="4x5", selects="ad_sold", style="lux_light",
                         tail=[{"file": IG + "end_card_4x5.mp4", "dur": 3.6}], bed=-27,
                         edl={"caption_base": 1090}, stack_y=0.6),  # face higher: captions sit under the chin
}


def build(name):
    cut = CUTS[name]
    keep = [[a, b, lab] for blk in cut["blocks"] for a, b, lab in BLOCKS[blk]]
    # v2: the camera original (3840x2160), strung together at 2560x1440 to fit the disk; v1 used the
    # proxy C0411S03.MP4 (1280x720, same timeline to the millisecond)
    sn = cut.get("selects", name)
    spec = {"source": "../raw/C0411.MP4", "transcript": "../transcript/phrases_large.json",
            "out": f"../work/selects_{sn}.mkv", "keep": keep, "scale": [2560, 1440], "crf": 12}
    sp = os.path.join(HERE, f"selects_{sn}.json")
    old = json.load(open(sp)) if os.path.exists(sp) else None
    json.dump(spec, open(sp, "w"), indent=1)
    sel = os.path.join(HERE, spec["out"])
    if not os.path.exists(sel) or old != spec:  # rebuild only when the takes change
        subprocess.run([sys.executable, os.path.join(REPO, "scripts/selects.py"), sp], check=True)
    mp = json.load(open(sel + ".map.json"))

    def m(t, near=None):
        """source time -> selects time (the piece containing t; ties go to the piece nearest 'near')"""
        hits = [(off + t - a) for a, b, off, _ in mp if a - 0.15 <= t <= b + 0.15]
        if not hits:
            raise SystemExit(f"{name}: {t} is not in any kept range")
        return round(hits[0], 3)

    blocks = cut["blocks"]
    broll, overlays = [], []
    for blk in blocks:
        for a, b, f in GFX.get(blk, []):
            broll.append({"from": m(a), "to": m(b), "file": f, "graphic": True})
        for a, b, f, st, fo, *opt in BROLL.get(blk, []):
            broll.append({"from": m(a), "to": m(b), "file": f, "start": st, "focus": fo, "move": "none",
                          **({"side": True} if "side" in opt and cut.get("fmt", "16x9") == "16x9" else {}),
                          **({"stack": True, "stack_y": cut.get("stack_y", 0.54)} if "stack" in opt and cut.get("fmt", "16x9") != "16x9" else {})})
        for a, b, f, dy in OVER.get(blk, []):
            overlays.append({"from": m(a), "to": m(b), "file": f, "dy": dy.get(cut.get("fmt", "16x9"), 0)})
    broll.sort(key=lambda x: x["from"])
    st = STYLES[cut.get("style", "house")]
    shots = []
    if st.get("pops"):
        for t in POPS:
            try:
                shots.append({"at": m(t), "zoom": 1.0, "move": "pop", "to": 1.22})
            except SystemExit:
                pass
    if st.get("push"):  # slow push-in through the first line of each block
        for blk in blocks:
            a = BLOCKS[blk][0][0]
            shots.append({"at": m(a + 0.2), "zoom": 1.0, "move": "push", "to": 1.08})
    caps = " | ".join(CAPS[b] for b in blocks)
    if st["mark"] is True:
        caps = house(caps)
    elif st["mark"] == "figures":
        caps = house(caps)
        import re as _re  # keep only figures and numbers as key words
        caps = _re.sub(r"\[([^\]£\d]*)\]", lambda mo: mo.group(1).lower() if mo.group(1).isupper() else mo.group(1), caps)
    elif st["mark"] == "serif":  # key words and figures become Cormorant italic, in sentence case
        import re as _re
        caps = _re.sub(r"\[([^\]]*)\]", lambda mo: "*" + (mo.group(1).lower() if mo.group(1).isupper() and
                       not _re.search(r"\d", mo.group(1)) else mo.group(1)) + "*", house(caps))
    elif st["mark"] == "plain":
        pass
    elif st["mark"] == "lux":  # key words keep their brackets (bigger serif), in the script's own casing
        caps = house(caps, keep_case=True)
    edl = {
        "title": f"Vendor VSL v3.1 ({name})",
        "source": spec["out"], "transcript": spec["out"] + ".json",
        "format": cut.get("fmt", "16x9"), "look": "house",
        "max_gap": st["max_gap"], "silence_db": "auto", "pad": [0.06, 0.12],
        "anchor": [1280, 520], "zoom": st["zoom"], "shots": shots,
        "audio": {"preset": "full"},
        "music": {"track": st.get("music", 770), "start": 0, "bed": cut.get("bed", -30)},
        "broll": broll, "overlays": overlays, "tail": cut["tail"], "outro": False,
        "joins": [off for a, b, off, _ in mp[1:]],  # piece boundaries: edge snapping never runs past one
        "captions": caps, **st.get("edl", {}),
        **({"caption_base": 1290} if cut.get("fmt") == "4x5" and "caption_base" in st.get("edl", {}) else {}),
        **cut.get("edl", {}),
        "srt_terms": ["Fabian House", "Cannon Street Road", "Calibre Acquire", "Home Counties", "Commercial Road",
                      "Roman Road", "Mile End", "Woodford Green", "Deanswift", "Deancross Street", "VAT", "EPC",
                      "For Sale", "Instagram", "London", "Monday"],
    }
    json.dump(edl, open(os.path.join(HERE, f"{name}.json"), "w"), indent=1, ensure_ascii=False)
    print(f"{name}: {len(keep)} pieces, {len(broll)} graphics/B-roll, {len(overlays)} overlays")


if __name__ == "__main__":
    for n in sys.argv[1:] or list(CUTS):
        build(n)
