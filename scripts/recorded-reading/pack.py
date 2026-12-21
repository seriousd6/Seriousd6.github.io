"""Gather times and audio into the layout recorded-voice.js reads.
  python pack.py SITE_DATA_DIR TIMES_DIR OPUS_DIR OUT_DIR [--all]
OUT_DIR/index.json, OUT_DIR/times/<book>.json, OUT_DIR/<book>/<ch>.webm (hard links where possible).
Only chapters with both a time file and an audio file are packed; --all stops if any of the
1,189 is missing, and reports chapters whose alignment score is poor."""
import json, os, shutil, sys
data_dir, times_dir, opus_dir, out_dir = sys.argv[1:5]
need_all = '--all' in sys.argv
books = json.load(open(os.path.join(data_dir, 'bible/books.json'), encoding='utf-8'))
os.makedirs(os.path.join(out_dir, 'times'), exist_ok=True)
have, missing, poor, total = [], [], [], 0
for b in books:
    bt = {}
    for ch in range(1, b['chapters'] + 1):
        total += 1
        tf = os.path.join(times_dir, b['id'], f'{ch}.json')
        af = os.path.join(opus_dir, b['id'], f'{ch}.webm')
        if not (os.path.exists(tf) and os.path.exists(af)):
            missing.append(f"{b['id']} {ch}"); continue
        t = json.load(open(tf))
        if t['score'] < -0.35: poor.append(f"{b['id']} {ch} ({t['score']})")
        bt[str(ch)] = {'d': t['dur'], 'v': {k: t['v'][k] for k in sorted(t['v'], key=int)}}
        dest = os.path.join(out_dir, b['id'], f'{ch}.webm')
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if not os.path.exists(dest):
            try: os.link(af, dest)
            except OSError: shutil.copyfile(af, dest)
    if bt:
        json.dump(bt, open(os.path.join(out_dir, 'times', b['id'] + '.json'), 'w'), separators=(',', ':'))
        have.append(b['id'])
json.dump({'narrator': 'Bob Souer', 'version': 'BSB', 'licence': 'Public domain (berean.bible/terms.htm)',
           'source': 'https://openbible.com/audio/souer/', 'format': 'webm/opus 16 kbps mono',
           'books': have}, open(os.path.join(out_dir, 'index.json'), 'w'), indent=1)
print(f'{total - len(missing)} of {total} chapters packed; {len(have)} books; poor alignment: {len(poor)}')
for p in poor[:40]: print('  poor', p)
if need_all and missing:
    sys.exit(f'missing {len(missing)}: ' + ', '.join(missing[:10]))
