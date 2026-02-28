import os
import sys

OUTPUT_DIR = "/app/output"
MODEL_CONTAINER_PATH = "/root/Models/HuggingFace/stable-diffusion-v1-5/451f4fe16113bff5a5d2269ed5ad43b0592e9a14"
DEFAULT_MODEL_DIR = "/app/models/stable-diffusion-v1-5"

def setup_output():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    app_path = "/app/lora_images"
    if os.path.islink(app_path):
        os.remove(app_path)
    os.symlink(OUTPUT_DIR, app_path)
    print("\nOutput folder is ready, images will be saved there")

def setup_model():
    model_path = os.environ.get("MODEL_PATH")
    
    if model_path:
        print(f"\nUsing provided model from {model_path}")
        source = model_path
    else:
        if os.path.exists(os.path.join(DEFAULT_MODEL_DIR, "model_index.json")):
            print(f"\nFound cached model at {DEFAULT_MODEL_DIR}")
            source = DEFAULT_MODEL_DIR
        else:
            print("\nDownloading Stable Diffusion v1.5... this might take a bit")
            from huggingface_hub import snapshot_download
            os.makedirs(DEFAULT_MODEL_DIR, exist_ok=True)
            snapshot_download(
                repo_id="stable-diffusion-v1-5/stable-diffusion-v1-5",
                local_dir=DEFAULT_MODEL_DIR
            )
            print("\nDownload complete")
            source = DEFAULT_MODEL_DIR
    
    os.makedirs(os.path.dirname(MODEL_CONTAINER_PATH), exist_ok=True)
    if os.path.islink(MODEL_CONTAINER_PATH):
        os.remove(MODEL_CONTAINER_PATH)
    os.symlink(source, MODEL_CONTAINER_PATH)
    print("\nModel path is set up")

def main():
    if not os.path.exists(OUTPUT_DIR):
        print("\nError: Output directory not mounted at", OUTPUT_DIR)
        print("\nUsage:")
        print("  docker run -it -v /path/to/output:/app/output pokemon-diffusion")
        print("\nWith existing model:")
        print("  docker run -it -v /path/to/output:/app/output -v /path/to/model:/model:ro -e MODEL_PATH=/model pokemon-diffusion")
        sys.exit(1)
    
    setup_output()
    setup_model()
    
    print("\nStarting main.py ...")
    os.execvp("python", ["python", "main.py"])

if __name__ == "__main__":
    main()