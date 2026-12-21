# Doctrine review: what N - theology reads, against what, and how it signs off

N - theology is the doctrine reader for the site. Nothing doctrinal goes live without its read. This guide
lets any session do the read the same way. The record of every read is
[doctrine-review-log.md](doctrine-review-log.md); add a line for each one.

## What comes for a read

| Lane | Who sends it | What is read |
|---|---|---|
| Study guides (`data/study-guides/<book>.json`) | B - Reader | every leader `firm` and `misread` entry, every `setting`, and the session notes and teaching lines |
| Biblepedia diagrams that compare views (`data/biblepedia/diagrams/*-views.json`) | the diagrams session | every cell, column note, caption and "views" text |
| Classic and modern answers (`/answers/`) | the answers writers | each answer, against [../plans/answers/CLASSIC.md](../plans/answers/CLASSIC.md) |
| Commentary summaries (Step 8) | Step 8 helpers | see [step8-gospels-acts.md](step8-gospels-acts.md), section 3 |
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

## How to sign off

- Reply to the sender with **approved**, or **approved after N required changes**, plus any recommended
  ones. Mark each change REQUIRED (doctrine or accuracy) or RECOMMENDED (fairness or wording).
- Give each change as **exact replacement text**: the old sentence and the new one, so the sender applies
  it word for word. If you correct yourself, send the correction before they apply it.
- When the sender reports the commit, check the changes are in it word for word and the old lines are
  gone (`git show COMMIT:path | grep`). Check again on origin/master once it is live.
- Add or update the line in [doctrine-review-log.md](doctrine-review-log.md), and push it.

## Voice traditions

The voice filter groups commentators by the tradition in `CATENA_VOICES` (`assets/js/core.js`). The label
is the voice's own church: Gill and Spurgeon Baptist, Lightfoot Anglican, Jamieson-Fausset-Brown Reformed
and Anglican (corrected in c6c3b2640, 2026-12-20). When a new voice is added, check its tradition and
period from a reliable biography before it goes live, and log it.
