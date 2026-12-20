"""
Print what a writer needs for one batch of the thin-article queue: for each subject, our present article and the
old dictionary entries on it (Easton, Smith, ISBE), as plain text.

  python scripts/enrich-brief.py 3            batch 3 of docs/plans/biblepedia-articles/enrich-queue.json
  python scripts/enrich-brief.py 3 --short    without the old dictionaries

The batch is written to docs/plans/biblepedia-articles/enrich-NN.txt, NN = batch + 5. See ENRICHING.md.
"""

import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIRS = (('easton', 'dictionary'), ('smith', 'smith'), ('isbe', 'isbe'))


def text(h):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h or ''))).strip()


def load(p):
    return json.loads(p.read_text(encoding='utf-8'))


def main():
    n = int(sys.argv[1])
    batch = load(ROOT / 'docs/plans/biblepedia-articles/enrich-queue.json')['batches'][n]
    sys.stdout.reconfigure(encoding='utf-8')
    print(f'Batch {n} -> docs/plans/biblepedia-articles/enrich-{n + 5:02d}.txt, {len(batch)} articles, '
          f'{sum(s["aim"] for s in batch)} words in all\n')
    for s in batch:
        art = load(ROOT / f'data/biblepedia/articles/{s["id"]}.json')
        print(f'=== {s["id"]} | {art["term"]} | kind {s["kind"]} | aim {s["aim"]} words (now {s["words_now"]})')
        print('KEY REFS NOW:', '; '.join(art.get('key_refs') or []))
        print('OUR ARTICLE NOW:', text(art.get('intro')))
        if '--short' not in sys.argv:
            for name, d in DIRS:
                for i in s['sources'].get(name, [])[:2]:
                    f = ROOT / f'data/{d}/{i}.json'
                    if f.exists():
                        t = text(load(f).get('html'))
                        print(f'{name.upper()} ({i}): {t[:3500]}{" [cut]" if len(t) > 3500 else ""}')
        print()


if __name__ == '__main__':
    main()
