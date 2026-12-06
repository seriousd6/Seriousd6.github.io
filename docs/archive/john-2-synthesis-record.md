# john 2 — COW synthesis record (LANDED)

**Status: LANDED as `25a3c1d1`, 9 spans over 25 verses.** Kept for the source
analysis below. The voice-to-school mapping that lived beside this file, derived
from the corpus itself and used by every Johannine chapter since, is now at
[../agents/johannine-voice-schools.md](../agents/johannine-voice-schools.md).

## Why this is a handoff

john 2 is **55,839 usable source words over 25 keys** — over the ~40k
whole-batch threshold, so it is correctly a batch of one. It was picked from a
clean `git reset --hard origin/master` at `688bd257`.

It was not drafted because the worker that picked it had already landed three
chapters in the same window (2kings 12, 1chronicles 1, 1samuel 27) and could not
finish an eleven-span chapter without degrading partway. The poke's own rule is
that an abandoned pick costs the run everything and the queue nothing, so the
expensive, cheap-to-verify part was done and tracked instead of opening prose
that would stall. **Every remaining legacy chapter is now over the ceiling**
(john 2 at 55,839, john 18 at 68,585, john 3 at 90,022, john 4 at 94,523, the
last already handed off under `docs/plans/john-4-in-flight/`), so the loop needs
a worker with a fresh window, not another poke at a spent one.

## What is here

- `tiling.py` — the verified **11-span tiling**, with each span's usable source
  words and a one-line note on what it covers. It asserts its own coverage and
  totals; run it. This is the expensive part and it is **done**.
- `voice-schools.md` — the **voice → school mapping derived from the corpus
  itself**, by counting which school each voice's summaries actually open under
  across every existing `john/` and `matthew/` tags entry. john 2 carries
  nineteen voices, most of them absent from the Old Testament chapters the
  recent workers have been doing, and nothing in `docs/agents/` recorded the
  mapping. Reusable for every remaining John chapter.
- No prose. Spans 1 through 23-25 are all unwritten.

## Why eleven spans and not four

The chapter's four narrative movements (Cana 1-11, Capernaum 12, the temple
13-22, the close 23-25) are the wrong unit here. Four spans of 650 prose words
against 55,839 source words gives expansion ratios as low as 0.026, far under
the corpus floor of 0.05, and would mean distilling eleven voices into one tile.
Eleven spans at ~5,000 source words each keep every ratio between 0.07 and 0.20,
which is where the rest of the corpus sits. Calibration: john 4 at 94,523 words
tiles into 18 spans, so ~5,000 source words per span is the house rate.

Henry anchors at keys **1, 12 and 23** (5,133 / his key-12 and key-23 blocks),
and the span boundaries respect all three. The Catena voices — Chrysostom,
Augustine, Origen, Theophylact, Bede, Alcuin, Cyril of Jerusalem — are
block-keyed to pericope openings, clustering at keys 1, 4, 5, 11, 12, 13, 14,
16, 18, 20, 21, 22, 23.

## Source defects already confirmed — file these with synthesis-note.py

- **JFB is foreign at keys 4 and 16 but genuine at key 10.** Both foreign blocks
  come from the parable of the prodigal son in Luke 15: key 4 carries the
  conversion passage ("Though no more worthy to be called his son, the prodigal
  sinner is taught to claim the defiled, but still existing relationship"), key
  16 the elder brother and "Like as a father pitieth his children". Key 10,
  though, is a real three-word gloss on the good wine — "kept for festive
  occasions". **This is a new signature:** the same voice is displaced at some
  keys and sound at another inside one chapter, so a blanket per-chapter
  exclusion of JFB would throw away a genuine gloss. Exclude JFB on the spans
  holding keys 4 and 16; declare it on the 7-10 span.
- **Ellicott chrome at key 25**, the chapter's last Ellicott block, which would
  be the 13th consecutive instance. Real commentary is about 60 words ("And
  needed not — better, and because He needed not... He then, as always, read
  what was in man"), followed by nav crumbs, Footnotes, Copyright Statement and
  kilobytes of inline CSS and JavaScript. It inflates the 23-25 span's apparent
  source by roughly 1,600 words, so budget that span by its real content.

## Resuming

    git fetch origin master && git reset --hard origin/master
    python3 scripts/synthesis-loop.py size john 2        # expect 55839
    python3 docs/plans/john-2-in-flight/tiling.py        # expect 11 spans / 25 covered

Then the standard chain per span: split the catena into per-voice blocks, read
the largest blocks first, draft at explicit per-paragraph word budgets (drafts
run 25-60% over the 650 ceiling on the first pass, so budget before writing
rather than trimming after), link every scripture ref as `.ref` before measuring
(linking adds one word per ref followed by punctuation), then the usual
`validate-synthesis.py`, `validate-data.py`,
`audit-synthesis-quality.py --gate --book john --chapter 2`, notes, and
`finish john 2 --unattended --push`.

Leave **>=5 words of headroom** under 650: the validator's count can run a
little above a hand count.
