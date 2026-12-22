# Builds docs/plans/apologetics-pages.md and docs/agents/apologetics-checklist.md from the list below.
import io, sys, json, os
root = sys.argv[1]
live = {a['slug'] for a in json.load(io.open(os.path.join(root,'data/answers/written.json'),encoding='utf-8'))['answers']}
# slug | title | edition (1, 2, M) | merges / notes | visual
D = {}
D["Front door"] = """
reasons-for-faith | Reasons for faith (the hub) | 1 | Lists only pages that are live | The case at a glance (chain)
what-argument-cannot-do | What an argument can and cannot do | 1 | The Spirit's work; prayer for the unbeliever | none: a short pastoral page
how-to-recognise-false-teaching | How to recognise false teaching | 1 | | none in the first edition
teachings-and-movements | Teachings and movements (the directory) | 1 | Lists only pages that are live; grows with them | The family tree of error (tree)
arguments-not-to-use | Arguments Christians should not use | 1 | Starts with the entries verified so far | none
quick-replies | Quick replies to slogans | 2 | Each reply needs its full page live first | none
print-and-share | Print and share | M | The posters | posters
how-to-think | How to think: evidence, fallacies, checking a quotation | 2 | Six parts on one page | The common fallacies (cards)
"""
D["The core case"] = """
does-god-exist | What reasons are there to believe in God? | 1 | The overview; links to each argument | none (the hub carries the chain)
big-bang | Did God cause the Big Bang? | 1 | Takes in the cosmological and kalam pages and "what caused God?" | The argument from the beginning (argument)
fine-tuning | Is the universe fine-tuned? | 1 | Takes in "who designed the designer?" | An argument map, when the kind exists
moral-law | Does right and wrong point to God? | 1 | Takes in Euthyphro and "good without God" | An argument map, when the kind exists
faith-and-reason | Is faith believing without evidence? | 1 | Takes in "faith is blind", Clifford, and "do I need an argument?" | none
why-anything-exists | Why is there anything at all? | 2 | Leibniz; Aquinas's Third Way | argument map
creation-and-evolution | Can I believe the Bible and science? | 2 | Takes in design in living things | none
adam-and-human-origins | Adam, the fall and human origins | 2 | Added by the review; N - theology rules on the "differ" points first | none
mind-and-reason | Does the mind point to God? | 2 | Consciousness; the argument from reason | argument map
experience-of-god | Is experience of God evidence? | M | Takes in "it is all in the brain" and desire and beauty | none
idea-of-god | Anselm's argument | M | | argument map
jesus-is-god | Is Jesus really God, or only a great teacher? | 1 | Takes in "who Jesus claimed to be" | Liar, lunatic, legend or Lord (path; a list until the kind exists)
did-jesus-exist | Did Jesus really exist? | 1 | Takes in the mythicists and the outside writers | Who mentions Jesus (timeline)
gospels-eyewitness | Are the Gospels eyewitness history? | 1 | | How soon the witnesses wrote (timeline)
can-the-bible-be-trusted | Has the Bible been changed, and does it contradict itself? | 1 | Takes in the manuscripts answer | Not the telephone game (tree)
how-the-books-were-chosen | Who chose the books of the Bible? | 1 | Takes in "Nicaea and Constantine chose them" | links to the canon shelves
lost-gospels | What about the lost gospels? | 2 | | The Gospels by date (timeline)
ehrman | Bart Ehrman's case | 2 | Variants, "forged" letters, "how Jesus became God" | none
paul-and-jesus | Did Paul invent Christianity? | 2 | | none
archaeology | Does archaeology support the Bible? | 2 | The head of the evidence pages | links to the finds
fulfilled-prophecy | Fulfilled prophecy | 2 | The head of the Messiah pages | Prophecy and fulfilment (lanes)
miracles | Can miracles be believed? | 2 | Takes in Hume, from both plans | argument map
pagan-myths | Is Christianity a copy of pagan myths? | 2 | | The parallels checked (compare)
science-and-faith-history | Has Christianity held back science? | 2 | Takes in Galileo, "science has explained it", and the Phase 17 science page | Galileo (timeline)
why-suffering | Why does God allow suffering? | 1 | Takes in "God and evil cannot both exist" | The problem of evil, first form (argument)
pointless-suffering | Why so much suffering that seems to have no point? | 1 | Rowe; Ivan Karamazov; what remains unanswered | The problem of evil, second form (argument)
animal-suffering | Animals, earthquakes and disease | 2 | | none
hiddenness-of-god | Why does God not show himself? | 2 | One page for both plans | argument map
hell | Is hell real, and is it forever? | 2 | One page: the answer, the modern debate and the doctrine objection | none
old-testament-violence | Did God command genocide? | 2 | With the hard-passage notes | The four hundred years (timeline)
this-generation | Did Jesus say he would return in that generation? | 2 | Also a Reader note | none
"""
D["The resurrection"] = """
jesus-resurrection | Did Jesus really rise from the dead? | 1 | The head of the cluster | The facts and the explanations (compare, cells in words)
resurrection-other-explanations | The other explanations of Easter | 1 | One page for all six in the first edition; split later if it grows | (the same chart)
easter-accounts | Do the Easter accounts agree? | 1 | | The four accounts side by side (parallel)
resurrection-earliest-witness | The earliest witness: 1 Corinthians 15 | 2 | | on the witnesses timeline
resurrection-appearances | The appearances | 2 | Takes in the empty tomb | The appearances (lanes)
resurrection-what-changed | What changed afterwards | 2 | Says what is and is not known of the apostles' deaths | none
if-jesus-rose | If it is true, what follows? | 2 | | none
"""
D["The modern debates"] = """
burden-of-proof | Who has to prove what? | 2 | Russell's teapot; "lack of belief"; "extraordinary claims" | none
one-god-fewer | "I believe in one god fewer than you" | 2 | | none
god-makes-no-sense | Is the idea of God coherent? | M | The stone; foreknowledge and freedom | none
religion-from-evolution | Is religion a product of evolution and the brain? | M | | none
wish-drug-weakness | Is religion a wish, a drug or a weakness? | 2 | Feuerbach, Marx, Freud, Nietzsche | none
god-talk-meaningless | Is talk about God meaningless? | M | | none
the-god-delusion | The God Delusion | 2 | | none
religion-and-war | Does religion cause most wars? | 2 | | Wars by cause (bars), if a named count is found
religion-and-children | Is teaching children religion abuse? | M | | none
morality-from-science | Can science tell us what is right? | M | | none
atheism | Atheism | 2 | One page for the worldview; takes in naturalism and scientism | none
agnosticism | Agnosticism | M | | none
relativism | "True for you": relativism and postmodernism | 2 | One page for both | none
secular-humanism | Secular humanism | M | | none
marxism | Marxism and the political faiths | M | Takes in critical theory | none
meaning-without-god | Meaning and nihilism | 2 | One page for both | none
human-worth | Human worth without God | 2 | | What each view must borrow (lanes)
determinism | Is free will an illusion? | M | | none
existentialism | Existentialism and the absurd | M | | none
utilitarianism | Utilitarianism | M | | none
the-self | The self as its own maker | M | | none
stoicism | Stoicism, old and new | M | | none
thinkers-behind-unbelief | The thinkers behind unbelief | M | | timeline
"""
D["Objections to the doctrines"] = """
trinity | What is the Trinity? | 2 | Takes in "three cannot be one" and "not in the Bible" | the Shield (exists)
incarnation | Why did God become a man? | 2 | Takes in "no one can be God and man" | One Christ, two natures (compare)
why-jesus-died | Why did Jesus have to die? | 2 | Takes in "cosmic child abuse" and "why not simply forgive?" | What the cross did (ring)
sin | Why am I guilty for Adam's sin? | 2 | Deepened in place | none
election | Is election unfair? | M | | none
prayer | If God knows and rules all, why pray? | M | | none
free-will | Is God the author of sin? | M | | none
never-heard | Is one way arrogant? What of those who never heard? | 2 | With other-religions, which takes in pluralism and "accident of birth" | none
other-religions | Are all religions the same? | 2 | See never-heard | none
grace | Is grace unfair? | M | | none
church-teaching-on-sex | Is the church's teaching on sex and gender harmful? | 1 | Added by the review. Under the owner's rule on what Scripture calls sin; N - theology reads first | none
religion-harmed-me | "Religion harmed me" | 2 | Added by the review: purity culture, fear, control | none
"""
D["Heresies: the roots"] = """
arianism | Arianism: "the Son is a creature" | 1 | | on the family tree
modalism | Modalism: "one person in three roles" | 1 | | on the family tree
gnosticism | Gnosticism | 1 | | on the family tree
marcionism | Marcion: the Old Testament God against Jesus | 1 | | on the family tree
pelagianism | Pelagianism: "we can obey God by the nature he gave us" | 1 | By ruling 2 | on the family tree
judaizers | The Judaizers: the law for salvation | 1 | | on the family tree
montanism | Montanism: new prophets, new scripture | 1 | | on the family tree
universalism | Universalism: "all will be saved" | 1 | Firm teaching by CLASSIC.md; the history by ruling 3 | on the family tree
docetism | Docetism | 2 | | none
adoptionism | Adoptionism | 2 | | none
antinomianism | Antinomianism | 2 | | none
socinianism | Socinianism and Unitarianism | 2 | | none
deism | Deism, old and new | 2 | One page; takes in "deism today" | none
manichaeism | Manichaeism | M | | none
donatism | Donatism | M | | none
apollinarianism | Apollinarianism | M | | none
macedonians | The deniers of the Spirit | M | | none
nestorianism | The teaching condemned at Ephesus | M | By ruling 4: the teaching, not the Church of the East; with a "Not to be confused with" paragraph | The four fences of Chalcedon (compare)
one-nature | The teaching condemned at Chalcedon | M | By ruling 4: Eutychianism, never the Oriental Orthodox churches | (the same)
"""
D["Movements"] = """
latter-day-saints | The Latter-day Saints | 1 | The short answer mormons-and-jehovahs-witnesses stays and links here | Five questions (compare), first columns
jehovahs-witnesses | Jehovah's Witnesses | 1 | | (the same)
black-hebrew-israelites | The Black Hebrew Israelites | 1 | Added by the owner 2026-12-21. Chiefly the street-preaching "Israelite camps" (their teaching that the Israelites of the Bible were Black peoples, that salvation is for them, and that Jesus is not God the Son, though camps differ). Distinguishes them from Black Jewish congregations within Judaism and from the African Hebrew Israelites of Dimona, each in its own words. Gate 1: only from their own published teaching that we hold; N - theology reads it with the antisemitism and racism answers in view | Five questions (compare), a column
christian-science | Christian Science | 2 | | (the same)
oneness-pentecostalism | Oneness Pentecostalism | 2 | | (the same)
seventh-day-adventists | Seventh-day Adventists | 2 | Borderline: an honest page | (the same)
prosperity-gospel | The prosperity gospel | 2 | Deepened in place | none
progressive-christianity | Progressive Christianity | 2 | | none
hebrew-roots | The Hebrew Roots movement | 2 | | none
new-age | New Age and "spiritual" | 2 | Takes in pantheism | none
spiritualism | Spiritualism | M | | none
freemasonry | Freemasonry | M | | none
unitarian-universalism | Unitarian Universalism | M | | none
bahai | The Bahá'í faith | M | | none
nation-of-islam | The Nation of Islam | M | | none
scientology | Scientology | M | No source we hold; not written until one is | none
someone-i-love-has-joined | Someone I love has joined a group | 2 | | none
leaving-a-group | I am leaving, or thinking of leaving | 2 | | none
"""
D["Other religions"] = """
islam | Do Muslims and Christians worship the same God? | 1 | Deepened in place; becomes the head of the Islam pages | Jesus in the Bible and in the Qur'an (compare)
islam-bible-corrupted | "The Bible was corrupted" | 2 | | path
islam-jesus-in-the-quran | Jesus in the Qur'an, and the cross denied | 2 | | (the compare above)
islam-muhammad-in-the-bible | "The Bible foretells Muhammad" | 2 | | none
islam-trinity-and-son | The oneness of God and the Son of God | 2 | | none
islam-muhammad-and-the-quran | Muhammad, and how the Qur'an came to be | M | From early Muslim sources only | timeline
islam-talking-with-a-muslim | Talking with a Muslim friend; "Who is Jesus?" for the Muslim reader | 2 | One page | none
judaism | Judaism and the Messiah | 2 | Special care (Decision 6) | The Messianic prophecies (lanes)
messiah-objections | The Jewish objections to Jesus as Messiah | 2 | One page first: Isaiah 7:14, Isaiah 53, peace, the law | none
hinduism | Hinduism | 2 | | none
buddhism | Buddhism | 2 | | none
sikhism | Sikhism | M | | none
religions-of-china | The ways of China | M | | none
shinto | Shinto and the Japanese new religions | M | | none
folk-religion | Traditional and folk religion | M | | none
zoroastrianism | Zoroastrianism | M | | none
denominations | Rome, Orthodoxy and the Reformation | 2 | Deepened in place: the head page. Not heresy; no side chosen | The branches of the church (tree)
scripture-and-tradition | Scripture and tradition: each tradition's case | M | And five more pages of the same kind (justification, the pope, Mary and the saints, the sacraments, purgatory) | compare
"""
D["The church's record"] = """
church-record | Has Christianity done more harm than good? | 2 | The head page for both columns; takes in "religion poisons everything" and "Christians are hypocrites" | Two thousand years of mercy (timeline)
crusades | The Crusades | 2 | | timeline and map
inquisition | The Inquisition and the witch trials | 2 | One page | bars
slavery | Does the Bible approve of slavery? | 2 | Deepened in place; takes in the slave trade and its abolition | Servitude and slavery (compare)
colonialism-and-missions | "A white man's religion"? Colonialism and missions | 2 | Takes in the church in Africa and Asia; wording on those churches by ruling 4 | map
antisemitism | Antisemitism in the church | M | Deepened in place | none
church-abuse | Abuse and its cover-up | M | Deepened in place; rule 6 | none
wars-of-religion | The wars of religion | M | | none
"""
D["The good Christianity does"] = """
world-before | The world before | 2 | Every claim to the standard of arguments-not-to-use | Before and after (compare)
care-of-the-sick | The sick | 2 | | none
poor-and-orphan | The poor, the orphan and the stranger | 2 | Takes in children | none
women-and-the-faith | Women | M | With the existing answer women | none
reading-and-schools | Reading, schools and universities | 2 | One page for three | Languages with the Scriptures (bars)
law-and-liberty | Law, liberty and human rights | M | | none
mercy-to-enemies | Prisons, the wounded, peacemaking | M | | none
arts | Music, art and story | M | | none
good-done-today | The good done today | M | Named, dated figures only | none
one-church-one-town | What one church does in one town | 2 | | none
what-unbelievers-grant | What unbelievers have granted | 2 | | none
lives | The lives (Biblepedia articles) | M | The list is made, and each life checked, before a number is set | The lives (ring)
"""
D["Doubt"] = """
doubt | What if I'm not sure I believe any more? | 1 | Deepened in place; the door of the path | "What is making it hard to believe?" (path; a list until the kind exists)
taking-faith-apart | "I am taking my faith apart" | 1 | | none
someone-left-the-faith | Someone I love has left the faith | 1 | | none
church-hurt | Hurt by Christians | 2 | Deepened in place | none
answered-prayer | "I prayed and nothing happened" | 2 | Deepened in place | none
cannot-feel-god | "I cannot feel God" | 2 | | none
want-to-believe | "I want to believe and cannot" | 2 | | none
coming-back | How do I come back? | 2 | | none
doubters-in-scripture | Doubters in Scripture | M | | none
conversion-stories | Conversion stories from the Library | M | | none
"""
D["The books and the evidence"] = """
who-wrote-the-bible | Who wrote the books of the Bible, and when? | 2 | The head page | When each book was written (lanes)
moses-and-the-pentateuch | Moses and the Pentateuch | 2 | | compare
one-isaiah | One Isaiah | M | | none
date-of-daniel | The date of Daniel | M | | Daniel's four kingdoms (compare)
synoptic-gospels | The first three Gospels | M | | compare
john-authorship | Who wrote John? | M | | none
pauls-disputed-letters | The letters Paul "did not write" | M | Takes in 2 Peter | none
book-pages | A page for each disputed book | M | About 15 books, not 66; the list is made first | none
finds | The finds | M | The list is made first; maps lane | map and timeline
people-outside-the-bible | People of the Bible named in other records | M | | lanes
manuscripts | The chief manuscripts | 2 | | timeline; the manuscripts beside other books (bars)
"""
D["Sharing the gospel"] = """
gospel | What is the gospel? | 1 | Deepened in place; takes in "the Christian faith in ten minutes" for the reader who has never heard it | The shape of the Christian story (chain)
how-to-be-saved | How can I be saved? | 1 | Deepened in place: written to the reader who wants to come to Christ today | none
first-steps | I have believed. What now? | 1 | Prayer, the Bible, baptism, a church; links to the Library's "New to the faith" | none
explaining-the-gospel | How to explain the gospel simply | 1 | Our own outline from Scripture, free to copy and print | A one-page printed outline
romans-road | The Romans Road | 1 | Added by the owner. The gospel in Paul's own order, from Romans alone: 3:23, 6:23, 5:8, 10:9-10, 10:13, with 5:1 and 8:1 for what follows. Each verse quoted from the BSB and opening in the Reader; free to copy | The road (chain), and a printed sheet
sharing-faith | How do I share my faith? | 1 | Deepened in place: the head page for the Christian; takes in "talking with someone who doubts" | none
how-not-to-share | How not to share the gospel | 2 | Pressure, tricks, half the message; the partner of arguments-not-to-use | none
your-story | Telling what Christ has done for you | 2 | With a worksheet | none
starting-conversations | Starting the conversation, and asking good questions | 2 | Jesus's own conversations | Jesus's conversations (compare)
praying-for-the-lost | Praying for those who do not believe | 2 | A private prayer list in the personal tools, kept on the reader's own device | none
sharing-with-family | Sharing with family and close friends | 2 | An unbelieving husband or wife; parents; grown children | none
sharing-with-a-child | Leading a child to Christ | 2 | N - theology first: baptism and the age of faith are "differ" points | none
at-a-deathbed | With someone who is dying | 2 | | none
grew-up-in-church | "I grew up in church": the reader who has the name without the faith | 2 | | none
too-far-gone | "God could not forgive me" | 2 | | none
counting-the-cost | What it costs to follow Jesus | 2 | | none
read-a-gospel-together | Read Mark with a friend who does not believe | 2 | Six sessions in the study-guide format (B - Reader's) | none
sermons-of-acts | How the apostles preached: the sermons of Acts | 2 | | The sermons of Acts (compare)
after-they-believe | Helping a new believer | 2 | | none
gospel-in-your-language | The gospel in Scripture's own words, in each language the site has | M | Verses only, from the Bible texts the site holds, so nothing is translated by us | none
for-the-member | "For the reader who is one": a closing section on each movement and faith page | M | A section, not a page; counted here so that it is planned | none
"""
D["Reader notes"] = """
difficulty-notes | "Difficulty" notes: the contradictions | 2 | The first 100, from Haley; needs the Reader's agreement | parallels
hard-passage-notes | "Hard passage" notes: the moral objections | 2 | The list is made first | none
"""
D["The treatise"] = """
no-other-name | No Other Name (30 chapters) | M | Written last, from finished pages, so that it does not double them. Title and length approved 2026-12-21. | The eight questions (compare)
"""
ed={'1':'First edition','2':'Second','M':'Map (not scheduled)'}
rows=[];seen=set()
out=["# Apologetics: the register of pages","",
"> Made 2026-12-21 after the [review](apologetics-review.md). **This file is the authority on which pages Step 13 has.** The plan",
"> files say what each page is for; this file says that it exists once, under one address. A page is added here before it is",
"> written. Rule from `answers/CLASSIC.md`: never repeat a live answer; deepen it.","",
"- **Deepen** means the answer is live now and grows on the same address. **New** means no page has that address yet.",
"- **Edition:** *First* is [scheduled](apologetics-first-edition.md). *Second* is likely next, chosen after the owner reads the first.",
"  *Map* is kept from the plans and is not scheduled.",
"- Where one line says \"takes in\", the plans listed those as separate pages, and they are now parts of this one.",""]
tot={'1':[0,0],'2':[0,0],'M':[0,0]}
body=[]
chk=[]
for sec,txt in D.items():
    body += ["## "+sec,"","| Address | Page | Kind | Edition | Notes | Visual |","|---|---|---|---|---|---|"]
    for line in txt.strip().splitlines():
        s,t,e,n,v=[x.strip() for x in line.split('|')]
        assert s not in seen, s; seen.add(s)
        kind='Deepen' if s in live else 'New'
        tot[e][0 if kind=='New' else 1]+=1
        body.append(f"| `{s}` | {t} | {kind} | {ed[e]} | {n} | {v} |")
        if e=='1': chk.append((sec,s,t,kind,n,v))
    body.append("")
