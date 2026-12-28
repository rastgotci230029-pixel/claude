# Qaradaghy — «لە یەکەم وانەوە تا ڕۆژی دەرچوون»

Six-slide Instagram carousel, 1080 × 1350, sRGB.

**Status: all six slides rendered.** Photos were made locally on CPU with `SG161222/RealVisXL_V5.0_Lightning` (OpenRAIL++) and `h94/IP-Adapter` face adapter (Apache-2.0). No paid API. The student and her friends are fictional, AI-generated people.

Known limits: the face is close but not identical across slides; in slide 6 she wears the cap rather than holding it, and the notebook shows only light wear.

## Remake photos
    pip install torch diffusers transformers accelerate safetensors
    python3 source/generate.py 03 --seeds 3     # candidates in source/.candidates/
    python3 source/facefix.py 06                # repaint one face to match identity.png

`assets/photos/` already holds the chosen, finished photos (slide 6 had stray lettering removed from the notebook; slides 4 and 6 had their faces repainted). Do not run facefix twice on the same photo.

## Render
    pip install numpy pillow opencv-python-headless
    NODE_PATH=$(npm root -g) node source/render.js

## Replace things
| What | Where |
|---|---|
| Photo | `assets/photos/slide-01.png` … `slide-06.png` (cropped to 4:5; `focus` in config sets the crop) |
| Kurdish text, crop, text position | `source/config.json` |
| Logo | `assets/brand/` + `logo` in config |
| Fonts (Rabar 038 / 043) | `fonts/` |
| Film look | `grade` in config, `source/grade.py` |
| Logo on a printed report in a photo | `overlays`: `[{"src":"../assets/brand/qaradaghy-full-color.svg","w":600,"quad":[[x,y],[x,y],[x,y],[x,y]]}]` (corners TL, TR, BR, BL) |
| Scene descriptions | `source/prompts.json` |

`preview/index.html` is a right-to-left swipe preview. The ZIP of final designs is built only when all six photos exist.

## Sources
Logo, fonts and previous campaign (`references/`) come from the Qaradaghy folders in the owner's Google Drive. Colours: blue #2C6AB4, sun #FDB745 → #F29236.
