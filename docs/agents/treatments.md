# Full Treatments for every book (Step 6b, part 2)

The working guide for writing a book's **Full Treatment**: the page `/topics/<book>/commentary/`, which reads a book
section by section and verse by verse with the church's teachers. A helper or a new session can pick it up from this
file alone. Progress is in [study-pipeline-tracker.md](study-pipeline-tracker.md). The schema and the older quality
bar are in [book-commentary-loop.md](book-commentary-loop.md); where the two differ, this file wins.

## Where it stands (2026-12-23)

- David, 2026-12-23: "focus on the study guides and complete treatment for each book". N - Bible Study holds the lane.
- Five books have a treatment: Romans, Psalms, Hebrews, Revelation, Philemon. 61 to go.
- A treatment is written from the book's **refreshed** summaries (Step 8). Those are done for the New Testament
  and for Genesis, Psalms, Isaiah, Exodus, Proverbs and Daniel. Any other Old Testament book waits until the second
  refresh has finished it (docs/agents/step8-checklist.md; B - Reader sends word as each book finishes).
- Order: John, Mark, Luke, Matthew, Acts, then the letters by how often they are studied (1 Corinthians, Galatians,
  Ephesians, Philippians, James, 1 Peter, 1 John, Colossians, 2 Corinthians, Thessalonians, the Pastorals, 2 Peter,
  Jude, 2-3 John), then Genesis and Isaiah, then the Old Testament as its refresh finishes.
- Written by Sonnet helpers, at most two at a time, one book (or a block of chapters) each. N - Bible Study reads
  every chapter; N - theology reads the doctrine of each book before it goes live.

## What a helper writes

Per book, in `data/commentary/exposition/<book>/`:

- `_book.json`: the overview (argument, occasion, theology, Christ, structure, witnesses, external). Copy the shape
  of `romans/_book.json`.
- `<ch>.json` for every chapter: sections keyed by their first verse, each with `pericope_label`, `range`,
  `exposition`, optional `original_language`, `historical_context`, `christ`, then `verses` (every verse of the
  chapter exactly once, in order), `witnesses`, `external`, optional `application`; and `_meta` with a `title` and
  three `reflection` questions. Shape: `romans/8.json`.

### Sources, per chapter (read in this order)

1. The BSB text: `PYTHONUTF8=1 python scripts/study-guides/bsb.py "John 3"`. Quote Scripture from this output only.
2. `data/synthesis/<book>/<ch>.json`: the pericopes. Use their boundaries and labels for the sections unless the
   argument plainly runs otherwise.
3. `data/commentary/cow-synthesis/<book>/<ch>.json`: the refreshed summary of what the teachers say, verse by verse.
   This is the main source. Every view you give a named teacher must be in it or in the raw catena.
4. `data/commentary/cow-start/<book>/<ch>.json`: the "Start with this" line for a passage, if there is one.
5. `data/commentary/cow/<book>/<ch>.json`: the raw catena. Open it to settle what a teacher actually said; it is
   large, so search it rather than reading it whole. It carries scrape residue; never draw a view from that.

### Rules

- **Scripture in curly double quotes is the BSB's wording**, exact, within one verse; split a longer quotation
  “…” (3:16). “…” (3:17). A teacher's own words or an older translation's wording go in single quotes ‘…’, and an
  older wording is named: the KJV's ‘only begotten’. Never straight double quotes in prose.
- **References** are always links: `<a class="ref" data-ref="John 3:16">v.16</a>`, never a bare "John 3:16".
- **Teachers:** name only teachers who are in this chapter's sources, with their tradition in bold the way the
  summaries do it (`<strong>Reformed</strong>`, `<strong>eastern</strong>`). A section's `witnesses` list names
  each teacher drawn on, `{voice, tradition, point}`.
- **Name traditions plainly.** Never carry a voice's party names (‘Popish’, ‘Papist’, ‘Romish’), even quoted:
  reword (‘the Catholic theologians of his day’). Give a confession or Catechism number only when sure of it.
- **Seats and links.** A doctrine is set out in full once per book (in John: the extent of the atonement at 3:16, grace
  and the will at 5:40, election at 6:37, perseverance at 6:39, the Jewish people at 8:44, absolution at 11:44, the
  filioque at 15:26); later places point back. A link written ‘v.N’ points only into the same chapter; a link
  elsewhere shows ‘C:N’ (check.py enforces it). Chalcedon is for the two natures; the two wills are the Third
  Council of Constantinople (681).
- **External scholarship** (modern commentators not in the catena): none from memory (N - theology, 2026-12-24).
  An `external` entry needs the scholar's own text in hand; otherwise leave `external` empty. A book's reading list
  keeps only lines checked against a publisher or library catalogue record.
- **Doctrine:** the standard in docs/agents/step8-gospels-acts.md section 2 binds every sentence (Catholic, Orthodox
  and Protestant readings set out fairly where they differ; firm where Scripture and the historic faith are firm;
  never one tradition given as "the church's answer"; nothing set against the New Testament's own reading of an Old
  Testament text). Read that section before the first chapter.
- **Length:** an `exposition` of 150–300 words per section; a verse note of 40–150 words, longer only where the
  verse carries the passage; three reflection questions. A chapter usually comes to 2,500–5,000 words. Do real
  exegetical work (the key Greek or Hebrew word, the grammar, the options and who holds them); never paraphrase
  the verse back. Vary how sections open.
- **Christ** across the whole book, not only at the famous texts, and never forced.

### Checks (must pass before reporting)

```
PYTHONUTF8=1 python scripts/treatments/check.py <book> <ch> [<ch> ...]
```

It runs validate-commentary.py (sections, every verse once, links, `_source`) and also checks that every curly
quotation is BSB wording, that every listed witness is in the chapter's catena, that no ‘v.N’ link points into another
chapter, and that no instruction text leaked into the prose. Fix until it prints `ok`. Helpers do not commit; they report the files written and anything unsure.

**Drafts live outside the repo** (from Mark on). A helper writes to a drafts folder in N - Bible Study's scratch space and checks
with `TREATMENT_DIR=<drafts folder> python scripts/treatments/check.py <book>`; the book is copied into
`data/commentary/exposition/` only when N - theology has read it. Untracked drafts in the tree would block a clean-tree
push and enter the offline manifest, and the commentary page would publish any book that has a `_book.json`.

## Wiring a finished book (N - Bible Study)

1. Read every chapter. Fix framing in place; send N - theology the book's disputed places, quoted.
2. `data/books-content.json`: `books.<book>.commentary` = `{exists: true, coverage: "full", chapters_done: [1..N],
   chapters_total: N}` (load, change, dump with CRLF, as in study-guides.md).
3. The tracker row: ✅ with the commit.
4. `python scripts/build-offline-manifest.py`, `python scripts/validate-data.py`, `npm run build`, then
   `bash scripts/validate-local.sh --pages`; push with `scripts/study-guides/push-when-green.sh` (study-guides.md step 12), and send B - Mgr the
   commit.

## Known debt

The five older treatments quote the KJV in curly quotes (about 3,500 places) and use straight quotes in prose;
`check.py` lists them. Bring them to the BSB rule after the new books, not before.
