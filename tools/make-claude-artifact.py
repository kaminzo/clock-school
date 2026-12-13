#!/usr/bin/env python3
"""Makes the Claude artifact version of the app from index.html.
Same code; it loads the fonts from Google Fonts and leaves out the home-screen and offline parts.
Usage: python3 tools/make-claude-artifact.py OUTPUT.html"""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = (root / 'index.html').read_text()
head = re.search(r'<meta name="description".*?<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<style>\n@font-face.*?</style>\n', src, re.S)
assert head, 'standalone head block not found'
gf = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
      '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
      '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Andika:wght@400;700&family=Fredoka:wght@500;600;700&display=swap">\n')
out = src[:head.start()] + gf + src[head.end():]
sw = re.search(r"<script>if\('serviceWorker' in navigator.*?</script>\n", out)
assert sw, 'service worker script not found'
out = out[:sw.start()] + out[sw.end():]
pathlib.Path(sys.argv[1]).write_text(out)
print('wrote', sys.argv[1])
