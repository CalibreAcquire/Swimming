#!/bin/bash
# Render one Knightsbridge 3D shot on another cloud machine and hand it back through git (28 Dec 2026: Jake chose to
# split the render across parallel cloud sessions). Usage, from the repository root on branch video-editor:
#   bash projects/2026-12-27_knightsbridge-talking-head/edl/render_shot_remote.sh <shot> setup|render|deliver
# setup: installs Blender as a Python module. render: renders all frames (resumable: rerun to continue; ~80-120 s a
# frame). deliver: encodes the frames to a high-quality mp4 and pushes it to branch anim-<shot>.
set -e
shot=$1; step=$2
D=projects/2026-12-27_knightsbridge-talking-head/work/anim/$shot
case $step in
  setup) pip install -q bpy && python3 -c "import bpy; print('bpy', bpy.app.version_string)";;
  render) mkdir -p $D; find $D -name "*.png" -size 0 -delete
          python3 scripts/street3d.py $shot $D --res 1080x1920 --samples 20 > $D.log 2>&1
          echo "frames: $(ls $D | wc -l)";;
  deliver) out=projects/2026-12-27_knightsbridge-talking-head/work/anim_$shot.mp4
           ffmpeg -v error -y -framerate 30 -i $D/${shot}_%04d.png -c:v libx264 -crf 10 -preset slow \
             -pix_fmt yuv444p $out
           ls -la $out
           git checkout -B anim-$shot
           git add -f $out && git commit -qm "Knightsbridge 3D shot: $shot (frames as mp4)"
           for i in 1 2 3 4; do git push -u origin anim-$shot && break || sleep $((2**i)); done;;
esac
