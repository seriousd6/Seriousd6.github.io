# Data Sources

Record every external data source here. Update this file whenever a source is added,
changed, or removed. Include the commit hash or version tag so re-syncs are not done blind.

---

## Bible Text

### KJV, BSB, WEB, ASV (committed)
- **Source:** Committed directly; KJV/WEB/ASV from public domain; BSB from Berean Standard Bible
- **Data path:** `data/bible/KJV/`, `data/bible/BSB/`, `data/bible/WEB/`, `data/bible/ASV/`
- **License:** KJV/WEB/ASV: public domain; BSB: public domain since 2023-04-30 (berean.bible/terms.htm)
- **Last pulled:** 2026 (initial setup)
- **Commit/version:** unknown — pin on next re-sync

### MSB (Majority Standard Bible)
- **Source:** https://majoritybible.com/msb.txt (the publisher's file), pulled 2026-12-15
- **Import:** `python scripts/import-bible-version.py MSB --tsv msb.txt`
- **License:** Public domain, stated at the head of the file
- **Notes:** The BSB with a New Testament from the Byzantine Majority Text, so Romans 16:25-27 stands at 14:24-26. 31,098
  verses. eBible.org's copy differs in 30 verses; the publisher's file was kept. Psalm titles are part of verse 1, as published.

### LSV (Literal Standard Version)
- **Source:** https://ebible.org/Scriptures/englsv_usfm.zip, pulled 2026-12-15; all 31,104 verses match eBible's plain-text copy
- **Import:** `python scripts/import-bible-version.py LSV --usfm DIR`
- **License:** CC BY-SA 4.0, © 2020 Covenant Press and the Covenant Christian Coalition (lsvbible.com). Credit is shown under the text.
- **Notes:** Words unchanged; word tags and extra spaces removed. `||` marks the LSV's poetry lines, `[ ]` supplied words and
  `[[ ]]` alternate or disputed readings. Psalm titles are part of verse 1, as published.

### HEB-GRK (the Bible in Hebrew, Aramaic and Greek)
- **Sources (all public domain):** words from the BSB Translation Tables by way of `data/interlinear/` (Westminster Leningrad
  Codex; Nestle 1904 base); Greek punctuation from https://github.com/biblicalhumanities/Nestle1904 (`morph/Nestle1904.csv`,
  CC0; base text by Diego Santos, public domain); 16 verses that the base text leaves out from the Textus Receptus,
  https://ebible.org/find/details.php?id=grctr. Pulled 2026-12-16.
- **Build:** `python scripts/build-original-bible.py Nestle1904.csv grctr_vpl.txt --write`; rerun it after `build-interlinear.py`
- **Notes:** Verse numbers follow English Bibles. Nehemiah 7:68 is not in the Leningrad Codex and is shown as a dash. 99.5% of the
  Greek words match Nestle 1904 in order; the rest keep their own spelling. Words of Jesus are carried over from the BSB's.

### Bibles in other languages (17 texts, 15 languages)
- **Sources:** eBible.org USFM (`https://ebible.org/Scriptures/<id>_usfm.zip`), pulled 2026-12-15; KRV and BUNGO from
  seven1m/open-bibles (`kor-korean.osis.xml`, `jpn-bungo.osis.xml`)
- **Import:** `python scripts/import-bible-version.py ID --usfm DIR`, then `scripts/clean-language-bibles.py` and
  `scripts/build-reader-languages.py` (reader labels in each language, `data/languages/`)
- **Licences** (checked against each eBible details page on 2026-12-20; credit is shown under the text):

| ID | Language | Name | Licence | Source |
|---|---|---|---|---|
| RV1909 | Español | Reina-Valera 1909 | Public domain | https://ebible.org/find/details.php?id=spaRV1909 |
| VBL | Español | Versión Biblia Libre | CC BY-SA 4.0 | https://ebible.org/find/details.php?id=spavbl |
| CCB | 中文（简体） | 圣经当代译本 (Biblica Open) | CC BY-SA 4.0 | https://ebible.org/find/details.php?id=cmncbs |
| TLULB | Tagalog | Banal na Bibliya (ULB) | CC BY-SA 4.0 | https://ebible.org/find/details.php?id=tglulb |
| VIE1934 | Tiếng Việt | Kinh Thánh 1934 | Public domain | https://ebible.org/find/details.php?id=vie1934 |
| AVD | العربية | الكتاب المقدس — فان دايك | Public domain | https://ebible.org/find/details.php?id=arb-vd |
| LSG | Français | Louis Segond 1910 | Public domain | https://ebible.org/find/details.php?id=fraLSG |
| KRV | 한국어 | 성경전서 개역한글판 | Public domain | https://github.com/seven1m/open-bibles |
| SYNOD | Русский | Синодальный перевод | Public domain | https://ebible.org/find/details.php?id=russyn |
| BSA | Kreyòl Ayisyen | Bib Sen An | CC BY-SA 4.0 | https://ebible.org/find/details.php?id=hatbsa |
| BLIVRE | Português | Bíblia Livre | CC BY 3.0 BR | https://ebible.org/find/details.php?id=porbr2018 |
| HINIRV | हिन्दी | इंडियन रिवाइज्ड वर्जन (IRV) | CC BY-SA 4.0 | https://ebible.org/find/details.php?id=hin2017 |
| LUT1912 | Deutsch | Lutherbibel 1912 | Public domain | https://ebible.org/find/details.php?id=deu1912 |
| UCV | اردو | اردو ہم عصر ترجمہ (Biblica Open) | CC BY-SA 4.0 | https://ebible.org/find/details.php?id=urdoucv |
| JFB | 日本語 | フリーダム・バイブル（草案 / draft） | Public domain | https://ebible.org/find/details.php?id=jpnm |
| BUNGO | 日本語 | 文語訳聖書（明治元訳・大正改訳） | Public domain | https://github.com/seven1m/open-bibles |
| BENIRV | বাংলা | ইন্ডিয়ান রিভাইজড ভার্সন (IRV) | CC BY-SA 4.0 | https://ebible.org/find/details.php?id=benirv |

- **Notes:** Footnotes and headings were left out. KRV (Korean Revised, 1961): the Korean Bible Society states its
  copyright term ended on 31 December 2011. **Held back:** AYT (Alkitab Yang Terbuka, Indonesian), because eBible's page
  gives both CC BY-NC-SA and CC BY-ND 4.0, and our copy drops its footnotes; it stays off the public site.

### YLT, DBY, GNV, AKJV, WEBBE (public domain versions)
- **Source:** https://github.com/wldeh/bible-api
- **Fetch script:** `scripts/fetch-versions.py`
- **Data path:** `data/bible/YLT/`, `data/bible/DBY/`, `data/bible/GNV/`, `data/bible/AKJV/`, `data/bible/WEBBE/`
- **License:** All public domain (pre-1930)
- **Last pulled:** 2026
- **Commit/version:** unknown — pin on next re-sync

---

## Cross-References

### OpenBible TSK Cross-References
- **Source:** https://openbible.info/data/cross-references.txt
- **Fetch script:** `scripts/fetch-crossrefs.py`
- **Data path:** `data/crossrefs/{bookId}.json`
- **License:** CC BY 4.0
- **Last pulled:** 2026
- **Commit/version:** n/a (file download, not a git repo)

### BSB cross-references (curated set)
- **Source:** https://bereanbible.com/bsb_usfm.zip (Berean Standard Bible USFM: footnote and section-heading references)
- **Build script:** `python -X utf8 scripts/crossrefs/build-bsb-refs.py bsb_usfm.zip`
- **Data path:** `data/crossrefs-curated/bsb.json`
- **License:** Public domain (Berean terms, 2023-04-30: all files offered for download are dedicated to the public domain)
- **Last pulled:** 2026-12-23
- **Plan:** docs/plans/crossref-strength.md

---

## Commentaries

### Matthew Henry Concise Commentary (MHC)
- **Source:** CrossWire SWORD Project MHCom module
- **Fetch script:** `scripts/fetch-commentary.py`
- **Data path:** `data/commentary/mhc/{bookId}.json`
- **License:** Public domain
- **Last pulled:** 2026
- **Commit/version:** unknown — pin on next re-sync

### Barnes' Notes, JFB, Adam Clarke, Calvin's Commentaries
- **Source:** CrossWire SWORD Project public domain modules
- **Fetch script:** `scripts/fetch-more-commentaries.py`
- **Data path:** `data/commentary/barnes/`, `data/commentary/jfb/`, `data/commentary/clarke/`, `data/commentary/calvin/`
- **License:** Public domain (all pre-1928)
- **Last pulled:** 2026
- **Commit/version:** unknown — pin on next re-sync

### Scofield Reference Notes (1917)
- **Source:** MySword module `scofield.cmt.mybible` (mysword.info), from the same web edition as
  CrossWire's `Scofield` module. C. I. Scofield's book introductions and notes.
