# Apologetics: lane guide

Who holds it: **the apologist** (named by the owner, 2026-12-21), who also holds the evangelist's work
([evangelism.md](../plans/evangelism.md)). Step 13 of the site plan.

- **Scheduled work:** [the first edition](../plans/apologetics-first-edition.md), 41 pages. Progress:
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
- Not ours: the diagram files (B - Visuals builds from our specs), the Reader, search, maps, the
  timeline, the other Library importers. Ask through B - Mgr.
- Work only in the worktree `..\kbs-apologist` (branch `apologetics`), never the main clone.

## Before every push

`npm run build`, `node tools/check-pages.mjs`, `python scripts/validate-data.py`, `python -X utf8 scripts/build-offline-manifest.py
--check`. Never bump a cache number by hand. Send B - Mgr the commit when pages are ready for the box.

## Making a page

The six gates of the first-edition plan: sources and facts, written, hostile read, N - theology, visual, live. Tick each in the
checklist with the commit.

## Rules that are easy to break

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
- No new section until the first edition is live.
