#!/bin/bash
cd "$(dirname "$0")/.."; . /home/user/venv/bin/activate
for s in "$@"; do a=$(date +%s); python src/shot.py $s --pct 33 --spp 8 --frames 0 $([ $s = 1 ] && echo 149 || ([ $s -ge 5 ] && echo 104 || echo 179)) 3 --threads 4 --out previews/s$s >> work/prev_s$s.log 2>&1; echo "PREVIEW $s $(( $(date +%s)-a ))s" >> work/preview_times.txt; done
