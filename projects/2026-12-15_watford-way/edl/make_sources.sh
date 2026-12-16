#!/bin/bash
# 631-639 Watford Way: every working clip the reels use, rebuilt from the camera originals (16 Dec 2026).
# The iPhone shot HDR (HLG); every proxy is tone-mapped to SDR first (scripts/hdr.py), or the footage comes out
# pale and washed out. Then the plate blurs, blue skies and the outline (brand/outlines/631-639-watford-way-*.json,
# their tracks are reused: the proxies keep the same frames). Run from the project folder.
set -eo pipefail  # SKIP_PROXIES=1 reuses the tone-mapped proxies
H="python3 ../../scripts/hdr.py proxy"
O="python3 scripts/outline.py"  # run from the repository root (inside the subshells)
B=../../brand/outlines/631-639-watford-way
cd "$(dirname "$0")/.."
# proxies (tone-mapped, 1080x1920, 30 fps)
[ -z "$SKIP_PROXIES" ] && $H raw/IMG_3494.MOV work/IMG_3494_1080.mp4
[ -z "$SKIP_PROXIES" ] && $H raw/IMG_3520.MOV work/IMG_3520_1080.mp4
[ -z "$SKIP_PROXIES" ] && $H raw/IMG_3491.MOV work/IMG_3491_slow.mp4 --t 2.0 --speed 0.5
[ -z "$SKIP_PROXIES" ] && $H raw/IMG_3590.mov work/IMG_3590_1080.mp4 --ss 0.2 --t 1.8
[ -z "$SKIP_PROXIES" ] && $H raw/IMG_3589.MOV work/IMG_3589_walk.mp4 --ss 9.5 --t 1.6
[ -z "$SKIP_PROXIES" ] && $H raw/IMG_3597.mov work/IMG_3597_q.mp4 --ss 2.0 --t 1.6
[ -z "$SKIP_PROXIES" ] && $H raw/IMG_3597.mov work/IMG_3597_p.mp4 --ss 37.6 --t 18.0
# front: blue sky, then the parked car's plate
(cd ../.. && $O render brand/outlines/631-639-watford-way-front-sky.json | tail -1)
ffmpeg -v error -y -i work/front-sky.mp4 -filter_complex "[0]split[a][b];[b]crop=72:44:4:1308,hue=s=0,scale=12:4,scale=72:44:flags=bilinear[p];[a][p]overlay=4:1308" \
  -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p work/front-sky_blur.mp4
ffmpeg -v error -y -sseof -0.05 -i work/front-sky_blur.mp4 -frames:v 1 -update 1 work/end_front.png
# rear yard (static camera): three plates, then the blue sky; and the longer version (its own sky is blue)
ffmpeg -v error -y -ss 0.3 -t 3.2 -i work/IMG_3520_1080.mp4 -filter_complex "[0]split=4[a][b][c][d];\
[b]crop=112:44:184:1364,hue=s=0,scale=12:4,scale=112:44:flags=bilinear[p1];[c]crop=110:42:552:1376,hue=s=0,scale=12:4,scale=110:42:flags=bilinear[p2];\
[d]crop=102:44:924:1368,hue=s=0,scale=12:4,scale=102:44:flags=bilinear[p3];[a][p1]overlay=184:1364[x];[x][p2]overlay=552:1376[y];[y][p3]overlay=924:1368" \
  -c:v libx264 -crf 12 -preset medium -pix_fmt yuv420p work/rear_blur.mp4
(cd ../.. && $O render brand/outlines/631-639-watford-way-rear-sky.json | tail -1)
ffmpeg -v error -y -ss 0.3 -t 5.7 -i work/IMG_3520_1080.mp4 -c:v libx264 -crf 12 -preset medium -pix_fmt yuv420p work/IMG_3520_long.mp4
python3 ../../scripts/blur_plates.py work/IMG_3520_long.mp4 work/rear_blur_long.mp4 1.0 184,1364,296,1408 552,1376,662,1418 924,1368,1026,1412
# the parade outline (half speed), its plates first
python3 ../../scripts/blur_plates.py work/IMG_3491_slow.mp4 work/IMG_3491_slow_blur.mp4 1.0 188,1110,220,1122 588,1165,620,1178
(cd ../.. && $O render brand/outlines/631-639-watford-way-parade.json | tail -1)
ffmpeg -v error -y -ss 1.7 -i ../../brand/outlines/clips/631-639-watford-way-parade.mp4 -frames:v 1 -update 1 work/end_outline.png
# the walk-up: round the corner (plate) and along the parade; blue skies
python3 ../../scripts/blur_plates.py work/IMG_3590_1080.mp4 work/IMG_3590_blur.mp4 0.6 798,1278,908,1310 --adapt
(cd ../.. && $O render brand/outlines/631-639-watford-way-corner-sky.json | tail -1)
(cd ../.. && $O render brand/outlines/631-639-watford-way-walk-up-sky.json | tail -1)
# Jake and Lee in the rear yard: plates carried by the building's track, then the blue sky
python3 ../../scripts/blur_by_track.py work/IMG_3597_q.mp4 $B-rear-talk-q.track.json work/IMG_3597_q_blur.mp4 \
  28,1110,68,1127 338,1062,362,1076 598,1068,632,1082 1005,1093,1045,1108 --soft
python3 ../../scripts/blur_by_track.py work/IMG_3597_p.mp4 $B-rear-talk-p.track.json work/IMG_3597_p_blur.mp4 \
  98,1144,140,1162 546,1094,584,1106 728,1097,768,1110 430,1082,500,1106 1030,1128,1085,1152@17.5 --soft
(cd ../.. && $O render brand/outlines/631-639-watford-way-rear-talk-q.json | tail -1)
(cd ../.. && $O render brand/outlines/631-639-watford-way-rear-talk-p.json | tail -1)
echo "sources rebuilt"
