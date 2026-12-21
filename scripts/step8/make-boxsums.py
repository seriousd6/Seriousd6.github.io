"""Write a hash list of commentary files at a commit, for checking the NOMAD box copy.

usage: python -X utf8 scripts/step8/make-boxsums.py REF OUT book:ch [book:ch ...]
Each line is the md5 of the parsed JSON (sort_keys, compact) and the path under data/commentary/,
for cow-synthesis, cow-synthesis-tags and cow-start. Compare on the box with boxcheck.py.
"""
import hashlib, json, subprocess, sys

ref, out, *specs = sys.argv[1:]
lines = []
for spec in specs:
    b, c = spec.split(':')
    for t in ('cow-synthesis', 'cow-synthesis-tags', 'cow-start'):
        p = f'{t}/{b}/{c}.json'
        r = subprocess.run(['git', 'show', f'{ref}:data/commentary/{p}'], capture_output=True)
        if r.returncode:
            continue
        o = json.loads(r.stdout.decode('utf-8'))
        h = hashlib.md5(json.dumps(o, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
        lines.append(f'{h} {p}')
open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
print(len(lines), 'files')
