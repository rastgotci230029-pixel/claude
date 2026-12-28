# Qaradaghy — «لە یەکەم وانەوە تا ڕۆژی دەرچوون»

Six-slide Instagram carousel, 1080 × 1350, sRGB.

**Status: layout draft. The six photographs are not made yet.** The files in `exports/` show the typography and brand on placeholders; do not publish them.

## Render
    pip install numpy pillow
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
