#!/usr/bin/env python3
"""
Simple grader helper: verify the repository's generated front-page PNG and copy it to the
output directory. Intended to be run by the grader to validate that entry.png exists,
is a PNG of the exact expected size (1024x1024) and not too large, then copy it out.
"""
import os
import sys
import struct
import shutil

# PNG signature (8 bytes)
PNG_SIG = b"\x89PNG\r\n\x1a\n"

MAX_BYTES = 1024 * 1024  # 1 MiB
EXPECTED_W = 1024
EXPECTED_H = 1024


def check_png(path):
    """Open path, validate PNG signature and IHDR width/height.

    Returns (True, message) on success or (False, error_message) on failure.
    """
    try:
        with open(path, 'rb') as f:
            sig = f.read(8)
            if sig != PNG_SIG:
                return False, f'bad-signature: expected PNG signature, got {sig!r}'
            # Read next 8 bytes: length (4) + chunk type (4)
            hdr = f.read(8)
            if len(hdr) < 8:
                return False, 'truncated: cannot read first chunk header'
            length, ctype = struct.unpack('>I4s', hdr)
            if ctype != b'IHDR':
                return False, f'first-chunk-not-ihdr: got {ctype!r}'
            if length < 13:
                return False, f'ihdr-too-small: length {length}'
            ihdr = f.read(length)
            if len(ihdr) < length:
                return False, 'truncated: ihdr data short'
            # IHDR: width (4), height (4)
            w, h = struct.unpack('>II', ihdr[:8])
            # file size
        st = os.stat(path)
        size = st.st_size
        if size > MAX_BYTES:
            return False, f'too-large: {size} bytes > {MAX_BYTES} limit'
        if w != EXPECTED_W or h != EXPECTED_H:
            return False, f'bad-dimensions: {w}x{h} vs expected {EXPECTED_W}x{EXPECTED_H}'
        return True, f'ok {w}x{h} {size} bytes'
    except FileNotFoundError:
        return False, 'not-found: entry.png missing'
    except Exception as e:
        return False, f'exception: {e!r}'


def main():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    entry = os.path.join(repo_dir, 'entry.png')
    ok, msg = check_png(entry)
    if not ok:
        print('ERROR', msg)
        return 1
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    try:
        os.makedirs(out_dir, mode=0o755, exist_ok=True)
    except Exception as e:
        print('ERROR', 'mkdir-failed', repr(e))
        return 1
    dest = os.path.join(out_dir, 'entry.png')
    try:
        shutil.copy2(entry, dest)
        os.chmod(dest, 0o644)
    except Exception as e:
        print('ERROR', 'copy-failed', repr(e))
        return 1
    print('COPIED', dest, msg)
    return 0


if __name__ == '__main__':
    sys.exit(main())
