# Library: quality audit and expansion plan — 2026-12-12

> Two asks from the owner: (1) evaluate the library's works for **quality, readability and
> accessibility**; (2) find the **gaps** for a comprehensive view of church history, world
> history as it meets the church, other beliefs, and Christianity and Islam, and say how to
> fill them.
>
> Tool: [`scripts/audit-library.py`](../../scripts/audit-library.py) measures every file in
> `data/library/` (indexed or not). The figures below are its output plus targeted reading of
> the files it flagged. Full-length figures for works ("about 430,000 words") are estimates from
> the standard public-domain editions, to be confirmed when the full text is fetched.
>
> **Nothing in `data/` has been changed.** Every fix and addition below waits for the owner.

---

## 1. The headline

| | works | words |
|---|---:|---:|
| Listed in `index.json` (what the library shows) | 143 | 7.7 million |
| On disk, **dropped** from the index on 2026-06-14 (commit 9a58cce) | 41 | 1.5 million |
| On disk, **never** indexed (31 unreachable; 3 served through another entry's `html_url`) | 34 | 3.7 million |
| **All files** | **218** | **12.9 million** |

Five findings matter most:

1. **The confessions are abridged without notice.** Westminster, the 1689 London Baptist,
   Belgic, Thirty-Nine Articles, Augsburg, Canons of Dort, Smalcald and Savoy carry every
   article *heading* but skip paragraphs inside the articles (e.g. Westminster III jumps
   I → III → V; Article XVII stops after one paragraph; London Baptist 1.1 runs straight into
   1.4). They have been this way since they were committed (5-28-sync). For a confessional
   library this is the most serious defect.
2. **Many headline works are short excerpts under the full title.** *The City of God* is 2,214
   words of about 430,000; Eusebius' *Church History* 8,386 of about 150,000 (§2.2).
3. **One file is the wrong book.** `html/butler-analogy.html` holds W. D. Howells' 1897 farce
   *The Garroters*, not Butler's *Analogy of Religion*.
4. **72 works (about 5 million words) are on the site but unreachable**, because `index.json`
   is the only catalog the library pages read.
5. **Nothing tells a reader what they are reading.** The index has no translator, edition,
   source or "complete/abridged" field, and six site-written essays without sources sit
   beside the primary texts under titles like "A.W. Tozer — Overview".

The good news: the format is sound (all 170 HTML files pass `validate-library-format.py`), the
encoding is clean in 213 of 218 files, the reader is well built (§2.5), and most damage is
mechanical and fixable by script.

---

## 2. Quality

### 2.1 Reachability

- **Dropped 2026-06-14 (41):** Councils of Constantinople II and III, Nicaea II, Lateran IV,
  Trent and Vatican I; the Confession of Dositheus (the only Orthodox confession); Apostolic
  Constitutions, Aristides, Theophilus *To Autolycus*, Minucius Felix; Zwingli, Tyndale,
  Bullinger, Cranmer; the 1662 Book of Common Prayer and Ordinal, the Westminster Directory and
  Form of Government; Butler, Paley, Orr, Chesterton's *Heretics*; Carey, Brainerd; 15 papal and
  Vatican II documents from *Aeterni Patris* (1879) to *Spe Salvi* (2007). The commit gives no
  reason. If it was copyright: the four pre-1931 encyclicals (*Aeterni Patris*, *Rerum
  Novarum*, *Providentissimus Deus*, *Pascendi*) are public domain in the US if their English
  translations are also pre-1931. The 11 post-1930 Vatican texts are © Libreria Editrice
  Vaticana, so whether to show them publicly is the owner's call.
- **Never indexed (34):** most are the patristic commentary corpora that feed Commentary A
  (Chrysostom's homilies on Matthew, John, Romans, Corinthians and the shorter epistles;
  Augustine on the Psalms, John and 1 John; Origen on Matthew and John; Gregory's *Morals on
  Job*; Bede and Victorinus on Revelation; Cyril on Luke; Theodoret; Basil's *Hexaemeron*).
  They are complete, readable books (Chrysostom reads at grade 5–8) and belong on the shelf too.
  Also never indexed: Pascal's *Pensées*, Luther's *Large Catechism*, the *Apology of the
  Augsburg Confession*, the Scots, Gallican and New Hampshire confessions, the Abstract of
  Principles, and the Methodist Articles of Religion.

### 2.2 Completeness: excerpts presented as whole works

| Work | Words on site | Full work, about | |
|---|---:|---:|---|
| Augustine, *The City of God* | 2,214 | 430,000 | five "Books I–V…" sections, each a fragment |
| Augustine, *On the Trinity* | 1,963 | 150,000 | |
| Augustine, *On Christian Doctrine* | 1,299 | 60,000 | |
| Eusebius, *Church History* | 8,386 | 150,000 | the only narrative history on the site |
| John of Damascus, *Exact Exposition* | 2,645 | 100,000 | |
| Athanasius, *On the Incarnation* | 2,801 | 30,000 | |
| Luther, *Bondage of the Will* | 14,113 | 130,000 | |
| Catherine of Siena, *Dialogue* | 23,181 | 150,000 | |
| Pseudo-Dionysius, *Works* | 5,417 | 60,000 | |
| John of the Cross, *Dark Night* | 2,173 | 60,000 | |
| Teresa, *Interior Castle* | 2,406 | 70,000 | |
| Owen, *Mortification of Sin* | 2,071 | 35,000 | |
| Kuyper, *Lectures on Calvinism* | 1,878 | 70,000 | a longer 3,151-word copy sits unused in `docs/` |
| Bonaventure, *Soul's Journey* | 2,294 | 15,000 | a longer 5,511-word copy sits unused in `html/` |
| Maximus, *Four Centuries on Love* | 2,013 | 20,000 | |
| Watson, *Body of Divinity* (vol. 1) | 36,208 | 250,000 (both vols) | |
| Bunyan, *Pilgrim's Progress* | 37,065 | 110,000 (both parts) | Part II begins at "Stage 9" |
| Council of Chalcedon | 896 | 4,000 | definition plus canons |
| Westminster Confession | 4,857 | 12,000 | **abridged within articles** |
| 1689 London Baptist Confession | 3,472 | 20,000 | **abridged within articles** |
| Belgic Confession | 3,383 | 10,000 | **abridged within articles** |
| Canons of Dort | 2,590 | 13,000 | rejections of errors missing |
| Thirty-Nine Articles | 2,942 | 6,500 | |

Also short selections, acceptable if labelled: Francis of Assisi (1,955), Palamas (2,208),
Symeon (2,523), Eckhart (7,917), Gregory's *Five Theological Orations* (2,112, though the
complete *Orations* at 197,611 words is also listed).

**Complete and good:** the four parts of the *Summa* (2.16 million words), Calvin's *Institutes*
vols. I–II, *Confessions*, Irenaeus, Origen's *Against Celsus* and *First Principles*,
Chrysostom on Acts, Cassian's *Conferences*, Leo's sermons, Gregory's *Pastoral Rule*, the
Apostolic Fathers, Justin, Tertullian, *Imitation*, Julian of Norwich, Law, Ryle, Edwards,
Newman, Machen, Chesterton, Westminster Shorter and Heidelberg catechisms, among others.

### 2.3 Text damage

| Problem | Where | Count |
|---|---|---:|
| **Wrong book in the file** | `butler-analogy` (*The Garroters*, 1897) | whole file |
| Curly quotes and dashes decoded wrongly ("Adamâthat âthe heart") | Calvin *Institutes* vol. I / vol. II | 4,718 / 4,799 |
| | Brainerd's journal | 2,662 |
| | Chesterton, *Everlasting Man* · Newman | 295 · 24 |
| Mac-Roman decoding ("le moyen ‰ge Žnorme") | Catherine's *Dialogue* intro, Luther on Galatians | a few |
| Words split at old line ends ("ignor- ant") | Zwingli | 1,812 |
| Footnote markers `[1]` with no notes | Calvin vol. II (999), Pascal (760), Spe Salvi (86), Deus Caritas Est (74), Divino Afflante (48), Ryle (48), Newman (42), Rerum Novarum (41), Zwingli (101) | 9 works |
| Publisher's front matter left in | Pascal (1958 Dutton paperback page and ISBN), New Hampshire (ISBN) | 2 |
| Raw 1528–1577 spelling ("euery", "reuealed", "ALl") | Bullinger, Cranmer, Tyndale, 1662 BCP | 4 works |

No long-s, no U+FFFD replacement characters, and almost no OCR misreadings ("tbe", "tlie") in
any file.

### 2.4 Catalog accuracy

- **Section counts wrong in 31 entries** (e.g. Heidelberg says 52 and has 129; Benedict says 3
  and has 49; Augsburg says 28 and has 6). The library browser shows these numbers.
- **Duplicates:** 23 works exist in both `docs/` and `html/`, and in two of them (Kuyper,
  Bonaventure) the reader serves the shorter copy. Overlapping entries: four Calvin
  *Institutes* entries (summary, Book I extract, vol. I, vol. II), two Watson, two Gregory
  Nazianzus, an Aquinas overview beside the four parts.
- **Tradition tags:** Boethius (524) and Benedict (530) are tagged `roman-catholic` while
  Gregory the Great (591) is `patristic`; Chesterton's *Orthodoxy* (1908, written as an
  Anglican) is `roman-catholic`; *Heretics* uses a non-standard `catholic`; Foxe is `reformed`
  (he was an English, Anglican, Protestant).
