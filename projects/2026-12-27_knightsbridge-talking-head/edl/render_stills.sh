#!/bin/bash
# Final 3D stills for the Knightsbridge renders (scripts/street3d.py), 1260x2240 (headroom for 2D moves), 40 samples.
cd "$(dirname "$0")/../../.."
D=projects/2026-12-27_knightsbridge-talking-head/work/renders
R="python3 scripts/street3d.py"
O="--res 1260x2240 --samples 40 --still 1"
for s in street portico railings facade close; do [ -f $D/$s.png ] || $R $s $D $O --name $s > /dev/null 2>&1; echo "$s $?"; done
for n in 0 1 2 3 4; do [ -f $D/windows_$n.png ] || $R windows $D $O --lit $n --name windows_$n > /dev/null 2>&1; echo "windows_$n $?"; done
echo ALLDONE
