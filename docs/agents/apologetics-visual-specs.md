# Apologetics visuals: the five specs for B - Visuals

Written by the apologist lane, 2026-12-22. Plan: [../plans/apologetics-visualizations.md](../plans/apologetics-visualizations.md);
list: [../plans/apologetics-first-edition.md](../plans/apologetics-first-edition.md), "Visuals: five". Build by
[biblepedia-diagrams.md](biblepedia-diagrams.md). All five are kinds that exist (chain, timeline, compare, tree).

**Rules these specs follow** (plan, "Rules for an apologetics visual"): every fact comes from the live page named in its source note and
nothing is added; no ticks, crosses or marks; each cell in words; dates keep "about", ranges and "the 80s" as the page gives them;
the facts are also a folded table (rule 7); say what the picture does not prove (rule 3, in each caption).

**For the build script.** Each spec is in the script's own data shape (copied from `exile`/`judea-under-rome` for timeline,
`seven-councils` for compare, `house-of-saul`/`house-of-omri` for tree, `covenants` for chain). Helpers used: `br(from, to, label, ref, a, tone, sub)`,
`mk(y, label, sub, ref, a, tone)`, `cn(who, a, cells, note)`, `n(k, label, x, y, ref, a, sub, note)`. A compare cell is `[number-or-None, "words"]`.

**Three things the build needs that do not exist yet** (small, listed once):

1. **`articles` is Biblepedia-only.** Every `articles` entry must pass `has()`, which looks in `data/biblepedia/articles`. These
   diagrams open on *answers* pages (`/answers/<slug>/`). Add a field `answers: [slug, ...]` (same `idx` logic, into the answers page's
   diagram slot), and put each diagram on its pages with it. The `articles` lists below are the Biblepedia pages that are a fair
   further read; they are not where the diagram opens.
2. **`chain` is covenant-shaped.** `_chainHtml` writes fixed "Promise / Sign / In Christ" lines. Spec 1 needs a second card form
   (`"variant": "steps"`): number, name, one line, and an "Opens: /answers/<slug>/" link. Its data is given below.
3. **`ref` on a node or bar is a Bible reference**, and several items below are not Bible texts (Josephus, Tacitus, the telephone
   game). Where there is none I give the source in the same field, in the page's own form ("Antiquities 20.9"); if the renderer
   should show only Bible references, the field can be `""` and the source goes in `sub`.

New browse section: the plan asks B - Visuals for a "Reasons for faith" section on the Diagrams page. `PERIODS` entry suggested:
`("Across Scripture", "Reasons for faith", [the five ids])`; `FAMILY`: chain/compare/tree/timeline already map; `KIND_BY_ID` labels
below.

---

## 1. The case at a glance

- **id:** `apol-case-at-a-glance`
- **kind:** chain, `"variant": "steps"` (see item 2 above)
- **title:** The case at a glance: from "Is there a God?" to "How do I talk about this with others?"
- **blurb:** The ten questions of the Reasons for faith hub in order, each with the one answer to open first.
- **Opens on:** `/answers/reasons-for-faith/` (the hub). It is the hub's own picture. (Also fine on `/answers/does-god-exist/` as a "where
  you are" strip, if the page wants it; not required.)
- **Doctrine:** no N - theology read needed beyond what each page already had; the lines are the pages' own opening words.
- **Source note:** "Every line is the opening of the page it opens (`short`); the order and questions are the hub's (`src/lib/apologetics-hub.mjs`)."
- **Caption (rule 3):** "The ten questions the hub asks, in the order it asks them, with the answer to open first. It does not
  prove the case. Each step has its own page, and several steps have more than one."

