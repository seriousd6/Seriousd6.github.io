# Cross-references: a curated strong set and our own evaluation

David, 2026-12-23: "I think some of these cross references are weak, where do they come from?" and, after hearing the
sources, "check the BSB cross references, and we will build our own curated strong set from open source, and our own
evaluation".

## The problem

Almost every link on the site is OpenBible.info's (CC BY 4.0): the Treasury of Scripture Knowledge (TSK, 1830s) plus
readers' votes. The TSK lists every link anyone might want, so many are one shared word or a broad theme. Of its
341,279 links, 38% have 1-2 votes, 49% 3-9, 11% 10-49 and 1% 50 or more. Votes are the only strength the explorer
knows, and a verse's own list shows all of its links, the weakest too.

## Open sources

| Source | Licence | What it gives | Size |
|---|---|---|---|
| OpenBible cross-references (TSK + votes) | CC BY 4.0 | coverage, readers' votes | 341,279 |
| BSB cross-references (`data/crossrefs-curated/bsb.json`, from bsb_usfm.zip) | public domain | hand-chosen: quotations (q), explanatory notes (n), section-heading links (h) | 3,580 (714 q, 840 n, 2,026 h) |
| The site's study notes (`data/ot-in-nt`, `data/echoes`, `data/parallels`) | site's own, AI-assisted | kinds: quotation, prophecy and fulfilment, type, allusion, theme, parallel | ~14,000 |
| Strong's-tagged text (`data/interlinear`) and the BSB text | public domain | our own word test: what the two passages share | every verse |

Looked at and left out: the enhanced TSK (670,558 links, more of the loose kind, conditional licence); the ESV,
NA28/UBS, Thompson and Logos sets (licensed); Scofield 1917 and Cambridge KJV margins (public domain, but no usable
digital data, and Scofield's would need a tradition label).

The BSB's heading links are not all strong (Psalm 21's heading lists all of Proverbs 21 for "the king's heart"), so
every source is a signal to be weighed, not a verdict.

## The method

1. **Signals for every link** (`scripts/crossrefs/build-strength.py`, to come): readers' votes; listed from both
   sides in the TSK; in the BSB's references (and which kind); a kind in the site's study notes; the same five words
   in a row; shared rare words. That means Hebrew or Greek lemmas within a Testament, and English words across the
   two, each weighted by how rare it is and scaled by the passages' length, so a whole-chapter target does not win
   by size.
2. **Our own evaluation.** A sample of about 400 links, drawn evenly from each vote band and each Testament pairing,
   plus BSB-only and notes-only links. Each link is judged blind to its votes and sources by two independent
   readers (Sonnet helpers, at most two at a time) against one written rubric:
   - **3 Strong:** a quotation, the same event told twice, a prophecy and the event it names, or the same
     distinctive phrase, name or rite.
   - **2 Real:** a clear allusion or the same specific subject (person, place, promise, law) that a reader sees once
     shown.
   - **1 Loose:** only a common word or a broad theme (love, sin, heaven, praise).
   - **0 None:** no connection a reader can see.

   Where the two disagree by more than one step, a third read settles it. Their agreement is reported (Cohen's
   kappa). The rubric judges what the two texts visibly share, not doctrine. Whether a link is a type or a
   prophecy stays with the kinds and N - theology's wording.
3. **A score from the signals,** fitted on half the judged sample and tested on the other half. Each link gets a
   tier:
   - **Strong:** mostly 3s.
   - **Good:** mostly 2 or better.
   - **Loose:** the rest.

   Each tier's measured precision is written on the About page beside the method.
4. **The explorer and lists:** by default show Strong and Good, plus any link with a kind, with a "Show loose links
   too" switch. The vote slider stays for readers who want it. The reader's cross-reference panel is B - Reader's
   lane; offer them the tiers.

## Pieces

- [x] BSB cross-references extracted (`scripts/crossrefs/build-bsb-refs.py`)
- [x] Signals for every link (`build-strength.py signals`: 303,368 links once each, 35 s)
- [x] Judged sample, two readers, agreement: 475 judged by two Sonnet readers, 81% exact, weighted kappa 0.81, none 2+
  apart (so no third read). Caveat: two readers of one model agree more than two people would.
- [x] Fitted score and tiers (`build-strength.py evaluate`, `tiers`; `data/crossrefs-strength/<book>.json`, 5.5 MB).
  Held out, random draws only: all links 41% Real or Strong; Strong 7% of links at 98%; Strong + Good 46-48% at
  67%, keeping 80% of the Real-or-Strong (votes 3+ alone: 61% at 53%, keeping 78%). Thresholds Good 0.4, Strong
  0.5. N - theology's floor: a q/f/t kind is never below Good. Lesson: the BSB and noted extras are not random within
  a cell, so they join the fit but never the reported shares (the first run said 46% Strong + Good at 82% because of
  them).
- [ ] Next signal: parallel accounts. Most misses are Samuel-Kings / Chronicles parallels and short quoted commands
  with few votes (2 Samuel 6:1 / 1 Chronicles 15:25, Deuteronomy 5:19 / Matthew 19:18). Tried 2026-12-23: shared
  names (the BSB's capitalised words, rarity-weighted) and parallel ranges from data/parallels. Held out, the
  numbers were unchanged (49% of links at 67%, keeping 80%, against 48% / 67% / 80%), because the random sample holds
  too few parallel accounts to show a gain. Not shipped. To measure it, judge a second sample drawn from the
  Samuel-Kings / Chronicles and Gospel book pairs, then compare the two models on that sample.
- [x] Explorer: the clearer links (Strong + Good) by default, Show menu (?links=strong|all), tier chip + AI badge in the card; method and numbers at /biblepedia/crossrefs/#strength
- [ ] Offer the tiers to B - Reader and B - Mgr

## The reading loop (David 2026-12-23: "apply Ruth and run the full loop")

Every link in scope (Strong or Clear by the score, or left out with 5+ votes: about 171,500 links) is read once by a
Sonnet reader against the rubric, book by book in Bible order. A reading replaces the score's tier (3 Strong, 2 Clear,
0-1 left out; N - theology's floor still holds). A link is read from whichever book reaches it first, so later books
need fewer readings.

- `build-strength.py queue <book>`: writes ../kbs-xr-work/queue/<book>-<k>.json (300 links each) and
  <book>-audit-for-<k>.json (one in ten of batch k-1, read again blind by batch k's reader).
- A reader takes two batches and writes data/crossrefs-curated/review/<book>-<k>.json and <book>-audit-<k>.json.
  At most two readers run at a time.
- `build-strength.py report <book>`: what moved, and the audit agreement. `tiers` applies every reading so far.
- After each book: report, tiers, commit the readings and tiers, push, and send B - Mgr the commit.
- Ruth (pilot): 424 read, 201 moved; audit 77% same score, kappa 0.74. Applied in 4c31b8287.
- Progress: ../kbs-xr-work/loop-state.json (the book under way and its next batch).

