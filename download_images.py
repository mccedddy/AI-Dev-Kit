from ddgs import DDGS
import requests
import os
from urllib.parse import urlparse
import uuid
import time

# --- User inputs ---
query = input("Search term: ").strip()
num_images = int(input("How many images to download: "))
output_folder = input("Output folder: ").strip()

os.makedirs(output_folder, exist_ok=True)

# --- Helper functions ---
def get_filename_from_url(url):
    path = urlparse(url).path
    name = os.path.basename(path)
    if "." in name:
        return name
    else:
        return str(uuid.uuid4()) + ".jpg"

def file_exists_same_size(path, content_bytes):
    return os.path.exists(path) and os.path.getsize(path) == len(content_bytes)

# --- Main ---
downloaded = 0
attempted = 0
batch_size = 5  # mas maliit = less chance ma-ban
max_retries = 2

fail_streak = 0
max_fail_streak = 5

with DDGS() as ddgs:
    while downloaded < num_images:
        remaining = num_images - downloaded
        fetch_count = min(batch_size, remaining)

        try:
            results = list(ddgs.images(query, max_results=fetch_count))
        except Exception as e:
            print(f"Search error: {e}")
            fail_streak += 1
            time.sleep(3)
            continue

        if not results:
            fail_streak += 1
            print(f"No results (fail streak {fail_streak})")

            if fail_streak >= max_fail_streak:
                print("⚠️ Mukhang na-rate limit ka. Cooling down 15s...")
                time.sleep(15)
                fail_streak = 0

            continue

        fail_streak = 0  # reset pag may results

        for r in results:
            if downloaded >= num_images:
                break

            attempted += 1
            retries = 0

            while retries < max_retries:
                try:
                    img_url = r.get("image")
                    if not img_url:
                        raise Exception("No image URL")

                    response = requests.get(img_url, timeout=10)
                    if response.status_code != 200:
                        raise Exception(f"Bad response ({response.status_code})")

                    filename = get_filename_from_url(img_url)
                    save_path = os.path.join(output_folder, filename)

                    if file_exists_same_size(save_path, response.content):
                        print(f"[{downloaded}/{num_images}] Skipped duplicate: {filename}")
                        break

                    with open(save_path, "wb") as f:
                        f.write(response.content)

                    downloaded += 1
                    print(f"[{downloaded}/{num_images}] Downloaded: {filename}")
                    break

                except Exception as e:
                    retries += 1
                    print(f"[{downloaded}/{num_images}] Retry {retries}: {e}")
                    time.sleep(1)

print("\nDone. Downloaded", downloaded, "images.")