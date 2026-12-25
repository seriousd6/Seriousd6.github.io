#!/usr/bin/env python3
"""check.py: check Full Treatment files (data/commentary/exposition/<book>/) beyond validate-commentary.py.

INTENT: a Full Treatment chapter is long prose written by helpers; this catches what a reader would trust wrongly.
  * everything validate-commentary.py checks (sections, every verse once, refs linked, _source);
  * every phrase in curly double quotes is the BSB's own wording (as in the study guides): Scripture is quoted only
    from the BSB, and anyone else's words go in single quotes or are paraphrased;
  * every witness voice named in a section's `witnesses` list occurs in that chapter's source catena
    (data/commentary/cow/<book>/<ch>.json) or its synthesis: no invented voices;
  * no straight double quotes in prose, no leaked instructions ("your brief", "as an AI", "TODO").
USE: PYTHONUTF8=1 python scripts/treatments/check.py john            # _book.json and every chapter present
     PYTHONUTF8=1 python scripts/treatments/check.py john 1 2 3      # those chapters (and _book.json if present)
     TREATMENT_DIR=<drafts folder> PYTHONUTF8=1 python scripts/treatments/check.py mark   # drafts kept outside the repo
VERIFY: exits 0 and prints "ok" per file on a good book (romans); exits 1 naming the file and the phrase on a bad one.
"""
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXPO = os.path.join(ROOT, 'data/commentary/exposition')

spec = importlib.util.spec_from_file_location('vc', os.path.join(ROOT, 'scripts/validate-commentary.py'))
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)

# Drafts may live outside the repo, so unfinished books never sit untracked in the tree (they would block a
# clean-tree push and enter the offline manifest): TREATMENT_DIR=<folder holding <book>/ folders>.
if os.environ.get('TREATMENT_DIR'):
    EXPO = vc.EXPO = os.path.abspath(os.environ['TREATMENT_DIR'])


