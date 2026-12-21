"""Run ON THE BOX (python3): compare the box's commentary files with a list from make-boxsums.py.

usage: python3 boxcheck.py /root/SUMSFILE
Prints DIFF/ERR lines and a summary: match N differ N.
"""
import glob, hashlib, json, os, sys

d = glob.glob('/opt/project-nomad/storage/bible-study/site/**/data/commentary/cow-start', recursive=True)[0]
C = os.path.dirname(d)
ok = bad = 0
for line in open(sys.argv[1]):
    h, p = line.split()
    try:
        o = json.load(open(os.path.join(C, p), encoding='utf-8'))
    except Exception as e:
        print('ERR', p, e); bad += 1; continue
    if hashlib.md5(json.dumps(o, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest() == h:
        ok += 1
    else:
        bad += 1; print('DIFF', p)
print('dir', C); print('match', ok, 'differ', bad)
