# john 3 — COW synthesis record (LANDED)

**Status: landed as `743b1d6b`, 18 spans over 36 verses, every span grade A, 0
gate violations, 0 fidelity signals.** Final spread 614-637 words; lowest TTR
0.598 and lowest compress 0.440, both on span 31-32. This file is kept for the
source-defect analysis below, which the drafting confirmed and extended; the
drafted spans themselves are superseded by the live data under
`data/commentary/cow-synthesis/john/3.json`, and the per-span findings are in
`docs/agents/cow-synthesis-notes.json`.

The chapter was prepared as a handoff by one worker and drafted by another. The
preparation — the verified 18-span tiling and the located defects — was the
expensive part, and it survived the handoff intact: no span had to be retiled,
and the two expansion anomalies called out below behaved exactly as predicted.

## Why this was a handoff

john 3 is **90,022 usable source words over 36 keys** — far over the ~40k
whole-batch threshold, so it is correctly a batch of one. It was picked from a
clean `git reset --hard origin/master` at `7fbf7f4b`.

No prose was drafted because the worker that picked it had already landed three
chapters in this window (2kings 12, 1chronicles 1, 1samuel 27), prepared the
john 2 handoff that chapter then landed from, and drafted john 4 span 7-9. An
eighteen-span chapter was not finishable from there, and the poke's own rule is
that an abandoned pick costs the run everything and the queue nothing.

**john 3 and john 4 are the last two chapters in the whole queue.** Both now
have tracked preparation; john 4 has 3 of 18 spans drafted under
`docs/plans/john-4-in-flight/`.

## What is here

- `tiling.py` — the verified **18-span tiling**, self-asserting on coverage and
  totals, with each span's usable source words and the expansion a 650-word span
  would record against it. Run it. This is the expensive part and it is **done**.
- No prose. All eighteen spans are unwritten.

For the voice → school mapping of the Johannine catena, which john 3 shares,
see `docs/plans/john-2-in-flight/voice-schools.md` — derived from the corpus
itself, with the `Chrysostom` / `John Chrysostom` and Cyril-of-Jerusalem traps
written out. For how the Catena Aurea stream is harvested in John and what that
forces on a span's declared voices, see the Catena attribution note in
`docs/plans/john-4-in-flight/README.md`; check which shape john 3 has before
drafting, since john 2 and john 4 differ.

## Two spans sit outside the usual expansion range, unavoidably

- **Span `1` (verse 1 alone) holds 14,349 source words**, so a 650-word span
  records an expansion of 0.045, just under the corpus floor of about 0.05. It
  cannot be split — it is one verse — and the figure is partly an artefact of
  the key-1 block carrying Henry's whole-chapter overview plus the Catena. Write
  it at the top of the band and note the ratio rather than trying to fix it.
- **Span `23-24` holds only 1,483 words** against span `22`'s 8,882, because
  verse 24 carries just 264. Splitting 22-24 three ways is worse: verse 24 alone
  is above the 200-word `THIN_SOURCE_MAX` that would license a short thin entry
  and far below what a 350-word floor needs. 23-24 at an expansion near 0.44 is
  the honest option, and spans at 0.55 and 0.73 have already landed elsewhere.

## Source defects already confirmed — file these with synthesis-note.py

- **JFB foreign on a clean stride-6 lattice: keys 2, 8, 14, 20, 26, 32.** Six
  blocks, six keys, every difference exactly 6, and all six foreign. They track
  *one continuous passage of Luke 16 in order*: the unjust steward's deductions
  at key 2 and the maxim drawn from his prudence at key 8, the Pharisees
  sneering at key 14, Lazarus's sores "not closed, nor bound up, nor mollified
  with ointment" at key 20, the stinging acknowledgment of the claimed
  relationship at key 26, and the rich man abandoning all hope for himself at
  key 32. This is the cleanest instance of the defect in the corpus so far —
  earlier chapters showed strides of 6 and 12 with gaps, or repeated blocks, or
  a mix of foreign and genuine keys. Exclude JFB on spans `2`, `7-8`, `14-15`,
  `19-21`, `25-26` and `31-32`; it contributes nothing to john 3.
- **Ellicott chrome at key 36**, the chapter's last Ellicott block and the 14th
  consecutive instance. The block measures 1,330 words of which roughly the
  first 200 are commentary — the real content runs from "Here too we have, in
  the words of John, thoughts which we have found already" through the argument
  that "he that believeth not" is better rendered "he that obeyeth not", the
  word occurring only here in the Gospels and showing that the faith intended is
  the subjection of the will. Everything after that is nav crumbs, Footnotes,
  Copyright Statement, inline CSS and inline JavaScript. Budget span `35-36` by
  its real content, not by the 5,483 the sizer reports.

