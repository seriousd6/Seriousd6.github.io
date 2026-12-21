#!/usr/bin/env python3
"""bsb.py: print the Berean Standard Bible text of passages, one verse to a line (Step 6b lane).

INTENT: every phrase a guide puts in curly quotes must be the BSB's own wording (scripts/check-study-guides.py).
  Print the passages before writing, and quote from this output, not from memory: most failed checks came from
  quoting another translation's wording.
USE: python scripts/study-guides/bsb.py "Isaiah 52:13-53:12" "James 2:14-26" "Romans 3:28"
  A reference is Book c:v, Book c:v-v or Book c:v-c:v; a bare chapter ("Isaiah 40") prints the whole chapter.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
books = json.load(open(os.path.join(ROOT, 'data/bible/books.json'), encoding='utf-8'))
books = books.get('books', books) if isinstance(books, dict) else books
by_name = {b['name'].lower(): b['id'] for b in books}
by_name['psalm'] = 'psalms'
REF = re.compile(r'^((?:[1-3] )?[A-Za-z ]+?) (\d+)(?::(\d+)(?:-(\d+)(?::(\d+))?)?)?$')

for ref in sys.argv[1:]:
    m = REF.match(ref.strip())
    if not m or m.group(1).lower() not in by_name:
        print(f'?? {ref}')
        continue
    ch = json.load(open(os.path.join(ROOT, 'data/bible/BSB', by_name[m.group(1).lower()] + '.json'), encoding='utf-8'))['chapters']
    c1 = int(m.group(2))
    v1 = int(m.group(3) or 1)
    if m.group(5):
        c2, v2 = int(m.group(4)), int(m.group(5))
    elif m.group(4):
        c2, v2 = c1, int(m.group(4))
    elif m.group(3):
        c2, v2 = c1, v1
    else:
        c2, v2 = c1, len(ch[str(c1)])
    print(f'== {ref}')
    for c in range(c1, c2 + 1):
        last = v2 if c == c2 else len(ch[str(c)])
        for v in range(v1 if c == c1 else 1, last + 1):
            print(f'{c}:{v} {ch[str(c)][str(v)]}')
