# Doctrine review: what N - theology reads, against what, and how it signs off

N - theology is the doctrine reader for the site. Nothing doctrinal goes live without its read. This guide
lets any session do the read the same way. The record of every read is
[doctrine-review-log.md](doctrine-review-log.md); add a line for each one.

## What comes for a read

| Lane | Who sends it | What is read |
|---|---|---|
| Study guides (`data/study-guides/<book>.json`) | B - Reader, as a draft in their scratchpad before it is committed | every leader `firm` and `misread` entry, every `setting`, and the session notes and teaching lines |
| Biblepedia diagrams (`data/biblepedia/diagrams/*.json`: the `*-views.json` comparisons, the `apol-*` apologetics diagrams, and any other diagram that states doctrine) | B - Visuals; diagrams wait on a branch (often `diagrams`) until approved | every cell, column or row note, caption and "views" text |
| Apologetics pages (`/answers/`, Step 13) | the apologist ("Apologetics plan current state") | each page's text in `docs/plans/answers/<n>-<topic>.txt` (what goes into `data/answers/written.json`), against [CLASSIC.md](../plans/answers/CLASSIC.md) and [apologetics-rulings.md](apologetics-rulings.md); gate **T** in [apologetics-checklist.md](apologetics-checklist.md) |
| Classic and modern answers (`/answers/`) | the answers writers | each answer, against [../plans/answers/CLASSIC.md](../plans/answers/CLASSIC.md) |
| Commentary summaries (Step 8) | Step 8 helpers | see [step8-gospels-acts.md](step8-gospels-acts.md), section 3; logged in [step8-checklist.md](step8-checklist.md), not in the review log |
| Commentary voice traditions (`CATENA_VOICES` rows in `assets/js/core.js`) | N - theology itself | each voice's tradition and period label, which the voice filter uses |

## The standard

Two sources, which agree:

- **[CLASSIC.md](../plans/answers/CLASSIC.md), "Firm teaching" and "Fair differ points".** Firm: the
  Trinity (the Spirit a person and God); Christ fully God and fully man; the virgin birth; the bodily
  resurrection and the bodily, visible return; God knows the whole future; salvation by grace in Christ
  alone; hell real and everlasting (universalism never an option, annihilationism a minority departure);
  the soul conscious after death; marriage one man and one woman for life; Scripture final and the canon
  closed. Groups that approve what Scripture calls sin are never shown as a Christian option.
- **[step8-gospels-acts.md](step8-gospels-acts.md), section 2**, with the standard sentences for the
  points where the churches differ: the Lord's Supper, baptism, Peter and the keys, absolution, the state
  after death, merit, grace and the will, Mary, Scripture and tradition, divorce, the return of Christ, and
  the Jewish people (Romans 11:1; Nostra Aetate).

## What to check, in order

1. **Firm points stated firmly.** Not hedged into "some believe".
2. **Differences set out fairly.** Catholic, Orthodox and Protestant (and within Protestants, Lutheran,
   Reformed, Anglican, Methodist, Baptist) each in its own best terms. The main text takes no side. Watch
   for quiet Protestant defaults: "the faith that justifies is never alone", "deeds are fruit", "a rite of
   our own doing", "Christians have always..." when only some have.
3. **Each church's teaching stated accurately.** Check the precise terms (for example: Catholic teaching
   is that the bread *and wine* become Christ's body *and blood*; the Catholic rite allows immersion as well as
   pouring; Catholic merit is itself the fruit of grace).
4. **Historical claims true.** Dates, councils, names and quotations. "Always" and "never" claims need
   proof (James was disputed in the early centuries; Eusebius lists it among the disputed books).
5. **Attacks attributed.** A voice's attack on another church is that voice's, and the church's own
   position follows in one plain sentence, with no verdict on the voice.
6. **Nothing against the Jewish people.** Woes, trials and the Passion are particular people's acts.
7. **Completeness.** Every column or row filled; no reading of a passage silently missing.

## How a read is asked for

The sender messages N - theology (SendMessage, by session name) with: what it is, **where to read it** (a
commit and path, a branch, or a scratch file for a draft not yet committed), and any points they want a
ruling on. A read that arrives as "please look at X" with no path gets one question back: which commit or file.

## How a read is done

1. **Dump the text to read.** Do not read raw JSON by eye. A short `python -X utf8` walk that prints every
   string field with its key path into a scratch file is enough (`scripts/step8/dumpchg.py` does this for
   commentary). For a committed file read `git show COMMIT:path`, not the working tree, which may differ.
2. **Read it all against the standard and the checklist above.** Look things up rather than trust memory:
   council canons, Catechism paragraphs (CCC), confessions (Augsburg, Westminster, Thirty-Nine Articles),
   dates. Check every quotation against its source.
