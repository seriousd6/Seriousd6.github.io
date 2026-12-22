# Apologetics, the first edition

> **Approved in outline by the owner, 2026-12-21** (he said yes to the [review](apologetics-review.md)'s eight steps). This is
> the only part of Step 13 that is scheduled. The other plans are the map: nothing in them is built until the owner has read
> this edition live and chosen what comes next. No new section is added to any plan until this edition is live. (One was: the
> owner added [the evangelist's work](evangelism.md) the same day, and six of its pages are in this edition.)

## What it is

42 pages that stand on their own: a reader who arrives with any of the common questions finds a full answer, and no link leads
to an empty page. 30 are new and 12 are answers that exist and are deepened on the same address. The list is the "First edition"
lines of the [register](apologetics-pages.md); progress is in the [checklist](../agents/apologetics-checklist.md).

| Group | Pages |
|---|---|
| The front door (5) | The hub; "What an argument can and cannot do"; "How to recognise false teaching"; the directory of teachings; "Arguments Christians should not use" |
| The core case (12) | Reasons to believe in God; the beginning of the universe; fine-tuning; the moral law; faith and evidence; who Jesus is; did Jesus exist; the Gospels as eyewitness history; has the Bible been changed; who chose the books; evil (two pages) |
| The resurrection (3) | The answer; the other explanations; the Easter accounts side by side |
| The roots (8) | Arianism, Modalism, Gnosticism, Marcion, Pelagianism, the Judaizers, Montanism, Universalism |
| Movements and faiths (4) | The Latter-day Saints; Jehovah's Witnesses; the Black Hebrew Israelites (added by the owner, 2026-12-21); Islam |
| Doubt (3) | "I'm not sure I believe any more"; "I am taking my faith apart"; "Someone I love has left the faith" |
| Sharing the gospel (6) | "What is the gospel?"; "How can I be saved?"; "I have believed. What now?"; how to explain the gospel simply; the Romans Road; how to share your faith ([evangelism.md](evangelism.md)) |
| The objection of the day (1) | "Is the church's teaching on sex and gender harmful?" |

At about 1,200 words a page this is about 50,000 words, about two-thirds of what Answers holds today.

## The format: the Answers format, as it is

The pages are answers, built by `scripts/add-answers.py` from text files, like the 151 that are live. This needs no new page
type. Three small changes are made by this lane, which holds the Answers files for this edition:

1. Two new groups, **Reasons for faith** and **Teachings and movements**.
2. A length for these two groups of up to about 1,500 words (the rule now is 500 to 750). "Going deeper" is an ordinary `##`
   section at the end, so the plain answer still comes first.
3. One optional line, `Checked:`, with a date, shown at the foot of a page that has dated facts or describes a living group.

The hub and the directory are two new pages that list answers by group and by question. Everything else the plans imagined (the
question chooser, "compare two", Reader notes, a book) is left out of this edition.

The rulings in `docs/plans/answers/CLASSIC.md` bind every page: the firm teachings are never "differ" points; quotations are exact
BSB words; creeds and Library works are quoted only through the Library; a live answer is never repeated.

## Visuals: five, all of kinds that exist

| Visual | Kind | On |
|---|---|---|
| The case at a glance | chain | The hub |
| How soon the witnesses wrote | timeline | `gospels-eyewitness`, `did-jesus-exist` |
| The resurrection: the facts and the explanations | compare, cells in words | `jesus-resurrection` |
| "Not the telephone game" | tree | `can-the-bible-be-trusted` |
| The family tree of error | tree | The directory, and each root page |

The apologist writes each as a spec; B - Visuals builds it when its list allows. A page goes live with its facts in a table and
gains the picture when it is built. The argument map is asked of B - Visuals as the first new kind, but no page waits for it: the
steps are a numbered list in the text until then.

## Sources: 14 works, none needing a reply file

Only what these pages quote is fetched now, from the [sources checklist](../agents/apologetics-sources-checklist.md): Paley's
*Evidences*; Greenleaf; Westcott and Orr on the resurrection; Lightfoot; Kenyon; Flint's *Theism*; the outside writers (Tacitus,
Pliny, Suetonius, Lucian); the early lists of the books; Athanasius *Against the Arians*; Tertullian *Against Praxeas*; Hippolytus
*Against Noetus*; Augustine's two works against Pelagius. The rest of the 104 are not scheduled.

The movements' own scriptures (the Book of Mormon and the rest) and the Qur'an are **not hosted on the site**: they are quoted by
a line with the reference (Decision 4), and their full texts are box-only, by the owner's decision of 2026-12-12.

## How a page is made: six gates

1. **Sources.** The works it quotes are in the Library. Every name, date and number in it is checked against the source, and
   listed in `docs/agents/apologetics-facts.md` with where it was checked. Nothing from memory goes on a page.
2. **Written**, by the apologist, by hand.
3. **A hostile read.** A fresh helper is given the page and no other context, briefed as the best-informed opponent of that page
   (an atheist philosopher, a historian of the manuscripts, a Latter-day Saint, a Muslim, a gay reader who has left the church).
   It lists what is false, what is unfair to its side, and what it would say back. Each point is fixed, granted on the page, or
   answered in a note that N - theology sees. This does not make the review independent of the model, but it is a read from the
   other side, which the pages have never had.
4. **N - theology's read**, for doctrine and for fairness to each tradition.
5. **The visual** built, or queued with the facts table in its place.
6. **Live**, and checked on the box after B - Mgr's refresh.

A page on a living group passes one more test at gate 1: its "what they teach" section is drawn only from the group's own
published sources that we hold, with edition and page.

## Rulings and lanes: settled 2026-12-21

- **N - theology ruled on all four questions** the same night: the wording of the heresy test, Pelagianism, Universalism and the
  council of 553, and how to speak of the Church of the East and the Oriental Orthodox churches. They are in
  [apologetics-rulings.md](../agents/apologetics-rulings.md) and bind every page. No page waits on a ruling now.
- **B - Mgr gave this lane the Answers files** for this edition (`scripts/add-answers.py`, `src/pages/answers/`,
  `data/answers/`) and the import of the 14 works, with an importer under `scripts/apologetics/`. Conditions: the live answers
  must render exactly as now (diff the built pages before and after); the two list pages go under /answers/
  (`/answers/reasons-for-faith/` and `/answers/teachings/`), not at a new top-level address; human translations only; the
  licence and edition of each work recorded; every push passes the build, `check-pages`, `validate-data.py` and the offline
  manifest check; cache numbers are never bumped by hand.

## Order

1. ~~Agree the format changes and the two new pages with B - Mgr. Send the questions to N - theology.~~ Done 2026-12-21.
2. Fetch and check the 14 works.
3. Write in six batches of about seven pages: the gospel pages first (every other page leads to them), then the core case, the
   resurrection, the roots, the movements with doubt, and the front-door pages last (they describe what is there, so they are written when it is).
4. Each batch goes through the six gates and goes live. The hub goes live with the first batch and lists only live pages.
5. When all 42 are live: the search test (30 questions a seeker would type, each finding its page), then the owner reads.

**Status, 2026-12-22: done.** All 42 pages passed the six gates (the [checklist](../agents/apologetics-checklist.md); 16 pictures queued for the second edition are marked q). The five pictures are live. The 30 search questions (`node tools/check-pages.mjs --search --questions tools/apologetics-search-questions.json`) pass 30 of 30. The box has it all (refresh e56ea7f12, at ecd96ab3f). The owner was told it is ready to read.

## Done when

All 42 pages have passed the six gates; the hub and the directory link only to live pages; the 30 search questions pass; the box
shows the same; and the owner has been told it is ready to read.

## What it costs

About 50,000 words written by hand, 42 hostile reads by helpers (two at a time), 42 doctrine reads, 14 imports and five visuals.
That is roughly one-fifteenth of the full plans. Helpers for fetching and hostile reads can be Sonnet; the writing is not.
