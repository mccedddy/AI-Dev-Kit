import os
import hashlib

folder = input("Folder to check duplicates: ").strip()

# --- Helper ---
def get_file_hash(path):
    """Compute MD5 hash of file"""
    hash_md5 = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

# --- Main ---
hashes = {}
duplicates = []

for filename in os.listdir(folder):
    path = os.path.join(folder, filename)
    if not os.path.isfile(path):
        continue
    file_hash = get_file_hash(path)

    if file_hash in hashes:
        duplicates.append(path)
        print(f"Duplicate found: {filename} (same as {hashes[file_hash]})")
    else:
        hashes[file_hash] = filename

# --- Delete duplicates ---
for dup in duplicates:
    os.remove(dup)
    print(f"Deleted duplicate: {dup}")

print(f"\nDone. Removed {len(duplicates)} duplicates from {folder}.")