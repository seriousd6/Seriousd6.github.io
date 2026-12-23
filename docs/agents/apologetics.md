# Apologetics: lane guide

Who holds it: **the apologist** (named by the owner, 2026-12-21), who also holds the evangelist's work
([evangelism.md](../plans/evangelism.md)). Step 13 of the site plan.

- **Done:** [the first edition](../plans/apologetics-first-edition.md), 42 pages. Record:
  [apologetics-checklist.md](apologetics-checklist.md).
- **Which pages exist:** [the register](../plans/apologetics-pages.md). Change it by editing
  `scripts/apologetics/build-register.py` and running `python scripts/apologetics/build-register.py .` (it rewrites the register and
  this lane's checklist table, and fails on a repeated address). Add a page there before writing it.
- **The map, not scheduled:** [apologetics.md](../plans/apologetics.md), [heresies-and-movements.md](../plans/heresies-and-movements.md),
  [modern-debates.md](../plans/modern-debates.md), [apologetics-further-sections.md](../plans/apologetics-further-sections.md),
  [apologetics-visualizations.md](../plans/apologetics-visualizations.md), [evangelism.md](../plans/evangelism.md), and the 104 works of
  [apologetics-sources-checklist.md](apologetics-sources-checklist.md).
- **Read first:** [the review](../plans/apologetics-review.md); `docs/plans/answers/CLASSIC.md` and
  [apologetics-rulings.md](apologetics-rulings.md), whose rulings bind.

## Status (2026-12-22)

**The first edition is done and on the box** (master 624290e08; box refresh e56ea7f12). All 42 pages passed the six gates
([checklist](apologetics-checklist.md); `q` in the V column = picture queued for the second edition). The five pictures are live
(B - Visuals; specs in [apologetics-visual-specs.md](apologetics-visual-specs.md)). The 30 search questions pass 30 of 30.
The owner has been told it is ready to read. **Nothing new starts until he has read it and said what next.**

The pages, in `docs/plans/answers/`: `15-gospel.txt`, `16-core-case.txt`, `17-teachings.txt`, `18-doubt.txt`, `19-movements.txt`,
`20-front-door.txt`; deepened entries stay in their old files (`7-belief`, `10-god-jesus`, `4-science`, `11-salvation`, `12-walk`,
`13-suffering-last`, `9-church`). Hostile-read reports and facts ledgers were scratch files and are not kept; each commit message
says what was fixed.

**Changed while you were away (2026-12-23, Step 14 piece 3, applied by N - Bible Study on B - Mgr's word, wording by
N - theology):** N - theology read the 31 Questions that share a name with a Biblepedia article for agreement. Answers
changed: `lords-supper` differ (spiritual presence: Reformed and confessional 1689 Baptists; memorial: most Baptists and
many evangelicals), `free-will` differ (Lutherans added, Formula of Concord 2), `trinity` differ (the Orthodox do not use the
Athanasian Creed), `moral-law` short answer (unbelievers can know and do right, Romans 2:14; the line about the page cut),
`war` differ (the Orthodox moved out of the just-war list: fighting in defense allowed, killing in war an evil needing
repentance, Basil Letter 188 canon 13), `spiritual-gifts` differ (the Catholic view of charisms, Lumen Gentium 12, Catechism
799-801). The articles baptism, gospel and war were corrected to match. Later the same day: the `jesus-resurrection` differ
(the Orthodox confess the Nicene Creed only; the Apostles' and Athanasian creeds are the West's), and the front door's
test of heresy (the Nicene Creed and Chalcedon; the Athanasian Creed's filioque is not a test).

## What is next (when the owner says)

- **The map, not yet scheduled:** the plans listed above (second-edition pages are the `2` rows of the register; about 16 pictures
  marked `q`). The owner picks the next batch.
- **Library imports still to do:** Westcott, *The Gospel of the Resurrection*; Orr, *The Resurrection of Jesus*; Kenyon, *Our Bible
  and the Ancient Manuscripts* (1895). All three exist only as archive.org scans, so the OCR text must be checked page by page.
  Locations in [apologetics-facts.md](apologetics-facts.md). The 10 other first-edition works are imported.
- **Known gaps:** the Library's Athanasian Creed (`data/library/docs/athanasian-creed.json`) stops at clause 27, so its last clause
  is stated, not quoted, on the universalism page. The Black Hebrew Israelites page answers only Israel United in Christ (the one
  camp that publishes its teaching); other camps wait for their own sources. `quran-crucified` and `quran-three` in
  `data/answers/sources.json` are older entries the new Islam page does not use; `mormons-and-jehovahs-witnesses` still cites them.

## How to build

- **Library imports:** `scripts/apologetics/import-sources.py` (Gutenberg and CCEL works through the shared importers
  `scripts/import-gutenberg-works.py` and `scripts/import-ccel-works.py`; catalog via `scripts/import-library-history.py`). After
  Library text changes run `scripts/update-library-search-index.py` and `scripts/clean-library-texts.py`, and revert any works the
  cleaner touches that are not ours (`git checkout` them by name).
- **Answers:** edit `docs/plans/answers/*.txt`, then `python -X utf8 scripts/add-answers.py` (check) and `--write` (writes
  `data/answers/written.json`). It checks every BSB quotation, reference, Library and outside-source quotation
  (`data/answers/sources.json`, one-space indent: keep it), Read link and Asked collision. Outside links go only in the `Read:` line; to link another page of the site in body text write `{/answers/church-hurt/|Hurt by the church}` (checked like `Read:`). Every pointer to another page ("see the page on X") must be such a link: the checker faults "page on", "page about", "study on" and bare "(/answers/...)" paths that are not linked (David, 2026-12-22);
  `[...]` in body text is a Bible reference.
- **Asked rules:** a space = all of these words, `|` = any of these for ONE word (not whole phrases). The rule matching the most
  of the visitor's words wins, so give each page a specific 2-5-word rule.
- **Search test:** `node tools/check-pages.mjs --search --questions tools/apologetics-search-questions.json` (30 questions; a hit
  must be in the first three and, for an answer, show one of its key verses). The site's own 100 (`--search` alone) must not drop
  (97 on 2026-12-22).
- **The register:** `python -X utf8 scripts/apologetics/build-register.py .` (the `.` argument is required). It keeps the ticks.
- **The method that worked:** a Sonnet helper drafts to the scratchpad; a fresh helper does the hostile read, briefed as the
  page's best-informed opponents (and adherents, for living groups); a third applies the fixes with written guardrails; then
  merge, build, push, N - theology, box. At most two helpers at once.

## What the owner asked (2026-12-21)

A front door and the full case; the Christian response to "all the heresies and other cults in the world"; the modern atheist
and philosophical debates; nine further sections; the good that Christianity does; as many of the sources as possible; a
treatise on why the faith is better than every other view of the world; diagrams planned with the pages. Then an adversarial
review, and yes to its fixes: stop adding, correct the mistakes, one register, a first edition, a hostile read. Last, the
evangelist's work: "tools and articles oriented towards sharing the gospel with unbelievers, the lost, the deceived".

## Files

- Ours: `docs/plans/apologetics*.md`, `heresies-and-movements.md`, `modern-debates.md`, `docs/agents/apologetics*.md`,
  `scripts/apologetics/`. For this edition, by B - Mgr's word of 2026-12-21, also `scripts/add-answers.py`, `src/pages/answers/`,
  `data/answers/` and `docs/plans/answers/` (the live answers must render exactly as before: diff the built pages), and the
  import of the first edition's 14 Library works. The two list pages live at `/answers/reasons-for-faith/` and
  `/answers/teachings/`.
- Not ours: the diagram files (B - Visuals builds from our specs), the Reader, search (N - Bible Study: ask first), maps, the
  timeline, the other Library importers. Ask through B - Mgr.
- Work only in the worktree `..\kbs-apologist` (branch `apologetics`), never the main clone.

## Before every push

`npm run build`, `node tools/check-pages.mjs`, `python scripts/validate-data.py`, `python -X utf8 scripts/build-offline-manifest.py
--check`. Never bump a cache number by hand. Send B - Mgr the commit when pages are ready for the box.

## Gotchas

- **Rebuild before checking.** `check-pages.mjs` tests `dist/`; after a pull, run `npm run build` first or it reports another
  lane's new pages as failures (this happened once with the Exodus guides).
- `scripts/diagrams/push-master.sh` rebases and pushes; it stops on an unclean tree (a generated file with only line-ending
  changes counts: restore it) and does **not** stop on check-pages failures, so run that yourself first.
- Files are CRLF; edit with newline-preserving code. `validate-data.py` needs `python -X utf8` on Windows.
- Never `git stash` (the stash list is shared with other sessions); copy files to the scratchpad instead.
- Box checks: the site is served from the `nomad_custom_bible_study` container (see `scripts/box/refresh-bible-site.sh`); curl
  `/answers/<slug>/` with `-H "Host: nomad_custom_bible_study"` at the container's IP, and grep for the new wording.
- **Search is N - Bible Study's lane** (`assets/js/search-*.js`, `tools/search-questions.json`). Ask them before changing it. One
  change was made without asking on 2026-12-22 (Asked words are never spell-"corrected"; ecd96ab3f); B - Mgr passed the note on.

## Making a page

The six gates of the first-edition plan: sources and facts, written, hostile read, N - theology, visual, live. Tick each in the
checklist with the commit.

## Rules that are easy to break

- **Every answer is strong** (the owner, 2026-12-22). State the objection in its strongest form, then answer it and end on the
  answer, not on a concession. No "neither is proof", "those are fair points" or "history cannot decide it for you" endings. Lead
  with the strongest positive evidence: enemies' admissions, details no one would invent, hostile witnesses, independent agreement.
  Strength never loosens accuracy: sources only, "most" where there is no count, silence worded as what the record shows. Brief
  hostile-read helpers to test accuracy, not to soften conclusions. All 179 answers were strengthened to this standard on 2026-12-22 (by file, with Sonnet helpers under a shared brief; N - theology read every batch). New answers must meet it from the first draft.

- Never repeat a live answer: deepen it on its own address.
- Nothing from memory on a page. The plans' titles and years are unverified.
- A living group's teaching comes only from its own sources that we hold. If we hold none, the page is not written.
- Answer the teaching, not the people. No scandals, no court cases, no named living person on the abuse page.
- No page says an argument proves more than it does. No chart gives ticks and crosses.
- A claim in the "good Christianity does" pages must pass the test of "Arguments Christians should not use".
- Rome, Orthodoxy and the Reformation are "Where Christians differ". The Church of the East and the Oriental Orthodox churches
  are never called Nestorian, Monophysite or Eutychian (ruling 4). No tradition is called Pelagian or semi-Pelagian (ruling 2).
- God's knowledge of the whole future is firm teaching. Only how it fits with human freedom is a "differ" point.
- The gospel is never shortened to make it easier to accept; no pressure, no tricks, no counting of decisions.
- The well-known gospel outlines belong to their publishers: named, not copied.
- No new section until the owner has read the first edition and chosen what is next.