```python
def st(k, name, slug, line, ref):
    return {"k": k, "name": name, "a": None, "slug": slug, "line": line, "ref": ref}
apol_case = {
    "id": "apol-case-at-a-glance", "kind": "chain", "variant": "steps",
    "title": "The case at a glance",
    "caption": "The questions of Reasons for faith in the order the hub asks them. Each card opens the answer to read first; the others on the "
               "hub's list are on the page itself. The picture does not prove the case: each step is argued on its own page, and sets out where "
               "others weigh the same evidence differently.",
    "cards": [
        st("god", "Is there a God?", "does-god-exist",
           "Christians say there are good reasons to believe, and that several lines of reasoning, taken together, point the same way.", "Romans 1:19-21"),
        st("jesus", "Is Jesus who he said he was?", "jesus-is-god",
           "Jesus is the eternal Son, fully God, and he is also fully man.", "John 1:1-3"),
        st("rose", "Did he rise from the dead?", "jesus-resurrection",
           "Christians say yes: Jesus was crucified and buried, and on the third day God raised him in his body, and he was seen alive by many.", "1 Corinthians 15:3-8"),
        st("bible", "Can I trust the Bible?", "can-the-bible-be-trusted",
           "It is God's own word, written through men whom his Spirit moved, and it is true in all that it teaches.", "2 Timothy 3:16-17"),
        st("evil", "Why does God allow evil and suffering?", "why-suffering",
           "The Bible gives real answers, though not every answer to every sorrow.", "Romans 8:18-25"),
        st("religions", "What about other religions?", "other-religions",
           "They are not the same, and they do not claim to be. Jesus said that he is the only way to the Father.", "John 14:6"),
        st("harm", "Is the church's teaching harmful?", "slavery",
           "Slavery is part of a fallen world, and not of God's design.", "Philemon 1:15-17"),
        st("doubt", "I am not sure I believe any more", "doubt",
           "Bring your doubts to Christ, as Thomas did, and do not leave his word or his people while you work through them.", "John 20:24-29"),
        st("gospel", "What is the good news, and how do I respond?", "gospel",
           "The good news that Jesus Christ, the Son of God, died for our sins, was buried, and rose on the third day.", "1 Corinthians 15:1-8"),
        st("share", "How do I talk about this with others?", "sharing-faith",
           "Tell people what Christ has done, in your own words and with your own life, kindly and honestly.", "Matthew 28:18-20"),
    ],
    "refs": ["Romans 1:19-21", "John 1:1-3", "1 Corinthians 15:3-8", "2 Timothy 3:16-17", "Romans 8:18-25", "John 14:6",
             "Philemon 1:15-17", "John 20:24-29", "Matthew 28:18-20"],
    "links": [{"label": "Reasons for faith", "href": "answers/reasons-for-faith/"}],
    "answers": ["reasons-for-faith"],
    "articles": [],
}
```

Notes: each `line` is a sentence (or its first clause, where I have kept the first part only) of that page's `short` in `data/answers/written.json`; each `ref` is the first
or best-fit verse of that page's `keys`. Step 7's first hub slug, `church-teaching-on-sex`, is **not live**, so the card opens `slavery` (the first live one,
which the hub itself shows first today); when `church-teaching-on-sex` goes live, swap `slug`, `line` and `ref` to its own, and say so in the commit. Step 3's
card shortens the page's line only at the sentence end; step 9's cuts the page's sentence after "third day" (the page continues "and that everyone who turns from sin and trusts him is forgiven and made new"; keep that
clause if the card has room).

---

## 2. How soon the witnesses wrote

- **id:** `apol-witnesses-timeline`
- **kind:** timeline (AD, to scale; as `judea-under-rome`)
- **title:** How soon the witnesses wrote
- **blurb:** Paul's letters, the four Gospels, Josephus, Pliny, Papias and Irenaeus on one scale, AD 26 to 180, with the dates as the pages give them.
- **Opens on:** `/answers/gospels-eyewitness/` and `/answers/did-jesus-exist/` (both; `first_on` for did-jesus-exist).
- **Source note:** "Every date is from `/answers/did-jesus-exist/` and `/answers/gospels-eyewitness/`, as those pages state it."
- **Caption (rule 3):** "To scale, in AD. Where a page gives 'about', a range or a decade, so does the picture: Mark about AD 70, Matthew and Luke in the
  80s, John about 90-95, are the dates most scholars give, and the page names a minority who argue for earlier ones; the dates are debated. The picture shows how soon
  these witnesses wrote. It does not show that what they wrote is true. Tacitus and Lucian are given by century only on the pages, so they stand in
  the note under the scale, not on it."

