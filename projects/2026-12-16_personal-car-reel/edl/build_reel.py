"""Jake's personal Instagram reel (16 Dec 2026, Jake: "I want one for my personal instagram too, use the clips of me
getting into the car and driving"). His iPhone clips from the Drive inbox (raw/IMG_7148-7156, 4K portrait 30 fps, SDR).
Music-led, no text, no Calibre watermark or outro (personal account). Cuts every 1.2-2.6 s, angle to angle (Jake,
16 Dec). Number plates blurred: work/7152_blur.mp4 (edl/blur_growing_plate.py, keyframed: the car drives up to the
camera) and work/7153_blur.mp4 (scripts/blur_plates.py --adapt). Proxies: scripts/hdr.py proxy (see notes.md).
Natural grade (as Watford Way). Run from the project folder; writes edl/reel.json."""
import json
NAT = "eq=contrast=1.03,curves=all='0/0 0.85/0.81 1/0.95'"
shots = [  # (file, in, dur, extra)
    # v2 (Jake, 17 Dec: "I walk in front of the camera at the start. The clip of me walking past it should be the only
    # intentional clip. I open the car door too many times, it doesn't flow"): no shot where he walks up to or past the
    # lens setting it up (7148 0-1.5 s, 7151 2.2-3.0 s); the door opens once, the action matched across two angles.
    ("7148.mp4", 4.5, 1.6, {"move": "none"}),                      # walking past, across the garden
    # v3 (Jake: "I still put my hand on the door handle twice"): the hand goes to the handle once, in the close angle;
    # the wide picks up as the door swings open (his hand already off the handle)
    ("7151.mp4", 0.95, 0.8, {"focus": [0.35, 0.5]}),               # arrives at the car, hand to the handle (close)
    ("7150.mp4", 10.6, 1.9, {"move": "none"}),                     # the door swings open, he steps in (wide)
    ("7151.mp4", 4.8, 0.9, {}),                                    # seated, the door swinging shut (close; no hand
                                                                   # reaching for the door again, as at 3.5-4.6 s)
    ("7152_blur.mp4", 2.6, 2.6, {"move": "none"}),                 # pulling out of the drive, up to the camera
    ("7153_blur.mp4", 14.0, 2.6, {"move": "none"}),                # and away (rear)
    ("7156.mp4", 0.5, 4.6, {}),                                    # the road, into the sun
]
out = [dict({"file": "../work/" + f, "in": a, "dur": d, "move": "push", "focus": [0.5, 0.5], "zoom": 1.0, "grade": NAT},
            **kw) for f, a, d, kw in shots]
edl = {"format": "9x16", "fps": 30, "shots": out, "audio": [], "text": [],
       "music": {"track": 744, "start": 30, "bed": -17, "master": True,
                 "filter": "highpass=f=60,acompressor=threshold=-24dB:ratio=2:attack=200:release=1200"},
       "music_led": True, "watermark": False, "outro": False}
if __name__ == "__main__":
    json.dump(edl, open("edl/reel.json", "w"), indent=1)
    print(len(out), "shots,", round(sum(s["dur"] for s in out), 2), "s")
