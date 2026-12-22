#!/bin/bash
# final 1080x1920 render: resumable (existing frames are skipped)
cd "$(dirname "$0")/.."; . /home/user/venv/bin/activate; T=${T:-4}
for s in "$@"; do a=$(date +%s); python src/shot.py $s --threads $T --save >> work/render_s$s.log 2>&1; echo "SHOT $s done in $(( $(date +%s)-a ))s" >> work/render_times.txt; done