```python
def br(f, t, label, ref, a=None, tone=None, sub=None): ...   # as in the script
def mk(y, label, sub, ref, a=None, tone=None): ...
apol_witnesses = {
    "id": "apol-witnesses-timeline", "kind": "timeline",
    "title": "How soon the witnesses wrote",
    "caption": "...(as above)...",
    "from": 20, "to": 182, "tick": 10, "k": 6.5, "lab": 120,       # k and lab: tune on the render
    "rows": [
        {"label": "The setting", "bars": [
            br(26, 36, "Pilate governs Judea", "Did Jesus exist?", "pontius-pilate", "governor", "he governed Judea from 26 to 36"),
        ], "marks": [
            mk(70, "The temple falls", "AD 70", "Are the Gospels eyewitness history?", "temple-herods"),
        ]},
        {"label": "Paul", "bars": [
            br(50, 59, "Paul's letters (the AD 50s)", "Are the Gospels eyewitness history?", "paul", "paul"),
            br(54, 55, "1 Corinthians, about AD 54-55", "1 Corinthians 15:3-6", "corinthians-first-epistle-to-the", "paul"),
        ], "marks": [
            mk(50, "1 Thessalonians", "about AD 50", "1 Thessalonians", "thessalonians-first-epistle-to-the", "paul"),
        ]},
        {"label": "The Gospels", "bars": [
            br(80, 89, "Matthew (the 80s)", "Matthew 28:13", "matthew-gospel-according-to", "gospel"),
            br(80, 89, "Luke (the 80s)", "Luke 1:1-4", "luke-gospel-of", "gospel"),
            br(90, 95, "John (about 90-95)", "John 19:35", "john-gospel-of", "gospel"),
        ], "marks": [
            mk(70, "Mark", "about AD 70", "Mark", "mark-gospel-according-to", "gospel"),
        ]},
        {"label": "Writers outside the church", "bars": [
            br(111, 113, "Pliny to Trajan (between 111 and 113)", "Pliny to Trajan", None, "outside"),
        ], "marks": [
            mk(93, "Josephus, Antiquities", "finished about AD 93", "Antiquities 20.9", "josephus", "outside"),
        ]},
        {"label": "The churches", "marks": [
            mk(130, "Papias", "about AD 130 (the Library's edition's date)", "Eusebius, Church History 3.39", None, "church"),
            mk(177, "Irenaeus, bishop of Lyons", "soon after 177", "Against Heresies 3.1", None, "church"),
        ]},
    ],
    "notes": [  # under the scale, in words (not drawn): the pages give no year
        "Tacitus: the early second century (Annals 15.44).",
        "Lucian: the second century (on Peregrinus).",
        "The Muratorian list: the late second century, and some scholars date it to the fourth.",
    ],
    "refs": ["1 Corinthians 15:3-6", "Luke 1:1-4", "John 19:35", "Matthew 28:13"],
    "links": [{"label": "The timeline of Judea under Rome", "href": "biblepedia/?cat=diagrams#diagram-judea-under-rome"}],
    "answers": ["gospels-eyewitness", "did-jesus-exist"],
    "articles": ["paul", "josephus", "pontius-pilate", "manuscripts-of-the-new-testament"],
    "first_on": [],
}
```

The page's own order: "Paul's letters, in the AD 50s; the Gospels, between about AD 65-70 and the 90s (...the dates are debated); Josephus about 93; Pliny between 111 and 113; Tacitus in the early second century" (did-jesus-exist, Going deeper). The Gospels row follows
gospels-eyewitness, which is more exact; the 65-70 start is kept in the caption ("between about AD 65-70 and the 90s") so the two pages agree.

Needs: new `tone` names `paul`, `gospel`, `outside`, `church` (CSS colours in `.bp-dg*`; four distinguishable in dark mode and in print without colour: the row label carries it), and `notes` (a line of text under the scale) if the timeline renderer has no such field. Each bar and mark has its row label, so the colours are not the only carrier.

**Not placed on the scale (the pages give no year):** Tacitus ("the early second century"), Lucian ("the second century"), the Muratorian list ("late second century", with a dissent to the fourth). I did not turn them into a year. If you prefer them drawn, the decision belongs to the apologist
(a bar over the whole century is the only form that adds nothing).

