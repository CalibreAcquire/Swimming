"""Named colour looks (ffmpeg filter chains) for listing_edit / calibre_edit shot grades.

Apply after HDR tone mapping (listing_edit does that first). Import: `from looks import LOOKS`;
use LOOKS["dark_b"] as a shot's "grade" (or the EDL's "grade").

  natural  close to the camera's colour (Jake's accepted grade, 16 Dec 2026)
  dark_a   the dark aesthetic, stronger (27 Dec 2026, reference/look-dark-analysis.md): mids pulled well down,
           true blacks, highlights kept, warm highlights / cool shadows, light vignette
  dark_b   the dark aesthetic, softer: same shape, a little more detail kept in the shadows
  dusk     a daylight exterior turned to dusk under a replaced dusk sky (outline.py sky top [22,30,58],
           horizon [150,104,92]): exposure well down, cool shadows, lit shopfronts kept bright. Not for the outline
           clips (their outside is already dimmed: use dark_b there)
"""
LOOKS = {
    "natural": "eq=contrast=1.03,curves=all='0/0 0.85/0.81 1/0.95'",
    "dark_a": ("curves=all='0/0 0.10/0.025 0.25/0.09 0.50/0.29 0.70/0.53 0.85/0.77 1/1',"
               "colorbalance=rs=-0.03:bs=0.03:rh=0.03:gh=0.01:bh=-0.03,eq=saturation=0.9,"
               "vignette=angle=PI/4.5:mode=forward"),
    "dark_b": ("curves=all='0/0 0.10/0.04 0.25/0.13 0.50/0.35 0.70/0.58 0.85/0.80 1/1',"
               "colorbalance=rs=-0.02:bs=0.02:rh=0.02:gh=0.01:bh=-0.02,eq=saturation=0.92,"
               "vignette=angle=PI/5:mode=forward"),
    "dusk": ("curves=all='0/0 0.15/0.03 0.35/0.11 0.55/0.24 0.75/0.45 0.9/0.72 1/1',"
             "colorbalance=rs=-0.05:gs=-0.01:bs=0.07:rm=-0.02:bm=0.04:rh=0.03:bh=-0.02,eq=saturation=0.85,"
             "vignette=angle=PI/4.5:mode=forward"),
}

if __name__ == "__main__":
    for k, v in LOOKS.items():
        print(f"{k}: {v}")
