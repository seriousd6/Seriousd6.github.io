# Biblepedia articles: the subject list, new and fuller articles, merges and navigation

Working guide for the Biblepedia article work, held by **B - Biblepedia** with the maps lane ([maps-engine.md](maps-engine.md)).
Progress: [biblepedia-articles-checklist.md](biblepedia-articles-checklist.md). The plan it serves is section J of
[../plans/site-evaluation-and-improvement.md](../plans/site-evaluation-and-improvement.md) (David, 2026-12-16: "a strong
look at the Biblepedia", with "articles on pretty much everything"). The size of "everything":
[../plans/biblepedia-subjects.md](../plans/biblepedia-subjects.md).

## Where it stands (2026-12-22)

- **Done and live:** the subject list (43,097 subjects from 71,792 headwords); 33 doubled articles merged; 194 missing Bible
  subjects written; every short Bible article rewritten (the first 50 by hand, 1,474 more in batches 0-55, approved by David
  2026-12-19; only `isidore-of-pelusium` stays short, for want of sources); the table sweep (tables-01, tables-02: charts,
  routes, family lists); the navigation and search review (2026-12-21). Details in the checklist.
- **Nothing is scheduled.** What could come next, each waiting on David or B - Mgr, is under "Next" in the checklist: church
  history subjects (about 960), the rest of section J (one page per subject, one shape for every article), and the
  apologetics plan's Biblepedia articles (the arguments and the apologists).
- **Not this lane any more:** diagrams on article pages (B - Visuals, [biblepedia-diagrams.md](biblepedia-diagrams.md));
  Answers (`scripts/add-answers.py`, `src/pages/answers/`, `data/answers/`, `docs/plans/answers/`: the apologist, by B - Mgr's
  word 2026-12-21).

## The files

| File | What it is |
|---|---|
| `data/biblepedia/index.json` | Every headword: id, term, category, brief, key refs, `has_article`. |
| `data/biblepedia/articles/` | One JSON per article. |
| `data/biblepedia/subjects.json` | The subject list (good, thin, section, none, pointer), from `scripts/build-biblepedia-subjects.py`. |
| `data/biblepedia/merges.json` | Merged and forwarded ids; old addresses forward (`scripts/apply-biblepedia-merges.py`). |
| `docs/plans/biblepedia-articles/` | The batches as text: `001-003.txt` (new subjects), `enrich-NN.txt` (fuller texts), `tables-NN.txt`; the order of work `enrich-queue.json`; the writing rules `ENRICHING.md`. |
| `scripts/add-biblepedia-articles.py` | Checks a batch (every reference, every BSB quotation) and, with `--write`, adds it; `--enrich` replaces an existing article's text and keeps its links, sources and connections. Usage at the top of the file. |
| `scripts/enrich-brief.py N` | Prints batch N's subjects with their present article and old dictionary entries: the writer's brief. |
| `scripts/repair-biblepedia-source-ids.py` | Points every article's `source_ids` at real Easton, Smith and ISBE entries. Rerun after adding articles. |
| `assets/js/biblepedia.js`, `assets/css/biblepedia.css` | The Biblepedia page. Shared: B - Visuals owns `_showDiagrams` and the `_dg*` helpers and the diagram CSS; the location maps are the maps lane's. |

## Writing a batch, start to finish

1. Work in the worktree `kbs-subjects` (branch `biblepedia-subjects`), never in the main clone.
2. **Brief:** `python scripts/enrich-brief.py N` (for an existing article) or read the subject's old dictionary entries.
3. **Write** the batch as text in `docs/plans/biblepedia-articles/`, in the format at the top of
   `scripts/add-biblepedia-articles.py`, by the rules in `ENRICHING.md` (plain English, BSB quotations only, tables only where
   a study Bible would print a chart, Scripture first, then the church's reading). Read two approved articles first
   (`enrich-01.txt`, `enrich-04.txt`).
4. **Check:** `python scripts/add-biblepedia-articles.py BATCH.txt [--enrich]` until it reports no fault.
5. **Read before publishing.** If helpers wrote the batch (Sonnet helpers are approved for bulk writing; never more than two
   at a time; local 12B drafts proved unusable), read a sample of every batch yourself and fix what the rules forbid.
6. **Publish:** the same command with `--write`, then `python scripts/repair-biblepedia-source-ids.py` if articles were added.
7. Before every push: `npm run build`, `node tools/check-pages.mjs` (all pass), `python -X utf8 scripts/build-offline-manifest.py --check`.
   Commit by name, rebase on `origin/master`, push, keep the checklist current in the same push, and send B - Mgr the commit
   with the counts. David reviews articles live, after publishing (his word, 2026-12-16 and 2026-12-19).
8. **Box check** after B - Mgr's refresh: the article pages answer 200 and show the new text, for example
   `curl -s -H 'Host: nomad_custom_bible_study' http://<container ip>/biblepedia/<id>/ | grep -c '<a phrase from the article>'`
   run inside the box (the pattern is in `tools/box-check-maps.sh`).

## Doctrine and wording (all standing rules)

- **The historic Christian teaching, stated plainly.** "Where Christians differ" only for real disputes among those who hold
  to Scripture (baptism, the Supper, church order, the millennium). Teaching the Catholic, Orthodox and historic Protestant
  churches share is stated as the church's teaching, and a modern minority view as a departure from it.
- **A group that approves what Scripture calls sin is never shown as a Christian option** (David, 2026-12-16). Firm about
  sin, merciful to sinners; an article on a sin ends with the way back. Pastors and elders are men.
- **The Bible's words are the BSB's, exactly**; the checker refuses any other wording.
- **Public-domain sources only.** Facts come from the old dictionaries on the site or from what is well established; never an
  invented find, number or quotation. Never write about the article's own sources ("the old article said").
- People of other faiths are described fairly; Jews are never blamed for what Christians did to them.

## Gotchas

- `--write` refuses to overwrite an article another hand has made; the batch text is the source, so edit it and rerun.
- A quotation in curly quotes that is not from the Bible must be listed (GLOSS, CREEDS, SAID in the script) or the check fails.
  Prefer to say it in your own words.
- After merging or adding articles, rerun `scripts/build-biblepedia-subjects.py` so the subject list stays true.
- The offline list conflicts on almost every rebase: take origin's copy, regenerate, commit it last.