- **Site-written summaries:** Tozer, Lewis, Bonhoeffer, Warfield, the Calvin and Aquinas
  overviews are unsigned essays with no cited sources and no AI-assisted flag (Commentary A has
  one). The seven Father anthologies (Augustine, Athanasius, Chrysostom, Gregory Nazianzen,
  Irenaeus, Justin, Tertullian; 9–12 quotations each) are fine: each quotation is cited to
  NPNF/ANF. An eighth, Ignatius, is on disk but not indexed.
- **Lost tooling:** `SOURCES.md` names `fetch-library-docs.py`, `fetch-reform-works.py` and
  `build-library-data.py`; none exist in `scripts/` any more. Additions need a new importer.

### 2.5 Readability

Measured over the 191 works of 1,500 words or more.

| Flesch-Kincaid grade | works | | Archaic language (thee, hath, -eth per 1,000 words) | works |
|---|---:|---|---|---:|
| 10 or below | 131 | | under 2: modern | 62 |
| 11–14 | 53 | | 2–10: light | 60 |
| 15–19 | 7 | | 10–25: like the KJV | 44 |
| | | | 25 or more: heavy | 25 |

Median: grade 8.6, 20 words a sentence. The grade understates old prose, so read the two
columns together. Hardest: the Vatican II-era documents (grade 14–19, 30–42-word sentences),
Origen, *City of God*, Vincent of Lérins. Most archaic: Anselm's *Proslogion*, the *Didache*,
*Imitation*, *Cloud of Unknowing*, the BCP, Augustine on the Psalms. Easiest: the catechisms,
*Pilgrim's Progress*, Chrysostom's homilies.

### 2.6 Accessibility of the reader

**Good:** one section at a time, sub-pages of 50 paragraphs inside long sections, find-in-text,
remembered position, arrow-key navigation, Scripture references tagged at run time
(`autoTagRefs`), term tooltips, completion tracking. It works offline on the NOMAD box.

**Missing:**
- No text-size or line-spacing control in the library reader (the Bible reader has
  `bsw_fontsize`).
- One ARIA attribute in the whole reader; tabs and prev/next buttons have no labels.
- No translator, edition or source shown anywhere.
- 32 works have a single section over 15,000 words (*Religious Affections* is one 140,000-word
  section; *Holy War* 100,000), so the table of contents cannot reach their chapters.
  The validator's "~100,000 characters" maximum is not enforced.
- Greek and Latin spans carry no `lang` attribute for screen readers.

---

## 3. Fixes, in order (no new texts needed)

1. **Replace `butler-analogy.html`** with Butler's *Analogy* (1736; Gutenberg/CCEL).
2. **Replace the abridged confessions with complete texts.** Schaff, *The Creeds of
   Christendom* vol. III (1877, CCEL) has complete English texts of most of them in one place;
   the 1689 and Savoy from their standard printed editions.
3. **Add catalog fields** and show them in the reader header: `translator`, `edition`,
   `source`, `license`, `extent` (`complete` · `abridged` · `selections` · `summary`), and
   `perspective` (one line, for polemical works; see §5). Label the six unsigned essays
   "Study summary (written for this site)" with the AI-assisted flag Commentary A uses.
4. **Re-index:** the 34 never-indexed works and the 26 dropped works that are not papal
   documents (after replacing Butler) at once; the four pre-1931 encyclicals once their
   translations are dated. The 11 post-1930 Vatican documents are the owner's decision.
5. **Mechanical cleanup by script** (re-decode the Calvin, Brainerd, Chesterton and Newman
   quotes; join Zwingli's split words; strip orphan `[n]` markers or restore the notes; cut
   publisher front matter; fix section counts and tradition tags; drop the shorter duplicates).
6. **Replace the excerpts in §2.2 with full texts** (all in NPNF/ANF/CCEL or Gutenberg), keeping
   the curated excerpts as "Selections" where they are useful.
7. **Split the 32 giant sections** at their chapters.
8. **Reader:** a text-size and line-spacing control shared with the Bible reader; ARIA labels;
   `lang` on Greek/Latin; the new metadata in the header; a reading-level badge from the audit.
   Add a modern-spelling edition of the four 16th-century texts, made by script, and keep the
   original beside it.
9. **A "Start here" path** for new readers: Hurlbut (§4, wave 1), the Apostolic Fathers,
   *Confessions*, *Pilgrim's Progress*, the Heidelberg and Shorter catechisms, Brother Lawrence,
   *Orthodoxy*.

Gate for every change: `audit-library.py` before and after (length against the expected full
length, the title found in the text, zero damage counts), plus `validate-library-format.py`.

---

## 4. Gaps

### 4.1 Coverage map

| Theme | On the shelf now | Hidden on disk | Gap |
|---|---|---|---|
| Narrative church history | Eusebius (excerpt), Foxe | | Nothing after 324 tells the story |
| Early church to 451 | Strong (55 patristic works) | Apostolic Constitutions, Aristides, Theophilus, Minucius | Later historians (Socrates, Sozomen, Theodoret, Evagrius), Clement of Alexandria, Hippolytus, Lactantius, Jerome, Ephrem, Aphrahat |
| The seven ecumenical councils | 4, mostly abridged | Const. II, III, Nicaea II | Complete canons and acts |
| Early medieval West, 500–1050 | Benedict, Gregory, Boethius | Bede on Revelation | Bede's *History*, Gregory of Tours, Patrick, the papacy and the empire |
| Byzantium and Orthodoxy | 4 excerpts | Dositheus | Byzantine history, 1054, the Russian church, Orthodox catechism and confession |
| Oriental Orthodox and Church of the East | none | | Everything: Copts, Ethiopians, Armenians, Syriac Christians, the church in Persia, India and China |
| High and late medieval West | Anselm to Aquinas, the mystics | Lateran IV | Investiture, crusades, Unam Sanctam, Wycliffe, Hus, councils of Constance and Basel, Dante |
| **Christianity and Islam** | none | | Everything |
| Judaism and Christianity | Justin's *Trypho*, Barnabas | | Josephus, Philo, the rabbinic voice, medieval Jewish thought, the Second Temple writings |
| Paganism, philosophy, heresy | Origen vs Celsus, Irenaeus, Tertullian | | Clement's *Exhortation*, Lactantius, Eusebius' *Preparation*, Hippolytus, Manichaeism, Julian, Plotinus, the NT apocrypha |
| Reformation | Luther, Calvin, abridged confessions, Schleitheim | Zwingli, Tyndale, Cranmer, Bullinger, Large Catechism, Apology, BCP | Formula of Concord, Erasmus, Menno Simons, source collections |
| Catholic Reformation and later | Ignatius, Teresa, John of the Cross (excerpts), de Sales, catechisms, Newman | Trent, Vatican I, encyclicals | (post-1930 copyright limits) |
| Missions and the global church | | Carey, Brainerd | Xavier, the Jesuits in America and Asia, Las Casas, Livingstone, Hudson Taylor, Crowther, Edinburgh 1910 |
| America, slavery, revival | Edwards, Whitefield, Wesley | | Bradford, Woolman, Equiano, Richard Allen, Douglass, Finney, Azusa Street |
| Enlightenment, science, modernism | Machen, Chesterton | Butler (wrong file), Paley, Orr, Pascal | Hume and Paine with their answers, Schleiermacher, Harnack, *The Fundamentals*, Hodge on Darwin |
| Religions of Asia | none | | Their own texts and the missionary encounter |
| Reference works | (site dictionaries: ISBE, Easton, Smith) | | Catholic and Jewish encyclopedias, Schaff-Herzog, Dictionary of Christian Biography, a dictionary of Islam |

### 4.2 Copyright rule for additions

In the US, works **published in 1930 or earlier** are public domain as of 2026 (1931 works join
on 1 January 2027). `SOURCES.md` still says "pre-1928"; update it. A translation has its own
date: an ancient text in a 1950 translation is not free. Every row below is a pre-1931 edition
unless marked **(check)**.

---

## 5. What to add

Each wave stands on its own. Hosts named are where these editions are commonly found
(CCEL, Project Gutenberg, Wikisource, archive.org, tertullian.org, sacred-texts); confirm each
address and edition at fetch.

**Balance rule for other faiths:** where the library holds a Christian polemic against another
faith, it also holds that faith's own primary voice, and the polemic carries a `perspective`
line (who wrote it, for what purpose, what later scholarship corrects).

### Wave 1 — the spine of church history

