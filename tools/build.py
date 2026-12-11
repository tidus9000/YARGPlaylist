"""Merge popularity scores into songs.json and inline the library into index.html.

Each song becomes [title, artist, year|null, genre, source, popularity].
popularity = Deezer rank / 1000, so 0..1000 (0 = not found on Deezer).

Usage: python tools/build.py
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
songs = json.loads((ROOT / 'songs.json').read_text(encoding='utf-8'))
cache_file = ROOT / 'tools' / 'popularity-cache.json'
cache = json.loads(cache_file.read_text(encoding='utf-8')) if cache_file.exists() else {}

for s in songs:
    del s[5:]
    s.append(round(cache.get(f'{s[0]}|{s[1]}', 0) / 1000))

data = json.dumps(songs, ensure_ascii=False, separators=(',', ':'))
(ROOT / 'songs.json').write_text(data, encoding='utf-8')

page = ROOT / 'index.html'
html = page.read_text(encoding='utf-8', newline='')  # keep the file's line endings
js = data.replace('</', '<\\/')
html, n = re.subn(r'const SONGS=\[.*?\];(?=\r?\n)', lambda m: f'const SONGS={js};', html, count=1, flags=re.S)
assert n == 1, 'SONGS line not found in index.html'
page.write_text(html, encoding='utf-8', newline='')
print(f'{len(songs)} songs, {sum(1 for s in songs if s[5])} with a popularity score')
