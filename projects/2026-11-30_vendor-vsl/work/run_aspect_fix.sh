#!/bin/bash
# 5 Dec: 4:5 renders were stretched 1.42x wide (calibre_edit cut a 9:16 window for every tall format).
# Re-render every 4:5 deliverable after the fix.
cd "$(dirname "$0")/../edl"
X=../exports/2026-11-30_vendor-vsl
CE=../../../scripts/calibre_edit.py
python3 $CE render ad_sold.json ${X}_ig-ad-talking_4x5_v3.mp4 > ../work/render_ad_sold_v3.log 2>&1; echo "talking 4x5 $(date +%H:%M) $(tail -1 ../work/render_ad_sold_v3.log)"
python3 $CE render ad_sold_tall.json ../work/ad_sold_tall_4x5_v3.mp4 > ../work/render_ad_sold_tall_v3.log 2>&1
ffmpeg -v error -y -i ../work/ad_sold_tall_4x5_v3.mp4 -vf "pad=1080:1920:0:150:color=0x111111,format=yuv420p" -c:v libx264 -preset slow -crf 17 -profile:v high -c:a copy -movflags +faststart ${X}_ig-ad-talking_9x16_v3.mp4
echo "talking 9x16 $(date +%H:%M)"
for c in ad_h1:v7 ad_h2:v7 ad_h3:v8; do n=${c%%:*}; v=${c##*:}; s=${n/_/-}
  python3 build_vsl.py $n > ../work/build_${n}_$v.log 2>&1
  python3 $CE render $n.json ${X}_${s}_$v.mp4 > ../work/render_${n}_$v.log 2>&1
  echo "$n $v $(date +%H:%M) $(tail -1 ../work/render_${n}_$v.log)"
  rm -f ../work/selects_${n}.mkv   # disk
done
echo ALL DONE
