# Plan: highlight every Biblepedia concept, and link every Bible reference

Status: plan, for David's approval (2026-12-25). It comes from two read-only surveys of master 8b03d0749. The survey scripts and full outputs are kept off the repo, in N - Bible Study's work folder.

There are two parts:
- **Part A, concepts:** make the reader highlight the multi-word concepts it misses, and close the gaps in Biblepedia. It starts with the alias pass, which is cheap and gives the largest gain.
- **Part B, references:** turn about 880,000 plain-text Bible references into working links.

## What the surveys found

**Concepts.**
- **The highlighter matches exact names only.** The reader's term highlighter (assets/js/terms.js) matches a Biblepedia entry's exact name, and only for entries with an article or a redirect.
- **About 500 existing articles therefore never light up.**
  - 265 have comma-inverted names, such as "Tabernacles, Feast of", "Cloud, Pillar of" and "Babel, tower of".
  - Hyphenated or parenthesised names fail the same way, such as "Mercy-seat" and "Lampstand (Menorah)".
- **About 2,200 phrases used in the reader's text have no entry to match.**
  - 211 are doctrine and Bible terms, for example Lord of Hosts (669 hits), Spirit of God, Sin Offering, Mercy Seat, Covenant of Grace, Book of Life, Seven Spirits of God and Sevenfold Spirit.
  - 403 are Bible-dictionary headwords, about 60% of them usable.
  - 556 are encyclopedia headwords, a mixed list.
  - About 1,000 are mined phrases, mostly noise.

**References.**
- **Plain text is linked only once, at page load.** `autoTagRefs()` runs once, on the text already on the page. Panes filled later never get it: the reader's sources and commentary panes, the devotionals, the desk, Biblepedia, the encyclopedia and the lexicon.
- **In those panes only stored links work.** A stored link is `<a class="ref" data-ref="…">` in the data.
- **The linker also misses most older styles:**
  - "Jn. 3:6", "Ps. cv. 8" and "1Co 13:4"
  - "I Cor 13:4", "Gen. 1, 1" and "Joh 3:16"
- **880,285 plain references are stored without a link:**
  - 657,517 are written in the normal "Book 3:16" shape, but sit in panes the linker never reaches.
  - 99,370 have the number attached to the book: 1Sam, 1Co, 2Chr.
  - 72,495 use a period and a Roman chapter: Ps. cv. 8.
  - 23,190 use abbreviations the site doesn't know: Joh, Lu, De, Mar, So, Jam.
  - The rest are Roman chapters, periods only, and rare forms.
- **Where they are:**

| Dataset | Unlinked references |
|---|---|
| Reader's sources pane (commentary/cow) | 499,062 |
| Lexicons | 249,772 |
| Reader's Christ, context and original-language panes (mkt-*) | 80,902 |
| Smith, ISBE and Easton | 29,708 |
| Church Fathers | 7,309 |
| Study guides | 3,974 |
| Biblepedia | 2,058 |
| Library | 2,289 |
| Devotionals | 687 |

---

## Part A: Concepts

### A1. The alias pass (first; one commit; no code change)

**Goal:** every existing Biblepedia article lights up in the reader under the names prose actually uses.

**Mechanism.** Add redirect entries to `data/biblepedia/index.json`, in the shape `scripts/apply-biblepedia-merges.py` already writes:

```json
{"id": "feast-of-tabernacles", "term": "Feast of Tabernacles", "category": "events",
 "brief": "", "key_refs": [], "redirect": "tabernacles-feast-of", "has_article": false}
```

terms.js already puts redirect entries into its phrase list and sends a click to the target article. Search sees them too, so neither needs a code change.

**What gets an alias.** A script proposes the aliases, and each one is read before it goes in.

1. **Inverted names (265).** Re-ordered by rule:
   - "X, Y of" becomes "Y of X": "Tabernacles, Feast of" → "Feast of Tabernacles"; "Cloud, Pillar of" → "Pillar of Cloud".
   - "X, the Y of" becomes "Y of X": "Canaan, the Land of" → "Land of Canaan".
   - "X, Adjective" becomes "Adjective X": "Baptism, Infant" → "Infant Baptism"; "Christs, False" → "False Christs".
   - "X, Y" where Y names a kind becomes "Y X": "Cherith, The Brook" → "Brook Cherith".
   - Names with no natural order are left alone: "Adam, a type", "Barachias, Berechiah".
