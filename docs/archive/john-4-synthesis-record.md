# john 4 — COW synthesis record (LANDED)

**Status: LANDED as `da72748b`, 18 spans over 54 verses, every span grade A, 0 gate violations, 0 fidelity signals.** Final spread 597-645 words by the validator's count; lowest TTR 0.611 and lowest compression 0.430, both on span 43-45. With this chapter the COW synthesis corpus is complete but for the one blocked chapter: all four queues read empty. This file is kept for the source analysis below; the drafted spans are superseded by `data/commentary/cow-synthesis/john/4.json`, and the per-span findings are in `docs/agents/cow-synthesis-notes.json`.

**Drafted by three sessions in turn** — spans 1-3 and 4-6, then 7-9, 10-12 and 13-15, then 16-18 through 52-54 — which is why the file reads as a running handover. Superseded claims are corrected in the notes, in particular the statement below that the Catena stream is headed Theophylact: that holds for span 7-9 only.

~~Status: 2 of 18 spans drafted. NOT committed to the data tree.~~ The queue
still offers john 4 (nothing is claimed or locked), so the pick is not lost —
but the drafting below is real work that would be, since it lived only in a
session scratchpad.

## Why this is a handoff and not a finished chapter

john 4 is **94,523 usable source words over 54 keys** — over the ~40k
whole-batch threshold, so it is correctly a batch of one. It was picked from a
clean `git reset --hard origin/master` at `8a5734cd`.

It was not finished because the worker's context degraded past the point where
careful exegetical prose is safe to write. The direct cause is mechanical, not
editorial: the hourly poke routine
(`trig_019Kd3xEeRNyLNuth964AEu5`, "COW synthesis — poke worker B (:43)") has
been firing for **5+ days** against a session that consumes 1–2 batches per
window. 67 byte-identical copies were drained in one window and **56 were still
queued**, at roughly 20k tokens per drain. That is the whole defect: the queue
spends the context the chapter needs.

## What is here

- `tiling.py` — the verified 18-span tiling (`spans: 18 covered: 54 source
  keys: 54`). This is the expensive part and it is **done**. Copy it straight
  into the `JFB=`/`SPANS=` block of a fresh `build.py`.
- `span-1-3.html` — **finished, 649vw, in band.**
- `span-4-6.html` — **finished, 635vw, in band** (was 718vw). Brought down by
  dropping whole sub-threads, as this file asked, not by clause trimming: the
  two it named (Barnes's well measurements, which duplicate Ellicott's, and
  Clarke's Sychar-from-drunkenness derivation, which Ellicott's better-attributed
  contempt-etymology already carries), plus Lightfoot's Josephus citation on the
  Galilean route, Gill's reconciliation of the apostolic prohibition, and
  Calvin's report of Jerome on Sichem. All eight voices are still named —
  Clarke 2, Robertson 6, Lightfoot 1, Gill 2, Ellicott 6, Henry 2, Barnes 2,
  Calvin 1 — and the span grades A (zip 0.480, TTR 0.649).
- `span-7-9.html` — **finished, 642vw, in band, grades A** (zip 0.480, TTR
  0.656). Ten voices named: Ellicott 3, Calvin 2, Gill 2, Barnes, Chrysostom,
  Robertson, Wesley, Clarke, Lightfoot, Theophylact. JFB is correctly excluded
  here — its key-7 block is foreign, carrying the increased-faith and
  unprofitable-servant material from Luke 17, which confirms the JFB exclusion
  this file's tiling already sets for the span. Zero 8-gram overlap with spans
  1-3 and 4-6.
- `span-10-12.html` — **finished, 641vw, in band, grades A** (zip 0.491, TTR
  0.636). Eight voices named: Calvin 5, Ellicott 3, Clarke 2, Wesley 2,
  Lightfoot 2, Barnes, Robertson, Gill. No JFB in keys 10-12, consistent with
  the stride. Zero 8-gram overlap with spans 1-3, 4-6 and 7-9. The span's real
  dispute is whether the woman's reply is reverence or mockery: Ellicott hears
  her tone change to respect and "Thou, being a Jew" pass into the reverential
  "Sir", while Lightfoot has her speaking "with all the scorn that could be" and
  Calvin has her mocking outright — both recorded.
