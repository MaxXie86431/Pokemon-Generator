import csv
import os

CSV_PATH = "data.csv"
OUTPUT_DIR = "tlabels" 

os.makedirs(OUTPUT_DIR, exist_ok=True)

def clean(text):
    return text.strip().lower()

with open(CSV_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row in reader:
        image_path = row["Image Path"]
        type1 = clean(row["Type 1"])
        type2 = clean(row["Type 2"])
        description = clean(row["Description"])

        #checks
        if not image_path or not os.path.exists(image_path):
            print(f"Skipping missing image: {image_path}")
            continue

        if type2 and type2 != "none":
            type_part = f"{type1} and {type2}"
        else:
            type_part = f"{type1}"

        # formatting
        caption = f"{type_part} type, {description}, centered, anime style, white background"

        # match names
        base_name = os.path.splitext(os.path.basename(image_path))[0]
        txt_path = os.path.join(OUTPUT_DIR, base_name + ".txt")

        with open(txt_path, "w", encoding="utf-8") as txt_file:
            txt_file.write(caption)

        print(f"Created: {txt_path}")

print("Done generating captions.")