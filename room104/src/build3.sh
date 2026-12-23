#!/bin/bash
# usage: src/build.sh 1   -> renders episode 1 in 4 parallel parts and muxes the sound
set -e; cd "$(dirname "$0")/.."; n=$1; F=$(node -e "import('./src/h$n.mjs').then(m=>console.log(Math.round(m.DUR*24)))"); Q=$(((F+3)/4))
for i in 0 1 2 3; do node src/render.mjs h$n part $((i*Q)) $(((i+1)*Q<F?(i+1)*Q:F)) build/h${n}_$i & done; wait
for k in sub clean; do for i in 0 1 2 3; do echo "file 'h${n}_${i}_$k.mp4'"; done > build/l_$k.txt; s=""; if [ $k = clean ]; then s=_clean; fi; o=out/Room104_Tarmay_Ep$n$s.mp4
ffmpeg -v error -y -f concat -safe 0 -i build/l_$k.txt -i audio/mix/h$n.wav -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart $o; done
ffmpeg -v error -y -i out/Room104_Tarmay_Ep$n.mp4 -c:v libx264 -preset fast -crf 25 -maxrate 7M -bufsize 14M -pix_fmt yuv420p -c:a copy -movflags +faststart out/Room104_Tarmay_Ep${n}_share.mp4
echo built
