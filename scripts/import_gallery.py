#!/usr/bin/env python3
"""Download the 22 public Flickr gallery photographs at available web resolution.

Existing valid JPEGs are kept unless --replace. No commit, upload, or publishing
occurs in this script. The gallery's source page is recorded in _data/gallery.json.
"""
import argparse
import concurrent.futures
import hashlib
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "_data/gallery.json").read_text(encoding="utf-8"))

def jpeg_dimensions(payload):
    """Read JPEG SOF markers without changing or decoding the image."""
    if len(payload) < 1024 or not payload.startswith(b"\xff\xd8") or not payload.rstrip(b"\x00").endswith(b"\xff\xd9"):
        return None
    index = 2
    while index < len(payload) - 3:
        if payload[index] != 255:
            return None
        while index < len(payload) and payload[index] == 255:
            index += 1
        if index >= len(payload):
            return None
        marker = payload[index]
        index += 1
        if marker in (0xD9, 0xDA):
            return None
        if marker in (0x01, 0xD8, *range(0xD0, 0xD8)):
            continue
        length = int.from_bytes(payload[index:index+2], "big")
        if length < 2 or index + length > len(payload):
            return None
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF) and length >= 7:
            height = int.from_bytes(payload[index+3:index+5], "big")
            width = int.from_bytes(payload[index+5:index+7], "big")
            return (width, height) if min(width, height) >= 100 else None
        index += length
    return None

def checked(path):
    if not path.is_file():
        return None
    return jpeg_dimensions(path.read_bytes())

def download(photo, replace=False):
    output = ROOT / photo["file"].lstrip("/")
    existing = checked(output)
    if existing and not replace:
        return f"Already present: {output.name} ({existing[0]} × {existing[1]})"
    output.parent.mkdir(parents=True, exist_ok=True)
    display = photo["source"]
    # Flickr's public standard large (_b) and medium 640 (_z) sizes use the
    # same photo-ID URL stem. Prefer these, falling back to the observed display URL.
    stem = re.sub(r"(?:_[a-z])?\.jpg$", "", display)
    urls = list(dict.fromkeys([stem + "_b.jpg", stem + "_z.jpg", display]))
    errors = []
    for url in urls:
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "TrinhPHAN-gallery-import/1.0"})
            with urllib.request.urlopen(request, timeout=25) as response:
                payload = response.read(20_000_001)
            dimensions = jpeg_dimensions(payload)
            if len(payload) > 20_000_000 or not dimensions:
                raise ValueError("Response was not a valid web-size JPEG")
            if existing and max(dimensions) < max(existing):
                return f"Kept larger original local copy: {output.name}"
            temporary = output.with_suffix(".jpg.part")
            temporary.write_bytes(payload)
            temporary.replace(output)
            return f"Downloaded: {output.name} ({dimensions[0]} × {dimensions[1]}, {len(payload):,} bytes)"
        except (OSError, urllib.error.URLError, ValueError) as exc:
            errors.append(str(exc))
    if existing:
        return f"Kept existing: {output.name} (download failed: {'; '.join(errors)})"
    return f"Missing: {output.name} ({'; '.join(errors)})"

def verify():
    valid = 0
    hashes = set()
    for photo in manifest:
        path = ROOT / photo["file"].lstrip("/")
        dimensions = checked(path)
        if not dimensions:
            print(f"Missing/invalid: {path.name}")
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in hashes:
            print(f"Duplicate image data: {path.name}")
            continue
        hashes.add(digest)
        valid += 1
        print(f"OK: {path.name} ({dimensions[0]} × {dimensions[1]})")
    print(f"{valid}/{len(manifest)} unique valid local gallery JPEGs")
    return 0 if valid == len(manifest) else 1

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replace", action="store_true", help="Try downloading a larger public version of existing images")
    parser.add_argument("--check", action="store_true", help="Verify existing files only; no internet access")
    args = parser.parse_args()
    if not args.check:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            for status in executor.map(lambda photo: download(photo, args.replace), manifest):
                print(status, flush=True)
    return verify()

if __name__ == "__main__":
    sys.exit(main())
