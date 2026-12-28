"""Repaint only the face of chosen photos, guided by assets/photos/identity.png, so it matches across slides.
  python3 source/facefix.py [06]  # reads "facefix" in source/prompts.json, edits assets/photos in place."""
import json, os, pathlib, sys
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
import torch
from PIL import Image, ImageDraw, ImageFilter
from diffusers import StableDiffusionXLImg2ImgPipeline, DPMSolverMultistepScheduler
from transformers import CLIPVisionModelWithProjection

root = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((root / "source/prompts.json").read_text())
dt = torch.bfloat16
enc = CLIPVisionModelWithProjection.from_pretrained("h94/IP-Adapter", subfolder="models/image_encoder", torch_dtype=dt)
pipe = StableDiffusionXLImg2ImgPipeline.from_pretrained(cfg["model"], variant="fp16", torch_dtype=dt, image_encoder=enc)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, algorithm_type="sde-dpmsolver++", use_karras_sigmas=True)
pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models", weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors", image_encoder_folder=None)
pipe.set_progress_bar_config(disable=True)
face = Image.open(root / "assets/photos/identity.png").convert("RGB")
for n, f in cfg["facefix"].items():
    if sys.argv[1:] and n not in sys.argv[1:]:
        continue
    path = root / f"assets/photos/slide-{n}.png"
    im = Image.open(path).convert("RGB")
    x, y, size = f["box"]
    crop = im.crop((x, y, x + size, y + size)).resize((1024, 1024), Image.LANCZOS)
    pipe.set_ip_adapter_scale(f["scale"])
    new = pipe(f["prompt"], negative_prompt=cfg["negative"], image=crop, strength=f["strength"], num_inference_steps=14,
               guidance_scale=1.8, ip_adapter_image=face, generator=torch.Generator().manual_seed(f["seed"])).images[0]
    mask = Image.new("L", (size, size), 0)
    m = int(size * 0.16)
    ImageDraw.Draw(mask).ellipse((m, m, size - m, size - m), fill=255)
    im.paste(new.resize((size, size), Image.LANCZOS), (x, y), mask.filter(ImageFilter.GaussianBlur(size * 0.06)))
    im.save(path)
    print("fixed", n, flush=True)
