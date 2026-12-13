"""Instagram Stories for the off-market posts (13 Dec 2026, Jake: "Create story's for all of these as well").

1080x1920, the same black house card as the posts (edl/make_posts.py): OFF MARKET label, area, headline, facts,
keyword, wordmark, fine inset frame. Stories can't take comments, so the ask is "Reply <KEYWORD>": a ManyChat
"Story reply" trigger with the same keyword sends the same DM (publish/manychat.md). Text kept inside the Story
safe area: clear of the top 250 px (profile bar) and the bottom 340 px (reply bar). Run from the project folder."""
import os
from PIL import Image, ImageDraw

from make_posts import POSTS, F, WM, centred, hairline, LABEL, HEAD, BODY, KEY, WHITE, LIGHT, GREY, DIM

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "publish", "stories")
W, H = 1080, 1920


def story(area, head, facts, key):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([44, 44, W - 45, H - 45], outline=(58, 58, 58), width=1)
    centred(d, "OFF MARKET", F(LABEL, 28), 330, sp=0.42)
    hairline(d, 388)
    hs, gap = 88, 102
    block_h = 64 + gap * len(head) + 36 + 50 * len(facts) - 24
    y0 = round((388 + 1130) / 2 - block_h / 2)  # centred between the two hairlines
    centred(d, area, F(LABEL, 22 if len(area) > 24 else 24), y0, sp=0.34, fill=GREY)
    y = y0 + 64
    for ln in head:
        centred(d, ln, F(HEAD, hs), y)
        y += gap
    y += 36
    for ln in facts:
        centred(d, ln, F(BODY, 26), y, sp=0.14, fill=LIGHT)
        y += 50
    hairline(d, 1130, half=30, fill=DIM)
    centred(d, "REPLY", F(LABEL, 22), 1172, sp=0.42, fill=GREY)
    centred(d, key, F(KEY, 100 if len(key) <= 10 else 86), 1220, sp=0.1, feat=["lnum"])
    centred(d, "for the full details", F(HEAD, 50), 1350, fill=LIGHT)
    centred(d, "Subject to contract", F(BODY, 20), 1460, sp=0.1, fill=DIM)
    wm = WM.resize((190, round(WM.height * 190 / WM.width)))
    img.paste(wm, ((W - wm.width) // 2, 1510), wm)  # bottom of the wordmark above the reply bar (y < 1580)
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for slug, area, head, facts, key in POSTS:
        p = os.path.join(OUT, f"2026-12-13_off-market-story_{slug}.jpg")
        story(area, head, facts, key).save(p, quality=95)
        print(p)
