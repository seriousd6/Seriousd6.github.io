# Study Pipeline Tracker

> The single source of truth for the **Book Treatment** loop across all 66 books.
> Procedure: [study-pipeline.md](study-pipeline.md). One column: each book gets one
> Full Treatment. Agents update the cell as they work. **Do not push**; commit
> tracker edits with the work.
>
> Legend: `⬜` not started · `🔄 @<ISO-time> <agent> (n/N ch)` in progress ·
> `✅` complete (overview + all chapters exist + validate) · `♻️` reframe (fold
> existing hand-authored content into the treatment) · `⛔` blocked.
>
> **Eligibility rule (owner, 2026-07-22):** a book gets a Full Treatment ONLY
> once its COW synthesis is complete — the treatment is built on the distilled
> synthesis tree, not the raw catena. **Since 2026-09-12 all 66 books qualify**
> (COW generation 1,189/1,189; polish and legacy queues closed 2026-12-06).
> Numbers 31 is the one chapter still below standard (see docs/TODO.md).
>
> **2026-12-23:** David asked for a Full Treatment of every book. The working guide is now
> [treatments.md](treatments.md) (helpers, BSB-only quotations, `scripts/treatments/check.py`); it overrides the
> procedure below where they differ. Five complete (Philemon, Hebrews, Romans, Revelation, Psalms).
>
> Snapshot (2026-12-14): **4/66** treatments complete (Philemon, Hebrews,
> **Romans**, **Revelation**); **62** eligible and not started. Reference
> exemplar: **Philemon**. Reframe exemplars done: Hebrews, Romans (16 ch),
> Revelation (22 ch). **Psalms** is next in line: its overview `_book.json` is
> already written (not wired) and it needs the big-book nav (grouped by the
> five books / search) before a 150-chapter picker scales; its hand-authored
> `topics/psalms/` and `study-guides/psalms/` pages fold into it (reframe).

| # | Book | T | Ch | Full Treatment |
|---:|------|:--:|--:|:--------------:|
| 1 | Genesis | OT | 50 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 50 chapters |
| 2 | Exodus | OT | 40 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 40 chapters |
| 3 | Leviticus | OT | 27 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 27 chapters |
| 4 | Numbers | OT | 36 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 36 chapters |
| 5 | Deuteronomy | OT | 34 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 34 chapters |
| 6 | Joshua | OT | 24 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 24 chapters |
| 7 | Judges | OT | 21 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 21 chapters |
| 8 | Ruth | OT | 4 | ✅ 2026-12-27 N - Bible Study, Sonnet helper; N - theology read all 4 chapters |
| 9 | 1 Samuel | OT | 31 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 31 chapters |
| 10 | 2 Samuel | OT | 24 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 24 chapters |
| 11 | 1 Kings | OT | 22 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 22 chapters |
| 12 | 2 Kings | OT | 25 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 25 chapters |
| 13 | 1 Chronicles | OT | 29 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 29 chapters |
| 14 | 2 Chronicles | OT | 36 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 36 chapters |
| 15 | Ezra | OT | 10 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 10 chapters |
| 16 | Nehemiah | OT | 13 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 13 chapters |
| 17 | Esther | OT | 10 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 10 chapters |
| 18 | Job | OT | 42 | ⬜ |
| 19 | Psalms | OT | 150 | ✅ |
| 20 | Proverbs | OT | 31 | ⬜ |
| 21 | Ecclesiastes | OT | 12 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 12 chapters |
| 22 | Song of Solomon | OT | 8 | ⬜ |
| 23 | Isaiah | OT | 66 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 66 chapters |
| 24 | Jeremiah | OT | 52 | ⬜ |
| 25 | Lamentations | OT | 5 | ⬜ |
| 26 | Ezekiel | OT | 48 | ✅ 2026-12-27 N - Bible Study, Sonnet helpers; N - theology read all 48 chapters |
| 27 | Daniel | OT | 12 | ⬜ |
| 28 | Hosea | OT | 14 | ✅ 2026-12-25 N - Bible Study, Sonnet helpers; N - theology read all 14 chapters |
| 29 | Joel | OT | 3 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 3 chapters |
| 30 | Amos | OT | 9 | ✅ 2026-12-25 N - Bible Study, Sonnet helpers; N - theology read all 9 chapters |
| 31 | Obadiah | OT | 1 | ✅ 2026-12-25 N - Bible Study, Sonnet helpers; N - theology read the chapter |
| 32 | Jonah | OT | 4 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 4 chapters |
| 33 | Micah | OT | 7 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 7 chapters |
| 34 | Nahum | OT | 3 | ✅ 2026-12-25 N - Bible Study, Sonnet helpers; N - theology read all 3 chapters |
| 35 | Habakkuk | OT | 3 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 3 chapters |
| 36 | Zephaniah | OT | 3 | ✅ 2026-12-25 N - Bible Study, Sonnet helpers; N - theology read all 3 chapters |
| 37 | Haggai | OT | 2 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read both chapters |
| 38 | Zechariah | OT | 14 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 14 chapters |
| 39 | Malachi | OT | 4 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 4 chapters |
| 40 | Matthew | NT | 28 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 28 chapters |
| 41 | Mark | NT | 16 | ✅ 2026-12-23 N - Bible Study, Sonnet helpers; N - theology read all 16 chapters |
| 42 | Luke | NT | 24 | ✅ 2026-12-23 N - Bible Study, Sonnet helpers; N - theology read all 24 chapters |
| 43 | John | NT | 21 | ✅ 2026-12-23 N - Bible Study, Sonnet helpers; N - theology read all 21 chapters |
| 44 | Acts | NT | 28 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 28 chapters |
| 45 | Romans | NT | 16 | ✅ |
| 46 | 1 Corinthians | NT | 16 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 16 chapters |
| 47 | 2 Corinthians | NT | 13 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 13 chapters |
| 48 | Galatians | NT | 6 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 6 chapters |
| 49 | Ephesians | NT | 6 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 6 chapters |
| 50 | Philippians | NT | 4 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 4 chapters |
| 51 | Colossians | NT | 4 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 4 chapters |
| 52 | 1 Thessalonians | NT | 5 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 5 chapters |
| 53 | 2 Thessalonians | NT | 3 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 3 chapters |
| 54 | 1 Timothy | NT | 6 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 6 chapters |
| 55 | 2 Timothy | NT | 4 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 4 chapters |
| 56 | Titus | NT | 3 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 3 chapters |
| 57 | Philemon | NT | 1 | ✅ |
| 58 | Hebrews | NT | 13 | ✅ |
| 59 | James | NT | 5 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 5 chapters |
| 60 | 1 Peter | NT | 5 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 5 chapters |
| 61 | 2 Peter | NT | 3 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 3 chapters |
| 62 | 1 John | NT | 5 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read all 5 chapters |
| 63 | 2 John | NT | 1 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read the chapter |
| 64 | 3 John | NT | 1 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read the chapter |
| 65 | Jude | NT | 1 | ✅ 2026-12-24 N - Bible Study, Sonnet helpers; N - theology read the chapter |
| 66 | Revelation | NT | 22 | ✅ |
