"""One film look for every photo: warm highlights, navy shadows, halation, grain, vignette.
Reads assets/photos/slide-NN.png, writes source/.graded/slide-NN.png. Originals are never changed."""
import json, pathlib
import numpy as np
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
    a = np.asarray(im, np.float32) / 255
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
    noise = np.asarray(Image.fromarray(noise, "F").filter(ImageFilter.GaussianBlur(0.6)))
    a += (noise * g["grain"] / 255 * (1.2 - lum[..., 0]))[..., None]
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out / f"slide-{s['n']}.png")
    print("graded", s["n"])
