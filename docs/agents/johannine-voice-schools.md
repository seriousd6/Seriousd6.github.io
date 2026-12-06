# Voice → school mapping, derived from the corpus itself

Not a judgment call: this table was derived mechanically from every
`cow-synthesis-tags` entry under `john/` and `matthew/` by matching each
school summary's opening voice name against that entry's declared `voices`,
then counting. The counts are how many existing school summaries open with
that voice under that school, so the first column is the corpus's own
settled practice and the stragglers are single mis-filings, not alternatives.

| voice | school | counts (top three) |
|---|---|---|
| A.T. Robertson | grammatical-historical | 146 · wesleyan-arminian 1 |
| Adam Clarke | wesleyan-arminian | 606 · grammatical-historical 3 · eastern-alexandrian 2 |
| Albert Barnes | grammatical-historical | 275 · wesleyan-arminian 16 · reformed 6 |
| Alcuin | latin-fathers | 11 |
| Augustine of Hippo | latin-fathers | 70 · eastern-antiochene 1 |
| Bede | latin-fathers | 17 |
| Charles Ellicott | grammatical-historical | 250 · puritan-evangelical 1 |
| Chrysostom | eastern-antiochene | 238 · latin-fathers 1 |
| Cyril of Jerusalem | eastern-antiochene | 38 · eastern-alexandrian 17 |
| Gregory the Great | latin-fathers | 2 |
| Hilary | latin-fathers | 26 · eastern-alexandrian 1 |
| John Calvin | reformed | 487 · wesleyan-arminian 1 |
| John Chrysostom | eastern-antiochene | 93 |
| John Gill | reformed | 446 · grammatical-historical 8 · wesleyan-arminian 3 |
| John Lightfoot | grammatical-historical | 35 · puritan-evangelical 3 · wesleyan-arminian 2 |
| John Wesley | wesleyan-arminian | 139 · grammatical-historical 4 |
| Matthew Henry | puritan-evangelical | 300 · reformed 1 |
| Origen | eastern-alexandrian | 149 · eastern-antiochene 2 |
| Theophylact | eastern-antiochene | 8 · latin-fathers 1 |

Plus the mappings already in use in the Old Testament chapters, unchanged:
Keil and Delitzsch and Jamieson, Fausset and Brown → grammatical-historical;
C.H. Spurgeon → puritan-evangelical.

## Two traps

- **`Chrysostom` and `John Chrysostom` are two separate harvested voices**, with
  different key sets in the same chapter (in john 2: `Chrysostom` at keys 1, 5,
  12, 14 with 5,640 words, `John Chrysostom` at keys 4, 11, 23 with 967). Both
  map to eastern-antiochene, both must appear in a verifier's SHORT table, and a
  span that uses both needs both declared. The short form for each is
  "Chrysostom", so a naive prose check cannot tell them apart — attribute by the
  block the material came from, not by the name in the prose.
- **`Cyril of Jerusalem` splits 38/17** between eastern-antiochene and
  eastern-alexandrian, the only voice in the table without a clear winner. Use
  eastern-antiochene for consistency with the majority and say so in the note.

## Regenerating this table

    python3 - <<'PY'
    import json,glob,collections,re
    SHORT={...}   # full name -> the name its summaries open with
    pairs=collections.Counter()
    for p in glob.glob('data/commentary/cow-synthesis-tags/*/*.json'):
        for k,v in json.load(open(p)).items():
            if not isinstance(v,dict): continue
            for s in v.get('schools') or []:
                for full in v.get('voices') or []:
                    sh=SHORT.get(full)
                    if sh and re.match(r'\s*'+re.escape(sh)+r'\b', s['summary']):
                        pairs[(full,s['school'])]+=1
    PY
