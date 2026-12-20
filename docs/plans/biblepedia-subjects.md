# Biblepedia's subject list: how big is "everything"?

> Built 2026-12-16 for section J, point 1 of
> [site-evaluation-and-improvement.md](site-evaluation-and-improvement.md). The list itself is
> `data/biblepedia/subjects.json`, made by `scripts/build-biblepedia-subjects.py`. It replaces `gaps.json`.
> **Corrected the same day.** The first version counted 169 left-over files as articles: subjects already merged or folded into
> a larger article. It also said 117 articles were doubled. Only 47 pairs were live, and 33 of them needed merging.

## The answer

The site holds 71,986 headwords: our own articles, five Bible dictionaries and topical indexes, *Hitchcock's*
names, and five encyclopedias. Joined where they mean the same thing, they are **42,913 subjects**, or somewhat fewer: some
doubles remain that only a reader would catch.

| Area | Good | Thin | A section of a larger article | No article of ours | Only "See X" |
|---|---|---|---|---|---|
| **The Bible**: in a Bible dictionary or topical index | 3,095 | 1,433 | 32 | 5,456 | 786 |
| **Church history and teaching**: only in Wace, the Catholic or the Schaff-Herzog encyclopedia | 17 | 41 | 0 | 17,732 | 914 |
| **World religions and thought**: only in Hastings | 0 | 0 | 0 | 1,386 | 374 |
| **Jewish history and life**: only in the Jewish Encyclopedia | 0 | 0 | 0 | 9,612 | 2,035 |

**"Good" measures length only.** It means at least half as long as the longest Bible-dictionary article on that
subject, never asking for less than 60 words or more than 600. Nobody has judged the writing.
Of the 194 articles written on 2026-12-16, 101 count as good and 93 as thin: they are complete but short.

## What a sensible job looks like

Most of the 43,000 do not need an article from us. The older works already cover minor bishops, towns and rabbis,
and the planned "one page per subject" can show those.

| Job | Subjects |
|---|---|
| **1. Enrich the thin articles.** Fifty of the largest were done on 2026-12-16 (Jerusalem, Prayer, Faith, David, Paul, Sin, Salvation among them); the owner approved them, and the rest are under way in batches | 1,140 |
| **2. Write the missing Bible subjects.** Sorted by hand, below | Done 2026-12-16: 194 written |
| **3. Write church history subjects** treated at length (1,000 words) and by two or more works: Arianism, the Crusades, Calvinism, Thomas Aquinas, the Waldenses | 960 |
| **4. Modern questions** | Done 2026-12-16: 88 answered ([modern-questions.md](modern-questions.md)) |
| **Left, before modern questions** | **about 2,400** |

### The 950 missing Bible subjects, sorted

The first count of 950 was every Bible-area title with 200 words or more in an older work. Read one by one, most need no article:

| | Subjects |
|---|---|
| Deserved an article; all written | 192 |
| Already covered under another form of the word: Lying by "Lie", Homicide by "Murder". Each now forwards there | 185 |
| Belong to the modern questions: Suicide, Abortion, Evolution | 9 |
| Need nothing: old English words ("Blast", "How"), other spellings, and subjects that are not the Bible's own ("Vampire") | 565 |

The sorted list is [biblepedia-articles/queue.json](biblepedia-articles/queue.json), in order of use. The first sorting kept 316; a second
reading found that many of those were covered already or needed nothing. The articles are written as plain text in
the same folder, and `scripts/add-biblepedia-articles.py` turns them into pages. It refuses a batch if any reference does not exist, or if any
Bible quotation of three words or more differs from the BSB. On a subject that Scripture calls sin, articles follow the rule at the top of
[modern-questions.md](modern-questions.md). "Sodomy" and "Lawlessness" were added to the first batch for that reason.

Left out of job 2:

- 1,200 subjects where we have a related article that may already cover them ("Ark" for "Ark of the Covenant",
  "Forgiveness of Sin" for "Forgiveness"). Some still deserve their own page, so each needs a look.
- 113 where we have the same word in another form ("Anoint" for "Anointing").
- 3,571 small ones: minor names, old English words, and 525 that are only lists of verses.

## Two things found on the way

1. **Modern questions are mostly absent from every source.** The works are about a century old or more. Of 52 modern subjects
   tried, 30 have no headword anywhere, among them homosexuality, contraception, artificial intelligence, racism,
   depression, pornography, addiction and in vitro fertilization. Abortion, euthanasia, evolution,
   gambling and atheism are there, but from the writers of that time. They need current sources.
2. **Some of our articles were the same subject written twice.** 33 live pairs were merged on 2026-12-16 (Prophet into Prophets,
   Canaanites into Canaanite). Each shorter article was read first, and what it alone had was carried over. 14 pairs with
   like titles stay apart because they differ: Ash the tree and Ashes, Bath the measure and Baths, Judge and Judges. They carry
   `twin_of` in the list. Merges are recorded in `merges.json` and applied by `scripts/apply-biblepedia-merges.py`.
3. **32 subjects could not be found**, among them Pentecost, Purim and Providence. They had become sections of larger articles, and the
   pointers to them were lost. Restored. Addresses of merged articles, such as `/biblepedia/calvary/`, gave "page not found"; they now forward.

## How far to trust it

- Titles are joined by rules, not by meaning. In a random check of 60 joins made across different titles, one was
  doubtful ("Dung" with "Dung Gate") and none was plainly wrong.
- Joins that are missed are commoner than wrong ones: "Slavery" and "Slaves and Slavery" still stand apart.
- People who share a bare name, such as the many Zechariahs, count as one subject, as they do in the dictionaries.
- 156 titles too damaged by scanning to read were left out. Others, mostly in the Jewish Encyclopedia and Hastings,
  are misspelt but kept.
- The area comes from which work has the subject, so "Africa" counts as Bible because a Bible dictionary has it.

## Using it

`python scripts/build-biblepedia-subjects.py --find hospitality` shows one subject. Run the script with no
arguments after articles are added or merged. Each row gives the subject, the state of our article, its length and
the length to aim for, every older work's entry on it, and a score for ordering the work: how many works have it, how much
they say, how many verses, and how often our articles mention it.
