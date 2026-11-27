#!/usr/bin/env python3
"""Write entry.png to the output directory, after verifying the PNG.

Standard library only — no Pillow, no network. Usage:
    python3 main.py [output_dir]      (default: /output)

Verifies PNG magic, every chunk's CRC, IHDR size (<= 1024x1024) and
total size (<= 1 MiB), then copies the file and re-verifies the copy.
Exits 0 on success, 1 on any failure. Never removes the output
directory itself; only files inside it are written.
"""
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
LIMIT_BYTES = 1024 * 1024
LIMIT_SIDE = 1024
SIGNATURE = b"\x89PNG\r\n\x1a\n"


def die(message):
    print("FAIL:", message, file=sys.stderr)
    return 1


def iter_chunks(blob):
    """Yield (kind, body) for each chunk, checking CRCs as we go."""
    if len(blob) < 8 or blob[:8] != SIGNATURE:
        raise ValueError("not a PNG (bad signature)")
    pos = 8
    while pos < len(blob):
        if pos + 8 > len(blob):
            raise ValueError("chunk header cut short at %d" % pos)
        size = struct.unpack(">I", blob[pos:pos + 4])[0]
        kind = blob[pos + 4:pos + 8]
        start = pos + 8
        end = start + size
        if end + 4 > len(blob):
            raise ValueError("chunk %r cut short" % kind)
        want = struct.unpack(">I", blob[end:end + 4])[0]
        got = zlib.crc32(kind + blob[start:end]) & 0xFFFFFFFF
        if want != got:
            raise ValueError("CRC mismatch in chunk %r" % kind)
        yield kind, blob[start:end]
        pos = end + 4


def dimensions_of(path):
    """Return (width, height) of a verified PNG, or raise ValueError."""
    with open(path, "rb") as handle:
        blob = handle.read()
    if len(blob) > LIMIT_BYTES:
        raise ValueError("file is %d bytes, over the 1 MiB limit" % len(blob))
    width = height = None
    closed = False
    for kind, body in iter_chunks(blob):
        if kind == b"IHDR":
            if len(body) != 13:
                raise ValueError("IHDR is %d bytes, expected 13" % len(body))
            width, height = struct.unpack(">II", body[:8])
            if width > LIMIT_SIDE or height > LIMIT_SIDE:
                raise ValueError("image is %dx%d, over 1024x1024"
                                 % (width, height))
        elif kind == b"IEND":
            closed = True
    if width is None:
        raise ValueError("no IHDR chunk found")
    if not closed:
        raise ValueError("no IEND chunk found")
    return width, height


def main(out_dir):
    if not os.path.isfile(SOURCE):
        return die("entry.png missing beside main.py: %s" % SOURCE)
    try:
        width, height = dimensions_of(SOURCE)
    except (OSError, ValueError) as exc:
        return die(str(exc))
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(SOURCE, "rb") as src, open(target, "wb") as dst:
        dst.write(src.read())
    try:
        dimensions_of(target)
    except (OSError, ValueError) as exc:
        return die("copied file failed verification: %s" % exc)
    print("OK: %s (%dx%d, %d bytes)"
          % (target, width, height, os.path.getsize(target)))
    return 0


if __name__ == "__main__":
    dest = sys.argv[1] if len(sys.argv) > 1 else "/output"
    sys.exit(main(dest))