cnt=["## Counts","","| Edition | New | Deepened | Lines |","|---|---|---|---|"]
for e in '12M':
    cnt.append(f"| {ed[e]} | {tot[e][0]} | {tot[e][1]} | {sum(tot[e])} |")
allc=sum(sum(v) for v in tot.values())
cnt += [f"| **All** | {sum(v[0] for v in tot.values())} | {sum(v[1] for v in tot.values())} | {allc} |","",
"Some map lines stand for several pages (the book pages, the lives, the finds, the three-traditions pages, the two kinds of",
"Reader note, the treatise's 30 chapters). Their numbers are set when their lists are made, not before.",""]
io.open(os.path.join(root,'docs/plans/apologetics-pages.md'),'w',encoding='utf-8',newline='\n').write("\n".join(out+cnt+body))
c=["# Apologetics, first edition: checklist","",
"Lane guide: [apologetics.md](apologetics.md). Plan: [../plans/apologetics-first-edition.md](../plans/apologetics-first-edition.md).",
"Each page passes six gates, in order: **S** sources held and facts verified; **W** written; **H** hostile read answered;",
"**T** N - theology's read; **V** visual built or queued; **L** live, and checked on the box.","",
"| Page | Kind | S | W | H | T | V | L | Visual |","|---|---|---|---|---|---|---|---|---|"]
old={}
cp=os.path.join(root,'docs/agents/apologetics-checklist.md')
if os.path.exists(cp):
    import re as _re
    for line in io.open(cp,encoding='utf-8').read().splitlines():
        m=_re.match(r"\| `([a-z0-9-]+)` [^|]*\| [^|]*((?:\|[^|]*){6})\|",line)
        if m: old[m.group(1)]=m.group(2)
for sec,s,t,kind,n,v in chk:
    gates=old.get(s,"|  |  |  |  |  |  ")
    c.append(f"| `{s}` {t} | {kind} {gates}| {v} |")
c.append("")
io.open(os.path.join(root,'docs/agents/apologetics-checklist.md'),'w',encoding='utf-8',newline='\n').write("\n".join(c))
print({ed[k]:v for k,v in tot.items()}, allc)
print([x for x in seen if x in live])
