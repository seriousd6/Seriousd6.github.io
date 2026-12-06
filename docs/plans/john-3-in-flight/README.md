# john 3 — COW synthesis prepared, not drafted (handoff)

**Status: tiling verified and the chapter's two source defects located. No prose
written. Nothing committed to the data tree.** The queue still offers john 3, so
the pick is not lost; what is here is the preparation that would otherwise be
repeated.

## Why this is a handoff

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
