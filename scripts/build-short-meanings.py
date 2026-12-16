#!/usr/bin/env python3
"""Gives every Strong's word a short, clean meaning, taken from how the BSB actually translates it.

Strong's own short entry is shorthand for the King James ("X exceeding, God, god(-ly, -ward)"). Here the
BSB's words for each Greek or Hebrew word are counted in data/interlinear/, forms of one English word are
put together (loved, loves -> love), and the commonest become the meaning. A word the BSB's text never has
keeps Strong's meaning with the shorthand marks taken out.

Run after scripts/build-interlinear.py:   python scripts/build-short-meanings.py --write

Writes  data/strongs/{greek,hebrew}.json   "short": "love, beloved"   (core.js shows it in place of "gloss")
        data/strongs/refs/<code>.json      "gloss": the same; "renders": [["love", 133], ["beloved", 6], …]
"""
import collections
import json
import pathlib
import re
import sys

DATA, WRITE = pathlib.Path(__file__).resolve().parent.parent / 'data', '--write' in sys.argv
Counter = collections.Counter

# Words that belong to English grammar or to a Hebrew prefix or ending, not to the word's own meaning.
EDGE = set('''having being a an the this that these those of to in on at by for from with as into unto upon and but or so then now when also
 he she it they we i you him her them us me his its their our your my mine yours who whom whose which what
 is are was were be been being am has have had do does did will shall would should may might can could must let not no
 there here o if than because until before after against among like about over under through even every each any all some one own'''.split())
IRREGULAR, PLURALS = {}, {}
for line in '''be is are was were been being am|have has had having|do does did done doing|go goes went gone going|come came comes coming
say said says saying|speak spoke spoken speaks speaking|see saw seen sees seeing|know knew known knows knowing|give gave given gives giving
take took taken takes taking|make made makes making|eat ate eaten eats eating|drink drank drunk drinks drinking|bring brought brings bringing
stand stood stands standing|sit sat sits sitting|send sent sends sending|find found finds finding|hear heard hears hearing|keep kept keeps keeping
fall fell fallen falls falling|rise rose risen rises rising|arise arose arisen arises|write wrote written writes writing|build built builds building
flee fled flees fleeing|lead led leads leading|lie lay lain lies lying|lay laid lays laying|die died dies dying|teach taught teaches teaching
seek sought seeks seeking|bear bore borne born bears bearing|break broke broken breaks breaking|choose chose chosen chooses|hold held holds holding
fight fought fights fighting|buy bought buys buying|sell sold sells selling|think thought thinks thinking|leave left leaves leaving|lose lost loses
swear swore sworn swears|throw threw thrown throws|drive drove driven drives driving|grow grew grown grows growing|draw drew drawn draws drawing
sing sang sung sings singing|weep wept weeps weeping|sleep slept sleeps sleeping|burn burned burnt burns burning|slay slew slain slays|run ran runs running
begin began begun begins beginning|tear tore torn tears|wear wore worn wears wearing|put puts putting|set sets setting|cut cuts cutting|feed fed feeds
spread spreads spreading|shut shuts|become became becomes|forgive forgave forgiven forgives|forget forgot forgotten|hide hid hidden hides hiding
strike struck stricken strikes|bind bound binds|wind wound|dwell dwelt dwelled dwells dwelling|tell told tells telling|meet met meets meeting|pay paid pays
man men|woman women|child children|foot feet|tooth teeth|ox oxen|wife wives|life lives|knife knives|calf calves|brother brothers brethren|mouse mice|sheep|people peoples
 stay stayed|obey obeyed|pray prayed prays praying|city cities|enemy enemies|body bodies|hades'''.replace('\n', '|').split('|'):
    forms = line.split()
    for f in forms:
        IRREGULAR.setdefault(f, forms[0])
        if 'man' in IRREGULAR:             # from "man men" on, the list is nouns and adjectives
            PLURALS.setdefault(f, forms[0])
# Words that mostly carry grammar; a list of their English stand-ins would mislead.
FIXED = {'G3588': 'the', 'G302': 'marks a statement as conditional; not translated', 'G846': 'he, she, it; himself; the same',
         'G1510': 'be, exist', 'G2443': 'so that, in order that', 'G1473': 'I, we', 'G4771': 'you', 'G1161': 'but, and, now', 'G3754': 'that, because',
         'H853': 'marks the direct object; not translated', 'H834': 'who, which, that', 'H1931': 'he, she, it; that', 'H1961': 'be, become, happen'}
FORM = re.compile(r'\b(?:case|imperfect|future|subjunctive|optative|indicative|participle|infinitive|person|form|imperative|contracted|plural|singular)\b[^;]*?\b(?:of|for|from)\s+([GH]\d+)')
SMALL = re.compile(r'^(?:Conj|Adv|Prtcl|Prep|I(?:ntrj)?$|Interj|Interrog|Pro|DPro|RelPro|PPro|Art)')
DOUBLED = re.compile(r'([bdgmnprt])\1(?:ed|ing)$')


