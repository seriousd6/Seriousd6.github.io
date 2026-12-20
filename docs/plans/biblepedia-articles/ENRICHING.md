# Enriching the thin Biblepedia articles

The owner approved the first 50 (2026-12-19, "the 50 articles look good, continue with the rest"). They are the model:
read two of them before writing, for example `enrich-01.txt` (Prayer, Faith) and `enrich-04.txt` (David, Jerusalem).
The order of work is `enrich-queue.json`, most important first. Batch *n* becomes `enrich-NN.txt`, where NN = *n* + 5.

## Steps

1. `python scripts/enrich-brief.py N` prints each subject's present article and its old dictionary entries.
2. Read the old dictionary entries in the brief before writing each article, and take facts from them. Then write `docs/plans/biblepedia-articles/enrich-NN.txt` in the batch format at the top of `scripts/add-biblepedia-articles.py`.
   One block per article: `# id | Title | Key Ref 1:1; Key Ref 2:3-4`, keeping the id and title from the brief.
3. `python scripts/add-biblepedia-articles.py docs/plans/biblepedia-articles/enrich-NN.txt --enrich` and fix every fault until
   there are none. Never pass `--write`: whoever publishes does that, after reading.

## What an article is

- **Length.** At least the batch's `aim` for that subject, counting references. Not padded: if there is not that much worth
  saying, say so in the report.
- **Shape.** The first sentence says plainly what the subject is; it becomes the summary shown in search and hover cards. Over
  about 400 words, use `## Headings`, short ones, three to six of them. A list (`- `) only for real lists.
- **Tables, where a reader expects one** (the owner, 2026-12-19: "surprised that the 10 commandments article didn't include a
  table"). When a subject IS a set of things that readers look up, give it as a table, not as a run of sentences: the Ten
  Commandments, the Beatitudes, the twelve tribes or apostles, the kings of a line, the feasts, the plagues, the sacrifices, the
  months, weights and measures, the books of a section, the judges. Ask: "would a study Bible print a chart here?" Write it as
  a block of lines starting with `|`: a header row, a `|---|---|` row, then rows of the same width. Cells are inline text, so
  quotations and references work in them (a cell that is only a reference shows as a bare link). Keep it to the facts the
  reader wants side by side (name, verse, meaning, date); the prose around it still explains. See ten-commandments in
  enrich-20.txt. **Sparingly**: most articles have none, about one in five or six does. A table needs four or more parallel
  items that are the subject itself, or men and places of the same name, or the parallel accounts of one event. Never a table
  for an argument or doctrine (assurance, mediator), a person's life (Thomas), a list of verses that mention a place
  (Alexandria, Cyrene), or "what X stands for" (lamp, oil): batch 20 tried those, and they read worse than prose.
- **Plain English.** Short sentences, common words, active verbs. No stock phrases ("rich tapestry", "plays a pivotal role",
  "it is worth noting", "serves as a reminder", "profound"), no dashes between clauses, no rhetorical questions in a row.
  Explain any Hebrew or Greek word you use.
- **The Bible's words are the BSB's, exactly.** Quote short pieces in curly quotes, “like this”, followed by the reference in
  square brackets: [John 3:16]. The checker compares every quotation with the BSB at the next reference and refuses any
  difference. Never quote the ESV, KJV or NIV from memory. If unsure of the wording, say it without quotation marks.
- **Other quotations.** Words from a creed or a Father may be quoted only when certain; the checker refuses them until their
  wording is added to CREEDS in the script, so prefer to say it in your own words. A book of the Apocrypha is given in round
  brackets, (1 Maccabees 4:46), not square ones.
- **Links.** `[words](/answers/slug/)` to a written answer when the subject touches it (list: `data/answers/written.json`).

## What it says

- **Scripture first**, then how the church has read it. Facts about places, dates and customs come from the old dictionaries in the
  brief or from what is well established. Where scholars disagree, say so briefly, and give the traditional view fairly.
  Do not invent finds, numbers, inscriptions or quotations. Leave a doubtful fact out rather than guess.
- **The historic Christian teaching**, stated plainly. "Where Christians differ" is only for real disputes among those who hold to
  Scripture (Catholic, Orthodox, Protestant): baptism, the Supper, church order, the millennium.
- **The owner's rule (2026-12-16):** a group that approves, practices or celebrates what Scripture calls sin is never shown as a
  Christian option. Firm about sin, merciful to sinners; any article on a sin ends with the way back. Pastors and elders are men.
- **People of other faiths** are described fairly and without contempt; Jews are never blamed for what Christians did to them.
- **Keep what the old article got right**, drop what it got wrong. Old articles were often in ESV wording, with errors such as
  "sixty gerahs to the shekel" (it is twenty). Never mention "the old article" in the text: readers never see it. State the
  right fact, and put the old error in your report.
- **"Where Christians differ"**: never open with "all churches agree" if a view you then list does not, and do not state one
  tradition's position as plain fact just before listing the others.
- **Shared historic teaching is not a "differ" point.** Where the Catholic, Orthodox and historic Protestant churches all
  hold a teaching (everlasting punishment, for example), state it firmly as the church's teaching and name a modern
  minority view as a departure from it, never as an equal side with "each side appeals to Scripture".

## The report

When a batch passes the checker, list in a few lines: anything you were unsure of, anything in the old article you found wrong,
and any article you could not bring to its aim honestly.
