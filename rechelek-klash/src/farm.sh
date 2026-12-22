#!/bin/bash
# final 1080x1920 render: resumable (existing frames are skipped); each finished shot is encoded + committed
cd "$(dirname "$0")/.."; . /home/user/venv/bin/activate
for s in "$@"; do
  a=$(date +%s); python src/shot.py $s --threads 4 --save >> work/render_s$s.log 2>&1 || python src/shot.py $s --threads 4 >> work/render_s$s.log 2>&1
  echo "shot $s: $(( $(date +%s)-a ))s wall, $(ls renders/s$s | grep -c 'png$') frames" >> docs/render_times.txt
  ffmpeg -loglevel error -y -framerate 30 -i renders/s$s/%04d.png -c:v libx264 -crf 10 -preset medium -pix_fmt yuv420p renders/shot${s}_ungraded.mp4
  ( cd ..; git add rechelek-klash; git add -f rechelek-klash/renders/shot${s}_ungraded.mp4; git commit -qm "Rechelek film: final render of shot $s

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Rp7MiWKQzsTWNS4Rk3ddu6"; git push -q origin claude/sharp-ritchie-6ys0pr ) >> work/git.log 2>&1
done
