"""One film look for every photo: warm highlights, navy shadows, halation, grain, vignette.
Reads assets/photos/slide-NN.png, writes source/.graded/slide-NN.png. Originals are never changed."""
import json, pathlib
import numpy as np
import cv2
from PIL import Image, ImageFilter, ImageOps

root = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((root / "source/config.json").read_text())
W, H, g = cfg["canvas"]["width"], cfg["canvas"]["height"], cfg["grade"]
out = root / "source/.graded"; out.mkdir(exist_ok=True)

for i, s in enumerate(cfg["slides"]):
    p = (root / "source" / s["photo"]).resolve()
    if not p.exists():
        continue
    im = ImageOps.fit(Image.open(p).convert("RGB"), (W, H), Image.LANCZOS, centering=tuple(s["focus"]))
    soft = im.filter(ImageFilter.GaussianBlur(1.1))
    im = Image.blend(im, soft, g["soften"])                              # tame digital crispness
    dy = s.get("shiftY", 0)
    if dy:                                                               # move the frame, fill the gap softly
        px = np.asarray(im)
        k, feather = abs(dy), 90
        if dy < 0: px = px[::-1]                                         # work as a downward shift
        padded = np.pad(px, ((k, 0), (0, 0), (0, 0)), mode="symmetric")[:H].astype(np.float32)
        soft_fill = cv2.GaussianBlur(padded, (0, 0), 16)
        t = np.clip((np.arange(H) - k) / feather, 0, 1)[:, None, None]   # 0 = blurred fill, 1 = sharp photo
        px = np.clip(soft_fill * (1 - t) + padded * t, 0, 255).astype(np.uint8)
        im = Image.fromarray(np.ascontiguousarray(px[::-1] if dy < 0 else px))
    a = np.asarray(im, np.float32) / 255
    grey = (a @ [0.299, 0.587, 0.114])[..., None]
    a = grey + (a - grey) * g["saturation"]
    a *= 1 + s.get("warm", 0) * np.array([1.0, 0.25, -0.9])
    lum = (a @ [0.299, 0.587, 0.114])[..., None]
    a += (1 - lum) ** 2 * (np.array([14, 26, 48]) / 255 - a) * 0.22      # navy shadows
    a *= 1 + lum ** 2 * np.array([0.05, 0.005, -0.07])                   # amber highlights
    a = 0.025 + a * 0.955                                                # lifted film blacks
    hi = Image.fromarray((np.clip((lum[..., 0] - 0.72) / 0.28, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
    a += (np.asarray(hi, np.float32) / 255)[..., None] * np.array([1.0, 0.45, 0.2]) * g["halation"]
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2 ** 0.5
    a *= 1 - g["vignette"] * np.clip(r - 0.35, 0, 1)[..., None] ** 1.5 * 2
    noise = np.random.default_rng(1400 + i).normal(0, 1, (H, W)).astype(np.float32)
    noise = cv2.GaussianBlur(noise, (0, 0), 0.6)
    a += (noise * g["grain"] / 255 * (1.2 - lum[..., 0]))[..., None]
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out / f"slide-{s['n']}.png")
    print("graded", s["n"])
