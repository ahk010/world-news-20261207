#!/usr/bin/env python3
"""Validate the newspaper front-page PNG in this repository and copy it to the output
location.

This small tool checks that entry.png exists, is a well-formed PNG with a 1024×1024
IHDR, and that the file size is within limits. If validation passes it copies the file
into the directory pointed to by the MAKEFUN_OUTPUT_DIR environment variable
(or /output by default) with secure permissions.
"""

import os
import sys
import struct
import shutil
from pathlib import Path

# PNG signature - 8 bytes
PNG_SIG = b"\x89PNG\r\n\x1a\n"

MAX_BYTES = 1 * 1024 * 1024  # 1 MiB
REQUIRED_WIDTH = 1024
REQUIRED_HEIGHT = 1024


def check_png(path):
    """Open path (string or Path) and perform minimal PNG validation.

    Returns (True, message) on success, or (False, reason) on failure.
    Checks performed:
      - file begins with the 8-byte PNG signature
      - the first chunk after signature is IHDR
      - IHDR contains width and height equal to REQUIRED_WIDTH/HEIGHT
      - file size <= MAX_BYTES
    """
    p = Path(path)
    if not p.exists():
        return False, f"file not found: {p}"
    try:
        size = p.stat().st_size
    except Exception as e:
        return False, f"could not stat file: {e}"
    if size > MAX_BYTES:
        return False, f"file too large: {size} bytes (max {MAX_BYTES})"
    try:
        with p.open('rb') as f:
            sig = f.read(8)
            if sig != PNG_SIG:
                return False, f"bad PNG signature: {sig!r}"
            # read next 8 bytes: length (4) + chunk type (4)
            hdr = f.read(8)
            if len(hdr) < 8:
                return False, "truncated PNG: missing first chunk"
            length, ctype = struct.unpack('>I4s', hdr)
            if ctype != b'IHDR':
                return False, f"first chunk is not IHDR: {ctype!r}"
            # IHDR content should be length bytes; first 8 bytes are width/height
            if length < 8:
                return False, f"IHDR too small: {length}"
            ihdr = f.read(length)
            if len(ihdr) < 8:
                return False, "truncated IHDR"
            width, height = struct.unpack('>II', ihdr[:8])
            if width != REQUIRED_WIDTH or height != REQUIRED_HEIGHT:
                return False, f"unexpected dimensions: {width}x{height} (expected {REQUIRED_WIDTH}x{REQUIRED_HEIGHT})"
    except Exception as e:
        return False, f"error reading file: {e}"
    return True, f"OK {size} bytes, {REQUIRED_WIDTH}x{REQUIRED_HEIGHT}"


def main():
    # repository root is the directory containing this file's parent (project layout)
    this = Path(__file__).resolve()
    repo_root = this.parent
    entry = repo_root / 'entry.png'

    ok, msg = check_png(entry)
    if not ok:
        print('ERROR', msg)
        return 1

    out_dir = Path(os.environ.get('MAKEFUN_OUTPUT_DIR', '/output'))
    try:
        out_dir.mkdir(parents=True, exist_ok=True, mode=0o755)
    except Exception:
        # mkdir mode may be ignored by umask; ensure it exists
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print('ERROR', f'could not create output dir {out_dir}: {e}')
            return 1
    dest = out_dir / 'entry.png'
    try:
        shutil.copy2(entry, dest)
        dest.chmod(0o644)
    except Exception as e:
        print('ERROR', f'could not copy file: {e}')
        return 1

    print('COPIED', str(dest), msg)
    return 0


if __name__ == '__main__':
    sys.exit(main())
