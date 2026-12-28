"""sRGB-tagged PNG + JPG, contact sheet, swipe preview, and (only when no photo is missing) the ZIP."""
import json, pathlib, sys, zipfile
from PIL import Image, ImageCms

root = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((root / "source/config.json").read_text())
missing = int(sys.argv[1])
icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
ims = []
for s in cfg["slides"]:
    png = root / f"exports/PNG/slide-{s['n']}.png"
    im = Image.open(png).convert("RGB"); assert im.size == (1080, 1350)
    im.save(png, icc_profile=icc)
    im.save(root / f"exports/JPG/slide-{s['n']}.jpg", quality=cfg["canvas"]["jpgQuality"], subsampling=0, icc_profile=icc)
    ims.append(im)

# RTL reading order: slide 1 at the top right.
sheet = Image.new("RGB", (3 * 540 + 4 * 24, 2 * 675 + 3 * 24), cfg["colors"]["navy"])
for i, im in enumerate(ims):
    col, row = 2 - i % 3, i // 3
    sheet.paste(im.resize((540, 675), Image.LANCZOS), (24 + col * 564, 24 + row * 699))
sheet.save(root / "preview/carousel-preview.jpg", quality=90, icc_profile=icc)

slides = "".join(f'<section><img src="../exports/JPG/slide-{s["n"]}.jpg" alt="{s["text"].replace(chr(10), " ")}"></section>' for s in cfg["slides"])
(root / "preview/index.html").write_text(f'''<!doctype html><html lang="ckb" dir="rtl"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{cfg["title"]}</title>
<style>body{{margin:0;background:{cfg["colors"]["navy"]};display:grid;place-items:center;min-height:100vh}}
main{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;width:min(100vw,calc(92vh * .8));scrollbar-width:none}}
section{{flex:0 0 100%;scroll-snap-align:center}}img{{width:100%;display:block}}
nav{{display:flex;gap:8px;padding:10px}}nav button{{width:9px;height:9px;border-radius:9px;border:0;background:#fff4;padding:0}}nav button.on{{background:{cfg["colors"]["sun"]}}}</style>
<main>{slides}</main><nav></nav>
<script>const m=document.querySelector('main'),n=document.querySelector('nav'),S=[...m.children];let cur=0;
const go=i=>S[Math.max(0,Math.min(S.length-1,i))].scrollIntoView({{behavior:'smooth',inline:'center',block:'nearest'}});
S.forEach((_,i)=>{{const b=document.createElement('button');b.onclick=()=>go(i);n.append(b)}});
const io=new IntersectionObserver(es=>es.forEach(e=>{{if(e.isIntersecting){{cur=S.indexOf(e.target);[...n.children].forEach((b,i)=>b.classList.toggle('on',i===cur))}}}}),{{root:m,threshold:.6}});
S.forEach(s=>io.observe(s));
addEventListener('keydown',e=>{{if(e.key==='ArrowLeft')go(cur+1);if(e.key==='ArrowRight')go(cur-1)}})</script>''')

z = root / "Qaradaghy_University_Journey_designs.zip"
z.unlink(missing_ok=True)
if missing:
    print(f"DRAFT: {missing} photo(s) missing, no ZIP built")
else:
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for d in ("exports/PNG", "exports/JPG", "preview"):
            for p in sorted((root / d).iterdir()):
                f.write(p, p.relative_to(root))
