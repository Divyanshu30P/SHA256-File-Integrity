import hashlib
import json
from pathlib import Path

BASELINE_FILE = Path("SHA256-File-Integrity/baseline.json")
TARGET_FOLDER = Path("SHA256-File-Integrity/test_folder")   

def hash_file(path):
    hasher = hashlib.sha256()
    try:
        with open(path, "rb") as data:
            while True:
                chunk  = data.read(4096)
                if not chunk:
                    break
                hasher.update(chunk)
        return hasher.hexdigest()
    except OSError as e:
        print(f"[ERROR] Could not read {path}: {e}")
        return None

def load_baseline():
    if BASELINE_FILE.exists():
        try:
            with open(BASELINE_FILE, "r", encoding="utf  -  8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            print(f"[WARNING] Could not read baseline file, starting fresh: {e}")
    return {}

def save_baseline(hashes):
    with open(BASELINE_FILE, "w", encoding="utf-8") as f:
        json.dump(hashes, f, indent=4)

def main():
    if not TARGET_FOLDER.exists() or not TARGET_FOLDER.is_dir():
        print(f"Folder not found: {TARGET_FOLDER}")
        return

    old_hashes = load_baseline()
    current_hashes =  {}
    for item in sorted(TARGET_FOLDER.iterdir()):
        if item.is_file():
            file_hash  = hash_file(item)
            if file_hash:
                current_hashes[item.name] = file_hash  

 
    if not old_hashes:
        save_baseline(current_hashes)
        print("Baseline created! Run the script again after modifying a file to detect changes.\n")
        for filename, h in current_hashes.items():
            print(f"[BASELINE] {filename}: {h}")
        return
    print("--- Integrity Check Results ---")
    for filename, new_hash in current_hashes.items():
        if filename not in old_hashes:
            print(f"[NEW FILE]  {filename}: {new_hash}")
        elif old_hashes[filename] == new_hash: 
            print(f"[OK]        {filename}: Unchanged")
        else:
            print(f"[MODIFIED]  {filename}")
            print(f"            Old: {old_hashes[filename]}")
            print(f"            New: {new_hash}")
    for filename in old_hashes:
        if filename not in current_hashes:
            print(f"[DELETED]   {filename} is missing from {TARGET_FOLDER.name}!")

  

if __name__ == "__main__":
    main()