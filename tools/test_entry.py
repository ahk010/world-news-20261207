#!/usr/bin/env python3
"""Check entry.png: 1024x1024, at most 1 MiB, and the same bytes on two compose runs."""
import hashlib
import os
import subprocess
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PNG = os.path.join(ROOT, 'entry.png')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def run_compose():
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'compose.py')], check=True, cwd=ROOT)


def main():
    run_compose()
    first = sha256(PNG)
    run_compose()
    second = sha256(PNG)
    size = os.path.getsize(PNG)
    im = Image.open(PNG)
    checks = [
        ('dimensions 1024x1024', im.size == (1024, 1024)),
        ('size <= 1 MiB', size <= 1024 * 1024),
        ('two runs identical', first == second),
    ]
    print('sha256', first)
    print('size', size, 'bytes', '| dims', im.size)
    for name, ok in checks:
        print(('PASS ' if ok else 'FAIL ') + name)
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
