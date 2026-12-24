"""Build data/offline-manifest.json: the categories a reader can download for offline use on the Settings page.

Every file under data/ that a page reads belongs to exactly one category; files only the writing scripts read are left
out (EXCLUDE). Each category also names the page addresses it covers (`pages`, path prefixes); tools/build-offline-pages.mjs
lists the built pages under them at build time, and every page no category claims goes to "Site pages", so a reader who
downloads every category has the whole site.

Run it after adding or removing data files:  python scripts/build-offline-manifest.py
validate-data.py runs it with --check and fails when a file is missing from its category or in none.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
OUT = DATA / 'offline-manifest.json'

# Read only by the writing scripts, never by a page: source texts, tags and notes the build or the authors work from.
EXCLUDE = ('data/commentary/cow-sources/', 'data/crossrefs-curated/', 'data/commentary/cow-synthesis-tags/', 'data/translation/notes/',
           'data/red-letter-sources/', 'data/library/responses/', 'data/encyclopedia/responses/', 'data/offline-manifest.json',
           'data/tts/', 'data/audio/')


def other_language_bibles():
    vs = json.loads((DATA / 'versions/versions.json').read_text(encoding='utf-8'))
    vs = vs if isinstance(vs, list) else vs.get('versions', [])
    return {v['id'] for v in vs if isinstance(v, dict) and v.get('lang')}


LANG = other_language_bibles()

# (id, label, description, data path prefixes, page path prefixes). Ids of the old manifest are kept, so a category a
# reader already downloaded stays marked as downloaded. A file goes to the category with the longest prefix it starts with.
GROUPS = [
    ('bible', 'Bibles in English', 'KJV, BSB, WEB, ASV, MSB and LSV, the Apocrypha, and the reader',
     ['data/bible/KJV/', 'data/bible/BSB/', 'data/bible/WEB/', 'data/bible/ASV/', 'data/bible/MSB/', 'data/bible/LSV/',
      'data/bible-apocrypha/', 'data/bible/books.json', 'data/versions/', 'data/paragraphs/', 'data/books/', 'data/books-content.json',
      'data/sections-', 'data/apocrypha-', 'data/languages/', 'data/audio-recordings.json'],
     ['read/', 'compare/', 'apocrypha/']),
    ('bible-languages', 'Bibles in other languages', 'Spanish, French, German, Portuguese, Russian, Chinese, Japanese, Korean, Arabic and more',
     [f'data/bible/{v}/' for v in sorted(LANG)], []),
    ('interlinear', 'Original languages', 'The Hebrew, Aramaic and Greek Bible, word by word, with both lexicons',
     ['data/bible/HEB-GRK/', 'data/interlinear/', 'data/grammar/', 'data/strongs/', 'data/lexicons/', 'data/idioms'],
     ['ol/']),
    ('crossrefs', 'Cross-references', 'Treasury of Scripture Knowledge links for every verse', ['data/crossrefs/', 'data/crossrefs-ways/', 'data/crossrefs-strength/'], []),
    ('study-aids', 'Study aids', 'Red letters, parallels, Old Testament echoes and quotations, background notes, the word cloud',
     ['data/echoes/', 'data/parallels/', 'data/red-letter', 'data/ot-in-nt/', 'data/cultural/', 'data/literary/',
      'data/second-temple/', 'data/study/', 'data/wordcloud/', 'data/provenance.json'],
     ['study/', 'wordcloud/']),
    ('commentary-classic', 'Commentaries', 'Henry, Calvin, Ellicott, JFB, Clarke, Barnes and others, the expositions, the Biblical Illustrator and the syntheses',
     ['data/commentary/exposition/', 'data/commentary/mkt-', 'data/commentary/echo/', 'data/commentary/cow-synthesis/',
      'data/synthesis/', 'data/illustrator/', 'data/commentary/'],
     []),
    ('commentary-cow', 'Cloud of Witnesses', 'The Church Fathers on every verse (Catena Aurea and others)',
     ['data/commentary/cow/', 'data/commentary/cow-start/', 'data/commentary/fathers/'], []),
    ('biblepedia', 'Biblepedia', 'Every Biblepedia article and Question, and the five encyclopedias behind it',
     ['data/biblepedia/', 'data/encyclopedia/'], ['biblepedia/']),
    ('answers', 'Topics', 'Every topic with its verses (the Questions come with Biblepedia)', ['data/answers/', 'data/topical/'],
     ['answers/']),
    ('dictionaries', 'Dictionaries', "Easton, Smith, ISBE, Hitchcock and Torrey", ['data/dictionary/', 'data/isbe/', 'data/smith/',
     'data/hitchcock/', 'data/torrey/'], ['dictionary/']),
    ('library', 'Library', 'Every work in the Library: Church Fathers, creeds, confessions, devotional classics',
     ['data/library/'], ['library/']),
    ('topics', 'Studies', 'Topical studies, Full Treatments and group study guides', ['data/topics', 'data/study-guides/'],
     ['topics/', 'studies/', 'study-guides/']),
    ('lessons', 'Greek, Hebrew and Aramaic lessons', 'The three courses and their picture stories', ['data/lessons/'], ['learn/']),
    ('maps', 'Maps and timelines', 'Bible maps, the time-lapse, the Bible and church-history timelines',
     ['data/maps/', 'data/timeline/'] + [f'data/maps/tiles/{z}/' for z in range(7)],   # the wide-view map tiles come with the maps
     ['maps/', 'timeline/', 'church-history/', 'history/']),
    ('map-tiles', 'Close-up maps', 'Sharp hills and valleys when you zoom in on a map: the Bible lands, Israel and Jerusalem',
     ['data/maps/tiles/'], []),
    ('plans', 'Plans and devotionals', 'Reading plans, devotionals and the verse of the day', ['data/devotionals/', 'data/plans/', 'data/votd/'],
     ['discipline/', 'today/', 'progress/', 'tracker/']),
    ('workshop', 'Draft translations', "The site's own draft translations and its book studies", ['data/translation/', 'data/workshop/'],
     ['translation/']),
    ('site', 'Site pages', 'Search, the Desk, My Study and every other page', [], []),
]


def main():
    files = sorted(p.relative_to(ROOT).as_posix() for p in DATA.rglob('*') if p.is_file())
    files = [f for f in files if not f.endswith('.md') and not f.startswith(EXCLUDE)]
    by = {g[0]: [] for g in GROUPS}
    loose = []
    rules = sorted(((p, gid) for gid, _, _, pre, _ in GROUPS for p in pre), key=lambda r: -len(r[0]))   # the longest prefix wins
    for f in files:
        gid = next((g for p, g in rules if f.startswith(p)), None)
        (by[gid] if gid else loose).append(f)
    groups = []
    for gid, label, desc, _, pages in GROUPS:
        fs = by[gid]
        groups.append({'id': gid, 'label': label, 'desc': desc, 'count': len(fs),
                       'bytes': sum((ROOT / f).stat().st_size for f in fs), 'pages': pages, 'files': fs})
    man = {'groups': groups}
    if '--check' in sys.argv:   # validate-data.py: the stored list puts every file where this one does (order and sizes aside)
        have = {g['id']: set(g['files']) for g in json.loads(OUT.read_text(encoding='utf-8'))['groups']}
        off = [f"{g['id']}: {len(set(g['files']) - have.get(g['id'], set()))} missing, {len(have.get(g['id'], set()) - set(g['files']))} extra"
               for g in groups if set(g['files']) != have.get(g['id'], set())]
        if off or loose:
            print('the offline list is out of date; run python scripts/build-offline-manifest.py.', *off, *loose[:5], sep='\n  ')
            sys.exit(1)
        print(f'offline list: {sum(g["count"] for g in groups)} files in {len(groups)} categories, all in place')
        return
    with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(man, ensure_ascii=False, separators=(',', ':')))
    for g in groups:
        print(f"{g['id']:20} {g['count']:6} files {g['bytes'] / 1e6:8.1f} MB")
    if loose:
        print(f'\n{len(loose)} data files are in no category; add their folder to GROUPS or EXCLUDE:', *loose[:20], sep='\n  ')
        sys.exit(1)


if __name__ == '__main__':
    main()
