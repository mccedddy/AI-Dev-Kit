import os
import uuid
from PIL import Image
import shutil

source_folder = input("Enter SOURCE folder path: ").strip()
output_folder = source_folder + "_dataset"
prefix = input("Enter filename prefix (example: mechpilot): ").strip()
max_size = int(input("Enter max size (e.g. 512 or 768): ").strip())

caption_input = input("Enter caption for all images (leave blank to skip): ").strip()

supported = [".jpg", ".jpeg", ".png", ".webp"]

# 🔥 create output folder if not exists, or clean it if it exists
if os.path.exists(output_folder):
    print("Cleaning existing output folder...")
    shutil.rmtree(output_folder)

os.makedirs(output_folder, exist_ok=True)
print("Output folder ready:", output_folder)

count = 1

for f in os.listdir(source_folder):
    ext = os.path.splitext(f)[1].lower()

    if ext in supported:
        source_path = os.path.join(source_folder, f)

        try:
            img = Image.open(source_path).convert("RGB")
            width, height = img.size

            # resize logic
            if width >= height:
                new_width = max_size
                new_height = int((max_size / width) * height)
            else:
                new_height = max_size
                new_width = int((max_size / height) * width)

            img = img.resize((new_width, new_height), Image.LANCZOS)

            new_name = f"{prefix}_{count:04d}.png"
            output_path = os.path.join(output_folder, new_name)

            img.save(output_path, "PNG")

            # optional caption
            if caption_input:
                txt_path = os.path.join(output_folder, new_name.replace(".png", ".txt"))
                with open(txt_path, "w", encoding="utf-8") as txt_file:
                    txt_file.write(caption_input)

            print(f"Processed: {f} -> {new_name} ({new_width}x{new_height})")
            count += 1

        except Exception as e:
            print(f"Skipped {f}: {e}")

print("\nDone. Source folder untouched, all images in fresh output folder.")