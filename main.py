#!/usr/bin/env python3
"""Entry program: validate the committed front page and write it to /output/entry.png."""
import os
import shutil
import sys

PNG_SIG = b"\x89PNG\r\n\x1a\n"


def check_png(path):
    with open(path, 'rb') as f:
        if f.read(8) != PNG_SIG:
            return False, 'bad signature'
        f.read(4)
        if f.read(4) != b'IHDR':
            return False, 'no IHDR'
        ihdr = f.read(13)
    w = int.from_bytes(ihdr[0:4], 'big')
    h = int.from_bytes(ihdr[4:8], 'big')
    size = os.path.getsize(path)
    if (w, h) != (1024, 1024):
        return False, f'bad dimensions {w}x{h}'
    if size > 1024 * 1024:
        return False, f'too large: {size} bytes'
    return True, f'{w}x{h}, {size} bytes'


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(root, 'entry.png')
    ok, msg = check_png(src)
    if not ok:
        print('ERROR', msg)
        return 1
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(outdir, mode=0o755, exist_ok=True)
    dst = os.path.join(outdir, 'entry.png')
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    print('COPIED', dst, msg)
    return 0


if __name__ == '__main__':
    sys.exit(main())
