"""Look up a popularity score for every song in songs.json using Deezer's public search API.

Deezer returns a `rank` per track (0..~1,000,000, based on recent plays). No API key needed.
Results are cached in tools/popularity-cache.json so the script can be stopped and re-run.

Usage:  python tools/fetch_popularity.py
Then:   python tools/build.py   (writes the score into songs.json and index.html)
"""
import json, re, sys, time, threading, unicodedata, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / 'tools' / 'popularity-cache.json'
API = 'https://api.deezer.com/search?'

def norm(s):
    s = unicodedata.normalize('NFKD', str(s)).lower()
    s = re.sub(r'\(.*?\)|\[.*?\]', '', s)  # drop "(Remastered)", "(Live)" etc.
    s = s.replace('&', 'and')
    s = re.sub(r'^the\s+', '', s.strip())
    return re.sub(r'[^a-z0-9]', '', s)

def clean_title(t):
    # Rock Band titles often carry "(Live)", "(RB3 version)", etc. Search without them.
    return re.sub(r'\s*[\(\[].*?[\)\]]', '', t).strip() or t

_lock = threading.Lock()
_last = [0.0]
def get(params):
    # Deezer allows 50 requests / 5 s. Stay at ~8/s across threads.
    for attempt in range(6):
        with _lock:
            wait = _last[0] + 0.125 - time.time()
            if wait > 0: time.sleep(wait)
            _last[0] = time.time()
        try:
            req = urllib.request.Request(API + urllib.parse.urlencode(params), headers={'User-Agent': 'song-request-page/1.0'})
            with urllib.request.urlopen(req, timeout=20) as r:
                d = json.load(r)
            if 'error' in d:  # code 4 = quota exceeded
                time.sleep(5 * (attempt + 1)); continue
            return d.get('data', [])
        except Exception:
            time.sleep(2 * (attempt + 1))
    return None

def artist_ok(ours, theirs):
    a, b = norm(ours), norm(theirs)
    return bool(a and b) and (a == b or a in b or b in a)

def title_ok(ours, theirs):
    a, b = norm(clean_title(ours)), norm(theirs)
    return bool(a and b) and (a == b or a in b or b in a)

def lookup(song):
    title, artist = song[0], song[1]
    t = clean_title(title)
    best = None
    for params in ({'q': f'artist:"{artist}" track:"{t}"', 'limit': 25},
                   {'q': f'{artist} {t}', 'limit': 25}):
        data = get(params)
        if data is None: return None  # network failure, retry on next run
        hits = [x['rank'] for x in data
                if artist_ok(artist, x.get('artist', {}).get('name', '')) and title_ok(title, x.get('title', ''))]
        if hits:
            best = max(hits); break
    return best if best is not None else 0  # 0 = not found on Deezer

def main():
    songs = json.loads((ROOT / 'songs.json').read_text(encoding='utf-8'))
    cache = json.loads(CACHE.read_text(encoding='utf-8')) if CACHE.exists() else {}
    key = lambda s: f'{s[0]}|{s[1]}'
    todo = [s for s in songs if key(s) not in cache]
    print(f'{len(songs)} songs, {len(todo)} to look up', flush=True)
    done = 0
    def work(s):
        return s, lookup(s)
    with ThreadPoolExecutor(6) as ex:
        for s, r in ex.map(work, todo):
            done += 1
            if r is not None: cache[key(s)] = r
            if done % 100 == 0 or done == len(todo):
                CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=0), encoding='utf-8')
                print(f'{done}/{len(todo)}', flush=True)
    found = sum(1 for s in songs if cache.get(key(s)))
    print(f'found {found}/{len(songs)}')

if __name__ == '__main__':
    main()
