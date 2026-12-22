#!/bin/bash
# graded low-res preview clip (10 fps source shown at true speed)
cd "$(dirname "$0")/.."; . /home/user/venv/bin/activate
for s in "$@"; do python src/post.py --res 360x640 --src previews --shots $s --step 3 --crf 20 --out previews/preview_shot$s.mp4; done
