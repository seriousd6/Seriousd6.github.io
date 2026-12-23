# "Where readers differ": the card on each book's infographic

The book infographic (`/biblepedia/books/<book>/`, `src/pages/biblepedia/books/[book]/index.astro`) ends with a card
"Where readers differ". Its text is `data/books/differ.json`, the only new writing on those pages. N - theology reads
every entry with its push (as with the teaching drawings) and their fixes go in at once.

## Shape

```json
{
  "ruth": {
    "points": [
      {
        "q": "Why does Ruth the Moabite enter Israel, when Deuteronomy 23:3 bars a Moabite?",
        "common": "All read the book as God's kindness to an outsider who takes refuge under his wings (2:12), and all note that she becomes David's great-grandmother (4:17).",
        "views": [
          { "who": "Jewish teachers (Mishnah, Yevamot 8:3)", "say": "The law barred Moabite men, not women: \"a Moabite, not a Moabitess\"." },
          { "who": "Many Christian readers", "say": "..." }
        ],
        "refs": ["Deuteronomy 23:3", "Ruth 2:12", "Ruth 4:17"]
      }
    ]
  }
}
```

- 2 or 3 points a book; never more than 3. Each point has 2 to 4 views (5 where a church would otherwise be left out, as N - theology asked for Hebrews and the Supper).
- `q`: one plain question, under 110 characters, about the book itself (what a passage means, how the book is read).
- `common`: what all the views share, in one or two sentences. It comes first, always.
- `who`: a tradition, a church, a school of reading or a named teacher, with a source where one is certain
  ("Augustine, City of God 20.7", "Westminster Confession 1.2", "Catechism of the Catholic Church 1.1"). If you are not
  certain of the exact place, name the tradition or the teacher without one. Never invent a section, page or number.
- `say`: that view in its own terms, the way its holders would put it, in one to three sentences. No ranking, no
  "rightly", "wrongly", "better", "simply", "merely". Do not end with a verdict.
- `refs`: 1 to 4 Bible references the views turn on, written out in full ("1 Corinthians 15:3", "Jude 1:9").

## What to choose

- Differences of reading among Christians who hold to Scripture: Catholic, Orthodox, Lutheran, Reformed, Anglican,
  Wesleyan, Baptist, Pentecostal and other Protestant readers, and the Church Fathers. A Jewish reading may stand as one view
  where the book is the Hebrew Bible's and the Jewish reading is the context (label it plainly: "Jewish teachers",
  "the rabbis", "Rashi").
- Good subjects: how a famous passage is read (Genesis 1's days, Isaiah 7:14, Daniel 9's weeks, Romans 7's "I",
  James 2 and Paul, Hebrews 6:4-6, Revelation 20's thousand years), how the whole book is read (Song of Songs as love
  poetry, as God and Israel, as Christ and the church), which sacrament or church practice a passage bears on.
- Date and authorship only where Christians who hold to Scripture differ among themselves (Hebrews' author; Job's date;
  whether Moses wrote all of Deuteronomy 34). Do not set out views that deny what the book says of itself; do not
  make claims of authorship or history beyond what the sources say.
- Never present a group that approves what Scripture calls sin as a Christian option.
- A picture that belongs to one tradition is labelled as theirs ("Catholic readers see in the woman of Revelation 12
  Mary as well as the church").
- No line characterising a whole people ("the Jews", "Muslims", "Catholics always...").
- Plain English: short sentences, everyday words, no Latin or Greek terms unless they are glossed.

## Process

Drafts go in scratch files, never straight to `data/books/differ.json`. The diagrams session checks the JSON, the
references (`python -X utf8 scripts/diagrams/bsb.py`), and the shape, merges, pushes, and sends the new entries to N - theology the same hour.
