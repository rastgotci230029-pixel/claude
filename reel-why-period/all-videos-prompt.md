# One prompt for all six videos

```
Create 6 separate vertical videos (1080x1920, 30 fps, 25 seconds each) for a Kurdish (Central Kurdish / Sorani) science-education Instagram series called «بۆچی وایە؟».

GLOBAL RULES (apply to all 6)
- No speech, no voiceover, no lip sync. Animation + on-screen text + optional soft calm music.
- Style: clean flat 2D vector, soft pink-to-lavender background, purple #8B5FBF, rose #D6457E, dark plum #4B2A6B, rounded shapes, gentle easing.
- Recurring character: Shilan, an original cartoon young woman, long dark hair, purple long-sleeved sweater. Same face and clothes in every video.
- Body processes are shown only as simple friendly diagrams and icons. No nudity, no sexual content, no blood, nothing graphic.
- On-screen text: Sorani Kurdish, right-to-left, correctly joined letters, font Vazirmatn Bold, large, inside Instagram safe margins. Copy every line exactly as written; never translate or change it. One short line per scene.
- Scene timing for every video: S1 0-4s (hook), S2 4-9s, S3 9-14s, S4 14-19s, S5 19-25s (ending).
- Small footer in S5: «زانیاریی گشتییە، جێگەی پزیشک ناگرێتەوە»

STYLE AND COLOURS
- Background: vertical gradient #FFE3EE (top) to #E6D9FF (bottom), with 2-3 large white circles at 30% opacity drifting slowly.
- Palette: dark plum #4B2A6B (main text), rose #D6457E (highlight word, key object), purple #8B5FBF (sweater), deep purple #7B50AE (sleeve, shadows), white #FFFFFF (cards). No other strong colours.
- Flat shapes, no outlines, no photo textures, no 3D, rounded corners (radius 36+).

CHARACTER SHEET (Shilan)
- Oval face, skin #F6C3A6, neck shadow #E9AD90. Long straight dark plum hair #3B2340 with a side fringe.
- Oval dark eyes with a white dot, thin curved brows, small line nose, soft pink cheeks #F08FA8 at 55%.
- Purple long-sleeved round-neck sweater. Expressions: curious, thinking (hand on chin), surprised, relieved smile.

LAYOUT (1080x1920)
- Keep all text between y=200 and y=1580 and at least 90px from the sides.
- Title text: top area (y 220-460), 100-112px, weight 900, at most 2 lines.
- Illustration: middle (y 560-1500). Bottom pill (y 1400-1540, white, 56px bold) for the short explanation.
- Disclaimer in S5: 34px, directly under the pill.

MOTION AND SOUND
- Text: fades in and rises 40px over 0.4s, stays at least 3s. Objects: pop in with a slight overshoot.
- Character: blinks every 3s, gentle breathing, small head tilt. Diagrams draw themselves step by step.
- Between scenes: soft 0.4s cross-fade or circle wipe. No flashing.
- Music: calm royalty-free piano or lo-fi at low volume, soft pop sounds on new objects. Or silent, adding music inside Instagram.

HOW TO PRODUCE (code animation, no paid AI needed)
1. Build one HTML file per video with inline SVG; all motion is a function of time t (seconds), so any frame can be rendered exactly.
2. Load Vazirmatn (open font licence) so Kurdish letters join correctly.
3. Render 750 frames (25s x 30fps) with a headless browser (Playwright/Chromium).
4. Encode with ffmpeg: H.264, yuv420p, 1080x1920, 30fps; add AAC audio if there is music.
5. Export one still per scene and check text, spelling, overlaps and character consistency before delivering.
6. Cover image: the S1 frame. Add a Kurdish caption and 3-5 hashtags for each video.
7. Deliver video 1 first for approval, then make the other five in the same style.

VIDEO 1 — Why the period happens
S1 Shilan looks at a calendar, question marks. Text: «بۆچی هەموو مانگێک؟»
S2 A brain icon sends small glowing messages downward. Text: «مێشک بە هۆرمۆن نامە دەنێرێت»
S3 A simple womb diagram; its lining grows like a soft cushion. Text: «منداڵدان خۆی ئامادە دەکات»
S4 A small glowing dot (egg) leaves the ovary. Text: «هێلکەیەک دەردەچێت»
S5 The cushion fades away, calendar resets, Shilan smiles. Text: «دووگیانی نییە، کەواتە نوێ دەبێتەوە»

VIDEO 2 — Why mood changes around the period
S1 Shilan with a small rain cloud over her head. Text: «بۆچی مەزاجم دەگۆڕێت؟»
S2 Two wave lines labelled by colour rise and fall. Text: «هۆرمۆنەکان بەرز و نزم دەبن»
S3 The waves drop before the calendar's marked day. Text: «پێش سووڕ دادەبەزن»
S4 Brain icon, weather icons changing above it. Text: «ئەمە کار دەکاتە سەر هەست»
S5 Sleep, walking and a friend icon; the cloud clears. Text: «خەو، جووڵە و قسەکردن یارمەتیدەرن»

VIDEO 3 — What hormones are
S1 Tiny envelope characters flying around Shilan. Text: «هۆرمۆن چییە؟»
S2 A gland icon releases an envelope. Text: «نامەبەری بچووکی جەستەن»
S3 Envelopes travel along a stylised blood stream. Text: «لە ناو خوێندا دەڕۆن»
S4 Each envelope opens at a matching door (heart, bone, skin). Text: «هەر نامەیەک شوێنی خۆی هەیە»
S5 Icons for growth, sleep, mood around Shilan. Text: «گەشە، خەو و مەزاج ڕێکدەخەن»

VIDEO 4 — Why pimples appear
S1 Shilan looks in a mirror at one small pimple. Text: «بۆچی زیپکە دەردەکەوێت؟»
S2 Skin cross-section diagram with a pore; oil increases. Text: «هۆرمۆن چەوری پێست زیاد دەکات»
S3 Oil and dead cells block the pore. Text: «کونیلەکە دەگیرێت»
S4 Cartoon bacteria gather, the spot turns rosy. Text: «بەکتریا هەوکردن دروست دەکات»
S5 Gentle face wash icon, a crossed-out squeezing finger. Text: «بە نەرمی بیشۆ و مەیگوشە»

VIDEO 5 — What happens in the brain when we feel affection
S1 Shilan smiles at a letter, a small heart appears. Text: «بۆچی دڵم خێرا لێدەدات؟»
S2 Brain lights up with little sparkles. Text: «دۆپامین هەستی خۆشی دەدات»
S3 A heart beating faster with a pulse line. Text: «ئەدرینالین دڵ خێرا دەکات»
S4 Two friends sharing tea, warm glow. Text: «ئۆکسیتۆسین هەستی نزیکی دروست دەکات»
S5 Shilan with a calm balanced scale of heart and brain. Text: «هەستەکان ئاساین، بە هێمنی بڕیار بدە»

VIDEO 6 — How pregnancy begins (school-biology level, cells and diagrams only, never show people in intimacy)
S1 A question mark beside a seed sprouting. Text: «دووگیانی چۆن دەست پێدەکات؟»
S2 Egg cell drawn as a soft glowing circle. Text: «هێلکە لە هێلکەدانەوە دێت»
S3 A sperm cell icon meets the egg cell. Text: «تۆو و هێلکە یەک دەگرن»
S4 The joined cell divides 2, 4, 8 while moving to the womb. Text: «خانەکە دابەش دەبێت»
S5 It settles in the womb lining; soft glow. Text: «لە دیواری منداڵداندا جێگیر دەبێت»

Before delivering: check every Kurdish line letter by letter, confirm no scene has speech, and confirm the character looks the same in all six videos.
```