- **Import script:** `scripts/import-commentary-sources.py scofield --mysword FILE --write`, with
  `scripts/scofield_corrections.py`
- **Data path:** `data/commentary/cow-sources/scofield/`; merged into `data/commentary/cow/`
- **License:** Public domain (1917)
- **Last pulled:** 2026-12-15
- **Coverage:** 3,202 verse notes in all 66 books
- **Corrections:** every digital copy carries the compiler's own topic links and headers (removed)
  and Greek type in place of Scofield's transliterations, often the wrong word. The 81 places are
  set back to the printed wording, read from archive.org scans of the 1917 edition
  (`scofieldreferenc00unse`, `scofieldreferenc0000revc`, `scofield-reference-bible-1917`). The note
  on 2 Corinthians 9:7 ("cheerful") is left out: its Greek could not be read in the scans. Some
  unmatched parentheses and small typing errors of the digital text remain.

### Church Fathers (New Testament, Psalms and 17 other Old Testament books)
- **Data path:** `data/commentary/fathers/` (one file per chapter; each comment once, pointed to by verse)
- **Import scripts:** `scripts/import-fathers.py` (its header lists inputs, the 95% rule and what is left out) and
  `scripts/fathers_direct.py` (commentaries read whole, verse by verse)
- **Read whole:** Gregory the Great on Job (Library of Fathers, 1844–50; lectionarycentral.com), Bede on Revelation
  (tr. E. Marshall, 1878; ecatholic2000.com), Origen's homilies on Ezekiel (tr. Mischa Hooker, © Roger Pearse 2014:
  "do whatever you like with them", but ask before commercial use), Eusebius on Luke, authorship doubtful
  (tr. A. Poulos, 2017, public domain); the last two from roger-pearse.com
- **Other text:** Ante-Nicene Fathers and Nicene and Post-Nicene Fathers (CCEL ThML, 38 volumes, 1885–1900), Catena Aurea
  (Newman, 1841), Theodoret on Romans, Victorinus on Revelation; from tertullian.org, Cyril of Alexandria on John
  (1874/1885), on Luke (Payne Smith, 1859) and *Scholia* (1881), Ambrose's letters (1881), Eusebius *Proof of the Gospel*
  (Ferrar, 1920), *Theophania* (Lee, 1843) and *On Easter* (Eastbourne, 2010), Irenaeus *Demonstration* (Robinson, 1920),
  Origen *Philocalia* (Lewis, 1911), Chrysostom *Four Discourses* (Allen, 1869). All public domain.
- **Verse alignment:** github.com/HistoricalChristianFaith/Commentaries-Database (compilation dedicated to the public
  domain). It also holds AI translations and modern excerpts; the script keeps only what matches the editions above.
- **Coverage:** New Testament and Psalms about 97% of verses (gaps: 2–3 John, James, 2 Peter, Jude); Job 92%, Jonah 90%; the other
  Old Testament books 27–72%, mostly verses quoted in works on something else. Other books had too little to show.
- **Library:** `scripts/import-fathers-library.py` puts the complete Gregory and Bede in `data/library/html/`.
- **Imported:** 2026-12-16

### The Biblical Illustrator (Exell, 1887–1905)
- **Source:** MySword module `biblical_illustrator.cmt.mybible` (mysword.info), 203,825,152 bytes.
  Joseph S. Exell's anthology of sermon extracts, anecdotes and illustrations on the whole Bible.
- **Import script:** `scripts/import-illustrator.py build FILE` (`check` runs inside
  `scripts/validate-data.py`)
- **Data path:** `data/illustrator/{bookId}/{chapter}.json.gz` and `index.json`; chapter 0 is a
  book's introduction
- **Shown by:** `assets/js/illustrator.js`, a drawer behind its own button. It is an anthology of
  thousands of voices, not a commentator, so it is not in the Cloud of Witnesses or its sources.
- **License:** Public domain
- **Last pulled:** 2026-12-15
- **Coverage:** 71,335 extracts in 1,240 chapter files, all 66 books. 3,709 extracts name nobody
  in the source. 310 had no title, and take their first words as one.
- **Known limits:** preachers' names stand as the digital text has them, so one man can appear in
  several forms, and scanning errors in the text remain ("Nod" for "God").

