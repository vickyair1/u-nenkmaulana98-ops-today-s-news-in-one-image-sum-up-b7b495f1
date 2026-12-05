#!/usr/bin/env python3
"""Today's News in One Image — entrypoint.

Ships the Sunday front page rendered by draw.py: reads entry.png
beside this file, verifies the PNG signature and the size caps,
and writes the identical bytes into the output directory.
Standard library only, so the run needs no third-party packages.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
DST = os.path.join(DST_DIR, "entry.png")
MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024


def png_size(blob):
    if len(blob) < 24 or blob[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG")
    if blob[12:16] != b"IHDR":
        raise SystemExit("entry.png lacks an IHDR chunk")
    return struct.unpack(">II", blob[16:24])


def main():
    with open(SRC, "rb") as fh:
        blob = fh.read()
    if len(blob) > MAX_BYTES:
        raise SystemExit("entry.png exceeds the 1 MiB cap")
    width, height = png_size(blob)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit("entry.png exceeds the 1024px side cap")
    os.makedirs(DST_DIR, exist_ok=True)
    with open(DST, "wb") as fh:
        fh.write(blob)
    os.chmod(DST, 0o644)
    with open(DST, "rb") as fh:
        if fh.read() != blob:
            raise SystemExit("output bytes differ from entry.png")
    sys.stderr.write(f"wrote {DST} ({len(blob)} bytes, {width}x{height})\n")


if __name__ == "__main__":
    main()