- `span-13-15.html` — **finished, 647vw, in band, grades A** (zip 0.482, TTR
  0.625). Nine voices: Chrysostom, John Chrysostom, Calvin, Barnes, Wesley,
  Cyril of Jerusalem, Clarke, Ellicott, Robertson. Zero 8-gram overlap with the
  four earlier spans. JFB's key-13 block is a ten-word stub, "probably on the
  confines of both" — a bare cross-reference residue rather than displaced
  prose, so this stride point is the *other* shape of the defect; the exclusion
  the tiling sets for the span is right either way.
- Spans 16-18 through 52-54 (13 spans) — not written.

**Weighed and dropped from span 13-15**: Ellicott's apparatus note on "come
hither" (the Sinaitic and Vatican reading "come through hither", Alford's "come
all the way hither" against Godet's "pass by here" and his supposition that the
woman was returning from work at meal-time, with Ellicott's own judgment that
the reading is uncertain and probably arose from dittography of the previous
word's last syllable) and the Catena's Augustine figure of the well-water as the
pleasure of the world, drawn with the waterpot of the lusts. The first draft ran
807vw. The apparatus note is the more losable of the two; Augustine's figure
would be worth restoring if a later pass finds room.

**This session is drafting john 4 only** (spans 7-9, 10-12, 13-15 so far) and is
not touching any other chapter. A worker picking up john 4 should start at span
16-18 and check the newest commit touching this directory first — see the claim
gap filed in the notes: the picker reads the data tree, not these files.

**Weighed and dropped from span 10-12**: the four-way account of what "the gift
of God" is (Clarke's free gift given without asking or entreaty, Robertson's
identification with the gift of John 3:16, Barnes's either-or, Ellicott's note
that expositors differ very widely with the summaries in Meyer and Godet) and
Barnes's reading that she supposed Jesus meant to direct her to a better well,
finding water being a matter of signal success in that region. The first draft
ran 980vw. The gift-of-God thread is the stronger of the two if a later pass
finds room; it was cut because the span already carries Ellicott's reversal of
the scene, which is the same material put to better use.

**Weighed and dropped from span 7-9**, so a successor need not re-reason it: the
Catena's humility excursus on the disciples' errand (Chrysostom on the Lord's
carelessness about food, that it lay in his power not to send them all away, and
that men of humble origin raised suddenly to dignity are the more liable to be
lifted up) and Augustine's figure of the woman as the type of the Church, not
yet justified but just about to be, coming from a foreign people as the Church
was to come from the Gentiles. Both are genuine and both are good; they were cut
as whole sub-threads because the span was 1,015vw on the first pass and the
remaining material carries the pericope's actual dispute. If a later pass finds
room, Augustine's figure is the stronger of the two.

**Catena attribution, important.** In john 4 the Catena Aurea stream is
harvested as a block *headed* `Theophylact` with the fathers' own abbreviations
inside it (`AUG.`, `CHRYS.`, `ORIGEN.`, `BEDE.`, `THEOPHYL.`) — unlike john 2,
where the splitter finds separate blocks for each father. So a span that uses
this material must either declare Theophylact and attribute the content to his
stream, as span 7-9 does, or declare the individual fathers and accept that the
attribution is groundable only inside a Theophylact-headed block. The first is
safer for the fidelity checker; pick one and be consistent across the chapter.

**Convention note:** the landed Johannine chapters do **not** introduce voices
with `<strong>` tags — check john 2 at `25a3c1d1`, where no entry carries one.
That differs from the Old Testament chapters the recent batches have been doing,
where every declared voice gets a bold first mention, and `validate-synthesis.py`
does not require either. Do not add bold introductions to these spans; the two
drafted here are already consistent with the landed john 2.

## Resuming

Harness pattern, then paste `tiling.py` into `build.py`:

    S=<scratchpad>/jn4
    mkdir -p $S/patch
    cp <prev-chapter-dir>/{_common,build,chk,dig,pchk,rd,setmeta,survey,sweep,vw,win}.py $S/
    sed -i "s/^BOOK,CH=.*/BOOK,CH='john','4'/" $S/_common.py

Copy `span-1-3.html` back to `patch/1.html` and `span-4-6.html` to
`patch/4.html` and carry on from span 7-9. Draft at ~150 words per paragraph to
avoid trim cycles, and leave **>=10 words of headroom** under 650 — the
validator can count up to 3 higher than `vw.py`.