3. **Write the verdict** (next section) and send it to the sender. Send any self-correction *before* they
   apply anything; a muddled REQUIRED item, once applied word for word, is live.
4. **Log it at once** as a pending row (below), so a read in flight is never lost.

## How to sign off

- Reply to the sender with **approved**, **approved, no changes**, or **approved after N required changes**,
  plus any recommended ones. Mark each change REQUIRED (doctrine or accuracy) or RECOMMENDED (fairness or wording).
- Give each change as **exact replacement text**: the old sentence and the new one, so the sender applies
  it word for word. Use the file's own punctuation: the site uses curly quotes (’ “ ”) and en dashes, and
  an old text with a straight quote will not be found.
- If you find a fault in text that is already live (a lost word, a broken list), send the fix as a REQUIRED
  change in the same message and say it is live.

## How it is recorded

[doctrine-review-log.md](doctrine-review-log.md) has one row per read, newest first:

`| Date | Item | From | Read at | Result | Live and checked |`

- **Read at:** the commit (and branch) or the draft file read.
- **Result:** "approved", or "approved after N required (short list), M recommended".
- **Live and checked:** `pending` until the sender reports the commit. Then check it (below) and replace
  `pending` with `verified SHA on master: <what was checked>`.

**Checking it is live.** `git fetch`, then `git merge-base --is-ancestor SHA origin/master`. For each
change, count the new phrase (expect 1 or more) and the old phrase (expect 0) in the file on master:
`git show origin/master:PATH | grep -oF 'phrase' | wc -l`. Pick a short phrase with no quote marks in it,
or check with Python, since curly quotes defeat a typed grep. Diagram JSON splits long strings across lines:
join them first with `tr -d '\n' | sed 's/"[[:space:]]*"//g'`. If a change is missing, tell the sender
which one; do not fix their file yourself.

**Pushing the log.** The log is pushed like any other docs change, through the Step 8 publisher so it never
races another session's push: a paths file that lists `docs/agents/doctrine-review-log.md`, then
`sh scripts/step8/shipit.sh MSGFILE PATHSFILE` ([step8-gospels-acts.md](step8-gospels-acts.md), section 4).
No box refresh is needed for the log.

**Finding an earlier read.** The exact text of every verdict is in the messages sent. If the session that
sent it is gone, search its transcript (`~/.claude/projects/<project>/<session>.jsonl`) for the
SendMessage calls, or ask the sender, who keeps the message.

## Rulings already made

These were settled in reads and bind every lane. Apply them without asking again.

- **The heresy test and the rulings for the apologetics lane:** [apologetics-rulings.md](apologetics-rulings.md)
  (the creeds and Galatians 1:6-9 are the test; never imply Catholics, the Orthodox or Protestants fail it;
  the *filioque* is not the test).
- **Sin:** groups that approve what Scripture calls sin are never shown as a Christian option. On sexual
  ethics state the teaching all the historic churches held "from the apostles until the late twentieth
  century", and that they still do; chastity is asked of everyone (CCC 2348-49).
- **Hell:** everlasting punishment is the teaching of all three churches (Lateran IV; CCC 1035; Augsburg
  Confession 17; Westminster Confession 33.2). Universalism is never an option; lead with what the churches hold.
- **The Latter-day Saints and Jehovah's Witnesses** are not counted Christian churches, by the test of the
  historic creeds (for the LDS, the Congregation for the Doctrine of the Faith, 2001, on baptism). Always
  add that this judges teaching, not hearts: "We say that of its teaching, and judge no member’s heart."
  Describe each group from its own sources (for the LDS, the Church's own essays).
- **Theosis** is by grace, not by nature.
- **Scholarly views are attributed**, not stated as fact: Markan priority is "most scholars"; the longer
  ending of Mark is set out with the Orthodox use of it (read at Matins, Eothina 3, and at the Ascension).
- **Women in office:** state the historic male priesthood and ministry (Catholic: *Ordinatio Sacerdotalis*;
  Orthodox), then the churches that ordain women (Anglican, Lutheran, Methodist), without a verdict.
- **Election:** the Reformed decree (Westminster 3.1) and the Lutheran and Catholic positions, each in its own terms.
- **The Jewish people:** Romans 11:1 and *Nostra Aetate*; the Passion and the woes are particular people's acts.

## Voice traditions

The voice filter groups commentators by the tradition in `CATENA_VOICES` (`assets/js/core.js`). The label
is the voice's own church: Gill and Spurgeon Baptist, Lightfoot Anglican, Jamieson-Fausset-Brown Reformed
and Anglican (corrected in c6c3b2640, 2026-12-20). When a new voice is added, check its tradition and
period from a reliable biography before it goes live, and log it.