### Ellicott's Commentary for English Readers
- **Source:** StudyLight.org (https://www.studylight.org/commentaries/eng/ebc/) — text is public domain
- **Fetch script:** `scripts/fetch-ellicott.py`
- **Data path:** `data/commentary/ellicott/{bookId}.json`
- **License:** Public domain (Charles J. Ellicott ed., 1878–1884; pre-1928)
- **Last pulled:** 2026-06-04
- **Coverage:** Full Bible (66 books, 22,300 verse sections) — complete OT and NT coverage
- **Note:** StudyLight.org robots.txt: `Allow: /, Content-Signal: search=yes` — scraping permitted

### Robertson's Word Pictures in the NT
- **Source:** CrossWire SWORD Project — RWP module (A.T. Robertson, 1930–1933)
- **Fetch script:** `scripts/fetch-more-commentaries.py --only rwp`
- **Data path:** `data/commentary/rwp/{bookId}.json`
- **License:** Public domain (published 1930–1933, pre-1928 for all volumes)
- **Last pulled:** 2026-06-03
- **Coverage:** NT only (27 books) — 7,201 sections

### Wesley's Explanatory Notes
- **Source:** CrossWire SWORD Project — Wesley module (John Wesley, 1765)
- **Fetch script:** `scripts/fetch-more-commentaries.py --only wesley`
- **Data path:** `data/commentary/wesley/{bookId}.json`
- **License:** Public domain (1765)
- **Last pulled:** 2026-06-03
- **Coverage:** Full Bible (64 books with content) — 15,649 sections

---

## Interlinear (Greek NT + Hebrew OT)

### Greek NT — SBLGNT with Morphological Tagging
- **Source:** https://github.com/morphgnt/sblgnt
- **Fetch script:** `scripts/fetch-lexicons.py`
- **Data path:** `data/interlinear/greek/{bookId}.json`
- **License:** CC BY 4.0
- **Last pulled:** 2026
- **Commit/version:** unknown — record hash on next pull

### Hebrew OT — OpenScriptures Morphological Hebrew Bible
- **Source:** https://github.com/openscriptures/morphhb
- **Fetch script:** `scripts/fetch-lexicons.py`
- **Data path:** `data/interlinear/hebrew/{bookId}.json`
- **License:** CC BY 4.0
- **Last pulled:** 2026
- **Commit/version:** unknown — record hash on next pull

---

## Strong's Concordance & Lexicons

### Strong's Numbers (Greek + Hebrew)
- **Source:** https://github.com/openscriptures/strongs
- **Fetch script:** `scripts/fetch-strongs.py`
- **Data path:** `data/strongs/greek.json`, `data/strongs/hebrew.json`
- **License:** Public domain (James Strong, 1890)
- **Also:** `data/strongs/greek-extra.json` and `hebrew-extra.json` hold Strong's again, with transliteration and
  pronunciation. Until 2026-12-15 they were misnamed `thayer.json` and `bdb.json` and shown as those lexicons.
- **Last pulled:** 2026
- **Commit/version:** unknown — record hash on next pull

### Brown-Driver-Briggs (1906) and Thayer (1889), full entries
- **Data path:** `data/lexicons/bdb/`, `data/lexicons/thayer/` (one file per hundred Strong's numbers)
- **Import script:** `scripts/import-lexicons.py` (its header explains sources, matching and checks)
- **BDB:** github.com/unfoldingWord/Brown-Driver-Briggs-Enhanced, CC BY, link required; 8,612 words. Hebrew-to-English
  verse numbers from openscriptures/morphhb `wlc/VerseMap.xml` (CC BY 4.0).
- **Thayer:** github.com/nigelmsipa/thayers-greek-lexicon-dataset, CC0; 5,443 words. An unproofread machine reading,
  checked against archive.org `greekenglishlexi00grimuoft`. Where it was empty, had lost text or skipped pages, 478 entries
  were copied from the page images by Claude Sonnet into `scripts/thayer-readings.json`; each was checked against the same
  scan's text, 13 of them by comparing with the page picture. The other 80 words are nearly all word forms with no entry of
  their own in Thayer. Verse links are added by the script; Apocrypha and unclear references stay unlinked.
- **Imported:** 2026-12-15, gaps and verse links 2026-12-16

### Gesenius' Hebrew-Chaldee Lexicon to the Old Testament (Tregelles tr., 1857)
- **Source:** archive.org — public domain (pre-1923); preferred item: `geseniushebrew00geseuoft`
- **Fetch script:** `scripts/fetch-gesenius.py`
- **Data path:** `data/strongs/gesenius.json`
- **License:** Public domain (1857 Tregelles translation of Wilhelm Gesenius)
- **Last pulled:** (not yet run — run fetch-gesenius.py to populate)
- **Why:** Foundational Hebrew lexicon with Semitic cognate data (Arabic, Aramaic, Syriac,
  Phoenician parallels) that grounds Hebrew roots in the broader Semitic family. BDB (1906)
  was built on Gesenius; Gesenius has richer cognate/etymology depth for disputed terms
  (e.g., H2617 חֶסֶד — Arabic cognate meaning shame/reproach illuminates why the range is wide).
- **Workshop UI:** Shown as "Gesenius (1857)" source card in the Lexical Sources section.
  Injected into Hebrew entries via `seed-glossary.py` (source_data.gesenius).

### Abbott-Smith, Manual Greek Lexicon of the New Testament (1922)
- **Source:** https://ccel.org/ccel/abbott_smith/lexicon (CCEL — G.H. Abbott-Smith, 3rd ed. 1922)
- **Fetch script:** `scripts/fetch-abbott-smith.py`
- **Data path:** `data/strongs/abbott-smith.json`
- **License:** Public domain (published 1922, pre-1928)
- **Last pulled:** (not yet run — run fetch-abbott-smith.py to populate)
- **Why:** NT-specific lexicon with classical usage notes and LXX cross-references;
  provides an independent witness for Greek semantic range alongside Strong's. Cited as the compact scholarly standard for NT Greek.
- **Workshop UI:** Shown as "Abbott-Smith (1922)" source card in the Lexical Sources section
  of the dossier. Injected into entries via `seed-glossary.py` (source_data.abbott).

---

## Nave's Topical Bible

- **Source:** https://github.com/openscriptures/nave
- **Fetch script:** `scripts/fetch-nave.py`
- **Data path:** `data/topical/{topic-slug}.json`
- **License:** Public domain (Orville Nave, 1896)
- **Last pulled:** 2026
- **Commit/version:** unknown — record hash on next pull

---

## Dictionary

### ISBE — International Standard Bible Encyclopaedia
- **Source:** CrossWire SWORD Project — ISBE module (James Orr ed., 1915)
- **URL:** `https://www.crosswire.org/ftpmirror/pub/sword/packages/rawzip/ISBE.zip`
- **Fetch script:** `scripts/fetch-isbe.py`
- **Data path:** `data/isbe/{slug}.json`, `data/isbe/index.json`, `data/isbe/verse-index/`
- **License:** Public domain (1915)
- **Last pulled:** 2026-06-03
- **Entries:** 9,380 articles; 24,736 verse index entries
- **Commit/version:** SWORD module version 2.2 (2009-09-07)

### Easton's Bible Dictionary
- **Source:** CrossWire SWORD Project — Easton module (M.G. Easton, 1897)
- **Fetch script:** `scripts/fetch-dictionary.py`
- **Data path:** `data/dictionary/{term-slug}.json`, `data/dictionary/index.json`
- **License:** Public domain (1897)
- **Last pulled:** 2026
- **Commit/version:** n/a (file download)

### Smith's Bible Dictionary
- **Source:** CrossWire SWORD Project / public domain text (William Smith, 1884)
- **Fetch script:** `scripts/fetch-smith.py`
- **Data path:** `data/smith/{slug}.json`, `data/smith/index.json`
- **License:** Public domain (1884)
- **Last pulled:** 2026
- **Commit/version:** n/a (file download)

### Hitchcock's Bible Names
- **Source:** Public domain text
- **Fetch script:** `scripts/fetch-hitchcock.py`
- **Data path:** `data/hitchcock/`
- **License:** Public domain
- **Last pulled:** 2026
- **Commit/version:** n/a

### Reference encyclopedias (library wave 5)
Built by `scripts/import-encyclopedias.py` into `data/encyclopedia/CODE/` (a term index and
gzip shards of about 60 articles); `data/encyclopedia/index.json` lists the works. Shown inside
Biblepedia (`assets/js/encyclopedia.js`): `?enc=CODE` browses a work, `&e=ID` opens an article.
Sources are kept in `scratchpad/library-sources/encyc/` (not committed).

- **Wace & Piercy, *A Dictionary of Christian Biography and Literature to the End of the Sixth
  Century*** (London: John Murray, 1911), code `dcb`.
  CCEL ThML `https://ccel.org/ccel/w/wace/biodict.xml`; pulled 2026-12-14. Public domain (1911).
  928 articles, 1.12 million words, 20 shards. Cross-references are linked only where the title
  is certain (382); a bare name several articles share stays as text (250).
- ***The Catholic Encyclopedia*** (New York: Robert Appleton, 1907–14; Wikisource's "Catholic
  Encyclopedia (1913)"), code `ce`. Wikimedia dump of 2026-12-01
  (`enwikisource-latest-pages-articles-multistream.xml.bz2`): only the bz2 streams holding the
  13,184 article pages and 15,032 proofread page scans were fetched, by HTTP Range, using the
  dump's title index. Public domain (1907–14); a faithful transcription adds no rights. 11,599 articles,
  14.9 million words, 267 shards; 755 links between articles; 11,951 verse links (Douay
  citations such as "III Kings, viii, 2" mapped to English book names; the Psalms, with their
  Vulgate numbering, and the deuterocanonical books left as text). A few unproofread pages keep
  OCR faults in their bibliographies.
- ***The Jewish Encyclopedia*** (New York: Funk and Wagnalls, 1901–06; Isidore Singer, managing
  ed.), code `je`. Public domain (1901–06). Not from jewishencyclopedia.com: its terms of use
  (§3.2) forbid systematic downloading and republishing, though the text is public domain.
  - The Internet Archive's OCR with word positions (`_djvu.xml`), pulled 2026-12-15, one scan per
    volume: `jewishencycloped01newy` (I), `jewishencycloped0000vari_i9f4` (II, with APOCRYPHA from
    Cornell's `cu31924091768196`, whose scan keeps the page this one lacks),
    `jewishencycloped0003isid` (III), `jewishencycloped0004isid` (IV), `jewishencycloped0005isid`
    (V), `jewishencycloped0006isid` (VI), `jewishencyclopedia07sing` (VII),
    `jewishencycloped0008vari` (VIII), `cu31924091768261` (IX, the only full scan),
    `jewishencycloped0010unse` (X), `jewishencycloped0000unse_z6d8` (XI),
    `jewishencycloped0012talm` (XII; the patrons list from scan page 748 is left out). For I and
    VII the Toronto and New York scans read better than Cornell's; Wellcome's `b29000488_*` set
    was passed over (its rights field says in copyright). Wikisource's proofread pages were not
    used: they cover a small share of the work.
  - Read by `scripts/encyclopedia_ocr.py` with `bands=False`: the JE sets no full-width headings,
    so full-width and centred capitals are captions and running heads and are dropped; its
    sub-headings ("——In Rabbinical Literature:", "1.—Biblical Data:") become headings. The older
    scans' OCR gives each word a box running up to the next word; the reader allows for that.
  - 14,923 articles, 8.0 million words, 251 shards; about 4,980 links between articles. Headwords
    found: about 95% in the clean scans, checked against the printed catchwords (fewer in IX,
    where Cornell's OCR also misreads many headwords). Headword pass of 2026-12-20: the volume
    title page no longer counts as XII's first article, Hebrew type in facsimiles read as capitals
    is not taken for a heading, and five junk titles ("Cen Phot", "Popp O") are gone.
  - OCR letter confusions corrected by `scripts/fix-encyclopedia-ocr.py` (run by every build) since 2026-12-20: 7,955 corrections ("tlie" the, "jiroposed" proposed), each logged in `docs/plans/encyclopedia-ocr-fixes.tsv`; only where one known confusion gives exactly one common word, never in proper names or beside garbled Greek and Hebrew.
  - Greek and Hebrew lines re-read from the page images (2026-12-20): the OCR read Greek and Hebrew type as Latin letters. A local model sorted the 10,769 garbled lines of the three encyclopedias; Sonnet helpers then read the 5,776 likely ones from page crops, eight to a sheet, each batch spot-checked against the image. 2,782 lines (ERE 2,137, JE 635, NSH 10) now carry the reading, logged in `docs/plans/encyclopedia-ocr-lines.tsv` (ident, page, line corner, OCR, reading) and applied by `scripts/encyclopedia_ocr.py`. Lines the reader was unsure of, two-column crops, cursive and manuscript facsimiles, and Arabic and Syriac keep the OCR.
    Other OCR misreadings stay, and much of the Hebrew is still lost; the credit line says so.
  - Christian response (plan §7.1): `data/encyclopedia/responses/je.json`, applied to the built
    shards by `import-encyclopedias.py respond je` (and on every build): a panel and passage
    notes on the articles that argue against the faith (Jesus of Nazareth, Saul of Tarsus, New
    Testament, Christianity in Its Relation to Judaism, Messiah, Crucifixion), quoting works in
    the site's library word for word (checked like the library's own response layer).
- ***Encyclopaedia of Religion and Ethics*** (Edinburgh: T. & T. Clark; New York: Scribner,
  1908–21; James Hastings, ed., with J. A. Selbie and L. H. Gray), code `ere`. Public domain in
  the United States (published before 1931); some contributors died after 1955, so it may still be
  in copyright in Britain. The index volume (1926) is left out.
  - The Internet Archive's OCR with word positions (`_djvu.xml`), pulled 2026-12-15:
    `encyclopdiaofrel0001unse` … `encyclopdiaofrel0011unse` (I–XI) and `encyclopaediaofr0012unse`
    (XII), chosen because their word boxes are accurate (the older Toronto scans' are not).
  - Read by `scripts/encyclopedia_ocr.py` with `qual=True`: the parts of a composite article keep
    their qualifier in the title ("BAPTISM (Christian)", "ANCESTOR-WORSHIP AND CULT OF THE DEAD
    (Celtic)"), parenthesised etymologies are dropped; "LITERATURE.—" opens the bibliography;
    numbered and lettered parts ("II. THE ABSOLUTE IN METAPHYSICS.—", "A. SWITZERLAND AND
    FRANCE.—") become headings inside the article; a composite title with nothing of its own is
    dropped (its parts stand as articles). A running head read as a title is dropped: it is the
    first line of its page and has no closing period, as the ERE's own full-width titles do.
  - 4,066 articles, 14.7 million words, 237 shards; about 1,900 links between articles. Headword
    pass of 2026-12-20: headings whose etymology runs over the line ("CHERUB, CHERUBIM (Heb. ...",
    "DOUKHOBORS [in pronunciation ...") are found, and a composite title followed only by the
    list of its parts ("CHASTITY. Introductory (A. E. CRAWLEY), p. 474. ...") is dropped, so the
    full article takes the plain id. 38 articles were recovered, among them Accommodation,
    Biology, Blasphemy, Casuistry, Cherub, Doukhobors and Drama.
  - Scripture citations: ERE prints them as "Is 49<sup>14</sup>", and the OCR runs the verse into
    the chapter ("Lv 1918"). `scripts/link-ere-scripture.py` (run after every build) links the
    4,978 that can be read only one way; about 3,500 are left as text.
  - OCR letter confusions corrected by `scripts/fix-encyclopedia-ocr.py` (run by every build) since 2026-12-20: 762 corrections ("tlie" the, "jiroposed" proposed), each logged in `docs/plans/encyclopedia-ocr-fixes.tsv`; only where one known confusion gives exactly one common word, never in proper names or beside garbled Greek and Hebrew. A few plate captions in the architecture articles stand as
    articles. OCR misreadings stay and the non-Latin scripts are garbled; the credit line says so.
  - Greek and Hebrew lines re-read from the page images (2026-12-20): the OCR read Greek and Hebrew type as Latin letters. A local model sorted the 10,769 garbled lines of the three encyclopedias; Sonnet helpers then read the 5,776 likely ones from page crops, eight to a sheet, each batch spot-checked against the image. 2,782 lines (ERE 2,137, JE 635, NSH 10) now carry the reading, logged in `docs/plans/encyclopedia-ocr-lines.tsv` (ident, page, line corner, OCR, reading) and applied by `scripts/encyclopedia_ocr.py`. Lines the reader was unsure of, two-column crops, cursive and manuscript facsimiles, and Arabic and Syriac keep the OCR.
- ***The New Schaff-Herzog Encyclopedia of Religious Knowledge*** (New York: Funk and Wagnalls,
  1908–12; S. M. Jackson, ed.), code `nsh`. Public domain (1908–12).
  - Vols. I, II and IX: CCEL ThML (`https://ccel.org/ccel/schaff/encyc01.xml`, `encyc02.xml`,
    `encyc09.xml`), pulled 2026-12-14; built like Wace. CCEL's other volumes are page images only.
  - Vols. III–VIII and X–XII: the Internet Archive's OCR with word positions (`_djvu.xml`) of
    scans of the first printings, pulled 2026-12-15: `newschaffherzoge0003samu_s1t6` (III, 1909),
    `newschaffherzogo0004samu` (IV), `newschaffherzoge0005samu` (V), `newschaffherzoge0006samu_g7w2`
    (VI), `schaffherzogency0007samu` (VII), `newschaffherzoge0000unse_u3y3` (VIII),
    `newschaffherzoge0010samu` (X), `newschaffherzoge0011samu` (XI), `newschaffherzoge0012samu`
    (XII; the contributors list from scan page 607 is left out). All open to download, not
    lending copies. `scripts/encyclopedia_ocr.py` rebuilds each page from the word boxes: the two
    columns, the running head dropped, full-width headings, side headings lifted out of the
    lines beside them (shown as sub-headings), headwords, paragraphs, bibliographies,
    signatures and foot-notes; "See X" and "(q.v.)" become links where the title is certain,
    and Authorized Version citations ("I Cor. vi. 19, xii. 4") become verse links.
  - 9,391 articles (about 2,400 from CCEL, 7,000 from OCR), 6.45 million words, 164 shards. Checked
    against the catchwords printed at each page head, about 95–96% of headwords are found; an
    article whose headword was missed stays inside the one before it. Headword pass of
    2026-12-20: a heading set at the top of a column, above its outline, is kept ("CHARLES V."); a
    heading centred across the gutter is read as one line ("HEROD AND HIS FAMILY."); a running
    head read lower on the page is dropped wherever it falls. That recovered 33 articles
    (Eastern Church, Pastoral Theology, Pantheism, Logos, Zionism, Charles V, Herod
    and His Family, Chronicles) and removed 81 junk "The New Schaff-Herzog" articles that had held
    their text. The OCR text keeps
    misreadings and has no italics; the credit line says so.
  - OCR letter confusions corrected by `scripts/fix-encyclopedia-ocr.py` (run by every build) since 2026-12-20: 25 corrections ("tlie" the, "jiroposed" proposed), each logged in `docs/plans/encyclopedia-ocr-fixes.tsv`; only where one known confusion gives exactly one common word, never in proper names or beside garbled Greek and Hebrew.
  - Greek and Hebrew lines re-read from the page images (2026-12-20): the OCR read Greek and Hebrew type as Latin letters. A local model sorted the 10,769 garbled lines of the three encyclopedias; Sonnet helpers then read the 5,776 likely ones from page crops, eight to a sheet, each batch spot-checked against the image. 2,782 lines (ERE 2,137, JE 635, NSH 10) now carry the reading, logged in `docs/plans/encyclopedia-ocr-lines.tsv` (ident, page, line corner, OCR, reading) and applied by `scripts/encyclopedia_ocr.py`. Lines the reader was unsure of, two-column crops, cursive and manuscript facsimiles, and Arabic and Syriac keep the OCR.

---

## Devotionals

### Spurgeon's Morning and Evening
- **Source:** https://ccel.org — C.H. Spurgeon, 1865
- **Fetch script:** `scripts/fetch-spurgeon.py`
- **Data path:** `data/devotionals/spurgeon-morning.json`, `data/devotionals/spurgeon-evening.json`
- **License:** Public domain
- **Last pulled:** 2026
- **Commit/version:** n/a (file download)

### Octavius Winslow — Morning Thoughts / Evening Thoughts (2026-06-15)
- **Source:** https://www.gracegems.org/WINSLOW/ — *Morning Thoughts* (1856) &
  *Evening Thoughts* (1858), "Daily Walking with God"
- **Fetch script:** `scripts/build-devotionals.py` (slugs `winslow-morning`, `winslow-evening`)
- **Data path:** `data/devotionals/winslow-morning.json`, `data/devotionals/winslow-evening.json`
- **License:** Public domain (author d. 1878); GraceGems permits free redistribution
- **Notes:** Powers the home-page "Variety" devotional (rotating authors per slot).
  Raw HTML cached under `working/devotionals-raw/`. Verse refs normalized to the
  project's canonical book names. The GraceGems edition omits a few days
  (Mar 4, Mar 8, May 28, Jun 12, Jun 22 morning; Sep 24, Oct 18 evening); the
  variety renderer falls through to the next author on gap dates.
- **Last pulled:** 2026-06-15

### F.B. Meyer — Our Daily Walk (2026-06-15)
- **Source:** https://www.preceptaustin.org/ — *Our Daily Walk* (366 daily readings)
- **Fetch script:** `scripts/build-devotionals.py` (slug `meyer`)
- **Data path:** `data/devotionals/meyer.json`
- **License:** Public domain (author d. 1929)
- **Notes:** Part of the home-page "Variety" rotation. PreceptAustin uses
  inconsistent month slugs (April is the bare `/our_daily_walk`; Jun/Jul/Sep are
  spelled out) and decorates citations with "-note" links, "(R.V.)" tags, and
  3-letter abbreviations — all normalized by the pipeline (0 unresolved refs, 366
  entries). Each entry keeps its thematic title heading and closing PRAYER.
- **Last pulled:** 2026-06-15

### J.H. Jowett — My Daily Meditation for the Circling Year (2026-06-15)
- **Source:** https://www.gutenberg.org/files/23241/23241-h/23241-h.htm (1914)
- **Fetch script:** `scripts/build-devotionals.py` (slug `jowett`)
- **Data path:** `data/devotionals/jowett.json`
- **License:** Public domain (Project Gutenberg eBook #23241; author d. 1923)
- **Notes:** Part of the home-page "Variety" rotation. Whole-year single page with
  ordinal-word date headers ("JANUARY The First"), all-caps titles, dropcap
  initials rendered as `<img alt="A">` (recovered), and Roman-numeral chapter
  refs on their own line ("—Hebrews xi. 6-10") — all normalized (364 entries, 0
  unresolved refs). Some readings cite a chapter only (rendered as a whole-chapter
  ref, e.g. "Psalms 115").
- **Last pulled:** 2026-06-15

---

## Confessional Library

### Creeds, Confessions, Catechisms (static HTML)
- **Source:** reformed.org, ccel.org, and public domain text
- **Fetch script:** `scripts/build-library-data.py` (parses committed HTML library pages)
- **Data path:** `data/library/`, `data/library/verse-index/`
- **License:** All documents public domain (pre-1700)
- **Last pulled:** n/a (text committed directly)

### Reformation-Era Works via EEBO-TCP + Archive.org (2026-06-03)
Four primary Reformation works added:
- **Tyndale, Obedience of a Christian Man (1528)** — TCP A14136 (EEBO-TCP CC0); original 1528 printing (Bodleian Library copy); 16 sections
- **Zwingli, Commentary on True and False Religion (1525)** — archive.org `latinworkscorres03zwin`; 1929 Heidelberg Press tr. (Henry Preble; public domain 2025); 9 sections
- **Bullinger, Decades I–II (1577 Eng. tr.)** — TCP A17183 (EEBO-TCP CC0); Parker Society translation; Decades I–II (20 sermons)
- **Cranmer, Defence of the True and Catholic Doctrine of the Sacrament (1550)** — TCP A19571 (EEBO-TCP CC0); original 1550 printing (British Library copy); 5 books
- **Fetch script:** `scripts/fetch-reform-works.py` (EEBO-TCP GitHub + archive.org stream)
- **Data path:** `data/library/html/` (`tyndale-obedience.html`, `zwingli-true-false-religion.html`, `bullinger-decades.html`, `cranmer-defence.html`)
- **License:** CC0 (EEBO-TCP) / Public domain 2025 (Zwingli 1929 tr.)
- **Last pulled:** 2026-06-03
- **Melanchthon Loci Communes** — DATA BLOCKED: all English translations (Hill 1944, Manschreck 1965) under copyright; no pre-1928 public domain English translation exists

### Papal Encyclicals and Vatican Documents (2026-06-03)
11 documents fetched from vatican.va and papalencyclicals.net:
- **Aeterni Patris (1879)** — Leo XIII — vatican.va; public domain
- **Rerum Novarum (1891)** — Leo XIII — papalencyclicals.net; public domain
- **Providentissimus Deus (1893)** — Leo XIII — papalencyclicals.net; public domain
- **Pascendi Dominici Gregis (1907)** — Pius X — papalencyclicals.net; public domain
- **Divino Afflante Spiritu (1943)** — Pius XII — vatican.va; public domain
- **Humani Generis (1950)** — Pius XII — vatican.va; public domain
- **Pacem in Terris (1963)** — John XXIII — vatican.va; freely available from Holy See
- **Dei Verbum (1965)** — Vatican II — vatican.va; freely available from Holy See
- **Deus Caritas Est (2005)** — Benedict XVI — vatican.va; freely available from Holy See
- **Spe Salvi (2007)** — Benedict XVI — vatican.va; freely available from Holy See
- **Fides et Ratio (1998)** — John Paul II — vatican.va; freely available from Holy See
- **Data path:** `data/library/html/` (rerum-novarum.html, providentissimus-deus.html, divino-afflante-spiritu.html, dei-verbum.html, fides-et-ratio.html, aeterni-patris.html, humani-generis.html, pascendi.html, pacem-in-terris.html, deus-caritas-est.html, spe-salvi.html)
- **License:** Pre-1928 documents public domain; post-1928 Vatican documents freely reproduced by the Holy See for non-commercial use
- **Last pulled:** 2026-06-03

### Additional Confessions fetched via fetch-library-docs.py (2026-06-03)
New confessions added from Wikisource and Project Gutenberg:
- **Gallican Confession (1559)** — Wikisource: *The Creeds of Christendom*, Vol. III
- **Scots Confession (1560)** — Wikisource: *Scots Confession*
- **Apology of the Augsburg Confession (1531)** — Gutenberg #6744 (Bente/Dau tr.)
- **Luther's Large Catechism (1529)** — Gutenberg #1722 (Bente/Dau tr.)
- **New Hampshire Confession of Faith (1833)** — Wikisource: *New Hampshire Baptist Confession of Faith (1833)*
- **Abstract of Principles (1858)** — Wikisource: *Abstract of Principles*
- **Methodist Articles of Religion (1784)** — Wikisource: *Articles of Religion (Methodist)*
- **Fetch script:** `scripts/fetch-library-docs.py` (Wikisource/Gutenberg modes)
- **Data path:** `data/library/html/`, `data/library/docs/`
- **License:** All public domain
- **Last pulled:** 2026-06-03

### Apologetics Documents — Patristic & 19th Century (2026-06-03)

New apologetics documents added from Wikisource (ANF) and CCEL:
- **To Autolycus** (Theophilus of Antioch, c. 180) — Wikisource: *Ante-Nicene Fathers/Volume II/Theophilus to Autolycus*, Books I–III; Roberts-Donaldson translation; first recorded use of "Trinity" (τριάς)
- **The Christian View of God and the World** (James Orr, 1893) — CCEL: `ccel.org/ccel/orr/view`, 5 grouped sections (Kerr Lectures I–IX + appendices)
- **Fetch script:** `scripts/fetch-library-docs.py` (Wikisource grouped_pages + CCEL ccel_grouped modes)
- **License:** Both public domain
- **Last pulled:** 2026-06-03

### Medieval Mystical Texts — Bonaventure (2026-06-04)

- **Bonaventure, Itinerarium Mentis in Deum / The Soul's Journey into God (c. 1259)** — CCEL: `ccel.org/ccel/bonaventure/mindsroad`; George Boas translation (1953, Johns Hopkins University Press); CCEL confirms public domain; 4 sections: Prologue, Chapters I–II (creation), Chapters III–IV (soul as image), Chapters V–VII (Being, Trinity, mystical passage)
- **Data path:** `data/library/html/bonaventure-itinerarium.html`
- **Library index:** `data/library/index.json` — id: `bonaventure-itinerarium`, abbrev: `BonI`, totalSections: 4
- **License:** Public domain (per CCEL)
- **Last pulled:** 2026-06-04

### Complete confessions and Butler's Analogy (2026-12-13)

Replaced files that were abridged inside the articles (and one wrong book) with complete texts.
Built by `scripts/import-library-texts.py` (sources cached in `scratchpad/library-sources/`);
each work's `edition` and `source` are also in `data/library/index.json`.
- **Westminster Confession, Larger Catechism (1647, with proof texts); 1689 London Baptist; Canons
  of Dort** — Creeds.json (github.com/NonlinearFruit/Creeds.json), transcribed from the 1647/1648
  and 1689 printings and the older public-domain Dort translation. *Not used:* its Belgic (the
  1985 CRC translation, still in copyright, though labelled public domain there) and its Savoy
  (marked copyright by Reformed Standards).
- **Belgic Confession, Methodist Articles (1784), New Hampshire Confession (1833)** — Schaff,
  *The Creeds of Christendom* vol. III (1877), CCEL ThML. Belgic proof texts come from Schaff's
  French text; its Psalm references are left out (French Psalm verse numbers differ). CCEL's
  machine-parsed references are checked against the printed citation (one, "Psa. cxix. 11", is
  parsed as Ps 19:11).
- **Thirty-Nine Articles** — Wikisource, *Book of Common Prayer (1863)/Articles of Religion*.
- **Augsburg Confession, Smalcald Articles** — Bente and Dau, *Triglot Concordia* (1921), Project
  Gutenberg #275 and #273.
- **Dordrecht Confession** — Wikisource (Sohm, *Martyrs Mirror*, 1886).
- **Schleitheim Confession** — McGlothlin, *Baptist Confessions of Faith* (1911), archive.org
  cu31924029452566; the English of Zwingli's 1527 Latin version. (The text it replaced appears to
  be Yoder's 1973 translation, in copyright.)
- **Butler, *The Analogy of Religion*** — Project Gutenberg #53346 (ed. Howard Malcolm). The file
  previously held W. D. Howells' *The Garroters* (1897).
- **Scripture references added for the site** to the Thirty-Nine Articles, Augsburg, Dort and the
  1689 (which have no proof texts in these editions) are kept from the old files in
  `scripts/library-site-refs.json` and shown as "Scripture references added for this site".
- **Copyright rule:** in the US, works published in 1930 or earlier are public domain as of
  2026 (1931 works on 1 January 2027); earlier notes here say "pre-1928".

### Full texts replacing excerpts — CCEL ThML (2026-12-13)

Built by `scripts/import-ccel-works.py` from CCEL's ThML XML (cached in
`scratchpad/library-sources/ccel/`); each work's `edition` and `source` are in `index.json`.
NPNF I.2 (City of God, Dods; On Christian Doctrine, Shaw), I.3 (On the Trinity), I.7 (Tractates
on John), II.1 (Eusebius, McGiffert), II.4 (On the Incarnation), II.7 (Theological Orations),
II.9 (John of Damascus); Luther, Bondage of the Will (Cole 1823); Catherine, Dialogue (Thorold
1896); Dionysius, Works (Parker 1897–99); John of the Cross, Dark Night (Zimmerman 1916); Teresa,
Interior Castle (Stanbrook 1921); Owen, Mortification; Bonaventure, Mind's Road to God (Boas;
public domain per CCEL); Watson, Body of Divinity; Bunyan, Pilgrim's Progress; Eckhart, Sermons
(Field 1909). License: public domain (all pre-1931 editions, Boas as noted).

### Church history, wave 1 — CCEL ThML (2026-12-13)

New works built by `scripts/import-library-history.py` with the same converter (sources cached
in `scratchpad/library-sources/ccel/`): Schaff, *History of the Christian Church*, vols. 1–8
(`ccel.org/ccel/s/schaff/hcc1`–`hcc8`; 1882–1910, vols. 5–6 by David S. Schaff; prefaces,
stand-alone bibliographies and indexes left out, footnotes kept); Eusebius, *Life of
Constantine* with the two orations (NPNF II.1, Richardson 1890); Socrates and Sozomen (NPNF
II.2, Zenos and Hartranft 1890); Theodoret, *Ecclesiastical History* (NPNF II.3, Jackson 1892);
Bede, *Ecclesiastical History* (`ccel.org/ccel/b/bede/history`; Jane, rev. Sellar, George Bell
1907). License: public domain (all published before 1931).

### Church history, wave 1 — Gutenberg, Wikisource, tertullian.org, archive.org (2026-12-13)

- **Project Gutenberg HTML** (`scripts/import-gutenberg-works.py`): Ayer, *A Source Book for
  Ancient Church History* (1913, #24979); Thatcher and McNeal, *A Source Book for Mediæval
  History* (1905, #42707); Bryce, *The Holy Roman Empire* (1904 printing, #44101); Gregory of
  Tours, *History of the Franks*, tr. Brehaut (1916, abridged, #74955).
- **tertullian.org**: Evagrius, *Ecclesiastical History*, tr. Walford (1846), transcribed by
  Roger Pearse (2002), public domain.
- **Wikisource, proofread** (`scripts/import-wikisource-works.py`, MediaWiki API): Hus, *The
  Church*, tr. D. S. Schaff (1915); Henderson, *Select Historical Documents of the Middle Ages*
  (1892).
- **archive.org OCR, cleaned by script** (`scripts/import-scanned-works.py`), with Wikisource's
  proofread chapters used where they exist: *Cambridge Medieval History* vol. II (1913;
  `CambridgeMedievalHistoryV2`); Fortescue, *The Orthodox Eastern Church* (1907;
  `orthodoxeasternc00fort`, chs. XII–XIII) and *The Lesser Eastern Churches* (1913;
  `lessereasternchu00fortuoft`, chs. VI–XIV); Wigram, *An Introduction to the History of the
  Assyrian Church* (1910; `introductiontohi0000wawi`, chs. IX–XIV). Footnotes of the OCR
  chapters are left out.
- License: public domain (all published before 1931).

### Church history, wave 1 — Schaff's *Creeds of Christendom* (2026-12-13)

- **CCEL ThML** of Schaff, *The Creeds of Christendom*, 4th ed. (1877; 1905, 1919),
  `scripts/import-schaff-creeds.py`:
  - vol. III, iv.xiv: **Irish Articles of Religion** (1615), modern spelling;
  - vol. III, v.ix: **Second Helvetic Confession**, English version from the appendix of the 3rd
    edition (1882), partly from the *Harmony of Reformed Confessions* (1586);
  - vol. III, iii.iv: **Formula of Concord**, the Epitome, English column only (Schaff's
    translation);
  - vol. II, vi.iii: **Longer Catechism of the Orthodox Church** (Philaret, 1839), English text
    after Blackmore (1845).
- Schaff's introductions are left out; his notes on the English text are kept.
- License: public domain (published before 1931).

### Christianity and Islam, wave 2 — batch A (2026-12-13)

`scripts/import-library-islam.py`:
- **Project Gutenberg HTML**: al-Ghazali, *The Confessions* (tr. Field, 1909; #58977); T. W.
  Arnold, *The Preaching of Islam* (2nd ed., 1913; #66960); D. B. Macdonald, *Development of
  Muslim Theology, Jurisprudence, and Constitutional Theory* (1903; #59135); Villehardouin,
  *Chronicle of the Fourth Crusade* (tr. Marzials, Everyman 1908; #6032); Edwin Pears, *The
  Destruction of the Greek Empire* (1903; #58119); T. P. Hughes, *A Dictionary of Islam* (1885;
  #61526).
- **Wikisource**: al-Ghazali, *The Alchemy of Happiness* (tr. Field, 1910).
- **CCEL ThML**: Aquinas, *Summa contra Gentiles*, tr. Rickaby, *Of God and His Creatures*
  (1905, abridged).
- **tertullian.org**: Timothy I, *Apology for Christianity* before the Caliph al-Mahdi (tr.
  Mingana, Woodbrooke Studies 2, 1928), transcribed by Roger Pearse (2008), public domain.
- **Internet Medieval Sourcebook** (Fordham, ed. Paul Halsall): Anna Comnena, *The Alexiad* (tr.
  Dawes, 1928). The underlying translation is public domain; the Sourcebook allows
  non-commercial copying with credit, which the catalog's `source` line gives.
- License: public domain (all published before 1931).

### Christianity and Islam, wave 2 — batch B (2026-12-14)

`scripts/import-library-islam-ocr.py`: archive.org scans (`_djvu.txt` OCR text), cleaned by
`clean_ocr` in `scripts/import-scanned-works.py`, footnotes left out. Identifiers:
- Usamah ibn Munqidh, *Memoirs* (tr. Hitti, 1929): `arabsyriangentle00usma`.
- Baha ad-Din, *Life of Saladin* (Palestine Pilgrims' Text Society 13, 1897): `lifesaladin00condgoog`.
- Ibn Battuta, *Travels in Asia and Africa* (tr. Gibb, 1929): `travelsinasiaafr0000ibnb`.
- Ameer Ali, *The Spirit of Islam* (1922): `spiritofislmhist0000alis`; lost chapter openings from
  `dli.ernet.4773`.
- *The Apology of al-Kindy* (tr. Muir, SPCK 1911 reprint of the 1887 2nd ed.): `ldpd_7746463_000`.
- Zwemer, *Raymund Lull* (1902): `raymundlullfirst0000samu`.
- Pfander, *Mizan ul Haqq* (tr. Weakley, 1866): `mizanulhaqqorba00pfangoog`.
- Dozy, *Spanish Islam* (tr. Stokes, 1913): `spanishislamhis00dozy`.
- Krey, *The First Crusade* (1921): `firstcrusade00krey`.
- Joinville, *The Life of St. Louis* (tr. Marzials, Everyman 1908): `memoirsofcrusade00villuoft`.
- License: public domain (all published before 1931).

### Other beliefs, wave 3 — batch A (2026-12-14)

`scripts/import-library-beliefs.py`, from clean electronic texts:
- **CCEL ThML** (`scripts/import-ccel-works.py` converter): ANF II (Clement, *Exhortation*), ANF V
  (Hippolytus, *Refutation*), ANF VI (*Acts of Archelaus*), ANF VII (Lactantius, *Divine
  Institutes*, *Deaths of the Persecutors*), ANF VIII (*Testaments of the Twelve Patriarchs*,
  Sinker), NPNF I.4 (Augustine, *Reply to Faustus*), NPNF II.4 (Athanasius, *Against the
  Heathen*), NPNF II.10 (Symmachus and Ambrose on the Altar of Victory), NPNF II.13 (Ephrem;
  Aphrahat); `josephus/complete` (Whiston), `philo/works` (Yonge, eight treatises),
  `edersheim/lifetimes`, `philip_allan/pilgrim` (*The Way of a Pilgrim*, tr. French 1930).
- **tertullian.org** (Roger Pearse, *Early Church Fathers — Additional Texts*): Eusebius,
  *Preparation for the Gospel* (tr. Gifford 1903; `eusebius_pe_01_book1.htm` … `_15_book15.htm`);
  Julian, *Against the Galileans* (tr. Wright, Loeb 1923; `julian_apostate_galileans_1_text.htm`).
- **sacred-texts.com** (archive mirror, `archive.sacred-texts.com`): Halevi, *Kuzari* (tr.
  Hirschfeld 1905, `jud/khz`); Charles, *Book of Enoch* (1917, `bib/boe`) and *Book of Jubilees*
  (1917, `bib/jub`); Budge, *Kebra Nagast* (1922 translation, from the 1932 edition, `chr/kn`;
  the 1932 introduction is not used); Maimonides, *Guide for the Perplexed* (tr. Friedländer 1904,
  `jud/gfp`); Plotinus, *Enneads* (tr. MacKenna and Page 1917–30, `cla/plotenn`).
- **Project Gutenberg**: Plato, *Apology* (#1656), *Phaedo* (#1658), *Timaeus* (#1572), tr. Jowett.
- **Khomiakov**, *The Church Is One* (tr. in Birkbeck, *Russia and the English Church*, 1895):
  University of Oregon course text, `pages.uoregon.edu/sshoemak/325/texts/Khomiakov/`.
- Non-Christian scripture (the Avesta, the Sacred Books of the East selections, the Mishnah's
  *Sayings of the Fathers*) is **not** in this repo: NOMAD box only (plan §7.2).
- License: public domain (all published before 1931).

### Missions, the Americas, slavery, revival and the critics, wave 4 — batch A (2026-12-14)

`scripts/import-library-missions.py`, from clean electronic texts:
- **Project Gutenberg** (HTML): Equiano, *Interesting Narrative* (#15399); Douglass, *Narrative*
  (#23); Livingstone, *Missionary Travels* (#1039); Bradford, *History of the Plymouth Settlement*,
  modern English by Paget (1909, #69871); Hudson Taylor, *A Retrospect* (#26744); MacNutt,
  *Bartholomew de las Casas* (1909, #23466), with his translation of the *Brevissima relacion* (its
  Appendix I); Erasmus, *The Praise of Folly*, tr. Wilson (1668), ed. Allen (1913, #9371); Dante,
  *Divine Comedy*, tr. Longfellow (#1004); Hume, *Dialogues Concerning Natural Religion* (#4583);
  Paine, *The Age of Reason*, ed. Conway (1896, #3743); Hodge, *What Is Darwinism?* (1874, #19192);
  Gibbon, *Decline and Fall*, Milman's edition (1845) with Guizot's notes, vols. 1–6 (#731–#736),
  chapters 15–16, 47–52, 57–59 and 68 only.
- **Project Gutenberg**, Thwaites, *The Jesuit Relations and Allied Documents* (1896–1901), vols.
  V–VIII (#48562, #51262, #53138, #54797): the English translation only, with Thwaites' notes and
  Carayon's footnotes.
- **Documenting the American South** (University of North Carolina): Richard Allen, *The Life,
  Experience, and Gospel Labours* (1833), `docsouth.unc.edu/neh/allen/allen.html`.
- **CCEL ThML** (`scripts/import-ccel-works.py` converter): `wesley/journal` (Parker's
  abridgment, 1903), `woolman/journal`, `finney/revivals`, `harnack/christianity` (tr. Saunders,
  2nd ed., 1908).
- Left out: editors' introductions, indexes, Livingstone's appendices, Longfellow's notes, the
  appreciations by Whittier (Woolman), Hughes and Birrell (Wesley).
- License: public domain (all published before 1931).

### Wave 4 — batch B (2026-12-14)

`scripts/import-library-missions-b.py`, from **archive.org OCR** (`<identifier>_djvu.txt`; footnotes,
running heads and page numbers removed):
- `replytopaineorap00wats` — Watson, *An Apology for the Bible* (1796), American Tract Society
  reprint as *Reply to Paine* (c. 1880), with its notices of Hume, Starkie and Gilbert West.
- `cu31924070675743` — Schleiermacher, *On Religion*, tr. Oman (Kegan Paul, 1893); Oman's
  introduction, his account of the first edition and the index not used.
- `franciscidevicto0000vito` — Vitoria, *De Indis et De Iure Belli Relectiones*, tr. Bate, ed. Nys
  (Carnegie Institution, 1917): the English translation only.
- `journalofexpedit00crow` — Crowther, *Journal of an Expedition up the Niger and Tshadda Rivers*
  (Church Missionary House, 1855); the word lists and Bleek's note not used.
- `lifelettersofstf01coleuoft`, `thelifeandletter02coleuoft` — Coleridge, *The Life and Letters of
  St. Francis Xavier* (Burns and Oates, 1872; 2nd ed. 1881), vols. I–II.
- `reportofcommissi01worluoft` — World Missionary Conference 1910, vol. I, *Report of Commission I*;
  the appendices (lists of correspondents, survey scheme) and index not used.
- `completeworksofm00menn` — *The Complete Works of Menno Simon* (Elkhart, Indiana: John F. Funk and
  Brother, 1871), both parts; the publishers' preface and the subject indexes not used.
- `fundamentalstest0001unse`, `fundamentalstest0002vari`, `fundamentalstest0003vari`,
  `fundamentalstest0004vari` — *The Fundamentals: A Testimony to the Truth*, ed. R. A. Torrey (Bible
  Institute of Los Angeles, 1917), vols. I–IV; the publisher's book lists not used.
- **CCEL ThML**: `harnack/mission` — Harnack, *The Mission and Expansion of Christianity*, tr.
  Moffatt (1908), vol. I (`scripts/import-library-missions.py`).
- License: public domain (all published before 1931).

### Pass 4 — the answering works (2026-12-14)

`scripts/import-library-answers.py`:
- archive.org OCR `twoapologiesonef00watsiala` — Watson, *An Apology for Christianity, in a Series of
  Letters Addressed to Edward Gibbon* (1776), as reprinted in *Two Apologies* (London, 1816), with the
  preface of 1791; footnotes not used.
- archive.org OCR `b22036660` (Wellcome Collection) — Paley, *Natural Theology*, twelfth edition
  (London: Faulder, 1809), all 27 chapters; footnotes and plates not used. Replaces an earlier file
  under this id that held the wrong book.
- **Project Gutenberg #34022** — Newman, *An Essay in Aid of a Grammar of Assent* (1870; text of the
  1889 edition), with his closing Note.
- **CCEL ThML** `hodge/theology1` — Hodge, *Systematic Theology*, vol. I (Scribner, 1872): the
  Introduction and Part I.
- License: public domain (all published before 1931).

### The Christian response layer — the polemics (2026-12-14)

`scripts/import-library-polemics.py`, all from **archive.org OCR** (`<identifier>_djvu.txt`), cut at
the books' own chapter headings; footnotes, running heads, page numbers and the Hebrew, Arabic and
Sanskrit type (which the OCR reads as Latin letters) removed:
- `thecoraanitscomp00muiruoft` — Muir, *The Corân: Its Composition and Teaching* (SPCK, 1878); each
  passage of Part II headed by its sura and verse.
- `parsireligiona00wils` — Wilson, *The Pársí Religion … Unfolded, Refuted, and Contrasted with
  Christianity* (Bombay, 1843); the appendices not used.
- `rationalrefutati00gorerich` — Goreh, *A Rational Refutation of the Hindu Philosophical Systems*,
  tr. Fitz-Edward Hall (Calcutta, 1862); Hall's notes and the list of Sanskrit works not used.
- `thehigherhinduis00slatuoft` — Slater, *The Higher Hinduism in Relation to Christianity* (Elliot
  Stock, 2nd ed., 1903), with Barrows' introduction.
- `lightofasialight00kell` — Kellogg, *The Light of Asia and the Light of the World* (Macmillan, 1885).
- `theoldpathsorthe00mcauuoft` — McCaul, *The Old Paths* (1880 printing of the 2nd edition, 1846; first
  published 1837).
- `manualofchristia01williala` — Lukyn Williams, *A Manual of Christian Evidences for Jewish People*,
  vol. I (SPCK, 1911).
- `julianemperorcon0000king` — King, *Julian the Emperor* (Bohn, 1888): only Gregory Nazianzen's two
  Invectives are used.
- License: public domain (all published before 1931).

### Other beliefs, wave 3 — the Ethiopian Synaxarium (2026-12-14)

`scripts/import-library-beliefs-b.py` (`build_synaxarium`), from **archive.org OCR**:
- `bookofsaintsofet0001unse`, `bookofsaintsofet0002unse` — Budge, *The Book of the Saints of the
  Ethiopian Church* (Cambridge, 1928), vols. I–II: preface, introduction, Maskaram to Yakatit.
- `bookofsaintsofet00yait` — a microfilm of all four volumes, used for vols. III–IV (Magabit to
  Paguemen); the clean scan of vol. IV (`bookofsaintsofet0004unse`) is lending-only.
- Left out: the plates, the Ethiopic text Budge quotes (the OCR reads it as Latin letters), his
  lists of the patriarchs (columns the OCR scrambled) and the indexes. Each day gets a heading.
- License: public domain (published 1928).

### Other beliefs, wave 3 — batch B, part 2 (2026-12-14)

`scripts/import-library-beliefs-b.py`, all from **archive.org OCR** (`<identifier>_djvu.txt`,
cleaned by `scripts/import-scanned-works.py`; footnotes, page numbers and running heads removed):
- `nestorianmove00saekuoft` — Saeki, *The Nestorian Monument in China* (SPCK, 1916): prefaces,
  introduction, translation, notes, the A-lo-han inscription; the Chinese text and the later
  appendices (Chinese characters the OCR cannot read) are not used.
- `journeyofwilliam00ruys` — Rockhill, *The Journey of William of Rubruck* (Hakluyt Society,
  1900), with Carpini's journey and Benedict the Pole; Rockhill's footnotes left out.
- `thehistoryofvartan` — Elishe, *The History of Vartan*, tr. Neumann (1830); endnotes left out.
- `earlyspreadofchr00ming`, `earlyspreadofchr00ming_0` — Mingana, *The Early Spread of
  Christianity in Central Asia and the Far East* (1925) and *… in India* (1926); the Syriac texts
  are not used.
- `nestorianmission0000revj` — Stewart, *Nestorian Missionary Enterprise* (1928). (The DLI scan
  `in.ernet.dli.2015.206488` sets its footnotes inside the text and was not used.)
- `thereligionsofch00legguoft` — Legge, *The Religions of China* (1880); his notes left out.
- `in.ernet.dli.2015.167824` — World Missionary Conference 1910, *Report of Commission IV*.
- `doncarlosthemeha0000fred` — *Harvard Studies and Notes in Philology and Literature* XII (1930),
  pp. 77–320: Cross's *Russian Primary Chronicle* with its appendices; notes and map left out.
- License: public domain (all published before 1931).

### Other beliefs, wave 3 — batch B, part 1 (2026-12-14)

`scripts/import-library-beliefs-b.py`:
- **Project Gutenberg**: Marco Polo, tr. Yule, 3rd ed. rev. Cordier (1903), vols. I–II (#10636,
  #12410), with Yule's and Cordier's chapter notes; the introductory notices, memoir, appendices
  and Cordier's 1920 *Notes and Addenda* (bundled in #12410) are not used.
- **Wikisource**: Budge, *The Paradise or Garden of the Holy Fathers* (1907), both volumes
  (`The Paradise/Volume 1`, `/Volume 2`); vol. I p. 282, not yet transcribed there, from the
  archive.org OCR (`theparadiseorgar01unkwuoft`). M. R. James, *The Apocryphal New Testament*
  (1924), the transcribed parts (`The Apocryphal New Testament (1924)/…`).
- **archive.org OCR** (`<identifier>_djvu.txt`, cleaned by `scripts/import-scanned-works.py`):
  `JAMESApocryphalNewTestament1924` (the Bartholomew and Assumption texts and the Acts of John,
  Peter, Andrew, Thomas and Philip, which Wikisource has not transcribed);
  `IsaacOfNinevehMysticTreatises` (Wensinck 1923; treatise titles from the Wikisource contents
  page). OCR footnotes are left out.
- License: public domain (all published before 1931).

### Liturgical & Church-Order Documents (2026-06-03)

New liturgical documents added from Wikisource:
- **Book of Common Prayer (1662)** — Wikisource: *Book of Common Prayer (1892)*, 4 sections
  (Morning Prayer, Evening Prayer, Holy Communion, The Litany); the 1892 Wikisource transcription
  preserves the 1662 text from the original manuscript attached to the Act of Uniformity
- **Apostolic Constitutions (c.380)** — Wikisource: *Ante-Nicene Fathers/Volume VII/Constitutions
  of the Holy Apostles*, 36 section sub-pages grouped into 6 library sections (Books I–VIII);
  Philip Schaff et al. translation; text is from ANF Vol. VII
- **Fetch script:** `scripts/fetch-library-docs.py` (Wikisource subpages/grouped_pages modes)
- **License:** Both public domain

---

## Apocryphal Bible Versions

### Douay-Rheims 1899 (DR)
- **Source:** eBible.org — `engDRA_usfm.zip` (ID: engDRA)
- **Coverage:** 73 books (66 canonical + 7 deuterocanonical: Tobit, Judith, 1–2 Maccabees, Wisdom, Sirach, Baruch)
- **Data path:** `data/bible-apocrypha/DR/`
- **Fetch script:** `scripts/fetch-apocrypha.py DR`
- **License:** Public domain (1899 American revision of the 1610 Rheims–Douai Bible)

### World English Bible Catholic Edition (WEB-CE)
- **Source:** eBible.org — `eng-web-c_usfm.zip` (ID: eng-web-c)
- **Coverage:** 74 books (66 canonical + 8 deuterocanonical: Tobit, Judith, 1–2 Maccabees, Wisdom, Sirach, Baruch, Additions to Esther; Greek Esther ESG and Greek Daniel DAG variants)
- **Data path:** `data/bible-apocrypha/WEB-CE/`
- **Fetch script:** `scripts/fetch-apocrypha.py WEB-CE`
- **License:** Public domain (CC0)

### KJV with Apocrypha 1611 (KJV-APO)
- **Source:** eBible.org — `eng-kjv_usfm.zip` (ID: eng-kjv)
- **Coverage:** 80 books (66 canonical + 14 Protestant Apocrypha: Tobit, Judith, 1–2 Maccabees, Wisdom, Sirach, Baruch, Additions to Esther, Prayer of Azariah, Susanna, Bel & Dragon, 1–2 Esdras, Prayer of Manasseh)
- **Data path:** `data/bible-apocrypha/KJV-APO/`
- **Fetch script:** `scripts/fetch-apocrypha.py KJV-APO`
- **License:** Public domain (1769 standardized text)

### Brenton's LXX English 1851 (BRENTON)
- **Source:** eBible.org — `eng-Brenton_usfm.zip` (ID: eng-Brenton); Psalm 151 extracted from Psalms USFM chapter 151
- **Coverage:** 51 books (OT-only translation — no NT; includes 15 deuterocanonical books including 3–4 Maccabees and Psalm 151)
- **Data path:** `data/bible-apocrypha/BRENTON/`
- **Fetch script:** `scripts/fetch-apocrypha.py BRENTON`
- **License:** Public domain (1851 translation by Sir Lancelot C.L. Brenton)

---

## Timeline & Maps

### Bible Timeline Events
- **Source:** Public domain / manually curated
- **Data path:** `data/timeline/events.json`
- **License:** n/a (project-created)

### Biblical Geography
- **Source:** OpenBible.info geography data
- **Data path:** embedded in `assets/js/maps.js`
- **License:** Public domain

### Map background
- **Source:** Coast, lakes and rivers from Natural Earth (naturalearthdata.com); height of the land from NOAA
  (ETOPO1) and the US Geological Survey (GMTED2010, SRTM), read from the Terrain Tiles open data set
- **Build script:** `scripts/build-map-base.py` (stops if a height tile comes from any other source)
- **Data path:** `data/maps/base/`
- **License:** Public domain

## Red letters

- **Source:** The words-of-Jesus markup in the World English Bible and King James Version files at eBible.org,
  matched to the wording of the other versions; God's words are the project's own list
- **Build script:** `scripts/build-red-letter.py`. Run it again whenever a version's text changes
- **Data path:** `data/red-letter/` by phrase; `data/red-letter.json` by verse, for versions without a file there
- **License:** Public domain

## Word families

- **Source:** The derivations in Strong's dictionary (`data/strongs/`)
- **Build script:** `scripts/build-cognate-families.py`
- **Data path:** `data/grammar/cognate-families-*.json`, `data/grammar/cognate-index-*.json`
- **License:** Public domain

---

## Word Cloud

### Frequency Data
- **Source:** Generated from interlinear data in this repo
- **Build script:** `scripts/generate-wordcloud.py`
- **Data path:** `data/wordcloud/frequencies.json`
- **License:** n/a (derived work)
- **Regenerate:** `python3 scripts/generate-wordcloud.py` from repo root

---

## Re-sync Procedure

When an upstream repo publishes corrections or new data:

1. Note the new commit hash you intend to pull
2. Clone or fetch the upstream repo at that commit
3. Run the corresponding fetch/build script from the repo root
4. Verify output with `python3 scripts/validate-data.py` (M3)
5. Commit the updated data files
6. Update the **Commit/version** field in this file
