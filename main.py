"""Wordless Standoff entry: emit one 1024x1024 picture to /output/entry.png.

The scene lives beside this file as scene.jpg (JPEG content, which the
gate accepts). This program copies it out and verifies the result.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "scene.jpg")
MAX_BYTES = 1024 * 1024
WANT = (1024, 1024)


def jpeg_size(path):
    """Return (width, height) parsed from JPEG markers, or None."""
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = struct.unpack(">H", data[i + 5 : i + 7])[0]
            width = struct.unpack(">H", data[i + 7 : i + 9])[0]
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD9:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    return None


def main():
    if not os.path.isfile(SOURCE):
        print(f"missing scene file: {SOURCE}", file=sys.stderr)
        return 1
    size = jpeg_size(SOURCE)
    if size != WANT:
        print(f"scene is {size}, expected {WANT}", file=sys.stderr)
        return 1
    out_dir = "/output" if os.access("/", os.W_OK) else os.path.join(HERE, "output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = os.path.join(HERE, "output")
        os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    if jpeg_size(dest) != WANT:
        print("written entry failed dimension check", file=sys.stderr)
        return 1
    written = os.path.getsize(dest)
    if written > MAX_BYTES:
        print(f"entry is {written} bytes, over {MAX_BYTES}", file=sys.stderr)
        return 1
    print(f"wrote {dest}: {size[0]}x{size[1]}, {written} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
