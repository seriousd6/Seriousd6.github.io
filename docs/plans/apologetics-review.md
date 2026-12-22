# Step 13, apologetics: an adversarial review of the plans

> Written by the apologist on 2026-12-21, at the owner's request ("do an adversarial review of this plan, what's missing,
> what's over-estimated, or under-planned?"). It reviews the five plan files and the sources checklist as they stood at
> `16839f6b0`. The owner said yes to the fixes the same day. They are applied in `apologetics-first-edition.md`, `apologetics-pages.md`,
> `docs/agents/apologetics.md` and notes in each plan. Mistakes 2 and 3 wait on N - theology's rulings.

## The main finding

In one evening the plan grew from about 20 new answers to about 345 pages, a 90,000-word book, 180 Reader notes beyond Haley's
900, 300 short entries, 104 Library works and 110 visuals. Not one page has been written. Every recommendation was approved as
made, and the planner (this session) made every recommendation. That is how plans grow past what will be built.

For scale: the whole of Answers today is 151 answers and 75,789 words. Step 13 as planned is roughly 600,000 to 700,000 words,
eight or nine times that, all written by hand on a frontier model and all read by N - theology.

## Mistakes in the plans

| # | Mistake | Where |
|---|---|---|
| 1 | **A rule of mine contradicts a binding ruling.** Rule 17 puts "how God knows the future" under "Where Christians differ". N - theology's rulings in `docs/plans/answers/CLASSIC.md` say God knows the whole future and open theism is never shown as an option. The rule should name only the dispute between Reformed and Molinist accounts, or be dropped. | modern-debates.md |
| 2 | **The plans call two churches heretical and praise them elsewhere.** The root pages list Nestorianism and "Eutychianism (one nature)". Phase 10 and Phase 17 hold up the Church of the East, Ethiopia and Egypt as proof that the faith is not Western. Those are the churches those words were used of. The Oriental Orthodox reject Eutyches and say they were never Eutychian. The pages must separate the error from the churches, and N - theology must rule on the wording first. | heresies-and-movements.md; Phases 10, 17 |
| 3 | **The heresy test leans Protestant while promising not to.** "The gospel of grace as Paul guards it in Galatians" as a test, Orange 529 as the answer to Semi-Pelagianism, and "Universalism: Constantinople II" are each read differently by Catholic, Orthodox and Protestant. (Whether the council of 553 itself condemned universal restoration is disputed by historians.) | heresies-and-movements.md, "The line" |
| 4 | **The resurrection chart breaks the visuals plan's own rules.** Its cells say "explains it, or does not", which is the tick-and-cross chart rules 4 and 5 forbid. | apologetics-visualizations.md |
| 5 | **Phase 17 leans on claims that Phase 12 would have to list as "arguments Christians should not use".** Telemachus ending the games rests on one late source. "Science grew because of Christianity" is a contested thesis, not a finding. That most apostles died as martyrs is thinly attested. Christian credit for ending foot-binding and widow-burning is partial. The existing resurrection answer says a woman's word "did not count in court", which is too strong. | Phases 15, 17 |
| 6 | **I rebuilt the duplication I found.** My first check faulted the plan for writing new pages beside existing answers. The plans now treat hell in four places, slavery in four, the resurrection in four, Islam in four, atheism in three. `CLASSIC.md` already has the rule: "Never repeat a live answer. Link to it instead." The page counts are inflated by this, perhaps by a fifth. | all |
| 7 | **The box-only question is left open** for the Book of Mormon, *Science and Health* and the rest ("check which stay box-only"). The owner's 2026-12-12 decision puts non-Christian scriptures on the box only. It should be decided, not left to the fetcher. | sources checklist |
| 8 | **The site plan's own row for Step 13 still describes six phases.** | site-evaluation-and-improvement.md |

## Under-planned

1. **The pages have no home in the code.** The Answers format has fixed fields (short, sections, differ, read) and a length of
   500 to 750 words. The plans assume "Going deeper", numbered steps, "checked on" dates, root links, a directory with three
   sort orders, a 30-chapter book, two new kinds of Reader note, a question chooser and a "compare two" tool. None of this exists,
   no session is named to build it, and the sessions whose files it touches (the Answers builder, the Reader, search, offline)
   have not been asked. /answers/ with 500 entries is a different page from /answers/ with 151.
2. **The response files are a hidden book-length cost.** About 35 of the 104 works are critics' or other faiths' texts, and the
   owner's rule gives each a reply panel and notes passage by passage. Doing that for *The Origin of Species*, Kant's *Critique*,
   Spinoza's *Ethics* and Lucretius is months of work that no phase counts.
