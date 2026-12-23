# کڵاشەکەی باپیرە · ڕەچەڵەک

فیلمێکی ستوونیی ٣٠ چرکەیی (1080x1920، 30fps) کە بە Blender و Python دروستکراوە.

| بوخچە | ناوەڕۆک |
|---|---|
| `final/` | فیلمی کۆتایی (MP4) |
| `renders/` | وێنەکانی ڕێندەر (تەنها ڤیدیۆکان لە گیتدان) |
| `blend/` | فایلەکانی Blender بۆ هەر دیمەنێک |
| `src/` | هەموو کۆدەکان |
| `assets/` | نەخشی قوماش، وێنە و مۆدێلی لەش (CC0) |
| `audio/` | دەنگ و مۆسیقا |
| `docs/` | لیستی دیمەنەکان، سەرچاوەکان، کاتی ڕێندەر |

## دووبارە دروستکردنەوە
```bash
python src/textiles.py                 # نەخشی قوماش
bash src/bakeall.sh elder dadx womx manx womy leadx womz many drum pipe clapf clapm sitm   # سیمولەیشنی جل
python src/arc.py dadx manx many leadx womx womy womz   # ڕیزکردنی هەڵپەڕکێ لەسەر نیوە بازنە
bash src/farm.sh 4 5 6 1 2 3           # ڕێندەری کۆتایی
python src/audio_el.py                 # تێکەڵکردنی دەنگ
python src/post.py --out final/picture.mp4   # ڕەنگ، تیشک، دەنکە و نووسین
```

فایلی فۆنتەکە (Rabar 038) و کاشی سیمولەیشنەکان (چەند گێگابایتێک) لە گیتدا نین. `blend/shot2_set.blend` و `blend/shot3_set.blend` تەنها دیمەن و شوێنەکەیان تێدایە؛ فایلە تەواوەکان بە کەسەکانەوە لە ١٠٠ مێگابایت گەورەترن و گیتهەب وەریان ناگرێت. کۆدەکانی `src/` بە تەواوی دروستیان دەکەنەوە.
