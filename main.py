import os
import torch
from diffusers import StableDiffusionPipeline, DDPMScheduler
from diffusers.utils import logging

logging.set_verbosity_error()

base_model_path = os.path.expanduser(
    "~/Models/HuggingFace/stable-diffusion-v1-5/451f4fe16113bff5a5d2269ed5ad43b0592e9a14"
)
lora_path = os.path.expanduser(
    "lora/final.safetensors"
)

output_dir = "lora_images"
os.makedirs(output_dir, exist_ok=True)

#select hardware
if torch.backends.mps.is_available():
    device = "mps"
    torch_dtype = torch.float16
else:
    device = "cpu"
    torch_dtype = torch.float32

#diffusion scheduler to match what it was trained on
scheduler = DDPMScheduler.from_pretrained(base_model_path, subfolder="scheduler")

#build pipeline
pipe = StableDiffusionPipeline.from_pretrained(
    base_model_path,
    torch_dtype=torch_dtype,
    safety_checker=None,
    scheduler=scheduler
)
pipe = pipe.to(device)

pipe.load_lora_weights(lora_path, scale=1.0)

#prompt
type1 = input("Type 1: ").strip().lower()
type2 = input("Type 2 (press enter to skip): ").strip().lower()
description = input("Description: ").strip().lower()
if not type2:
    core_prompt = type1 + " type, " + description
else:
    core_prompt = type1 + " and " + type2 + " type, " + description
prompt = core_prompt + ", centered" + ", anime style" + ", white background"
print(prompt)

#inference
scale = 10
if device == "mps":
    with torch.autocast("mps"):
        image = pipe(prompt, guidance_scale=scale).images[0]
else:
    image = pipe(prompt, guidance_scale=scale).images[0]

existing_files = os.listdir(output_dir)
numbers = [
    int(f.split("_")[-1].split(".")[0])
    for f in existing_files
    if f.startswith("lora_image_") and f.endswith(".png")
]
next_index = max(numbers) + 1 if numbers else 1
output_path = os.path.join(output_dir, f"lora_image_{next_index}.png")
image.save(output_path)

# text file from inference
txt_output_path = os.path.join(output_dir, f"lora_image_{next_index}.txt")
with open(txt_output_path, "w") as f:
    f.write(core_prompt)

print(f"Saved image as {output_path}")
print(f"Saved prompt as {txt_output_path}")