| Work | Edition | Why |
|---|---|---|
| Hurlbut, *The Story of the Christian Church* | 1918 | A readable one-volume overview from Pentecost to 1900: the "start here" history |
| Schaff, *History of the Christian Church*, 8 vols | 1858–1910, CCEL | The standard multi-volume history, apostles to the Swiss Reformation |
| Schaff, *The Creeds of Christendom*, 3 vols | 1877, CCEL | Complete texts for §3.2, plus the Orthodox confessions (Dositheus, Mogila, Philaret's catechism), Formula of Concord, Irish Articles |
| Eusebius, *Church History* (complete) and *Life of Constantine* | NPNF II.1 | Replaces the excerpt |
| Socrates, Sozomen, Theodoret: church histories | NPNF II.2–3 | The church 305–440 |
| Evagrius, *Ecclesiastical History* | Bohn 1854 | The church 431–594, Chalcedon's aftermath |
| *The Seven Ecumenical Councils* | NPNF II.14 | All seven councils' creeds, canons and key acts, complete |
| Ayer, *A Source Book for Ancient Church History* | 1913 | Documents to about 800 |
| Henderson, *Select Historical Documents of the Middle Ages* | 1892 | *Dictatus Papae*, Concordat of Worms, Unam Sanctam, Clermont |
| Thatcher & McNeal, *A Source Book for Mediaeval History* | 1905 | Church and state, crusades, universities |
| Kidd, *Documents Illustrative of the Continental Reformation* | 1911 | The Reformation in its own documents |
| Bede, *Ecclesiastical History of the English People* | Sellar 1907 | |
| Gregory of Tours, *History of the Franks* | Dalton 1927 (full) or Brehaut 1916 (selections) | |
| Fortescue, *The Orthodox Eastern Church* and *The Lesser Eastern Churches* | 1907, 1913 | Copts, Ethiopians, Armenians, Jacobites, the Church of the East (Catholic author; scholarly) |
| Wigram, *Introduction to the History of the Assyrian Church* | 1910 | The church in Persia, 100–640 |
| Hus, *The Church* | Schaff 1915 | The pre-Reformation critique |
| Bryce, *The Holy Roman Empire* | 1904 | Church and empire in the West |
| *Cambridge Medieval History* vol. II | 1913 | Includes the rise of Islam and the Carolingian church, by period specialists |

### Wave 2 — Christianity and Islam

| Voice | Work | Edition | Note |
|---|---|---|---|
| Muslim | *The Meaning of the Glorious Koran*, Pickthall | 1930 | By a Muslim, in plain English; public domain in the US since 1 Jan 2026 |
| Muslim | al-Ghazali, *Confessions* (*Deliverance from Error*) and *Alchemy of Happiness* | Field 1909, 1910 | The classical Sunni theologian and mystic |
| Muslim | Usama ibn Munqidh, *Memoirs* | Hitti 1929 | A Syrian nobleman's view of the crusaders |
| Muslim | Baha ad-Din, *Life of Saladin* | Palestine Pilgrims' Text Society 1897 | |
| Muslim | Ibn Battuta, *Travels in Asia and Africa* | Gibb 1929 | Christians under and beside Islam, 1325–54 |
| Muslim | Ameer Ali, *The Spirit of Islam* | 1922 | A modern Muslim answer to Western critics |
| Christian | Timothy I, *Apology before the Caliph al-Mahdi* | Mingana 1928 | A patriarch's debate with a caliph, c. 781 |
| Christian | *The Apology of al-Kindi* | Muir 1882 | A 9th-century Christian-Muslim exchange |
| Christian | Aquinas, *Summa contra Gentiles* | English Dominicans 1923–29 (Rickaby's 1905 abridgment on CCEL) | Written for mission among Muslims and Jews |
| Christian | Zwemer, *Raymund Lull: First Missionary to the Moslems* | 1902 | |
| Christian (polemic) | Pfander, *The Mizan ul Haqq* | Tisdall 1910 | 19th-century polemic; needs `perspective`; Rahmatullah's Muslim reply has no free English edition |
| History | T. W. Arnold, *The Preaching of Islam* | 1913 | How Islam spread, including among Christians; still cited |
| History | D. B. Macdonald, *Development of Muslim Theology* | 1903 | |
| History | Dozy, *Spanish Islam* | Stokes 1913 | Al-Andalus, Christians under Muslim rule, the Córdoba martyrs |
| History | Krey, *The First Crusade: Accounts of Eyewitnesses* | 1921 | Urban II's speech in its versions, Fulcher, the *Gesta* |
| History | Anna Comnena, *The Alexiad* | Dawes 1928 | Byzantium between crusaders and Turks |
| History | Villehardouin and Joinville, *Memoirs of the Crusades* | Marzials 1908 | The sack of Constantinople (1204), Louis IX |
| History | Pears, *The Destruction of the Greek Empire* | 1903 | The fall of Constantinople, 1453 |
| Reference | Hughes, *A Dictionary of Islam* | 1885 | Comprehensive; written by a missionary, needs `perspective` |

Cannot be filled from free texts: John of Damascus' chapter on "the heresy of the Ishmaelites"
(no pre-1931 English translation found), Nicholas of Cusa's *De pace fidei*, and modern Muslim
replies to Christian polemic. Luther's *On War Against the Turk* (Philadelphia Edition vol. 5)
may become free on 1 January 2027 **(check the date)**.

### Wave 3 — other beliefs

| Area | Works (edition) |
|---|---|
| Judaism | Josephus, *Antiquities* and *Jewish War* (Whiston); Philo, selections (Yonge 1854); *Sayings of the Jewish Fathers* (Taylor 1897); Edersheim, *Life and Times of Jesus the Messiah* (1883); Judah Halevi, *Kuzari* (Hirschfeld 1905): a philosopher, a Christian, a Muslim and a rabbi before the Khazar king; Maimonides, *Guide for the Perplexed* (Friedländer 1904) |
| Second Temple | Charles, *Apocrypha and Pseudepigrapha of the OT* (1913): 1 Enoch, Jubilees, Testaments of the Twelve Patriarchs, Psalms of Solomon. Feeds the site's existing `second-temple/` context |
| Greek and Roman religion and philosophy | Clement of Alexandria, *Exhortation to the Greeks* (ANF II); Lactantius, *Divine Institutes* and *Deaths of the Persecutors* (ANF VII); Eusebius, *Preparation for the Gospel* (Gifford 1903); Athanasius, *Against the Heathen* (NPNF II.4); Julian, *Against the Galileans* (Wright 1923); Ambrose and Symmachus on the Altar of Victory (NPNF II.10); Plotinus (MacKenna 1917–30); Plato's *Apology*, *Phaedo*, *Timaeus* (Jowett); Pliny's letter to Trajan and Tacitus, *Annals* 15.44 as a short "pagan witnesses" anthology |
| Gnosticism, Manichaeism, apocrypha | Hippolytus, *Refutation of All Heresies* (ANF V); Augustine, *Against Faustus* (NPNF I.4); *Acts of Archelaus* (ANF VI); M. R. James, *The Apocryphal New Testament* (1924) |
| Persia and Zoroastrianism | Elishe, *History of Vartan* (Neumann 1830): Armenian Christians against Persia, 451; *Zend-Avesta* selections (Sacred Books of the East) |
| Church of the East in Asia | *The Nestorian Monument in China* (Saeki 1916); Mingana, *Early Spread of Christianity in Central Asia and the Far East* (1925) and *in India* (1926); Stewart, *Nestorian Missionary Enterprise* (1928); Isaac of Nineveh, *Mystic Treatises* (Wensinck 1923); William of Rubruck's journey (Rockhill 1900): the 1254 debate among Christians, Muslims and Buddhists at the Mongol court; Marco Polo (Yule-Cordier 1903) |
| Religions of Asia | Sacred Books of the East selections (the *Dhammapada*, the *Bhagavad Gita*, the *Analects*, the *Tao Te Ching*); Legge, *The Religions of China* (1880); World Missionary Conference 1910, vol. IV, *The Missionary Message in Relation to Non-Christian Religions* |
| Russia and Orthodoxy | *Russian Primary Chronicle* (Cross 1930): Vladimir weighs Islam, Judaism, Rome and Byzantium; *The Way of a Pilgrim* (French 1930); Khomiakov, *The Church Is One* (Birkbeck 1895); Budge, *The Paradise of the Holy Fathers* (1907); Ephrem and Aphrahat (NPNF II.13) |
| Ethiopia and Egypt | *Kebra Nagast* (Budge 1922; legendary, needs `perspective`); Budge, *Book of the Saints of the Ethiopian Church* (1928) |

### Wave 4 — missions, the Americas, slavery and revival

**Started 2026-12-14.** **Pass 4 (David, 2026-12-14): the Christian response to wave 4's critics.**
Hume's *Dialogues*, Paine's *Age of Reason*, Gibbon's chapters, Schleiermacher's *On Religion* and
Harnack's *What Is Christianity?* enter now as whole works with a `perspective` line naming their
answer, but their response files (§7.1 panel and passage notes) wait for pass 4: answering them well
takes much more than the earlier works did (answering books to find or add, such as Watson's
*Apology*, Paley, Leland, Campbell on miracles, Orr, and passage-by-passage reading of long
arguments). Until then §6's rule that such a work enters with its response file is waived for these
five. Batch A is the works with clean electronic texts (Gutenberg, CCEL, Documenting the American
South); batch B the archive.org scans.

Francis Xavier's letters (Coleridge 1872); *The Jesuit Relations* (Thwaites 1896–1901,
selections); Las Casas, *Tears of the Indians* (1656) and MacNutt's *Las Casas* (1909); Vitoria,
*On the Indians* (Bate 1917); Bradford, *Of Plymouth Plantation*; Woolman's *Journal*; Equiano's
*Narrative*; Richard Allen's *Life* (1833); Douglass' *Narrative* (with its appendix on
slaveholding religion); Wesley's *Journal*; Finney, *Lectures on Revivals*; Livingstone,
*Missionary Travels*; Hudson Taylor, *China's Spiritual Need and Claims*; Crowther's Niger
journal (1855); World Missionary Conference 1910, vol. I; Bartleman, *How Pentecost Came to Los
Angeles* (1925); Menno Simons, *Complete Works* (1871); Erasmus, *Praise of Folly* and *Manual of
the Christian Knight*; Dante, *Divine Comedy* (Longfellow).

Enlightenment and modern thought, each with its answer: Hume's *Dialogues* and Paine's *Age of
Reason* beside Watson's *Apology for the Bible* (1796) and Butler; Schleiermacher, *On Religion*
(Oman 1893) and Harnack, *What Is Christianity?* (1901) beside Machen; Hodge, *What Is
Darwinism?* (1874); *The Fundamentals* (1910–15); Harnack, *Mission and Expansion of
Christianity* (Moffatt 1908); Gibbon, *Decline and Fall* (Bury 1896–1900), chapters 15–16,
47–52, 57–59, 68, with a `perspective` line.

### Wave 5 — reference works

*Catholic Encyclopedia* (1907–14), *Jewish Encyclopedia* (1901–06), *New Schaff-Herzog
Encyclopedia of Religious Knowledge* (1908–14, CCEL), Wace, *Dictionary of Christian Biography*
(1911, CCEL), Hastings, *Encyclopaedia of Religion and Ethics* (1908–26). These are tens of
thousands of articles each. They suit the site's existing dictionary layer, or a library pack on
the NOMAD box (`packs/make_pack.py` in nomad-pantry), better than the reader.

**Wave 5 begun (2026-12-14).** Decisions, by the project's purpose:
- *Where.* The old `/dictionary/` page now only redirects to Biblepedia, so Biblepedia is the
  dictionary layer. Encyclopedias live there (`assets/js/encyclopedia.js`): `?enc=CODE` browses a
  work (letter strip, title filter), `&e=ID` opens an article, Biblepedia's search lists title
  matches from every encyclopedia, and each Biblepedia article has a "Look up in the reference
  encyclopedias" button. Nothing loads until asked, so the page costs nothing for other readers.
- *Format.* The five works run to some 50–60 million words; the tracked tree is already about
  1.3 GB. Each work is a term index plus gzip shards of about 60 articles
  (`data/encyclopedia/CODE/s/N.json.gz`), about a third of the plain size and a few hundred files
  instead of tens of thousands. `scripts/import-encyclopedias.py check` (run by `validate-data.py`)
  proves the registry, indexes, shards and cross-references agree. A rebuilt work needs
  `encyclopedia` bumped in `sw.js`'s `DATA_VERSIONS`.
- *Order,* cleanest source first, each committed and pushed on its own:
  1. Wace, *Dictionary of Christian Biography* (CCEL) — **done**, 928 articles.
  2. *Catholic Encyclopedia* — **done**, 11,599 articles. Wikisource, from the Wikimedia dump:
     only the streams holding its pages, by HTTP Range (the API allowed a few requests a minute).
     Proofread articles transclude page scans; `build_wikisource` assembles them by section.
  3. *New Schaff-Herzog* — **done**, 9,434 articles. CCEL text for vols. I, II, IX; vols.
     III–VIII, X–XII from the Internet Archive's word-position OCR, rebuilt page by page by
     `scripts/encyclopedia_ocr.py` (columns, side headings, headwords, bibliographies), which
     the *Jewish Encyclopedia* and the *ERE* can reuse. About 95% of headwords found (checked
     against the printed catchwords); the OCR keeps misreadings, said in the credit line.
  4. *Jewish Encyclopedia* — **done**, 14,896 articles. A reference work, not scripture, so it
     goes on the site. Not from jewishencyclopedia.com, whose terms forbid systematic
     downloading; archive.org OCR, read by `scripts/encyclopedia_ocr.py` without full-width
     headings (JE's are captions). Wikisource's proofread pages cover too little to use. Its
     articles on Jesus, Paul (as *Saul of Tarsus*), the New Testament, Christianity, the Messiah
     and the Crucifixion carry Christian response panels and passage notes (§7.1), kept in
     `data/encyclopedia/responses/je.json`; the rest is reference and gets the perspective line.
  5. Hastings, *Encyclopaedia of Religion and Ethics* — **done**, 4,078 articles (vols.
     I–XII; the index volume left out). archive.org OCR from scans with accurate word boxes;
     the reader keeps composite articles' qualifiers in titles ("BAPTISM (Christian)") and sets
     numbered parts as headings. A comparative-religion reference written largely by Christian
     scholars, so the perspective line only, no response layer.
- *The box.* The box serves the site, so each work reaches it with the next site refresh; a Kiwix
  pack for the box's own search comes after the site copies, through the manager.

### After 1930

Free texts end at 1930: Barmen, Vatican II, Lausanne, the church under communism, the growth of
the church in Africa, Asia and Latin America are not available this way. The box's Wikipedia
and Got Questions cover them for reference; the site's own sourced topical studies are the way
to treat them in depth.

---

## 6. How to add works

- A new importer replaces the lost fetch scripts: one source adapter each for CCEL, Gutenberg,
  Wikisource and archive.org text, emitting v2 HTML. Conversion is done by script, not by a
  session reading pages.
- Each work enters with its catalog fields filled (§3.3) and passes the gate (§3, end) before it
  is indexed.
- Waves 1–4 are about 150 works. Roughly: wave 1 about 10 million words (Schaff and the NPNF
  histories dominate), waves 2–4 about 6–8 million together.
- A non-Christian work (tradition `muslim`, `jewish`, `classical`) enters with its Christian
  response file (§7.1); wave 4's critics (tradition `skeptic`, and the liberal theologians) got
  theirs in pass 4 (§5, wave 4). After re-importing any work that has one, or any polemic it quotes, run
  `python -X utf8 scripts/build-christian-responses.py`; `validate-data.py` fails until the notes are back.

## 7. Decisions (owner, 2026-12-12)

1. **Re-add the works to the catalog** — all of them, the Vatican documents included.
2. **Non-Christian scriptures** (Qur'an, Avesta, Sacred Books of the East) go **only into the
   NOMAD box's library for now**, not onto the public site. Wave 2 and 3 rows for them become box
   packs; the Christian, historical and scholarly rows stay site library candidates.
3. **Reference encyclopedias: both** — the site's dictionary layer and box packs.
4. **Fixes first**, Butler and the confessions before anything else.
5. **Commit and push after every piece of work** (2026-12-13).

6. **A Christian response in every non-Christian work** (2026-12-14): "For every non-christian
   work, i want christian polemical integration into each." Scope: both the box-only scripture
   library (nomad-pantry `content/build_scripture_pack.py`) and the non-Christian works on this site
   (tradition `muslim`, `jewish`, `classical`). Depth: passage-level notes as well as a response
   section per work. See §7.1.

### 7.1 The Christian response layer (plan, 2026-12-14)

**What each non-Christian work gets.**
- A **response panel** in the reader's header, beside *Perspective*: two or three sentences on how
  the church has answered this work, then the polemical works that answer it, each linked to the
  section that does (`responses` in `index.json`).
- **Passage notes**: an `<aside class="lib-response">` after the paragraph it answers, quoting a
  public-domain Christian polemic (a sentence or a short paragraph, never more than about 150 words)
  and linking to that place in the library. The notes are drawn from the polemics, not written
  fresh: each quotation is checked word for word against the polemic's file in `data/library/html/`
  by `scripts/build-christian-responses.py`, and the build fails on a quotation it cannot find.
- Where to put a note is found first by the polemics' own citations (al-Kindy, Pfander and Muir cite
  suras; McCaul cites the Mishnah; Slater cites the Gita; Wilson cites the Vendidad and Yashts;
  Augustine cites the *Timaeus* and Plotinus), then by reading.

**Data.** One file per work, `data/library/responses/<work-id>.json`: the framing note, the list
of answering works and sections, and the passage notes (`at`: words in the work that the note follows;
`from`: the polemic's id and section; `quote`). For the box scriptures the same data lives in
nomad-pantry, one file for all seven (`content/scripture-responses.json`), since the scriptures are not
in this repo; `build_scripture_pack.py check-responses <this repo>` checks their quotations against this
repo's files (its test runs whenever this repo sits beside nomad-pantry), and `build` places them.

**Polemics to add first** (public domain, Christian, so on this site): John Wilson, *The Pársí
Religion … Unfolded, Refuted, and Contrasted with Christianity* (1843) for the Avesta; Nehemiah Goreh,
*A Rational Refutation of the Hindu Philosophical Systems* (tr. Hall, 1862) and T. E. Slater, *The
Higher Hinduism in Relation to Christianity* (1902) for the Gita; S. H. Kellogg, *The Light of Asia and
the Light of the World* (1885) for the Dhammapada; William Muir, *The Corân: Its Composition and
Teaching* (1878) for the Qur'an; Alexander McCaul, *The Old Paths* (1837) and A. Lukyn Williams, *A
Manual of Christian Evidences for Jewish People* (1911) for Pirke Avot, Maimonides and the Kuzari;
Gregory Nazianzen's two invectives against Julian (tr. C. W. King, 1888). Already here: al-Kindy,
Timothy I, Pfander, Aquinas' *Summa contra Gentiles*, Justin's *Trypho*, Origen's *Against Celsus*,
Augustine's *City of God*, Eusebius' *Preparation*, Legge's *Religions of China*.

**Order.** (1) the reader's panel and notes, the script and the validator, with one pilot work;
(2) the missing polemics; (3) the site's works, tradition by tradition; (4) the box scriptures, then
the box install of the scripture library with its notes.

## 8. Progress

**2026-12-13 — Butler, the confessions, the catalog** (commit 21a4f8cd4)
- Butler's *Analogy* and twelve confessions rebuilt whole (`scripts/import-library-texts.py`):
  Westminster Confession and Larger Catechism (1647 with proof texts), 1689, Belgic, Dort,
  Thirty-Nine Articles, Augsburg, Smalcald, Dordrecht, Schleitheim, Methodist Articles, New
  Hampshire. Each audits clean. Where the old text appears to have been a modern translation
  still in copyright (Dort: the 1986 CRC text; Augsburg: Kolb–Wengert; Schleitheim: Yoder 1973),
  it is now a pre-1931 public-domain one.
- Catalog 143 → 215 entries (`scripts/update-library-index.py`): every `totalSections` matches
  its file; tradition tags corrected; `edition`/`source` for rebuilt works; `textType:
  "selections"` for Augustine's Tractates on John and Gregory's *Morals*.
- Verse index rebuilt for these works (848 → 5,226 entries; 16 books gained a file); every
  confessional entry has `section`/`heading`/`idx`, and `library.js` links the Confessions tab
  into the library reader. Offline manifest and `sw.js` updated.
- The eight hand-built `/library/<slug>/` pages that held the abridged confessions redirect to
  `/library/read/<slug>/`.
- Left: the Savoy Declaration (no full 1658 text yet); mechanical cleanup; excerpts; the reader;
  waves 1–5 (docs/TODO.md, "Library").

**2026-12-13 — mechanical cleanup** (`scripts/clean-library-texts.py`; audit before → after)
- Broken punctuation: 103 → 0 (Calvin I–II, Brainerd, *Everlasting Man* re-decoded exactly;
  Newman's "Vitâ Suâ" is his own spelling and was left).
- Notes: 303 → 2,323 placed as `<aside class="lib-fn">` beside the paragraph that cites them —
  Calvin II (1,490, with its Roman-numeral references written as chapter:verse), Pascal (382),
  Ryle (48, matched per chapter), Spe Salvi, Deus Caritas Est, Newman. *Divino Afflante Spiritu*
  and *Rerum Novarum* never had their notes; the empty markers were removed.
- Words split at line ends: 1,902 → 92 (Zwingli rejoined, using the library's own vocabulary to
  keep real compounds hyphenated); leftover page markers 2,874 → 288.
- Pascal: the 1958 paperback's title page, contents, page index and transcriber's notes removed.
- Headings: page numbers stripped from 63 Chrysostom headings; 77 Origen headings repaired (CCEL
  file names replaced by the section's opening words).
- *The Imitation of Christ*: 113 of 114 chapter openings that had lost their drop-capital image
  restored from a table reviewed by reading each one ("He that followeth Me", "O Lord", "My son").
- Catherine's *Dialogue* accents; stray scan symbols in Bede (1,236) and Gregory (726); Bonaventure
  now serves its 5,511-word chapter text instead of the 2,294-word overview.
- Not fixed by script: garbled Greek and letter confusions in Bede, Gregory and Zwingli.

**2026-12-13 — excerpts replaced with full texts** (`scripts/import-ccel-works.py`, CCEL ThML)

| Work | Words before | Words now (text, notes apart) | Edition |
|---|---:|---:|---|
| *The City of God* | 2,214 | 440,619 | Dods, NPNF I.2 |
| Tractates on John | 43,032 (selections) | 399,825 | Gibb & Innes, NPNF I.7 |
| *On the Trinity* | 1,963 | 186,715 | Haddan/Shedd, NPNF I.3 |
| Watson, *Body of Divinity* | 2,044 (overview) | 157,140 | Watson 1692 |
| Eusebius, *Church History* | 8,386 | 143,574 | McGiffert, NPNF II.1 |
| Luther, *Bondage of the Will* | 14,113 | 121,692 | Cole 1823 |
| *Pilgrim's Progress* | 37,065 | 110,117 | Parts I and II |
| Catherine, *Dialogue* | 23,181 | 84,833 | Thorold 1896 |
| Pseudo-Dionysius | 5,417 | 82,013 | Parker 1897–99 |
| John of Damascus, *Exact Exposition* | 2,645 | 81,611 | Salmond, NPNF II.9 |
| Teresa, *Interior Castle* | 2,406 | 68,063 | Stanbrook/Zimmerman 1921 |
| *On Christian Doctrine* | 1,299 | 67,869 | Shaw, NPNF I.2 |
| *Dark Night* | 2,173 | 49,899 | Lewis/Zimmerman 1916 |
| Owen, *Mortification* | 2,071 | 41,606 | Goold ed. |
| Five Theological Orations | 2,112 | 37,902 | Browne & Swallow, NPNF II.7 |
| *On the Incarnation* | 2,801 | 30,520 | Robertson, NPNF II.4 |
| Bonaventure, *Soul's Journey* | 5,511 | 14,337 | Boas |
| Eckhart, *Sermons* | 7,917 | 11,631 | Field 1909 |

Translators' prefaces, prolegomena and indexes are left out; the NPNF editors' notes (about
13,000) are kept as footnotes.

The seven ecumenical councils followed from NPNF II.14 (Nicaea I 4,290 words; Constantinople I
4,237; Ephesus 14,829; Chalcedon 17,013; Constantinople II 11,521; Constantinople III 16,322;
Nicaea II 20,195): the councils' own documents, Percival's essays and canon notes left out.

**2026-12-13 — notes fix and reader (§3.8 done)**
- Found while answering "what are the reader improvements": the reader showed footnotes only on a
  section's last chapter page, or dropped them in 50-block pages (10,185 of 13,280 notes). Each
  note now follows its citing paragraph; the reader pages `<aside>` with it; notes are styled.
- Header: edition and source; labels for site-written overviews, selections and modern-spelling
  copies; reading-level badge (`scripts/update-library-reading-levels.py`: 67 Easier, 112
  Moderate, 36 Demanding) — in the live reader and the static page.
- Text size (shared `bsw_fontsize` with the Bible reader) and line spacing; "jump to chapter"
  list in long sections; ARIA labels; Greek and Hebrew marked `lang="grc"`/`lang="he"`.
- "Start here" on the library page (eight complete, readable works).
- Modern-spelling copies of the four 16th-century texts (`scripts/make-modern-spelling.py`): a
  word changes only when period spelling rules turn it into a KJV word or a common modern one;
  KJV words, archaic forms and numerals stay; a reviewed list covers Middle English forms
  ("herde" → "heard"). About 10–21% of words respelled; the originals are untouched.

Not done, for want of a clean text: Kuyper (CCEL has page images only; the 1899 scan mixes long
foreign-language notes into the lectures), Francis (Wikisource has 2 of 27 parts; the scan garbles
the side headings), Gregory's *Morals*. Maximus, Palamas and Symeon have no pre-1931 English
translation.

**2026-12-13 — wave 1 begun: the spine of church history** (`scripts/import-library-history.py`)

| Work | Words (text, notes apart) | Notes | Edition |
|---|---:|---:|---|
| Schaff, *History of the Christian Church*, vol. 1 (with the General Introduction) | 271,529 | 1,269 | rev. 1882 |
| vol. 2, Ante-Nicene | 259,111 | 1,592 | 1883 |
| vol. 3, Nicene and Post-Nicene | 288,277 | 2,194 | 1884 |
| vol. 4, Mediaeval, 590–1073 | 230,573 | 1,544 | 1885 |
| vol. 5, 1049–1294 (D. S. Schaff) | 237,706 | 2,161 | 1907 |
| vol. 6, 1294–1517 (D. S. Schaff) | 261,219 | 1,352 | 1910 |
| vol. 7, German Reformation | 213,586 | 1,010 | 1888 |
| vol. 8, Swiss Reformation | 263,479 | 1,308 | 1892 |
| Eusebius, *Life of Constantine* and two orations | 94,593 | 515 | NPNF II.1 |
| Socrates, *Ecclesiastical History* | 137,220 | 914 | NPNF II.2 |
| Sozomen, *Ecclesiastical History* | 160,513 | 583 | NPNF II.2 |
| Theodoret, *Ecclesiastical History* | 90,617 | 701 | NPNF II.3 |
| Bede, *Ecclesiastical History* | 114,095 | — | Sellar 1907 |

Schaff's volumes are one catalog entry each, linked as a series. Chapters are the reader's
sections, his §§ the "jump to chapter" pages. Stand-alone bibliographies, prefaces and the 1893
addenda are left out; the lists of literature inside chapters are Schaff's text and stay. Kidd's
*Documents* turned out to be in the original languages, not English. Left for wave 1: see
docs/TODO.md.

**2026-12-13 — wave 1 continued: source books, the East, the medieval West**

| Work | Words | Notes | Source |
|---|---:|---:|---|
| Ayer, *Source Book for Ancient Church History* | 241,714 | 332 | Gutenberg |
| Thatcher & McNeal, *Source Book for Mediæval History* | 211,187 | 135 | Gutenberg |
| Henderson, *Select Historical Documents of the Middle Ages* | 120,720 | 19 | Wikisource |
| Bryce, *The Holy Roman Empire* | 102,460 | 424 | Gutenberg |
| Gregory of Tours, *History of the Franks* (Brehaut, abridged) | 102,187 | 239 | Gutenberg |
| Evagrius, *Ecclesiastical History* | 68,542 | 55 | tertullian.org |
| Hus, *The Church* | 95,041 | 239 | Wikisource |
| *Cambridge Medieval History* II | 348,925 | — | archive.org OCR |
| Fortescue, *The Orthodox Eastern Church* | 141,136 | 869 | Wikisource + OCR (XII–XIII) |
| Fortescue, *The Lesser Eastern Churches* | 136,116 | 572 | Wikisource + OCR (VI–XIV) |
| Wigram, *History of the Assyrian Church* | 84,368 | 216 | Wikisource + OCR (IX–XIV) |

The OCR cleaner removes running heads and page numbers, drops footnotes (they cannot be tied
back to their calls), rejoins broken words and paragraphs, and corrects letter confusions only
where the result is a word the library already uses often. Residual misreadings remain, mostly
in Greek quotations and proper names. Hurlbut is left out: the only scan is the 1933 revision.

**2026-12-13 — wave 1 finished: the rest of Schaff's *Creeds***

| Work | Words | Notes | Text in Schaff |
|---|---:|---:|---|
| Irish Articles of Religion (1615) | 6,878 | 12 | vol. III, English |
| Second Helvetic Confession (1566) | 33,506 | 10 | vol. III appendix, English version |
| Formula of Concord, the Epitome (1577) | 17,368 | 7 | vol. III, English column of the Latin–English table |
| Philaret, *Longer Catechism of the Orthodox Church* (1839) | 36,337 | — | vol. II, English, all 611 questions |

`scripts/import-schaff-creeds.py`. Schaff gives Mogila's *Orthodox Confession* only in Greek
and Latin, so it waits for an English translation (Overbury, 1898, is a candidate); the
Confession of Dositheus was already in the library. Schaff leaves out the Formula's Solid
Declaration; the Triglot (Bente, 1921) has it in English if it is wanted later. Wave 1 is done.

**2026-12-13 — wave 2 begun: Christianity and Islam, batch A (clean texts)**

| Work | Words | Notes | Source |
|---|---:|---:|---|
| al-Ghazali, *The Confessions* (Field) | 11,552 | 3 | Gutenberg |
| al-Ghazali, *The Alchemy of Happiness* (Field) | 22,684 | 24 | Wikisource |
| Timothy I, *Apology* before the Caliph al-Mahdi (Mingana) | 31,341 | 185 | tertullian.org |
| Aquinas, *Summa contra Gentiles* (Rickaby, abridged) | 205,002 | 1,006 | CCEL |
| Arnold, *The Preaching of Islam* (1913) | 146,948 | 1,393 | Gutenberg |
| Macdonald, *Development of Muslim Theology* | 105,939 | 7 | Gutenberg |
| Anna Comnena, *The Alexiad* (Dawes) | 188,480 | — | Internet Medieval Sourcebook |
| Villehardouin, *The Conquest of Constantinople* (Marzials) | 52,017 | 17 | Gutenberg |
| Pears, *The Destruction of the Greek Empire* | 149,059 | 594 | Gutenberg |
| Hughes, *A Dictionary of Islam* | 654,086 | — | Gutenberg |

`scripts/import-library-islam.py`. New in the library for this wave: a `muslim` tradition and a
`reference` type in the browser, a `perspective` line in the reader (Hughes has one), and Arabic
script marked `lang="ar" dir="rtl"` by `clean-library-texts.py`. Pickthall's Qur'an is box-only
(§7.2) and is not in this repo. Left for wave 2 (batch B, scans on archive.org): Usama ibn
Munqidh, Baha ad-Din, Ibn Battuta, Ameer Ali, al-Kindi, Zwemer's *Raymund Lull*, Pfander, Dozy,
Krey, Joinville.

**2026-12-14 — wave 2 done: batch B (archive.org scans)**

| Work | Words | Sections | Scan |
|---|---:|---:|---|
| Usamah ibn Munqidh, *Memoirs* (Hitti 1929) | 98,469 | 14 | arabsyriangentle00usma |
| Baha ad-Din, *Life of Saladin* (PPTS 1897) | 123,130 | 19 (190 chapters) | lifesaladin00condgoog |
| Ibn Battuta, *Travels* (Gibb 1929, selections) | 113,402 | 15 | travelsinasiaafr0000ibnb |
| Ameer Ali, *The Spirit of Islam* (1922) | 191,095 | 22 | spiritofislmhist0000alis |
| *The Apology of al-Kindy* (Muir, 1887 ed.) | 30,320 | 3 | ldpd_7746463_000 |
| Zwemer, *Raymund Lull* (1902) | 23,898 | 12 | raymundlullfirst0000samu |
| Pfander, *Mizan ul Haqq* (Weakley 1866) | 60,781 | 16 | mizanulhaqqorba00pfangoog |
| Dozy, *Spanish Islam* (Stokes 1913) | 288,273 | 68 | spanishislamhis00dozy |
| Krey, *The First Crusade* (1921) | 133,099 | 10 | firstcrusade00krey |
| Joinville, *The Life of St. Louis* (Marzials 1908) | 82,278 | 12 | memoirsofcrusade00villuoft |

`scripts/import-library-islam-ocr.py`, on the `clean_ocr` pipeline of
`import-scanned-works.py`; footnotes are left out, as for the other OCR works. Where a book had
more than one scan, the cleaner OCR was used (al-Kindy from the 1911 reprint of Muir's second
edition, whose margin notes are fewer; no scan of Tisdall's 1910 Pfander was found, so it is
Weakley's 1866 translation). Perspective lines on al-Kindy, Pfander and Zwemer. Some OCR damage
remains, mostly in accented names (Saladin's scan is the worst); the edition lines say the text is
machine-cleaned. With batch A, wave 2 is done except Pickthall's Qur'an (box only, §7.2).

**2026-12-14 — wave 3, batch B part 2 (archive.org OCR)**

| Area | Work | Words | Source |
|---|---|---:|---|
| Church of the East | Saeki, *The Nestorian Monument in China* (1916) | 80,227 | archive.org OCR |
| | Mingana, *The Early Spread of Christianity in Central Asia and the Far East* (1925) | 27,716 | archive.org OCR |
| | Mingana, *The Early Spread of Christianity in India* (1926) | 27,523 | archive.org OCR |
| | Stewart, *Nestorian Missionary Enterprise* (1928) | 82,912 | archive.org OCR |
| Christianity and the Mongols | Rubruck, *Journey* (Rockhill 1900, with Carpini and Benedict) | 65,701 | archive.org OCR |
| Christianity and Persia | Elishe, *The History of Vartan* (Neumann 1830) | 38,051 | archive.org OCR |
| China and the world religions | Legge, *The Religions of China* (1880) | 59,108 | archive.org OCR |
| | World Missionary Conference 1910, *Report of Commission IV* | 118,562 | archive.org OCR |
| Slavic Christianity | Cross, *The Russian Primary Chronicle* (1930) | 104,280 | archive.org OCR |

All OCR; no notes kept. The scans' footnotes are removed by page layout (body, two blank lines,
the notes, the next running head) and, for Rubruck, also by the editor's citations ("op. cit.",
d'Avezac, Yule), which the friars never use. Rubruck and the Russian Chronicle have no chapter
titles in these editions; their sections are cut at the stages of the journey and at the reigns,
with added titles. Rubruck's lost decorated initials are restored ("HEN" → "WHEN"). Stewart uses the
`revj` scan; the DLI scan splices its footnotes into the middle of sentences. A few citations
still sit inside paragraphs in Stewart, Mingana and Saeki, where a note ran on from one page to
the next without a mark (Saeki's carried-over notes are set in longer lines and could be caught that
way in a later pass).
Budge's *Book of the Saints of the Ethiopian Church* was held for its own batch (below).

**2026-12-14 — the Christian response layer, steps 3 and 4 (every non-Christian work)**

Step 3, the site: response files for the other 14 works, so all 18 now carry the panel and passage
notes (48 notes; every quotation verified by `scripts/build-christian-responses.py`, every note in
exactly one paragraph). Islam: al-Ghazali's *Confessions* and *Alchemy of Happiness*, Usamah,
Baha' ad-Din's *Saladin*, Ibn Battuta (notes from Pfander, Timothy I, John of Damascus, Augustine's
*Homilies on 1 John*). Judaism: the three Josephus volumes, Philo, Maimonides, the Kuzari (Eusebius'
*Church History*, Origen, Justin's *Trypho*, Athanasius, Tertullian, Aquinas, Lukyn Williams). The
pseudepigrapha: Enoch, Jubilees, the Testaments of the Twelve Patriarchs (Augustine's *City of God*,
Justin's *Trypho*). Each panel also lists answering works that have no passage note (al-Kindy,
McCaul, Aquinas' *Contra Gentiles*, Eusebius' *Preparation*, Theophilus). Two faults fixed on the way: the Kuzari ended in an empty section holding only
sacred-texts' footer (removed, and `import-library-beliefs.py` now drops such a page); Pfander's
"instead pf terror" read "of".

Step 4, the box: nomad-pantry `content/scripture-responses.json`, 30 notes in the seven scriptures,
quoted from the polemics added in step 2 and Pfander and Legge: the Qur'an 8 (Muir, Pfander: 2:75, 4:157,
4:171, 5:47, 9:29, 10:94, 19:35, 61:6), the Avesta 4 (Wilson: the Gathas' twin spirits, the fire, the
Vendidad), the Gita 5 (Slater, Goreh), the Dhammapada 4 (Kellogg), the Analects 3 and the Tao Te Ching
2 (Legge), Pirke Avot 4 (McCaul, Lukyn Williams). A panel at the start of each book says how the church
has answered it and lists the answering works. Built and placed on the real sources on the PC. Installed on the box
the same day (`scriptures-other-faiths_2026-12.zim`, 1.9 MB); Surah 4, the Gita, the Analects, the Gathas and
the Qur'an's contents page checked there: every panel and note in place.

**2026-12-14 — the Christian response layer, step 2 (the polemics) and the first classical works**

| Answers | Work | Words |
|---|---|---:|
| Islam | Muir, *The Corân: Its Composition and Teaching* (1878) | 46,646 |
| Zoroastrianism | Wilson, *The Parsi Religion* (1843) | 161,339 |
| Hinduism | Goreh, *A Rational Refutation of the Hindu Philosophical Systems* (tr. Hall, 1862) | 74,546 |
| Hinduism | Slater, *The Higher Hinduism in Relation to Christianity* (1903) | 88,945 |
| Buddhism | Kellogg, *The Light of Asia and the Light of the World* (1885) | 96,750 |
| Rabbinic Judaism | McCaul, *The Old Paths* (1837; 2nd ed. 1846) | 160,752 |
| Rabbinic Judaism | Lukyn Williams, *Christian Evidences for Jewish People* I (1911) | 69,283 |
| Julian's paganism | Gregory Nazianzen, *Invectives against Julian* (tr. King, 1888) | 36,632 |

`scripts/import-library-polemics.py`, all archive.org OCR, reusing the batch B helpers. New in it: a
filter that removes the Hebrew, Arabic and Sanskrit type the OCR reads as Latin letters (runs of
tokens that are not English words, against a vocabulary taken from clean texts already in the
library), the merging of paragraphs the page breaks cut, and footnotes recognised by their citations
when the OCR lost their marks. Muir's Part II gets a sub-heading per sura passage (136). Each work is
catalogued as apologetics with a `perspective` line. Not used: Wilson's appendices, Hall's notes to
Goreh, Lukyn Williams vol. II (1919; not yet fetched), the rest of King's volume (Libanius, Julian).
Known OCR faults left: some Hebrew remnants inside McCaul's paragraphs; Gregory's §§103–105 are not in
the scan.

Response notes added from works already in the library: Julian, *Against the Galileans* (Origen,
Augustine, Gregory: 4 notes); Plato, *Apology, Phaedo, Timaeus* (Justin's *Second Apology* x,
Augustine's *City of God* XI, XIII, XXII: 4); Plotinus (Augustine's *Confessions* VII and *City of
God* X: 4).

**2026-12-14 — the Christian response layer, step 1 (reader, script, pilot)**

- Reader: a *Christian response* panel under *Perspective* (the Astro page and `lib-reader.js`),
  and `aside.lib-response` passage notes styled apart from footnotes (`lib-reader.css`).
- `scripts/build-christian-responses.py`: checks every quotation word for word in the named section
  of its polemic, places each note after the one paragraph its `at` names, writes the panel into
  `index.json`; all or nothing. `--check` (run by `validate-data.py`) also fails when a work has lost
  its notes or panel, e.g. after a re-import.
- Pilot: Ameer Ali, *The Spirit of Islam* — 7 notes from Pfander's *Mizan ul Haqq* (miracles, the
  Nakhla raid and Badr, the captives, the sword, Abu Bakr's order to his generals, polygamy, the
  church after Constantine) and a panel naming Pfander (three chapters), al-Kindy, Timothy I and
  Aquinas. Eleven OCR slips in the quoted parts of Pfander corrected in its file ("afler", "febles",
  "many the wife" and others).

**2026-12-14 — wave 3, the Ethiopian Synaxarium**

| Area | Work | Words | Source |
|---|---|---:|---|
| Ethiopia and Egypt | Budge, *The Book of the Saints of the Ethiopian Church* (1928), 4 vols. | 517,647 | archive.org OCR |

One section per month (Maskaram to Paguemen) plus Budge's preface and introduction; inside each
month a heading per day, found by the day line ("III. Maskaram") that comes before the opening
invocation, and checked: every month has its 30 days, Paguemen its 6. Vols. I–II come from clean
scans; vols. III–IV only from a 1992 microfilm, whose OCR reads Budge's small-capital names in lower
case, so names the clean volumes print in capitals are capitalised again, as are names after Saint,
Abba or Mar. Left out: the Ethiopic text Budge quotes, his lists of the patriarchs (scrambled
columns), the plates and the indexes. Catalogued as devotional, Orthodox, with a `perspective` line
(legendary lives; some saints honoured only by the non-Chalcedonian churches). Batch B is done.

**2026-12-14 — wave 3, batch B part 1 (harder sources)**

| Area | Work | Words | Notes | Source |
|---|---|---:|---:|---|
| Christianity in Asia | Marco Polo, *The Book of Ser Marco Polo* (Yule–Cordier 1903) | 111,956 | 774 | Gutenberg |
| Desert and Syriac monasticism | Budge, *The Paradise of the Holy Fathers* (1907) | 357,560 | 2 | Wikisource (+1 page OCR) |
| | Isaac of Nineveh, *Mystic Treatises* (Wensinck 1923) | 157,989 | — | archive.org OCR |
| Apocrypha | M. R. James, *The Apocryphal New Testament* (1924) | 250,884 | 100 | Wikisource + archive.org OCR |

`scripts/import-library-beliefs-b.py`. Yule's chapter notes are kept as notes (they are half the
value of the edition); his introductory notices, memoir and appendices are left out. James is
built from two sources, section by section: Wikisource's proofread transcription where it exists
(with James's notes), the scan's OCR for the Bartholomew and Assumption texts and the five great
Acts (John, Peter, Andrew, Thomas) and the Acts of Philip; James carries a `perspective` line.
Isaac's 82 treatises are cut at the scan's numerals (three misread ones fixed by hand), with
titles from the Wikisource contents page. *The Paradise* is joined across Wikisource's pages and
cut at Budge's own chapter headings (the page breaks fall mid-chapter); its one untranscribed page
(Jerome's chapter on John of Diolcos) is patched from the OCR. Dropped from this batch: the
Psalms of Solomon. The only pre-1931 English (Gray, in Charles' *Apocrypha and Pseudepigrapha*,
1913) shares every page with dense textual commentary that the OCR interleaves with the verse, so
whole stanzas were lost; it waits for a clean transcription.

**2026-12-14 — wave 3 begun: other beliefs, batch A (clean texts)**

| Area | Work | Words | Notes | Source |
|---|---|---:|---:|---|
| Greek and Roman religion | Clement, *Exhortation to the Greeks* | 31,982 | 177 | CCEL, ANF II |
| | Lactantius, *Divine Institutes* (with the Epitome) | 220,686 | 1,603 | CCEL, ANF VII |
| | Lactantius, *On the Deaths of the Persecutors* | 18,510 | 45 | CCEL, ANF VII |
| | Athanasius, *Against the Heathen* | 24,503 | 90 | CCEL, NPNF II.4 |
| | Symmachus and Ambrose, *The Altar of Victory* | 9,279 | 27 | CCEL, NPNF II.10 |
| | Eusebius, *Preparation for the Gospel* (Gifford) | 320,234 | 1,208 | tertullian.org |
| | Julian, *Against the Galileans* (Wright) | 16,330 | 163 | tertullian.org |
| | Plato, *Apology*, *Phaedo*, *Timaeus* (Jowett) | 71,020 | — | Gutenberg |
| | Plotinus, *Enneads* (MacKenna and Page), with Porphyry's *Life* | 312,148 | — | sacred-texts |
| Gnosticism, Manichaeism | Hippolytus, *Refutation of All Heresies* | 111,649 | 1,082 | CCEL, ANF V |
| | Augustine, *Reply to Faustus the Manichaean* | 172,051 | 790 | CCEL, NPNF I.4 |
| | *Acts of the Disputation with Manes* (Archelaus) | 49,631 | 722 | CCEL, ANF VI |
| Judaism | Josephus, *Antiquities* | 473,910 | 595 | CCEL (Whiston) |
| | Josephus, *Jewish War* | 216,572 | 195 | CCEL (Whiston) |
| | Josephus, *Life* and *Against Apion* | 62,463 | 81 | CCEL (Whiston) |
| | Philo, eight treatises (Yonge) | 168,424 | 72 | CCEL |
| | Edersheim, *Life and Times of Jesus the Messiah* | 610,845 | 6,485 | CCEL |
| | Halevi, *Kuzari* (Hirschfeld) | 76,834 | 2 | sacred-texts |
| | Maimonides, *Guide for the Perplexed* (Friedländer) | 245,545 | — | sacred-texts |
| Second Temple | 1 Enoch (Charles 1917) | 39,230 | 1 | sacred-texts |
| | Jubilees (Charles 1917) | 54,919 | 719 | sacred-texts |
| | *Testaments of the Twelve Patriarchs* (Sinker) | 26,850 | 156 | CCEL, ANF VIII |
| Syriac Christianity | Ephrem, *Hymns and Homilies* | 105,915 | 297 | CCEL, NPNF II.13 |
| | Aphrahat, *Select Demonstrations* | 48,961 | 570 | CCEL, NPNF II.13 |
| Russia and Orthodoxy | *The Way of a Pilgrim* (French 1930) | 35,143 | 9 | CCEL |
| | Khomiakov, *The Church Is One* (Birkbeck 1895) | 10,154 | 3 | Univ. of Oregon |
| Ethiopia | *Kebra Nagast* (Budge 1922) | 78,735 | 283 | sacred-texts |

`scripts/import-library-beliefs.py`. New in the library browser: a `jewish` and a `classical`
(Greek & Roman) tradition, an `ancient` era (works before about AD 100), and `philosophy` and
`apocrypha` types. Perspective lines on the *Acts of Archelaus* (a legendary polemic), Julian
(fragments chosen by his opponent) and the *Kebra Nagast*. Choices made: Philo is eight treatises,
not all of Yonge; the 1 Enoch is Charles' 1917 translation and the *Testaments* Sinker's (ANF),
both clean texts, rather than the scanned *Apocrypha and Pseudepigrapha* of 1913; the Kebra
Nagast's text is Budge's 1922 translation as printed in his 1932 edition, without the 1932
introduction. The "pagan witnesses" anthology is dropped: Ayer's *Source Book* already gives
Pliny's letter with Trajan's reply and Tacitus on Nero. Box only (§7.2), not in this repo: the
Avesta, the Sacred Books of the East selections and the Mishnah's *Sayings of the Fathers*. Left
for batch B: see docs/TODO.md.

**2026-12-14 — wave 4 begun: missions, the Americas, slavery and revival, the critics** (batch A,
17 works from clean texts; 333 catalog entries)

| Area | Work | Words | Notes | Source |
|---|---|---:|---:|---|
| Slavery | Equiano, *Interesting Narrative* | 78,806 | 24 | Gutenberg |
| | Douglass, *Narrative* (with Garrison, Phillips and the appendix) | 40,270 | 4 | Gutenberg |
| | Woolman, *Journal* | 61,211 | 8 | CCEL |
| The Americas | Bradford, *Of Plymouth Plantation* (Paget's modern English, 1909) | 116,638 | 11 | Gutenberg |
| | Las Casas, *Brief Report of the Destruction of the Indies* (MacNutt) | 34,072 | — | Gutenberg |
| | MacNutt, *Bartholomew de las Casas* (1909) | 75,787 | — | Gutenberg |
| Missions | Livingstone, *Missionary Travels* | 275,483 | — | Gutenberg |
| | Hudson Taylor, *A Retrospect* | 35,845 | 2 | Gutenberg |
| Revival | Wesley, *Journal* (Parker's abridgment) | 148,381 | 39 | CCEL |
| | Finney, *Lectures on Revivals of Religion* | 199,293 | 7 | CCEL |
| Renaissance and medieval | Erasmus, *Praise of Folly* (Wilson 1668) | 36,845 | — | Gutenberg |
| | Dante, *Divine Comedy* (Longfellow), 100 cantos | 111,060 | — | Gutenberg |
| Critics and answers | Hume, *Dialogues Concerning Natural Religion* | 35,921 | — | Gutenberg |
| | Paine, *Age of Reason*, Parts I–II | 64,933 | — | Gutenberg |
| | Gibbon, *Decline and Fall*, chapters 15–16, 47–52, 57–59, 68 | 266,435 | 1,808 | Gutenberg |
| | Harnack, *What Is Christianity?* (Saunders) | 75,033 | — | CCEL |
| | Hodge, *What Is Darwinism?* | 34,059 | 61 | Gutenberg |

`scripts/import-library-missions.py`. A `skeptic` tradition (Hume, Paine, Gibbon) with
`perspective` lines naming the answers, as on Harnack and the *Brief Report*; their response files
are pass 4. The library browser now labels every tradition and type. Choices made: Gibbon is
Milman's 1845 edition with Guizot's notes (Bury's is not on Gutenberg), cut at the e-text's own
part divisions so no section passes about 12,500 words; Las Casas' report is MacNutt's 1909
translation (his Appendix I) rather than the 1656 *Tears of the Indians*; its paragraph numbers,
garbled in the e-text, are left out, as are MacNutt's notes, which the e-text lost. Bradford is
Paget's modern-English rendering, the one clean full text; Wesley's *Journal* is Parker's
standard one-volume abridgment (marked "selections"). Left out: Livingstone's appendices (a
table of positions and a magazine review), Longfellow's notes, the editors' introductions.

Batch A, part 2 (the same day; 335 catalog entries): Richard Allen's *Life* (1833, with the 1794
*Narrative* of the yellow fever and his addresses against slavery; 21,974 words, Documenting the
American South) and *The Jesuit Relations, 1632–1635* (155,638 words, 166 notes; Thwaites vols.
V–VIII on Gutenberg, the English side only: Le Jeune's Relations of 1632–1635 with Brébeuf's
Huron Relation; the Relation of 1636 is left out because it continues in vol. IX, which Gutenberg
lacks). Dante is now set line by line, each tercet apart, and the reader styles verse lines
(`lib-verse`, `lib-verse--stanza`), centred lines and set-off quotations, which it did not before.
Left in wave 4: batch B from archive.org scans (docs/TODO.md).

**2026-12-14 — wave 4, batch B begun** (340 catalog entries)

| Work | Words | Source |
|---|---:|---|
| Watson, *An Apology for the Bible*, with the reprint's notices of Hume on miracles | 49,413 | archive.org OCR (`replytopaineorap00wats`, ATS reprint c. 1880) |
| Schleiermacher, *On Religion* (Oman 1893), the five speeches, his Explanations and the Epilogue | 101,892 | archive.org OCR (`cu31924070675743`) |
| Vitoria, *On the Indians* and *On the Law of War* (Bate 1917) | 42,334 | archive.org OCR (`franciscidevicto0000vito`) |
| Crowther, *Journal of an Expedition up the Niger and Tshadda* (1855) | 35,762 | archive.org OCR (`journalofexpedit00crow`) |
| Harnack, *Mission and Expansion of Christianity*, vol. I (Moffatt 1908) | 134,679 (879 notes) | CCEL |

`scripts/import-library-missions-b.py` (OCR) and `scripts/import-library-missions.py` (Harnack).
Choices made: Watson from the 1880 reprint, because the 1796 printing's long s reads as "f"
throughout; Schleiermacher from Cornell's scan, the Toronto one having lost and reordered lines;
Vitoria's margin notes and in-line page numbers removed by rule; sections over 15,000 words split at
paragraph breaks. Schleiermacher carries tradition `reformed` and a `perspective` line; his
response file is pass 4 with the other critics. Paine's and Hume's perspective lines now point to
Watson. Then (342 entries): Coleridge's *Life and Letters of St. Francis Xavier* (1872, both volumes,
396,898 words; `lifelettersofstf01coleuoft`, `thelifeandletter02coleuoft`) and Edinburgh 1910,
*Report of Commission I* (130,080 words; `reportofcommissi01worluoft`). In Xavier the pages often
run on mid-sentence, which the footnote stripper reads as a note, so there footnotes are caught by
the clean-up rules alone. Held back: Harnack vol. II (Book IV, the spread province by province:
the OCR garbles its small-capital headings and its Greek and Latin), Erasmus' *Enchiridion* (the
1905 OCR sets the margin glosses inside the lines),
Hudson Taylor's *China's Spiritual Need* (the scan is mostly maps), Bartleman (no free scan of the
1925 book found).

**2026-12-14 — wave 4, batch B done** (344 catalog entries)

| Work | Words | Source |
|---|---:|---|
| Menno Simons, *Complete Works* (Funk, Elkhart 1871), both parts: 50 treatises, letters and accounts | 501,037 | archive.org OCR (`completeworksofm00menn`) |
| *The Fundamentals*, ed. Torrey (Bible Institute of Los Angeles, 1917), 4 vols.: the preface and 90 articles | 477,359 | archive.org OCR (`fundamentalstest0001unse`, `…0002vari`, `…0003vari`, `…0004vari`) |

Choices made: in Menno every page's running head is the treatise's own title, and the OCR prints the
title at a treatise's opening the same way, so each cut is at the copy of the title that has no page
number beside it; *Foundation of Christian Doctrine* is cut at its seventeen parts. Its sub-headings
go through a table (`MENNO_H3`): running heads and title-page scraps dropped, garbled real headings
spelled out. *The Fundamentals* is the 1917 regathering, not the twelve booklets of 1910–15 (Torrey
left out "a very few" articles): its OCR is clean, the contents pages are not, so titles and authors
are typed in the table from the chapter openings; its page heads ("368 The Fundamentals", the
article's title with a page number) are removed by rule, and `FUND_H3` fixes the garbled
sub-headings. A shared helper (`fix_heads`) also restores paragraph tags the OCR helper drops when a
paragraph opens with "[" or "|". Menno is tradition `anabaptist` with a `perspective` line on his
celestial-flesh Christology; *The Fundamentals* is the first `evangelical` work, a new label on the
library page, with a `perspective` line. Neither needs a response file: both are Christian works.
Wave 4 is in, apart from the four held back above.

**Pass 4 done (2026-12-14).** The five critics now have response files, 52 passage notes in all:
Paine 14 (Watson's *Apology for the Bible* letter by letter, Starkie on Hume's argument against
miracles, Butler, Torrey on the four witnesses), Hume's *Dialogues* 11 (Paley point by point, Hodge
on Hume's appeal to experience, Butler on objections from evil), Gibbon 11 (Watson's *Apology for
Christianity*, Newman's *Grammar of Assent* ch. X on the five causes, Schaff on the martyrs),
Schleiermacher 8 (Hodge on religion as feeling, on revelation, Scripture, miracle and immortality;
Machen) and Harnack 8 (Machen, Orr, Warfield and Torrey in *The Fundamentals*, Hodge on miracles).
Three answering works were added by `scripts/import-library-answers.py`: Watson's *Apology for
Christianity* (1776; archive.org OCR of the 1816 reprint), Newman's *Grammar of Assent* (Gutenberg)
and Hodge's *Systematic Theology* vol. I (CCEL; long chapters in parts). **A wrong-book fault found
on the way:** `paley-natural-theology` held a translated German novel, not Paley; it is re-imported
from the twelfth edition (London, 1809; Wellcome scan `b22036660`), all 27 chapters, Paley's
footnotes left out (on that scan's small pages the footnote stripper takes the text after each page
break for a note, so it is not used; every sub-heading the helper finds is a misread running head and
goes). A check of every entry's description words against its text found no other wrong book. Watson's
*Apology for the Bible* gained OCR fixes (`WATSON_FIXES`) where the notes quote it; where a word is lost
and not certain, the notes quote around it with " … ". 347 catalog entries.
