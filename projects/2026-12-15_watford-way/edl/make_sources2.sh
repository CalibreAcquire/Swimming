#!/bin/bash
# Working clips beyond make_sources.sh (27 Dec 2026): Kim's camera (walk-in, rear-yard angle), the dusk hero versions
# for the brand dark look, and Jake's car clips for the personal reel. Run after make_sources.sh, from anywhere.
set -eo pipefail
cd "$(dirname "$0")/.."
H="python3 ../../scripts/hdr.py proxy"
B=../../brand/outlines/631-639-watford-way
# Kim's camera (SDR)
$H raw/kim/C0623.MP4 work/C0623_walkin.mp4 --t 3.0
$H raw/kim/C0625.MP4 work/C0625_long.mp4 --ss 40.4 --t 18.2
python3 ../../scripts/blur_by_track.py work/C0625_long.mp4 $B-rear-talk-kim.track.json work/C0625_long_blur.mp4 \
  436,1232,484,1250 786,1252,838,1271 --soft
(cd ../.. && python3 scripts/outline.py render brand/outlines/631-639-watford-way-rear-talk-kim.json | tail -1)
# dusk heroes: the parade outline and the front (then the front's plate, as front-sky_blur)
(cd ../.. && python3 scripts/outline.py render brand/outlines/631-639-watford-way-parade-dusk.json | tail -1)
ffmpeg -v error -y -ss 1.7 -i ../../brand/outlines/clips/631-639-watford-way-parade-dusk.mp4 -frames:v 1 -update 1 work/end_outline_dusk.png
(cd ../.. && python3 scripts/outline.py render brand/outlines/631-639-watford-way-front-dusk.json | tail -1)
ffmpeg -v error -y -i work/front-dusk.mp4 -filter_complex "[0]split[a][b];[b]crop=72:44:4:1308,hue=s=0,scale=12:4,scale=72:44:flags=bilinear[p];[a][p]overlay=4:1308" \
  -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p work/front-dusk_blur.mp4
ffmpeg -v error -y -sseof -0.05 -i work/front-dusk_blur.mp4 -frames:v 1 -update 1 work/end_front_dusk.png
# Jake's car clips (personal reel)
C=../2026-12-16_personal-car-reel
$H $C/raw/IMG_7148.MOV $C/work/7148.mp4 --ss 1.5 --t 7
$H $C/raw/IMG_7150.MOV $C/work/7150.mp4 --ss 15 --t 13
$H $C/raw/IMG_7151.MOV $C/work/7151.mp4 --ss 4 --t 5.5
$H $C/raw/IMG_7152.MOV $C/work/7152.mp4 --ss 14 --t 5.5
$H $C/raw/IMG_7156.MOV $C/work/7156.mp4
(cd $C && python3 edl/blur_growing_plate.py)
echo "sources2 rebuilt"