## Resuming

    git fetch origin master && git reset --hard origin/master
    python3 scripts/synthesis-loop.py size john 3        # expect 90022
    python3 docs/plans/john-3-in-flight/tiling.py        # expect 18 spans / 36 covered

Then per span: split the catena into per-voice blocks, read the largest blocks
first, draft at explicit per-paragraph word budgets of about 130-150 words
(first drafts run 25-60% over the ceiling, so budget before writing rather than
trimming after), and where a draft overshoots, **drop whole sub-threads rather
than trimming clauses** — one pass of four drops beats three passes of clause
surgery, and it keeps the prose readable. Link every scripture ref as `.ref`
before measuring; linking adds one word per ref followed by punctuation. Leave
at least 5 words of headroom under 650. Do **not** add `<strong>` voice
introductions: the landed Johannine chapters carry none.

Then the standard chain: `validate-synthesis.py`, `validate-data.py`,
`audit-synthesis-quality.py --gate --book john --chapter 3`, notes, and
`finish john 3 --unattended --push`.

## Drafting in progress — spans 1 through 11 written

`spans.py` holds the verified span table in the form `build.py` wants (the
18 spans with their labels and the JFB exclusions). `spans/*.html` holds the
spans drafted so far, named by first key, each measured in band and graded A:

    1   630w  A      7   629w  A
    2   620w  A      9   633w  A
    3   614w  A     11   637w  A
    5   629w  A

Seven of eighteen. Remaining: `14-15`, `16-18`, `19-21`, `22`, `23-24`,
`25-26`, `27-28`, `29-30`, `31-32`, `33-34`, `35-36`.

### Source findings added while drafting

- **The JFB lattice is confirmed independently.** The voice label is
  `Jamieson, Fausset and Brown` and it appears at keys 2, 8, 14, 20, 26, 32 and
  **nowhere else** in the chapter — the stride-6 lattice exactly as recorded.
  Keys 2 and 8 carry Luke 16 in order (the steward's deductions, then the maxim
  drawn from his prudence), so the passage advances across landings.
- **Ellicott's John 3:8 note is split and wrapped to the chapter's start.** His
  block at key 8 is genuine and ends by promising to "state briefly the grounds
  on which it rests" for rendering the verse *the Spirit breatheth*. Those
  grounds are the blocks filed at keys **1, 2, 3, 4, 5 and 6**, in argument
  order: the count of πνεῦμα in the New Testament (key 1), the cognate verb
  (key 2), the objection to personifying "wind" (key 3), σound versus voice for
  φωνή (key 4), the conclusion that the rendering suits the context (key 5), and
  the authorities — Origen, Augustine, Bengel, Maurice (key 6). Six fragments of
  one footnote, distributed over the six keys preceding its home. Ellicott at
  keys 7 and 8 is genuine, so the wrap is bounded: **budget spans `1`, `2`,
  `3-4` and `5-6` with no Ellicott content at all.**
- **Every one of those fragments ends with a bare `A.T.`** — and so does the
  foreign JFB block at keys 2, 8 and 26. The truncation is therefore not
  Ellicott's data: whatever block precedes the Robertson block loses
  Robertson's label and keeps its initials.
- **The Catena Aurea stream is labelled `Augustine` in john 3**, not
  `Chrysostom` as in john 2. Keys 1 and 13 carry it with Bede, Chrysostom,
  Augustine, Haymo, Gregory and Theophylact as in-body sub-attributions. At
  **key 9 the stream has no label at all** — 603 words parsed as UNATTRIB,
  opening on a bare `Haymo:`.
- **The Cyril of Jerusalem intrusion in Wesley is mostly correct here.** The
  same block appears at keys 3, 5 and 8. At key 5 Cyril quotes John 3:5 and at
  key 8 he quotes John 3:8 and names Nicodemus, so both landings are apt; only
  **key 3 is spurious**. This supports the trigger identified in john 18: the
  matcher keys on scripture quoted inside the father's own text.
- **Chrysostom's blocks at keys 5 and 6 open with homily chrome** (the preamble
  about children going daily to their teachers, and "two days only in the week
  do we exhort you"), and key 6 ends with an **Augustine block that is chrome
  throughout** — "the intimation with which we yesterday excited your attention",
  the debt of a discourse, what was effected concerning the peace of the Church.
  No exegesis of the verse in it.
- **Calvin's apparatus damage runs through the chapter**, as in john 2: the
  French translator's glosses appear inline at keys 2, 5 and 12, and the
  editorial footnote on the 1553 and 1555 publication dates is dumped into the
  middle of his key-1 block.
