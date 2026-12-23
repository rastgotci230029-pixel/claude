# Room 104 (ژووری ١٠٤) — Qaradaghy Print House mini series
2D / 2.5D cartoon puppet animation, drawn in code on every frame (Node + @napi-rs/canvas -> FFmpeg). No 3D, no AI images or video. All sound: ElevenLabs.
Style: bold navy outlines, paper grain, bendable limbs, squash & stretch, word-timed lip-sync, parallax sets.

## Build
`npm i` · `python src/mix1.py` (numpy, soundfile, pyloudnorm) · `src/build.sh 1` · preview: `node src/render.mjs ep1 still 3 8.5 20`

- `src/engine.mjs` characters, Kel rig, motion helpers · `src/sets.mjs` places and props · `src/ep1.mjs` shots, dialogue timing, subtitles

## Voices (ElevenLabs eleven_v4, premade; keep the same in every episode)
Aram `pqHfZKP75CvOlQylNhV4` · Ako `TX3LPaxmHKxFdv7VOQHJ` · Rezan `EXAVITQu4vr4xnSDxMaL` · Diyar `nPczCjzI2devNBz1zQrb` · Nazdar `cgSgspJ2msm6clMCkdW9` · Hemin `bIHbv24MWmeRgasZH58o` · Registrar `Xb7hH8MSUJpSbSDYk0k2`
Flow: `PViCIsWoF2nemGD5Emvp`. Scribe transcription costs ~490 credits a minute although the estimate says 0; v4 already returns word timings, so it is not needed.

## Lines changed in proofreading (Ep1)
- «هەموویم سێ کۆپی دەوێت» -> «لە هەمووی سێ کۆپیم دەوێت»
- «وەک تاوانبار دەچم» -> «لە تاوانبار دەچم» · «وەک ئەستێرەی فیلم دەچیت» -> «لە ئەستێرەی فیلم دەچیت»
- «بسوڕێنن» -> «بیسوڕێنن»
- «ئەم ماشێنە» -> «ئەم ئامێرە». Rule from the client, all episodes: always «ئامێر», never «ماشێن» (Ep4: «ئامێرەکەم»، «ئامێرەکەشت»)

## Progress
- [x] Episode 1  - [x] Episode 2  - [x] Episode 3  - [x] Episode 4  - [x] Episode 5  - [x] Trailer (ep6)

## Second cut (mystery storyline)
- `src/s1..s5.mjs` new episodes (remix earlier shots with `old()` + new shots), `src/s6.mjs` trailer, `src/kit2.mjs` emotions/props helpers, `src/mix2.py N`, `src/mix7.py` (trailer), `src/build2.sh N` -> `out/Room104_Mystery_EpN*.mp4`
- Story: the shop's golden letter «ق» is stolen (Ep1), messages from the thief (Ep2), Hemin suspected (Ep3), Aram's secret + trap (Ep4), Dr. Sardar and the 40-year-old box, then «ژووری ٢٠٥» (Ep5). Clue planted from Ep2: the judge wears the thief's watch chain.
- Pointing hands: index + thumb out (never a lone raised finger)

## Third cut (spooky comedy, current)
- One question: who took the golden letter? Ep1 blackout, Ep2 Hemin = "ghost", Ep3 Ako deleted the video, Ep4 trap + golden hand = Aram, Ep5 surprise graduation cards. Every scare has a silly explanation.
- `src/h1..h5.mjs`, trailer `src/h6.mjs`, helpers `src/kit3.mjs`, `src/mix3.py N`, `src/mix8.py`, `src/build3.sh N` -> `out/Room104_Tarmay_EpN*.mp4`
