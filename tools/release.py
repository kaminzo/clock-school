#!/usr/bin/env python3
"""Run after editing the app: gives the offline cache a new name so devices fetch the new version.
Usage: python3 tools/release.py"""
import hashlib, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
h = hashlib.sha1()
for f in ['index.html', 'manifest.webmanifest']:
    h.update((root / f).read_bytes())
sw = root / 'sw.js'
text = sw.read_text()
new, n = re.subn(r"const CACHE='clock-school-[0-9a-f]+';", f"const CACHE='clock-school-{h.hexdigest()[:8]}';", text)
assert n == 1, 'CACHE line not found in sw.js'
sw.write_text(new)
print('sw.js cache name:', h.hexdigest()[:8])