Then the standard chain: `build.py` -> `vw.py` -> `sweep.py` -> voice
cross-check -> `setmeta.apply(META)` -> `validate-synthesis.py` ->
`audit-synthesis-quality.py --gate --enforce-all --book john --chapter 4` ->
`synthesis-fidelity.py --book john --chapter 4 --signals-only` -> notes ->
`finish --dry-run` -> `finish --unattended --push`.

## Source notes for john 4, already gathered — file these with synthesis-note.py

- **JFB foreign-chapter intruder at seven lattice points** (keys 1, 7, 13, 25,
  31, 37, 49) — a new maximum. Differences 6,6,12,6,6,12: stride 6 with keys 19
  and 43 skipped. JFB is excluded from the spans containing it.
- Ellicott nav-crumb chrome at key 54 (would be the 16th consecutive chapter).
- Henry is **block-keyed at keys 4, 27 and 43**, holding 9,551 / 6,789 / 4,139
  words — 20,479 words between three anchors. Strong case for span-aware source
  resolution.
- The Catena Aurea stream is block-keyed to pericope-opening verses.
- Calibration datum: a 94.5k-word chapter tiles into 18 spans.

## Substantive content already weighed (span 1-3, kept)

Augustine and Chrysostom on the withdrawal; the baptized/baptized-not
contradiction (Augustine states it, Chrysostom locates the error in the
informers, Ellicott corrects the report rather than the writer); Calvin's
doctrine that baptism's power depends on its Author and not its minister;
Ellicott on "again" and the chronology, Henry's ~six months against Gill's
~eight, closing on Tertullian's *Fit, non nascitur, Christianus*.

## Work split — read this before picking a span (2026-12-06 13:45 UTC)

**Two sessions have now drafted the same span twice.** `span-13-15.html` was
written independently by `session_013xkvPJq515yFmCAvqphtBx` and by
`session_01BdCRyGizjgvGFkFJur2Sos` within the same hour; the committed copy is
the latter's (`35539270`) and the duplicate was discarded. Neither session did
anything wrong — the picker reads the data tree, not this directory, so nothing
claims a span. Until something does, **this file is the claim.**

So that the remaining spans are not drafted twice, work from the two ends:

- **`session_013xkvPJq515yFmCAvqphtBx` is taking the spans upward from `19-21`**
  — 19-21, 22-24, 25-27, 28-30, 31-33, 34-36 — and has `16-18` finished below.
- **A second session should take the spans downward from `52-54`** — 52-54,
  49-51, 46-48, 43-45, 40-42, 37-39 — and push each as it lands, so the other
  end can see where to stop.

Whoever reaches the middle first and finds the next span already pushed has the
chapter complete and should build, validate and land it. **Push each finished
span on its own rather than batching**, since a span that exists only in a
scratchpad is invisible to the other session and is what caused the collision.

### Spans finished since the first handoff

- `span-13-15.html` — 647vw, grade A, nine voices (committed as `35539270`).
- `span-16-18.html` — 635w by the validator's own counter, grade A (zip 0.463,
  TTR 0.655). Eight voices: Calvin 3, Ellicott 4, Barnes 3, Robertson 2,
  Lightfoot, Clarke, Gill, Wesley. The span's dispute is what the five husbands
  were: Lightfoot convicts her of impudent adulteries and Calvin of being a
  froward wife who constrained her husbands to divorce her, while **Clarke
  denies any of it is clear**, since an adulteress was to be put to death under
  both the Jewish and the Samaritan law and not divorced. Barnes, Wesley and
  Ellicott all decline to decide.
  **Weighed and dropped**: Clarke's remark that exaggerators let nothing pass
  without increase, with Heracleon giving her six husbands and Jerome
  twenty-two — restore it first if a later pass finds room, since it is the
  span's only external-tradition note.

### Tiling correction — span 19-21 must exclude JFB

The tiling as handed off excluded JFB on spans 1-3, 7-9, 13-15, 25-27, 31-33,
37-39 and 49-51, but **not on 19-21**. Key 19 does carry a JFB block, and it is
foreign: *"rather, were not the ten cleansed? an example (by the way) of
Christ's omniscience [Bengel]"* — Luke 17 again, like key 7, and ending in the
same stranded `A.T.`. The JFB keys in this chapter are **1, 7, 13, 19, 25, 31,
37, 49** — stride 6 with a gap at 43. `tiling.py` here is corrected; a worker
who copied the old table into `build.py` should re-check that line.
