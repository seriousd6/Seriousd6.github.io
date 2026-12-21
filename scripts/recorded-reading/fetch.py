"""Download Bob Souer's BSB chapter MP3s (public domain, https://berean.bible/terms.htm).

  python fetch.py WORK_DIR

Reads the folder listing at openbible.com/audio/souer/ (saved as WORK_DIR/index.html) and
downloads every BSB_NN_Abc_CCC.mp3 into WORK_DIR/mp3/ (1,189 files, about 5.2 GB), four at a
time. Safe to run again: a file whose size matches the server's Content-Length is skipped.
Keep WORK_DIR outside the repository."""
import os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = 'https://openbible.com/audio/souer/'
UA = {'User-Agent': 'offline Bible reader (audio mirror)'}
work = Path(sys.argv[1])
OUT = work / 'mp3'
OUT.mkdir(parents=True, exist_ok=True)
listing = work / 'index.html'
if not listing.exists():
    with urllib.request.urlopen(urllib.request.Request(BASE, headers=UA), timeout=120) as r:
        listing.write_bytes(r.read())
names = sorted(set(re.findall(r'href="(BSB_[^"]+\.mp3)"', listing.read_text(encoding='utf-8'))))


def get(name):
    dest = OUT / name
    err = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + name, headers=UA), timeout=120) as r:
                size = int(r.headers.get('Content-Length') or 0)
                if dest.exists() and size and dest.stat().st_size == size:
                    return 'skip'
                tmp = dest.with_suffix('.part')
                with open(tmp, 'wb') as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b:
                            break
                        f.write(b)
                if size and tmp.stat().st_size != size:
                    raise IOError('short ' + name)
                os.replace(tmp, dest)
                return 'ok'
        except Exception as e:
            err = e
    return 'FAIL ' + name + ' ' + str(err)


res = list(ThreadPoolExecutor(4).map(get, names))
fails = [r for r in res if r.startswith('FAIL')]
print(len(names), 'files;', res.count('ok'), 'downloaded;', res.count('skip'), 'already there;', len(fails), 'failed')
for f in fails:
    print(f)
if len(names) != 1189:
    print('WARNING: expected 1189 chapter files in the listing')
