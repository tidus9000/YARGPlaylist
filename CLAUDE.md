# YARGPlaylist – Rock Band Xmas party song requests

A static page where party guests search every Rock Band song and request one. Requests become votes; the "Most requested" chart shows the top 8. No sign-in needed.

Live: https://tidus9000.github.io/YARGPlaylist/ (GitHub Pages, repo `tidus9000/YARGPlaylist`, branch `main`)

## Files
- `index.html` – the whole front end. Song library is inlined as `const SONGS=[...]` (one very long line, ~260 KB) – don't open it whole; edit around it with targeted search/replace.
- `songs.json` – the same library as a standalone file: array of `[title, artist, year|null, genre, source, popularity]`. Source is one of RB1, RB2, RB3, RB4, Beatles, Green Day, Lego, Blitz, Unplugged, DLC, RBN, Custom. Popularity is Deezer's track `rank` ÷ 1000 (0–1000; 0 = not found).
- `tools/fetch_popularity.py` – looks up each song on Deezer's public search API (no key) and caches results in `tools/popularity-cache.json`. Only uncached songs are fetched, so after adding songs just re-run it.
- `tools/build.py` – writes popularity into `songs.json` and replaces the `SONGS` array in `index.html` with it (escapes `</`, keeps CRLF). Run after editing `songs.json` or the cache.
- `Code.gs` – Google Apps Script backend (copy of what's deployed; edit in the Apps Script editor, then redeploy a new version).
- `rockband-xmas-qr-sign.pdf` – A4 printable sign with a QR code to the live URL.
- `rb-official.json`, `rb-rbn.json` – raw scraped sources (from Wikipedia) that `songs.json` was built from.

## How it works
- **Browse:** sort by Most popular (default), Song A–Z, Artist A–Z, Newest, Oldest. "Big hits" chip and the ★ Hit tag = top 10% of the library by popularity. Surprise me picks from the more popular half of the current results.
- **Request:** the Request button POSTs `song=Title – Artist` (form-encoded, no preflight) to the Apps Script `/exec` URL (`API` const in index.html), which appends a row to the Google Form responses sheet.
- **Chart:** GETs the same `/exec` URL every 10 s → JSON `[[timestampMs, "Title – Artist"], ...]`; counts by normalized song string. Falls back to the sheet's published CSV (`CSV` const; Google caches it ~5 min).
- **Google Form** (backup input, same sheet): `FORM` const, prefill field `entry.766380500`.
- Host clears played songs by deleting their rows in the responses sheet.

## Known gaps in the library
- Rock Band VR on-disc songs missing (no source found).
- Rock Band Network only ~1,290 of ~1,700 songs (source pages truncated).
- A few official DLC years may be missing 1–3 songs.
- Host's custom songs (source "Custom"): Last Christmas (Wham!), All I Want for Christmas Is You (Mariah Carey), Wonderful Christmastime (Paul McCartney), All I Want for Christmas Is You (My Chemical Romance), Merry Xmas Everybody (Slade).

## Style
Pine green `#0d3326`, deep `#082119`, ink `#fff4e6`, red `#e63946`, gold `#f2c14e`; fonts Anton (display) + Work Sans (text).
