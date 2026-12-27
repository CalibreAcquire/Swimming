#!/bin/bash
# Full 3D animation of every Knightsbridge shot (Jake, 27 Dec 2026: "A day is fine"), 1080x1920, 30 fps, 20 samples
# (adaptive, denoised), about 80 s a frame. Resumable: frames already on disk are skipped, so just run it again.
cd "$(dirname "$0")/../../.."
D=projects/2026-12-27_knightsbridge-talking-head/work/anim
for s in street windows portico railings facade close end; do
  mkdir -p $D/$s
  python3 scripts/street3d.py $s $D/$s --res 1080x1920 --samples 20 > $D/$s.log 2>&1
  echo "$(date -u +%H:%M) $s exit $? frames $(ls $D/$s | wc -l)"
done
echo ALLDONE