2. **Hyphenated common nouns** get the spaced form: "Mercy-seat" → "Mercy Seat", "Sin-offering" → "Sin Offering". Hyphenated place and person names (Abel-meholah, Baal-gad) are written with the hyphen in prose too, so they get no alias.
3. **Parenthesised names (20)** get each part: "Lampstand (Menorah)" → "Lampstand", "Menorah".
4. **Survey phrases an article already covers**, for example:
   - Sin Offering → Sin-offering
   - Year of Jubilee → "Jubilee, the Year of"
   - Herod's Temple → "Temple, Herod's"
   - Covenant of Works → "Works, Covenant of"
   - Pillar of Cloud → "Cloud, Pillar of"

   A fuzzy match proposes these; each is read before it goes in.

**Gates for each alias:**
- **Present in the text.** The alias occurs at least once in the BSB, syntheses, treatments or devotionals; the survey script gives the count.
- **No clash.** It does not collide with an existing entry's name (case-insensitive).
- **Not generic.** It is not a phrase so common that it would highlight everywhere: "Wise Man", "That Day" and "Old Man" are rejected.
- **One target.** It points at exactly one article.

**Checks:**
- `python scripts/validate-data.py`.
- The redirect-fault check in `scripts/add-biblepedia-articles.py`.
- `node tools/check-pages.mjs`.
- On the live site and on the box: open three reader chapters and confirm twenty sample aliases highlight and open the right article. Include Feast of Tabernacles (Leviticus 23), Mercy Seat (Exodus 25) and Pillar of Cloud (Exodus 13).
- Count the highlightable entries before and after.

**Size:** about 500 to 600 entries added to a 5,045-entry index, a few hundred KB uncompressed. The highlighter's phrase pattern grows by the same count, so check reader load time once (cold, throttled), as for the earlier speed work.

**Ownership:** Biblepedia data is B - Biblepedia's lane. Agree the list with them before the commit, or hand them the reviewed file to apply.

**Effort:** one session. The work is a script plus reading the list. Model use is light.

### A2. Clean and sort the candidate list

- **Filter by script.** Drop fragments ("Sons Of", "In The Lord"), commentator name pairs ("Wesley and Poole"), phrases built on pronouns or verbs ("Because He", "Says Paul"), and generic phrases.
- **Read what is left.** Sort every survivor into one of three buckets:
  - **Alias:** an existing article already covers it, and it goes into a second, small alias commit.
  - **New article:** it needs one.
  - **Reject:** it is not a concept.
- **Give David the new-article list in tiers by hit count, with a recommendation.**
  - **Tier 1:** the doctrine and Bible terms with 50 or more hits, about 60.
  - **Tier 2:** the rest of the doctrine and Bible list, plus the strongest dictionary headwords.
  - **Tier 3:** encyclopedia headwords that serve the site's purpose: creeds and confessions, councils, and historic doctrines.
  - The Revelation set goes in Tier 1 or 2 regardless of count: Sevenfold Spirit, Seven Spirits of God, Seven Seals, Seven Trumpets, Seven Bowls, Two Witnesses, Four Living Creatures, Twenty-four Elders, Great White Throne, Marriage Supper of the Lamb, Book of Life and Second Death.

**Effort:** one session.

### A3. Write the new articles

- **Format:** Biblepedia's own guide and checklist (docs/agents/biblepedia-articles.md, biblepedia-articles-checklist.md).
- **Batches:** about 20 articles, in tier order. Each goes in with its natural-order name, so it highlights on landing.
- **Doctrine:** N - theology reads every article that states doctrine, as for the treatments. The Biblepedia doctrinal rules bind: strong traditional answers; churches cited; no framing; no claim of error.
- **Writer:** David decides. B - Biblepedia, or N - Bible Study with Sonnet helpers (at most two at once). This is the only heavy model use in the whole plan, so it should wait until the usage limits allow.

