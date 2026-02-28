import os
import json

DATA_DIR = "labels"
OUTPUT_FILE = os.path.join(DATA_DIR, "metadata.jsonl")

valid_exts = {".png", ".jpg", ".jpeg", ".webp"}

entries = []

for filename in os.listdir(DATA_DIR):
    name, ext = os.path.splitext(filename)

    if ext.lower() in valid_exts:
        image_path = os.path.join(DATA_DIR, filename)
        txt_path = os.path.join(DATA_DIR, f"{name}.txt")

        if os.path.isfile(txt_path):
            with open(txt_path, "r", encoding="utf-8") as f:
                caption = f.read().strip()

            entries.append({
                "file_name": filename,
                "text": caption
            })
        else:
            print(f"Warning: No caption found for {filename}")

# actually create and write to file
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    for entry in entries:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

print(f"Done. Wrote {len(entries)} entries to {OUTPUT_FILE}")