**Left out because they are not on these two pages** (they are on others; add only if the apologist agrees): Ignatius ("by tradition died about 117", on `resurrection-other-explanations`); the papyri P52 (about AD 125), P66 (about AD 200), P75 (second or third century), Sinaiticus and Vaticanus (fourth century) on
`can-the-bible-be-trusted`; the creed of 1 Corinthians 15 within "two or three years" (up to about five) of the cross on `jesus-resurrection`. The cross itself has no year on these two pages ("within about two or three decades"), so it is not drawn: the Pilate bar stands for it.

---

## 3. The resurrection: the facts and the explanations

- **id:** `apol-resurrection-matrix`
- **kind:** compare, `rowhead: "Explanation"`, `colnote` as in `seven-councils`
- **title:** The resurrection: the facts and the explanations
- **blurb:** Six other explanations of Easter and the Christian one, set against what each has to explain, in the words of the pages.
- **Opens on:** `/answers/jesus-resurrection/` (first), and `/answers/resurrection-other-explanations/`.
- **Source note:** "Every cell is from `/answers/resurrection-other-explanations/`, with the Christian row from `/answers/jesus-resurrection/`."
- **Doctrine:** the sixth view and the Christian row speak of what the churches confess; the pages' DIFFER paragraphs already say the sixth view is a departure from the churches' confession. Send to N - theology with the page.
- **Caption (rule 3, and the page's own conclusion):** "The honest summary on the page is that none of the six is shown to be impossible, and none alone covers everything without strain; most sceptical historians combine them. Cells say how each view accounts for the fact, in the words of its defenders; the line under each name is the reply the page gives. The grid does not decide between them: the page says history can narrow the choice but cannot make it for you."
- Cells where the page says nothing of that view on that fact read "The page gives no account of this for this view" (never left blank, never a mark).

```python
def cn(who, a, cells, note=None): ...      # as in the script
apol_resurrection = {
    "id": "apol-resurrection-matrix", "kind": "compare", "rowhead": "Explanation",
    "title": "The resurrection: the facts and the explanations",
    "caption": "...(as above)...",
    "cols": [{"label": "His death", "ref": "Mark 15:44"},
             {"label": "The burial and the tomb", "ref": "Mark 15:42-47"},
             {"label": "Appearances to his followers", "ref": "1 Corinthians 15:5-6"},
             {"label": "To James and to Paul", "ref": "1 Corinthians 15:7-8"},
             {"label": "The rise of the belief", "ref": "1 Corinthians 15:3-4"}],
    "colnote": ["that he died on the cross", "that he was buried, and the tomb reported empty",
                "that followers said they saw him", "a sceptic and a persecutor joined them", "how the first Christians came to say it"],
    "groups": [
        {"label": "Six other explanations", "rows": [
            cn("1. He did not die", None, [
                [None, "Denied. Taken down alive and revived in the tomb; crucified men did survive (Josephus saw three taken down, and one recovered)"],
                [None, "He revived inside the tomb"],
                [None, "The page says swoon explains a missing body, not the appearances"],
                [None, "The page says swoon explains a missing body, not the appearances"],
                [None, "Strauss, who rejected the resurrection: a half-dead man could not have convinced the disciples that he had conquered death"]],
               "Reply: Pilate had the centurion confirm his death (Mark 15:44), and a soldier pierced his side (John 19:34)."),
            cn("2. The body was stolen or moved", None, [
                [None, "He died; the question is what became of the body"],
                [None, "Empty because the disciples took the body (Matthew 28:13), or because someone else, such as Joseph of Arimathea, moved it"],
                [None, "Reimarus: the apostles invented the resurrection. The moved-body form: the disciples found the tomb empty and honestly thought God had raised him"],
                [None, "The page says the moved-body form must still explain how a moved body gave rise to the appearances"],
                [None, "Theft: the apostles invented it. A moved body: the first Christians were sincere"]],
               "Reply: the tomb was sealed and guarded (Chrysostom); a sceptic answers that only Matthew has the guard."),
            cn("3. The women went to the wrong tomb", None, [
                [None, "The page gives no account of this for this view"],
                [None, "Lake, 1907: the women went to the wrong tomb, where a young man told them Jesus was not there; the empty tomb is a mistake later made into a story"],
                [None, "The page says the view does not touch the appearances"],
                [None, "The page says the view does not touch the appearances"],
                [None, "The mistake was made into a story; Mark ends with the women fleeing and saying nothing to anyone (Mark 16:8)"]],
               "Reply: the women had watched the burial (Mark 15:47); the authorities needed only to show the right tomb. The page says few critical scholars hold it."),
            cn("4. His followers saw visions", None, [
                [None, "The page gives no account of this for this view"],
                [None, "Holders deny that the empty-tomb tradition is early or true; the page notes that a vision does not empty a tomb"],
                [None, "Lüdemann: Peter, wracked by guilt for denying him, had a vision, and others followed. Many bereaved people report sensing the one they have lost"],
                [None, "Paul says \"appeared\" of every one, including his own, which Acts describes as a light and a voice (Acts 9:3-4). The page says the view must still explain James and Paul, who did not expect him"],
                [None, "Ehrman: only a few, such as Peter and Paul, had visions, and the stories grew"]],
               "Reply: Paul's list names groups, and grief visions are usually private and brief. The page calls this the strongest rival."),
            cn("5. The story grew into a legend", None, [
                [None, "The page gives no account of this for this view"],
                [None, "Bultmann: the empty-tomb story is an \"apologetic legend\"; Crossan: the followers did not know what became of the body; Ehrman doubts a proper burial. Brown judges the burial very probable"],
                [None, "Stories grow, and no one has to lie; the Gospels' differences show the telling was not fixed. In combined views, visions for Peter and Paul and legend for the rest"],
                [None, "In combined views, visions for Peter and Paul"],
                [None, "Believers retold their faith as history, over time"]],
               "Reply: Paul's list was received before he wrote and has the burial and the third day (1 Corinthians 15:3-4). The page grants that detail written decades later may not all be early."),
            cn("6. \"Resurrection\" was never a bodily event", None, [
                [None, "The page gives no account of this for this view"],
                [None, "The page gives no account of this for this view"],
                [None, "Easter happened in the disciples' faith: they saw that his cause was not dead, and said \"he is risen\" (Marxsen; Bultmann in a different way)"],
                [None, "The page gives no account of this for this view"],
                [None, "Easter happened in the disciples' faith"]],
               "Reply: Paul writes as if a body were meant (1 Corinthians 15:44); Ignatius wrote that he did eat and drink with them. The page says this departs from what the churches have confessed."),
        ]},
        {"label": "The Christian explanation", "rows": [
            cn("7. God raised Jesus", None, [
                [None, "He was crucified under Pilate and was buried (1 Corinthians 15:3-4)"],
                [None, "A tomb found empty, which the page says many historians doubt; it rests more on the appearances and the tomb together than on either alone"],
                [None, "Appearances to Peter and the Twelve, and a report of appearances to more than five hundred at once (1 Corinthians 15:5-6)"],
                [None, "To a sceptic like James and to an enemy like Paul (1 Corinthians 15:7-8)"],
                [None, "A body of people who changed. Acts reports Peter saying within weeks, \"God raised Him from the dead\" (Acts 2:24); the page notes some critics hold Luke composed such speeches"]],
               "The page says a critic may reply that a chain of ordinary, unknown events is more likely than a miracle, and that the choice depends on the question that comes before the history: whether there is a God who acts."),
        ]},
    ],
    "refs": ["Mark 15:42-47", "1 Corinthians 15:3-8", "Matthew 28:11-15", "John 20:3-8", "Acts 2:22-24"],
    "links": [{"label": "Do the Easter accounts agree?", "href": "answers/easter-accounts/"}],
    "answers": ["jesus-resurrection", "resurrection-other-explanations"],
    "articles": ["resurrection-of-christ", "resurrection", "tomb", "crucifixion"],
    "first_on": [],
}
```

Phone layout: the grid is 5 wide; fold to one explanation at a time as the plan says. Cell wording is the page's; I have shortened and joined, and kept every
name the page gives for the view. Where the page treats the explanations only in combination (4, 5), cells quote the page's combined summary ("visions for Peter and Paul, legend for the rest").

---

## 4. "Not the telephone game"

- **id:** `apol-telephone-game`
- **kind:** tree (copies branch downwards; as `house-of-saul`)
- **title:** "Not the telephone game": how copies can be checked against each other
- **blurb:** A whisper passes down one line and cannot be checked; the Bible was copied in many places at once, and the lines can be set side by side.
- **Opens on:** `/answers/can-the-bible-be-trusted/` (`first_on`), and, as a short cross-link, `/answers/gospels-eyewitness/`, which uses the same comparison for the oral stage.
- **Source note:** "Every fact from `/answers/can-the-bible-be-trusted/`, 'Has it been changed?'."
- **Caption (rule 3):** "A schematic, not a count: the page says the Bible was copied 'in many places at once, by many hands', and gives no number of lines, so three are drawn. In the game of telephone, one whisper passes along a single line and no one can check it. Here a scribe's slip is copied by later copies of that copy, but not by copies of other lines, so comparing the lines can show where a slip entered. The one case it cannot catch is a slip made before the lines divided: that shows in all of them. The picture shows how the text can be checked. It does not show that what the text says is true."

```python
N = []   # n(k, label, x, y, ref, a=None, sub=None, note=None)
n("orig", "What the writers wrote", 2, 0, "", sub="the sheets Paul wrote on are lost; we hold copies")
n("trunk", "Copies before the lines divide", 2, 1, "", note="A slip made here shows in every line below, and comparing the lines cannot catch it")
n("l1", "One line of copying", 0, 2, "", note="copied in one place, by its own hands")
n("l2", "Another line", 2, 2, "", note="copied in another place, by other hands")
n("l3", "Another line", 4, 2, "", note="and so on: the page says many places at once")
n("slip", "A scribe's slip", 0, 3, "", note="copied by later copies of this copy")
n("later", "Later copies in this line", 0, 4, "", sub="carry the slip")
n("c2", "Copies in this line", 2, 3, "", sub="do not have the slip")
n("c3", "Copies in this line", 4, 3, "", sub="do not have the slip")
apol_telephone = {
    "id": "apol-telephone-game", "kind": "tree",
    "title": "\"Not the telephone game\": how copies can be checked against each other",
    "caption": "...(as above)...",
    "unit": [118, 84], "box": [110, 58],
    "nodes": N,
    "families": [{"from": "orig", "to": ["trunk"]}, {"from": "trunk", "to": ["l1", "l2", "l3"]},
                 {"from": "l1", "to": ["slip"]}, {"from": "slip", "to": ["later"]}, {"from": "l2", "to": ["c2"]}, {"from": "l3", "to": ["c3"]}],
    "marriages": [],
    "facts": [  # the folded table (rule 7), all from the page
        "The game of telephone: one whisper along a single line; no one can check it.",
        "The Bible was copied in many places at once, by many hands, and the copies can be set beside one another.",
        "A scribe's slip is copied by later copies of that copy, but not by copies of other lines; by comparing the lines we can often find where a slip entered.",
        "A slip made before the lines divided shows in all of them, and that is the one case we cannot catch this way.",
        "The New Testament: about 5,800 Greek manuscripts and pieces or more, depending on the date of the count (Institute for New Testament Textual Research, Münster); most are from the Middle Ages, and only a small number are from the first three centuries.",
        "Modern Bibles are translated straight from the Hebrew, Aramaic and Greek.",
    ],
    "refs": ["Luke 1:1-4", "2 Timothy 3:16-17"],
    "links": [{"label": "Are the Gospels eyewitness history?", "href": "answers/gospels-eyewitness/"}],
    "answers": ["can-the-bible-be-trusted", "gospels-eyewitness"],
    "articles": ["manuscripts-of-the-new-testament", "manuscripts-of-the-old-testament", "scribes", "canon-of-the-new-testament"],
    "first_on": [],
}
```

Question asked ("how many independent copying lines"): **the page does not give a number**; it says "many places at once, by many hands" and, of the New Testament,
"about 5,800 Greek manuscripts and pieces or more". The three lines are a drawing device and the caption says so; the 5,800 stands in the facts table, not as a count of lines. The
`ref` on these nodes is empty (the page speaks of the Bible in general; Luke 1:1-4 and 2 Timothy 3:16-17 are in `refs` for the book filter only).

---

## 5. The family tree of error

- **id:** `apol-family-tree-of-error`
- **kind:** tree (as `house-of-omri`: root, five groups, eight leaves)
- **title:** The family tree of error: eight old teachings, by what they touch
- **blurb:** Eight teachings the early church answered, grouped by what each touches: God, Christ, Scripture, salvation, the end.
- **Opens on:** `/answers/teachings/` (the directory; `first_on`) and each of the eight root pages: `arianism`, `modalism`, `gnosticism`, `marcionism`, `pelagianism`, `judaizers`, `montanism`, `universalism`.
- **doctrine: N - theology reads before live.** The grouping and the one-line account of each teaching are doctrine; push to a branch and send them the commit. Questions for them below.
- **Source note:** "Every fact from `/answers/<slug>/` for each of the eight, as in `docs/plans/answers/` drafts (`roots.txt`), checked 2026-12-22."
- **Caption (rule 3, and the plan's):** "Eight teachings from the first centuries, each put under the matter it touches most. It describes teachings and not the groups that hold them today; the pages name no living group in this picture. A teaching can touch more than one matter, as the note on it says. The picture does not decide whether a teaching is wrong: each page sets out what the church answered, from Scripture."
- **Boundary:** no modern group is drawn or named (the drafts' "Where it lives on today" sections are not used).

```python
N = []
n("root", "Eight teachings the church answered", 3.5, 0, "")
# five groups: what each touches (the page's own key verse for the group)
n("g-god", "God", 0.5, 1, "Deuteronomy 6:4", sub="who God is, and which God")
n("g-christ", "Christ", 2, 1, "John 1:3", sub="who the Son is")
n("g-scripture", "Scripture", 3, 1, "Jude 1:3", sub="what the Bible is, and what may be added")
n("g-salvation", "Salvation", 5, 1, "Ephesians 2:8-9", sub="how a person is saved")
n("g-end", "The end", 7, 1, "Matthew 25:46", sub="what happens at the last")
n("modalism", "Modalism", 0, 2, "Matthew 28:19", sub="one person in three roles; Praxeas was in Rome between 177 and 202",
  note="Also touches Christ: it teaches that the Father himself was born, suffered and died. Church: the Son prays to the Father; the Father sends the Son and the Spirit.")
n("marcionism", "Marcion", 1, 2, "Luke 10:21", sub="the Old Testament God against Jesus; Rome, 140 to 155",
  note="Also touches Scripture: he cut the Gospel of Luke and the letters of Paul. Church: the Father of Jesus is the Creator, and the two Testaments tell one story.")
n("arianism", "Arianism", 2, 2, "John 1:3", sub="the Son is a creature; Nicaea, 325",
  note="Church: the Son is \"begotten, not made, being of one substance\" with the Father.")
n("montanism", "Montanism", 3, 2, "1 John 4:1", sub="new prophets, new scripture; second century, Phrygia",
  note="Church: it did not deny that God can give prophecy; it rejected prophets above the church who could add to what the apostles had taught.")
n("gnosticism", "Gnosticism", 4, 2, "John 1:14", sub="salvation by secret knowledge; second century on",
  note="Also touches God (a lesser maker made the world) and Christ (a saviour who only seemed to suffer). Church: one good God made all things, the Word became flesh, the gospel is open to all.")
n("pelagianism", "Pelagianism", 5, 2, "Ephesians 2:8-9", sub="we can save ourselves by our own will; Rome, 409; condemned 418 and 431",
  note="Church: all share in the fall, we can do nothing apart from Christ, and salvation is a gift, not earned.")
n("judaizers", "The Judaizers", 6, 2, "Acts 15:10-11", sub="the law of Moses for salvation; the first church",
  note="Not an attack on Jewish believers who keep Jewish customs as their heritage; the error is to make them a condition for salvation.")
n("universalism", "Universalism", 7, 2, "Matthew 25:46", sub="all will be saved in the end",
  note="Church: Jesus spoke of eternal punishment alongside eternal life. The page separates hope and prayer for all from teaching that all will be saved.")
apol_error_tree = {
    "id": "apol-family-tree-of-error", "kind": "tree",
    "title": "The family tree of error: eight old teachings, by what they touch",
    "caption": "...(as above)...",
    "unit": [118, 84], "box": [110, 58],
    "nodes": N,
    "families": [{"from": "root", "to": ["g-god", "g-christ", "g-scripture", "g-salvation", "g-end"]},
                 {"from": "g-god", "to": ["modalism", "marcionism"]}, {"from": "g-christ", "to": ["arianism"]},
                 {"from": "g-scripture", "to": ["montanism"]},
                 {"from": "g-salvation", "to": ["gnosticism", "pelagianism", "judaizers"]}, {"from": "g-end", "to": ["universalism"]}],
    "marriages": [],
    "refs": ["Deuteronomy 6:4", "John 1:3", "Jude 1:3", "Ephesians 2:8-9", "Matthew 25:46", "Matthew 28:19", "Luke 10:21",
             "1 John 4:1", "John 1:14", "Acts 15:10-11"],
    "links": [{"label": "The Teachings directory", "href": "answers/teachings/"}],
    "answers": ["teachings", "arianism", "modalism", "gnosticism", "marcionism", "pelagianism", "judaizers", "montanism", "universalism"],
    "articles": ["gnosticism", "heresy", "trinity", "canon", "justification", "circumcision", "hell", "eternal-punishment"],
    "first_on": [],
}
```

Notes on the build: the eight root pages are drafts today (`roots.txt`), and none is in `data/answers/written.json`, so none of the pages' links resolves yet. Hold the build until
the pages are live, or build with the `answers` links left off and add them with the pages. `a` (Biblepedia article) is left unset on the leaves: the only matching article that exists is `gnosticism`
(set `a: "gnosticism"` on that node); `heresy` and `trinity` fit the root and the God group, if wanted. The Biblepedia pages named in the drafts that do not exist (`arianism`, `marcionism`, `montanism`, `pelagianism`) are not linked.

**Questions for N - theology (the grouping is the apologist's draft):**

1. Each teaching has one parent, so a teaching that touches more than one sits under the matter its page leads with; the second matter is in its note. Gnosticism (God, Christ, salvation) and Marcion (God, Scripture) are the close calls. Gnosticism's page title is "salvation by secret knowledge"; Marcion's question is "Is the God of the Old Testament different from the God of Jesus?"
2. Modalism is under God (its page asks "Is God one person who shows himself as Father, Son and Spirit?") though it also touches Christ.
3. Christ and the end hold one teaching each, and Scripture one (Marcion could stand there). If you want every group to hold two or more, move Marcion to Scripture and Modalism to Christ; I have not, because the pages' own questions say otherwise.
4. Universalism's page states carefully that Origen's name is linked with it and that the council's anathemas are disputed; the node says only that all will be saved in the end and that the church held "eternal punishment" alongside "eternal life". If a date is wanted on the node, the page's own is: Second Council of Constantinople, 553 (anathema 11 names Origen).

---

## What I could not place

- **A count of independent copying lines** (spec 4): the page gives none; drawn as three, said so.
- **Tacitus, Lucian, the Muratorian list** (spec 2): dated only by century; in the note under the scale.
- **The cross itself and the creed of 1 Corinthians 15** (spec 2): the two pages give no year for the cross, and the creed's "within two or three years" is on `jesus-resurrection`; not drawn.
- **Ignatius and the papyri** (spec 2): not on the two pages; listed above for the apologist to decide.
- **Hub step 7** (spec 1): `church-teaching-on-sex` went live 2026-12-22 (batch 5b); B - Visuals swapped the card to it in 659198f84.
- **The cells marked "The page gives no account of this for this view"** (spec 3): six cells (the death column for views 3, 4, 5 and 6, and the tomb and the James-and-Paul columns for view 6) where the page treats a view without saying how it accounts for that fact. They are marked as such and not filled.
- **All eight root pages** (spec 5): drafts only, none live; the tree cannot link until they are.
