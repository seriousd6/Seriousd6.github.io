# Splitting people who share a name (for the people web)

David, 2026-12-23: "start the name split for the people web". Order he chose: the cross-reference explorer (done), then
this split, then the people web explorer at `/biblepedia/people/web/`.

## The problem

Nave's Topical Bible (`data/topical/nave.json`) gives each name one flat verse list. Under JOSEPH it lists Jacob's son,
Mary's husband, Joseph of Arimathea, Joseph Barsabbas and others together. The people web links two people by the
verses they share, so a merged list joins people who never met (the patriarch "appears with" Pilate). Some people have
an article of their own with no Nave verses (John the Baptist, the Herods), so today they are missing from the web.

## What one split looks like

One file a name, `<id>.json`, where `<id>` is the article that carries the Nave heading:

```json
{
  "id": "joseph",
  "people": [
    {"key": "joseph-son-of-jacob", "label": "Joseph, son of Jacob", "article": "joseph",
     "verses": ["Genesis 30:24", "Acts 7:9"]},
    {"key": "joseph-husband-of-mary", "label": "Joseph, husband of Mary", "article": null,
     "verses": ["Matthew 1:18-25"]}
  ],
  "not_people": [{"ref": "Numbers 26:28-37", "what": "the tribe of Joseph"}],
  "unsure": [{"ref": "Luke 3:26", "why": "the text gives only the name in a genealogy"}],
  "shared": [{"ref": "Acts 1:13", "keys": ["james-son-of-zebedee", "james-son-of-alphaeus"], "why": "the verse names both"}],
  "disputed": [{"keys": ["mary-magdalene", "mary-of-bethany"], "note": "Smith: some have held them to be one woman"}]
}
```

Rules:

1. **Every reference in the input's `verses` appears exactly once** in `people[].verses`, `not_people`, `unsure` or `shared`, spelled
   exactly as given. Do not split, merge or rewrite references.
2. **One entry for each distinct person the verses show.** Use the dictionaries' numbered entries to tell them apart. Use
   the verse text and its book and context to place each verse. A verse can name the person outright or sit in that
   person's story.
3. **`key`**: lower-case words joined by hyphens, starting with the name: `joseph-son-of-jacob`, `mary-magdalene`,
   `james-son-of-zebedee`. Unique within the file.
4. **`label`**: how a reader tells them apart, short and plain, drawn from the dictionaries or the text: "Joseph, son of
   Jacob", "Joseph of Arimathea", "Zechariah, son of Jehoiada". At most 40 characters: it names a dot in the web.
5. **`article`**: the Biblepedia article that is this person, or null.
   - The input's own `id` and `article_intro` say which person the name's article describes (Joseph = Jacob's son).
   - `other_articles` lists articles for other people of the name (john-the-baptist, herod-antipas). Use one of those
     ids when the person is that article's subject.
   - Never invent an id.
   - An article is one person: give it to one person in the file at most. When one article covers two people (both
     kings Ahaziah), give it to the one its intro is about, or to neither if it treats them alike.
6. **`not_people`**: a tribe, a people, a place, a book or a title named after the person ("the tribe of Dan", "the city of
   Dan", "the house of Joseph"). The web is people. If the verse is about the person, it is a person.
7. **`unsure`**: only when the text and the dictionaries cannot tell which person it is. Say why in a few words.
7b. **`shared`**: a verse that names two people of the name (Acts 1:13 names both Jameses) is listed once here with both keys,
   not in either person's verses; the merge gives it to each.
8. **`disputed`**: when the dictionaries say some readers hold two of your people to be one person (Mary Magdalene and
   Mary of Bethany; James the Lord's brother and James son of Alphaeus), keep them as separate people. Add an entry
   with the two keys and a short note that says only what the dictionary says, and which dictionary says it. Don't
   decide the question, and don't add views of your own. B - Visuals words these notes for N - theology.
9. **If the heading holds one person only** (Moses), write one entry with every verse. That is a correct answer.
10. Claims come from the input only: the verse text and the dictionary entries. No outside facts.

## The checks (run on every file)

`python -X utf8 scripts/people/check-split.py IN_DIR OUT_DIR` checks that:
- every input reference is placed exactly once;
- no reference was invented;
- keys are unique and well formed;
- each `article` exists;
- each person has at least one verse.

It also lists, for a reader to look at, every verse whose text does not contain the person's name. Those are fine
when the verse is in the person's story, and worth a second look otherwise.

## Where it goes

The checked files are merged into `data/biblepedia/people-split.json`. That file is keyed by the article id that carries
the Nave heading, holds the people as above, and is built by `scripts/people/build-split.py`. The people-network build
(`scripts/build-biblepedia-diagrams.py`, section 69) then uses the split people instead of the merged heading:
- A person with an `article` joins that article's node.
- A person without one becomes a node of their own, labelled with its `label`, and links to the name's article.