3. **The review is not independent.** N - theology is the same model as the writer and shares its blind spots, most of all on
   the philosophy pages (modal arguments, probability, Plantinga's argument against naturalism), where a subtle error reads as
   fluent. No person with training reads anything. There is no hostile read at all: nobody is asked to attack a page as an
   informed atheist, Muslim or Latter-day Saint would before it goes live.
4. **Living groups from memory.** Full pages are planned for Shincheonji, Eastern Lightning, the World Mission Society, Iglesia
   ni Cristo and others. Their own sources are mostly not in English and not in the Library, and I cannot state their teaching
   to the standard of rule 7 ("a member would say yes, that is what we believe") without research that is not planned. A wrong
   statement about a living group is the most likely way for this work to do harm.
5. **Every name and date is "from memory".** That is about 300 titles, years and attributions. The plans say "verify when
   written", but there is no register of facts, no citation format and no check that fails the build. The yearly re-read of
   dated facts has no list to read from.
6. **No pace, no stopping points, no cost.** There is no batch size, no order of magnitude for time, and no statement of what it
   costs in frontier credits, though the owner's standing rule is frugality there. No phase but the first has a "done when".
7. **The front door may open on empty rooms.** The first build is a hub, a directory of 126 one-line entries, a chooser and
   quick replies, before the pages they point to exist.
8. **No one knows whether anyone will read it.** The 100-question test checks the site's own search. Nothing is planned for how
   a doubter arrives from outside, and nothing measures which pages are used, so nothing tells us what to build next. The owner's
   review of the 88 modern answers is still open in the TODO; more pages will not get more review.
9. **Other sessions have been given work without being asked.** The plans hand jobs to B - Visuals (three new kinds, 110
   visuals), B - Reader (book pages, two guides), N - Bible Study (search, timeline), the maps lane and N - theology (about 500
   readings). The first plan says B - Mgr assigns lanes. B - Mgr has not been told of any of it, and there is no lane guide in
   `docs/agents/`, which every lane must have. Step 13 also competes with Steps 4 to 12 for the same sessions, and nothing says
   which comes first.
10. **The repository is already 1.77 GiB.** GitHub advises under 1 GiB. The Library is 220 MB; 104 more works, 345 pages and
    110 visuals all add to it and to the offline download.

## Over-estimated

| What | Why it is too much |
|---|---|
| 30 root heresy pages | Few readers will ever look up Monothelitism, Tritheism, Novatianism or the later Arians. Eight to ten roots carry nearly every modern branch. |
| 60 short entries on small groups | Most rest on no source we hold (item 4 above). |
| 66 pages on who wrote each book | The dispute is real for perhaps 15 books. For the rest the page would say "no serious dispute" at length. The 12 essays cover the ground. |
| 104 works to fetch | A page can cite a work without the Library hosting it. Perhaps 30 are needed to write the core pages. Hosting Nietzsche, Ingersoll, Marx and Lucretius in full on a Bible study site, each needing a reply file, is the costliest and least-read part. |
| The treatise at 90,000 words | It restates the pages. Written alongside them, it doubles the work and the review; a chapter and its pages will drift apart. |
| 110 visuals | The diagram lane has its own list, and the owner told it to finish that first. 13 argument maps, 13 treatise profiles and 6 three-tradition grids are near-copies of each other. |
| 40 lives, 100 finds, 60 quick replies, 30 bad arguments, 80 hard-passage notes | Round numbers chosen before any list was made. |
| The four interactive tools | Each is a small application to build and keep. |
| "Step 13 is about 345 pages" | Double-counted (mistake 6). |

## Missing

1. **The objection that drives most people away today is not in Phases 8 to 10: sexuality and gender.** "Christianity harms gay
   and transgender people" is absent from the doctrine objections, the hard passages and the church's record. The answers exist
   (`homosexuality`, `transgender`); the apologetic case for the church's teaching, under the owner's rule on what Scripture
   calls sin, is not planned.
2. **"Religion harmed me":** purity culture, fear of hell in childhood, religious trauma. The doubt path has "hurt by
   Christians" but not this.
3. **The gospel itself as the centre.** Eighteen phases defend; one chapter (30) invites. Nothing plans a plain "What is the
   Christian faith, in ten minutes?" for the reader who has never heard it, though `gospel` and `how-to-be-saved` exist to grow from.
4. **What argument cannot do.** Nothing says how the plans understand the Spirit's work in conversion, prayer for the unbeliever,
   or that people are seldom argued into faith. Without it the whole reads as if the right page converts.
5. **Adam, the fall and human origins.** It is left to "Where Christians differ" inside design pages, but it is a first-rank
   reason for doubt and needs its own treatment.
6. **A hostile reader, and a real one.** See under-planned 3.
7. **Upkeep after the build:** who owns the dated facts, the living-group pages and the reader questions in a year.
8. **A single register of pages.** One file with every planned page's slug, its phase, what it grows from, and its visual. It
   would have caught mistake 6, and it is the only way five plan files stay one plan.
9. **Languages.** The site has Bible texts in 15 languages. Nothing says whether any apologetics page is ever for a reader who
   does not read English.

## What I would do

1. **Stop adding.** No new section until something is live.
2. **Correct the eight mistakes**, the first three with N - theology's ruling.
3. **Make the page register** (missing 8), merging the duplicates. Report the true count.
4. **Define a first edition that stands on its own, of about 40 pages:** the hub; "What is the Christian faith?"; about 12 core
   answers, deepened in place where they exist; the resurrection cluster in brief; the two pages on evil; eight root heresies and
   "How to recognise false teaching"; Latter-day Saints, Jehovah's Witnesses, Islam; "Arguments Christians should not use"; three
   doubt pages; the five visuals those pages need. Fetch only the works those pages quote.
5. **Settle the format and who builds it** with B - Mgr and the sessions whose files it touches, before writing.
6. **Add a hostile read** to every page's checklist: a fresh helper briefed as the informed opponent, whose objections are
   answered or granted before N - theology reads.
7. **Then the owner reads the first edition live**, and what comes next is chosen from what it showed: the second edition, the
   treatise (written last, from finished pages), or stopping there.
8. **Keep the rest of the plans as the map**, marked "not scheduled", so nothing is lost.