def bases(word, verb):
    """Every form this word might be a form of. Only a verb loses -ed and -ing: "blessed" may be an adjective."""
    if word in (IRREGULAR if verb else PLURALS):
        return [IRREGULAR[word]]
    out = [word]
    if verb and DOUBLED.search(word):
        out.append(DOUBLED.sub(r'\1', word))
    for end, put in (('ies', 'y'), ('ied', 'y'), ('es', ''), ('es', 'e'), ('s', ''), ('ed', ''), ('ed', 'e'), ('ing', ''), ('ing', 'e')):
        if (verb or end[-1] == 's') and word.endswith(end) and len(word) - len(end) >= 3 and not word.endswith('ss'):
            out.append(word[:-len(end)] + put)
    return out


def core(text):
    words = re.sub(r'\[[^\]]*\]', ' ', text).replace('[', ' ').replace(']', ' ')
    words = re.findall(r"[A-Za-z][A-Za-z’'-]*", words)
    words = [re.sub(r"[’']s?$", '', w) for w in words]
    full = list(words)
    while words and words[0].lower() in EDGE:
        words.pop(0)
    while words and words[-1].lower() in EDGE:
        words.pop()
    return ' '.join(words or (full if len(full) == 1 else []))


def group(counts, verb):
    """{'loved': 60, 'love': 50} -> [('love', 110)]"""
    lower, written = Counter(), collections.defaultdict(Counter)
    for text, n in counts.items():
        lower[text.lower()] += n
        written[text.lower()][text] += n
    out = Counter()
    for text, n in lower.items():
        if ' ' in text:
            head, rest = text.split(' ', 1)
            base = (IRREGULAR.get(head, head) if verb else head) + ' ' + rest
            out[base if base in lower else text] += n
            continue
        known = [b for b in bases(text, verb) if b in lower or b in VOCABULARY]
        out[min(known, key=len) if known else text] += n
    def cased(t):                       # a name or title is nearly always written with a capital
        capital = sum(n for w, n in written[t].items() if w[:1].isupper())
        return written[t].most_common(1)[0][0] if t in written and capital > 0.8 * lower[t] else t
    return [(cased(t), n) for t, n in sorted(out.items(), key=lambda kv: (-kv[1], kv[0]))]


def tidy(gloss):
    """Strong's shorthand made readable, for a word the BSB's text does not have."""
    text = re.sub(r'\[\w+\]\s*|\([^)]*\)|(?:^|(?<=[\s,]))[X+]\s+|-+(?=[A-Z])', '', gloss or '')
    parts = [re.sub(r'\s+', ' ', p).strip(' .-') for p in re.split(r'[,;]', text)]
    return ', '.join(list(dict.fromkeys(p for p in parts if p and not p.startswith('-')))[:4])


counts, verbs = collections.defaultdict(Counter), Counter()
for f in sorted((DATA / 'interlinear').glob('*.json')):
    for chapter in json.loads(f.read_text(encoding='utf-8')).values():
        for tokens in chapter.values():
            for t in tokens:
                if t['s'] and 'w' in t:
                    verbs[t['s']] += 1 if any(part.startswith('V') for part in t['p'].split(' | ')) else -1
                if t['s'] and 'w' in t and t['text'] not in '–…':
                    text = core(t['text'])
                    if text:
                        counts[t['s']][text.lower() if SMALL.match(t['p'].split(' | ')[-1]) else text] += 1
VOCABULARY = {w for c in counts.values() for text, n in c.items() for w in [text.lower()] if ' ' not in text and n >= 2}

for lang in ('greek', 'hebrew'):
    path = DATA / f'strongs/{lang}.json'
    raw = path.read_text(encoding='utf-8')
    words, made = json.loads(raw), 0
    for code, entry in words.items():
        ranked = group(counts[code], verbs[code] > 0) if code in counts else []
        ranked = [(t, n) for t, n in ranked if t]
        total = sum(n for _, n in ranked)
        keep = []
        for t, n in ranked:                 # "endures forever" adds nothing after "forever"
            if n >= max(2, 0.06 * total) and len(keep) < 4 and not any(t.lower().endswith(' ' + k.lower()) for k in keep):
                keep.append(t)
        keep = keep or [t for t, _ in ranked[:2]]
        form = None if keep else FORM.search(entry.get('deriv') or '')
        entry['short'] = FIXED.get(code) or ', '.join(keep) or (f'a form of {words[form[1]]["lemma"]}' if form and form[1] in words else '') or tidy(entry.get('gloss')) or tidy(entry.get('def'))
        made += bool(keep)
        ref = DATA / f'strongs/refs/{code.lower()}.json'
        if WRITE and ref.exists():
            r = json.loads(ref.read_text(encoding='utf-8'))
            r['gloss'] = entry['short']
            if ranked:
                r['renders'] = [[t, n] for t, n in ranked[:12]]
            ref.write_text(json.dumps(r, ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')
    print(lang, len(words), 'words,', made, 'from the BSB')
    for c in sys.argv:
        if c in words:
            print(' ', c, words[c]['lemma'], '|', words[c]['gloss'], '|', words[c]['short'])
    if WRITE:
        path.write_text(json.dumps(words, ensure_ascii=False, separators=(',', ':') if '": "' not in raw[:400] else None), encoding='utf-8', newline='\n')
