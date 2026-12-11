#!/bin/bash
# Put the 9 ElevenLabs clips next to this script as s1.mp3 ... s9.mp3, then run it.
# Start times (seconds) match the on-screen timing and subtitles.
V=leyla-qasim-visuals-music.mp4
ffmpeg -y -i $V \
 -i s1.mp3 -i s2.mp3 -i s3.mp3 -i s4.mp3 -i s5.mp3 -i s6.mp3 -i s7.mp3 -i s8.mp3 -i s9.mp3 \
 -filter_complex "[0:a]volume=0.5[m];\
[1]adelay=500|500[a1];[2]adelay=9940|9940[a2];[3]adelay=15460|15460[a3];[4]adelay=20500|20500[a4];\
[5]adelay=27380|27380[a5];[6]adelay=32520|32520[a6];[7]adelay=39360|39360[a7];[8]adelay=47200|47200[a8];[9]adelay=55000|55000[a9];\
[m][a1][a2][a3][a4][a5][a6][a7][a8][a9]amix=inputs=10:normalize=0[out]" \
 -map 0:v -map "[out]" -c:v copy -c:a aac -b:a 192k leyla-qasim-final.mp4
