# Pokemon Diffusion

Generate Pokemon-style images using Stable Diffusion with LoRA.

## Docker Usage

**Build:**
```bash
docker build -t pokemon-diffusion .
```

**Run with existing model:**
```bash
docker run -it \
  -v ~/output:/app/output \
  -v ~/Models/HuggingFace/stable-diffusion-v1-5/451f4fe16113bff5a5d2269ed5ad43b0592e9a14:/model:ro \
  -e MODEL_PATH=/model \
  pokemon-diffusion
```

**Run (auto-downloads model):**
```bash
docker run -it -v ~/output:/app/output pokemon-diffusion
```

## Files

| File | Description |
|------|-------------|
| `main.py` | Image generation script (interactive prompts) |
| `entrypoint.py` | Docker entrypoint - sets up model symlinks and output directory |
| `lora/` | LoRA weights for fine-tuned generation |
| `utils/label.py` | Generate text captions from CSV |
| `utils/metadata.py` | Create metadata.jsonl for training |
| `scrape.py` | **Host only** - requires Chrome (undetected-chromedriver) |

## Output

Generated images save to ~/output