### A4. Keep the list current

Rerun the concept survey after each content wave: new books' treatments, new syntheses, new devotionals. Add new gaps to the A2 list.

**2026-12-28:** rerun after A3; results and the next wave's list in [refs-and-concepts-tiers.md](refs-and-concepts-tiers.md#a4-re-survey-2026-12-28). Doctrine gaps 211 to 1; three aliases added.

---

## Part B: References

### B1. The approach (recommended: link the data at build time, and widen the runtime linker)

- **Build-time linker.** One shared script, `scripts/link-refs.py`, rewrites plain references in the data into stored links.
  - It works in every pane and offline, and costs readers nothing.
  - **The visible text stays exactly as written.** Only the link target is normalised: `<a class="ref" data-ref="Psalms 105:8">Ps. cv. 8</a>`.
- **Runtime linker (B4).** Gets the same alias table, for static pages and content added later.

The other option was linking at run time in every pane. It was rejected: it costs time on every render and can't apply the context rules below.

### B2. Build the linker, with tests, before touching data

**Book table:**
- books.json names and abbreviations.
- An extended table:
  - period forms (Jn., Lk., Matt., 1 Cor.)
  - number-attached forms (1Co, 1Sam, 2Chr, 1Pe, 1Jo)
  - Roman book numbers (I John, II Kings)
  - ordinals (First Corinthians)
  - old forms (Joh, Lu, Mar, De, Jam, Canticles, Apoc.)

**Chapter and verse forms:**
- `3:16`, `3. 16`, `3, 16`
- Roman chapters (`iii. 16`, `cv. 8`)
- `ch. 3:16`
- `ver.` forms
- Ranges, and runs that continue a reference ("Rom. 8:28, 30; 9:1").

**Context rules for ambiguous tokens:**
- So, Is, Am, De, Re, Ob, Mi and Job link only when the chapter-and-verse pattern follows directly and the token is capitalised. Lowercase "so 2:3" never links.
- "1 and 2 Esdras" stay unlinked unless the dataset says which naming it uses; the apocryphal books go through the apocrypha linker's form.
- **Latin numbering** applies only in the Fathers and other datasets marked as using it, where "3 Kings" means 1 Kings and "1 Kings" may mean 1 Samuel. Elsewhere, Kings means Kings.

**Validation of every link it makes:**
- the reference parses with the site's own parser rules;
- the chapter and verse exist in the BSB (so "Ps. 151:1" is refused);
- it never writes inside an existing link, a tag, or Hebrew and Greek text.

**Re-running:**
- Running it twice changes nothing.
- Every run writes a report: per dataset, per form, with samples.

**Tests:** fixtures for every form above, negatives ("at 3:30 pm", "so 2:3", "Vol. 3:4", "ch 3:4" with no book), and the Latin-numbering switch.

### B3. Run it, one dataset per commit, in order of reach

For each dataset, in this order:
1. A dry-run report.
2. Fifty random rewrites read by eye.
3. A real run.
4. The repo's checks (validate-data, check-pages, and validate-commentary for commentary data).
5. A push.
6. A box check after B - Mgr's refresh.

| Order | Dataset | Notes |
|---|---|---|
| 1 | Reader's sources pane, commentary/cow (499k) | **Wait until B - Reader's synthesis refresh is complete**, since the catena is their input. Agree with them that stored links in the input don't disturb their pipeline. Make the importer (scripts/import-commentary-sources.py) call the linker, so a re-import keeps the links. |
| 2 | Lexicons (250k) | Many Roman-chapter and number-attached forms. |
| 3 | mkt-christ, mkt-context, mkt-original (81k) | Nearly all normal shape. **2026-12-28:** done. The chapter files the Reader loads were already linked; 98,610 links brought the whole-book files (the fallback) into line. |
| 4 | Smith, ISBE, Easton (30k) | Easton has 3,733 "Gen."-style forms. |
| 5 | Church Fathers (7k) | Latin numbering on; read 100 samples, not 50. |
| 6 | Study guides, Biblepedia, library, devotionals, and the rest | Link the source files in data/devotionals; tools/build-assets.mjs splits them into the day files. **2026-12-27:** Biblepedia articles done (367 new links in 179 articles; the page only wires stored links). Study guides left as they are: their own `{Ref|label}` markup would break, and their built pages run the runtime linker. Devotionals are plain text escaped on display, so stored links would show as code; they need a runtime call in daily.js instead. The library already runs the runtime linker when it renders. |

