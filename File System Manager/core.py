import os
import hashlib

def hash_file(path):
    sha256 = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(65536), b''):
            sha256.update(block)
    return sha256.hexdigest()

def scan_duplicates(directory, progress_callback):
    hashes = {}
    total_files = sum(len(files) for _, _, files in os.walk(directory))
    processed = 0
    for root, _, files in os.walk(directory):
        for f in files:
            processed += 1
            fp = os.path.join(root, f)
            try:
                h = hash_file(fp)
                if h in hashes:
                    hashes[h].append(fp)
                else:
                    hashes[h] = [fp]
            except Exception:
                pass
            if processed % 10 == 0:
                progress_callback(processed, total_files)
    progress_callback(total_files, total_files)
    return {k: v for k, v in hashes.items() if len(v) > 1}

def scan_storage(directory, progress_callback):
    sizes = {}
    total_dirs = sum(1 for _ in os.walk(directory))
    processed = 0
    for root, _, files in os.walk(directory):
        processed += 1
        size = 0
        for f in files:
            fp = os.path.join(root, f)
            try:
                size += os.path.getsize(fp)
            except Exception:
                pass
        sizes[root] = size
        if processed % 5 == 0:
            progress_callback(processed, total_dirs)
    progress_callback(total_dirs, total_dirs)
    return sizes
