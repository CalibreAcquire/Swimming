#!/bin/bash
# 4 Dec: 611 Roman Road shown as portrait drone footage beside Jake (side-by-side), 16:9 cuts only.
# Selects were cleared from disk; rebuilt from the same specs, then the audited analysis caches are put back
# so the cut points stay exactly as audited.
cd "$(dirname "$0")/../edl"
for c in page followup thankyou; do
  [ -f ../work/selects_${c}.mkv ] || python3 build_vsl.py $c > ../work/build_${c}_v8.log 2>&1
  for x in levels.npy auto.silences.json vad.json; do cp ../work/cache_bak/selects_${c}.mkv.$x ../work/; done
  echo "$c selects $(date +%H:%M)"
  [ "$1" = selects ] && continue
  v=$([ $c = page ] && echo v7 || echo v8)
  python3 ../../../scripts/calibre_edit.py render $c.json ../exports/2026-11-30_vendor-vsl_${c}_$v.mp4 > ../work/render_${c}_$v.log 2>&1
  echo "$c $(date +%H:%M) $(tail -1 ../work/render_${c}_$v.log)"
done
echo ALL DONE