**Size cost:** each link adds about 40 bytes, so the whole pass adds about 35 MB uncompressed, much less compressed. Check the offline download and the box's disk before step 1. If it is too large, David can choose a shorter link form.

**Repair 2026-12-28:** in a run like "1Jo 4:9, 1Jo 4:14" or "Gen 3:15, 1 Sam 6" the linker read the next reference's book number as a verse (a link on "1" to 1 John 4:1, the rest left plain). About 1,340 such links in the catena, MKT, Fathers, ISBE and Easton. link-refs.py now stops the run there (numbered books and the Apocrypha), and link_html undoes the old wrong links before linking, so a rerun over each dataset repaired them (543 files, text unchanged). A verse number that starts a sentence ("Rom 8:28, 1 Paul says") stays a link.

### B4. Widen the runtime linker (small code change)

- **Aliases:** add the extended aliases to books.json `abbrevs`, so search parsing and static pages read "Jn", "Joh", "1Co" and the rest. Search is N - Bible Study's lane.
- **Pattern:** widen `REF_RE` in assets/js/wire.js so a period after the book ("Jn. 3:6") and a number attached to the book ("1Co 13:4") match.
- **Out of scope for the runtime:** Roman chapters stay a build-time job; the context rules are too much to run on every page.

**Checks:** the wire.js VERIFY steps, check-pages, and a search for "Jn. 3:6" and "1Co 13:4" that resolves.

**Done 2026-12-27 (B - Reader, reviewed by N - Study):** autoTagRefs drops words caught before the book until one parses ("See John 3:16" never linked before), takes a full stop after the book and a touching number, and skips a stoplist of short English words in lower case; 18 older forms added to books.json abbrevs (Joh, Matth, Song of Songs, Eccles and others; Philip, Mar, Jam, Apocalypse left out as names or words). daily.js tags devotional text at runtime, and check-pages has a devotional check. Search sections unchanged (60/60, 37/40, 29/32, 32/32).

### B5. A guard against slipping back

Add a check to `scripts/validate-data.py`. It counts the plain references in each dataset already linked, and fails if new ones appear. New content must then arrive linked, or go through the linker.

**Done 2026-12-28:** scripts/check-plain-refs.py, run by validate-data.py (about 20 seconds on 12 cores). Per dataset it counts the strings link-refs.py would still change, with that dataset's own settings, against scripts/plain-refs-baseline.json. Everything linked counts 0 except Job in the catena (1,038, waiting for N - Study). After linking more, run it with --update.

---

## Order and effort

1. **A1, the alias pass.** One session, one commit. Agree the list with B - Biblepedia first.
2. **B2 (linker and tests) and B4 (runtime aliases).** One or two sessions. Script work; model use is light.
3. **A2, the cleaned list.** One session, then David picks the tiers.
4. **B3, dataset by dataset.** The lexicons and dictionaries can go first, because they don't wait on B - Reader. The catena goes once B - Reader's refresh is complete. One commit per dataset.
5. **A3, new articles.** In batches, when the usage limits allow. Done 2026-12-27: 221 articles in rc-01..rc-12, all three tiers, each read by N - theology.
6. **B5 and A4.** Once B3 and A3 are done. Done 2026-12-28.

## Decisions for David

1. Approve the build-time linker (B1) and the size cost of about 35 MB uncompressed.
2. Who writes the new articles in A3: B - Biblepedia, or N - Bible Study with helpers.
3. How deep to go in A2: Tiers 1 and 2 only, or Tier 3 as well.
