"""Make the photographs locally with an open model (CPU). No paid API.
  python3 source/generate.py 00            # identity portrait (face reference)
  python3 source/generate.py 01 02 03      # scenes; add --seeds 3 for more candidates
Candidates go to source/.candidates/; copy the chosen one to assets/photos/slide-NN.png."""
import argparse, json, os, pathlib, time
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # plain HTTPS downloads
import torch
from PIL import Image
from diffusers import StableDiffusionXLPipeline, DPMSolverSDEScheduler, DPMSolverMultistepScheduler
from transformers import CLIPVisionModelWithProjection

root = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((root / "source/prompts.json").read_text())
ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="+"); ap.add_argument("--seeds", type=int, default=1)
a = ap.parse_args()
dt = torch.bfloat16
face_path = root / "assets/photos/identity.png"
use_face = face_path.exists() and any(cfg["scenes"][i]["face"] for i in a.ids)
kw = {}
if use_face:
    kw["image_encoder"] = CLIPVisionModelWithProjection.from_pretrained("h94/IP-Adapter", subfolder="models/image_encoder", torch_dtype=dt)
pipe = StableDiffusionXLPipeline.from_pretrained(cfg["model"], variant="fp16", torch_dtype=dt, **kw)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, algorithm_type="sde-dpmsolver++", use_karras_sigmas=True)
if use_face:
    pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models", weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors", image_encoder_folder=None)
pipe.vae.enable_tiling()
pipe.set_progress_bar_config(disable=True)
out = root / "source/.candidates"; out.mkdir(exist_ok=True)
face = Image.open(face_path).convert("RGB") if use_face else None
for i in a.ids:
    s = cfg["scenes"][i]
    n_tok = len(pipe.tokenizer(s["prompt"]).input_ids)
    if n_tok > 77: print("WARNING prompt truncated", i, n_tok)
    for k in range(a.seeds):
        seed = s["seed"] + 100 * k
        extra = {}
        if use_face:
            pipe.set_ip_adapter_scale(s["face"]); extra["ip_adapter_image"] = face
        t = time.time()
        im = pipe(s["prompt"], negative_prompt=cfg["negative"], width=cfg["size"][0], height=cfg["size"][1],
                  num_inference_steps=cfg["steps"], guidance_scale=cfg["guidance"],
                  generator=torch.Generator().manual_seed(seed), **extra).images[0]
        im.save(out / f"slide-{i}-{seed}.png")
        print(i, seed, f"{time.time() - t:.0f}s", flush=True)