def norm(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    s = s.replace('\u2019', "'").replace('\u2018', "'").replace('\u2014', ' ').replace('\u2013', ' ')
    s = re.sub(r"[^a-z0-9' ]+", ' ', s.lower())
    return re.sub(r'\s+', ' ', s).strip()


books = json.load(open(os.path.join(ROOT, 'data/bible/books.json'), encoding='utf-8'))
books = books.get('books', books) if isinstance(books, dict) else books
whole = []
for b in books:
    p = os.path.join(ROOT, 'data/bible/BSB', b['id'] + '.json')
    if os.path.exists(p):
        for c in (json.load(open(p, encoding='utf-8')).get('chapters') or {}).values():
            for t in c.values():
                whole.append(norm(str(t)))
WHOLE = ' | '.join(whole)
LEAK = re.compile(r'\b(per the brief|your brief|in the brief|as an ai|language model|TODO|TBD|lorem|helper agent|the prompt)\b', re.I)

SLUR = re.compile(r'\b(popish|papists?|romish|romanists?|heretics? of rome)\b', re.I)
problems = []
warnings = []
# A whole-people sentence (N - theology, 2026-12-23): read each hit; John's own narrative use of 'the Jews' is fine.
PEOPLE = re.compile(r'\bthe Jews (had|were|held|counted|rejected|killed)\b')
# Inside a voice's sentence (a <strong> tradition label, or a witness point), 'the Jews' followed by a comma or any verb
# or by the possessive ('the Jews’ unbelief') (N - theology, 2026-12-23): read each hit; a warning only.
VOICE_PEOPLE = re.compile(r'\bthe Jews(?:,|[\u2019\'] [a-z]|\s+(?!(?:of|and|in|at|to|from|as|or|on|by|for|with|but|nor|than|themselves|alone|also|only|then|there|here|which|whom|whose|who|that|this|is|had|were|held|counted|rejected|killed)\b)[a-z]+)')
PLACEHOLDER = re.compile(r"\{[A-Za-z_]\w*\(|\{[A-Za-z_]\w*\}")
STRANDED = re.compile(r'[A-Za-z],\.|[A-Za-z]:\.|\);[A-Z]')
STRANDED_P = re.compile(r'[;,:]</p>')  # a paragraph ending on a cut clause (Acts 6:3, 2026-12-23)


def strings(x, path=''):
    if isinstance(x, str):
        yield path, x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k != '_source':
                yield from strings(v, f'{path}.{k}' if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from strings(v, f'{path}[{i}]')


def check_text(name, data):
    quotes = 0
    for where, t in strings(data):
        text = re.sub(r'<[^>]+>', ' ', t)
        if '"' in text:
            problems.append(f'{name}: {where}: straight double quote in prose (use curly quotes)')
        # Straight single quotes hid in witness points and reflection questions (Matthew 17-20, Luke 13-16; 2026-12-24).
        if "'" in text and not re.search(r'\.(range|v|voice|tradition)$', where):
            i = text.index("'")
            problems.append(f'{name}: {where}: "{text[max(0, i - 30):i + 30].strip()}": straight single quote in prose (use ‘ ’)')
        # The writers' label "Firm:" printed on the page (36 places in the Gospels and Acts; 2026-12-24). Write "The churches agree that …".
        m = re.search(r'\bFirm(?: (?:in|for|throughout)[^:]{0,40})?: ', text)
        if m:
            problems.append(f'{name}: {where}: "{text[m.start():m.end() + 30].strip()}": writers\' label "Firm" printed (write "The churches agree that …")')
        # A book name run into another (data-ref="Acts 1 Corinthians 15:3"; 16 links in Acts 5, 7 and 8; 2026-12-24).
        m = re.search(r'data-ref="((?:[1-3] )?[A-Z][a-z]+ [1-3] [A-Z][^"]*)"', t)
        if m:
            problems.append(f'{name}: {where}: data-ref="{m.group(1)}": two book names in one reference')
        if 'Thirty-nine Articles' in text:
            problems.append(f'{name}: {where}: "Thirty-nine Articles": write "Thirty-Nine Articles"')
        # The verse given again in single quotes right after the BSB quotation (155 notes in Matthew 21-23; 2026-12-24).
        m = re.match(r'<p>\u201c(.*?)\u201d \u2018((?:[^\u2018\u2019]|\u2019(?=[A-Za-z]))*?[.?!,;:]?)\u2019(?=[ <:;,.])', t)
        if m:
            said = set(re.findall(r'[a-z]+', m.group(2).lower()))
            verse = set(re.findall(r'[a-z]+', m.group(1).lower()))
            # A short lemma (‘Make my joy complete’: …) is allowed; most of the verse again is not.
            if len(said) >= 4 and len(said & verse) / len(said) >= 0.6 and (m.group(2)[-1] in '.?!,;:' or len(said & verse) / max(len(verse), 1) >= 0.6):
                problems.append(f'{name}: {where}: "\u2018{m.group(2)[:60]}\u2019": the verse repeated in single quotes after the BSB quotation')
        m = LEAK.search(text)
        if m:
            problems.append(f'{name}: {where}: leaked wording "{m.group(0)}"')
        for m in PEOPLE.finditer(text):
            warnings.append(f'{name}: {where}: "{text[max(0, m.start() - 40):m.end() + 40].strip()}": a whole people? name the persons or group')
        # Sentences about the voices as a group, "hard" verses and manuscript remarks (N - theology, 2026-12-24):
        # go straight to the named readings; never call a verse hard; one approved manuscript sentence only.
        plain = re.sub(r'\u201c[^\u201d]*\u201d', ' ', text)
        for pat, why in ((FRAMING, 'a sentence about the voices as a group: go straight to the named readings'),
                         (HARD, 'a verse called hard or difficult: cut the remark'),
                         (MSS, 'a manuscript remark: only the approved sentence may stand')):
            for m in pat.finditer(plain if pat is not MSS else plain.replace(MS_OK, ' ')):
                warnings.append(f'{name}: {where}: "{plain[max(0, m.start() - 40):m.end() + 40].strip()}": {why}')
        m = DOUBLED.search(t)
        if m:
            warnings.append(f'{name}: {where}: "{m.group(1)[:60]}": the same quotation printed twice')
        for sent in re.split(r'(?<=[.;!?])\s+', t):
            if '<strong>' in sent or 'witnesses' in where:
                st = re.sub(r'<[^>]+>', ' ', sent)
                for m in VOICE_PEOPLE.finditer(st):
                    warnings.append(f'{name}: {where}: "{st[max(0, m.start() - 40):m.end() + 40].strip()}": a whole people in a voice? name the persons or group')
        # A builder's code left in the prose (the Acts overview once read "{R('1:1')}"), or punctuation stranded by a cut.
        m = PLACEHOLDER.search(t)
        if m:
            problems.append(f'{name}: {where}: "{m.group(0)}": a builder placeholder left in the text')
        m = STRANDED.search(re.sub(r'<[^>]+>', '', t)) or STRANDED_P.search(t)
        if m:
            problems.append(f'{name}: {where}: "{m.group(0)}": stranded punctuation, probably from a cut')
        m = SLUR.search(text)
        if m:
            problems.append(f'{name}: {where}: "{m.group(0)}": name the tradition plainly ("the Catholic theologians of his day")')
        for q in re.findall(r'\u201c([^\u201d]+)\u201d', t):
            quotes += 1
            for part in re.split(r'\u2026|\.\.\.', q):
                nq = norm(part)
                if nq and nq not in WHOLE:
                    problems.append(f'{name}: {where}: \u201c{q[:90]}\u201d is not the BSB\'s wording')
                    break
    return quotes


FRAMING = re.compile(r'\b(?:[Tt]he|[Mm]ost(?: of the)?|[Aa]ll(?: the)?|[Ss]everal|[Ss]ome|[Oo]ther) voices\b|'
                     r'\bEvery voice\b|(?:^|[.;:] )(?:All|Most) (?:take|read|hear|see)\b|\b(?:Two|Three|Four|Several) readings are given\b|'
                     r'\bdraws? (?:careful |much |close |word )?(?:comment|studies|discussion)\b|\b[Ww]hatever the reading\b|'
                     r'\b(?:is |are )?read (?:in )?(?:two|three|four|several|different|many) ways\b|\b[Oo]thers locate\b|'
                     r'\balive or dead\?|\bAll agree\b|\bEveryone agrees\b|\bThe teachers (?:agree|differ)\b|\bThe commentators\b|'
                     r'\b(?:readings|interpreters|voices|teachers) (?:divide|differ)\b|\b[Tt]he churches read\b|\bread in the church as\b|'
                     r'\b[Tt]he [Cc]hurch has (?:long )?(?:read|seen|heard)\b|\b[Ww]hatever (?:your|one|we) (?:decide|conclude|hold|think)')
HARD = re.compile(r'\b[Tt]he (?:hard|harder|hardest|difficult) (?:verse|saying|sayings|phrase|clause|part|word|question|sentence)\b|'
                  r'\b(?:verse|saying|sentence|phrase|clause) (?:is|are) (?:hard|difficult)\b')
MSS = re.compile(r'\bmanuscripts?\b', re.I)
MS_OK = 'Some manuscripts lack this verse, and the Berean Standard Bible omits it.'
DOUBLED = re.compile(r'(\u201c[^\u201d]{20,}\u201d) \1')


VLINK = re.compile(r'<a class="ref" data-ref="([^"]+?) (\d+):[^"]*">(vv?\.\s?\d[^<]*)</a>')


def check_links(book, ch, data):
    # A link written "v.N" must point into this same chapter; elsewhere its text is "C:N" (or "Book C:N").
    for where, t in strings(data):
        for m in VLINK.finditer(t):
            same_book = re.sub(r'[^a-z0-9]', '', m.group(1).lower()) == re.sub(r'[^a-z0-9]', '', book.lower())
            if not same_book or m.group(2) != str(ch):
                problems.append(f'{book} {ch}: {where}: link text "{m.group(3)}" points to {m.group(1)} {m.group(2)}; write the chapter, not "v."')


def check_voices(book, ch, data):
    src = ''
    for tree in ('cow', 'cow-synthesis'):
        p = os.path.join(ROOT, 'data/commentary', tree, book, f'{ch}.json')
        if os.path.exists(p):
            src += open(p, encoding='utf-8').read()
    for k, sec in data.items():
        if k == '_meta' or not isinstance(sec, dict):
            continue
        for w in sec.get('witnesses') or []:
            voice = (w or {}).get('voice', '')
            names = [t for t in re.sub(r'[^A-Za-z\u00C0-\u024F ]', ' ', voice).split() if len(t) >= 4]
            if names and not any(t in src for t in names):
                problems.append(f'{book} {ch}:{k}: witness "{voice}" is not in this chapter\'s catena')


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    book, chs = a[0], a[1:]
    d = os.path.join(EXPO, book)
    if not chs:
        chs = sorted((f[:-5] for f in os.listdir(d) if f.endswith('.json') and f[0].isdigit()), key=int)
    before = len(vc.fails)
    if os.path.exists(os.path.join(d, '_book.json')):
        vc.validate_overview(book)
        n = check_text(f'{book} _book', json.load(open(os.path.join(d, '_book.json'), encoding='utf-8')))
        print(f'  {book} _book: {n} quotations')
    words = 0
    for ch in chs:
        vc.validate_chapter(book, ch)
        p = os.path.join(d, f'{ch}.json')
        if not os.path.exists(p):
            continue
        data = json.load(open(p, encoding='utf-8'))
        n = check_text(f'{book} {ch}', data)
        check_voices(book, ch, data)
        check_links(book, ch, data)
        w = sum(len(re.sub(r'<[^>]+>', ' ', t).split()) for _, t in strings(data))
        words += w
        print(f'  {book} {ch}: {w} words, {n} quotations')
    bad = len(vc.fails) - before + len(problems)
    for w in warnings:
        print('WARN ', w)
    for p in problems:
        print('FAIL', p)
    print(f'{book}: {len(chs)} chapter(s), {words} words; ' + (f'{bad} problem(s)' if bad else 'ok'))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
