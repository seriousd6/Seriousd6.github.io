"""Corrections to the digital text of Scofield's Reference Notes (1917), from the printed book.

Every digital copy descends from one web edition whose compiler replaced Scofield's transliterated
Greek ("Gr. grammateis") with Greek type, often the wrong word ("ἀπόλλυμι" for the scribes), and lost
some of the English around it. Each place is set back to the printed wording, read from scans of the
1917 edition on archive.org (scofieldreferenc00unse, scofieldreferenc0000revc,
scofield-reference-bible-1917). A correction that no longer matches stops the import.
"""
import re

# (book, chapter, verse, what follows the inserted Greek word, the printed wording of the whole)
GREEK = [
    ('joel', 2, 28, ')', '(Gr. eschatos)'),
    ('matthew', 2, 4, ' = "writer")', 'Gr. grammateis, "writer."'),
    ('matthew', 4, 24, '," demonized;', 'Gr. daimonizomai, demonized.'),
    ('matthew', 8, 2, ' Heb). "Adonai."', 'Gr. equivalent of the Heb. "Adonai"'),
    ('matthew', 8, 16, ' - "demonized").', 'Gr. daimonizomai, demonized.'),
    ('matthew', 8, 28, ' - "demonized").', 'Gr. daimonizomai, demonized.'),
    ('matthew', 9, 32, '," demonized).', 'Gr. daimonizomai, demonized.'),
    ('matthew', 10, 6, ')."', 'Gr. apollumi.'),
    ('matthew', 12, 22, '," demonized).', 'Gr. daimonizomai, demonized.'),
    ('matthew', 13, 47, ' -net)', '(Gr. drag-net)'),
    ('matthew', 16, 18, ' (ek=="out of," kaleo =="to call"), an assembly of called out ones).',
     'Gr. ecclesia (ek = "out of," kaleo = "to call"), an assembly of called-out ones.'),
    ('matthew', 18, 11, ').', 'Gr. apollumi.'),
    ('matthew', 19, 28, ' = "re-creation," "making new)."', 'Gr. palingenesia = "re-creation," "making new."'),
    ('matthew', 21, 44, '," i).e. the Gentile', '(Gr. "winnowed"), i.e. the Gentile'),
    ('matthew', 22, 35, '," "of the law";', 'Gr. nomikos, "of the law";'),
    ('matthew', 24, 34, '," the primary definition of which is, "race, kind, family, stock, breed)."',
     'Gr. genea, the primary definition of which is, "race, kind, family, stock, breed."'),
    ('matthew', 27, 50, ').', 'Gr. implies an act of the will.'),
    ('mark', 2, 22, ')."', 'Gr. apollumi.'),
    ('mark', 5, 30, '," power).', 'Gr. dynamin, power.'),
    ('mark', 10, 45, '," the soul or the essential life, not as commonly, "zoe," the active life).',
     'Gr. psuche, the soul, or the essential life, not, as commonly, zoe, the active life.'),
    ('luke', 1, 3, '," "from above)."', 'Gr. anothen, "from above."'),
    ('luke', 1, 3, '," lit). followed', 'Gr. parakolouthekoti, lit. followed'),
    ('luke', 2, 1, ' = "inhabited earth)."', 'Gr. oikoumene = "inhabited earth."'),
    ('luke', 15, 4, ')."', 'Gr. apollumi.'),
    ('luke', 16, 23, ', "the unseen world,"', 'Gr. hades, "the unseen world,"'),
    ('luke', 17, 21, ' = "in the midst)."', 'Gr. entos = "in the midst."'),
    ('john', 3, 16, '," trans). "marred," Mark 2:22, "lost,";', 'Gr. apollumi, trans. "marred," Mark 2:22; "lost,"'),
    ('john', 5, 18, '," his own Father).', 'Gr. patera idion, his own Father.'),
    ('john', 6, 70, '," adversary, usually trans). Satan.', 'Gr. diabolos, adversary, usually trans. Satan.'),
    ('john', 21, 15, ', deeply love;', 'Gr. agapas, deeply love;'),
    ('john', 21, 15, ', am fond of).', 'Gr. phileo, am fond.'),
    ('john', 21, 16, ', deeply love;', 'Gr. agapas, deeply love;'),
    ('john', 21, 16, ', am fond of).', 'Gr. phileo, am fond.'),
    ('john', 21, 17, ', am fond of).', 'Gr. phileo, am fond.'),
    ('acts', 1, 20, ', overseership).', 'Gr. episkopen, overseership.'),
    ('acts', 3, 21, ' = restoration,', 'Gr. apokatastaseos = restoration,'),
    ('acts', 3, 25, ', sons).', 'Gr. huioi, sons.'),
    ('acts', 4, 16, ', sign).', 'Gr. semeion, sign.'),
    ('acts', 9, 7, '), but', '(Gr. phone), but'),
    ('acts', 13, 6, ')."', 'Gr. magos.'),
    ('acts', 14, 23, ', to designate by stretching out (or pointing with) the hand).',
     'Gr. cheirotonesantes, to designate by stretching out (or pointing with) the hand.'),
    ('acts', 16, 16, '," "a Python)."', 'Gr. a spirit, a Python.'),
    ('acts', 16, 19, '," probably by the feet).', 'Gr. dragged, probably by the feet.'),
    ('acts', 16, 20, '," Roman magistrates).', 'Gr. praetors, Roman magistrates.'),
    ('acts', 16, 35, ')."', 'Gr. lictors.'),
    ('acts', 17, 29, ' = "race)."', 'Gr. genos = "race."'),
    ('acts', 17, 30, ' ("metanoia-metanoeo")', 'Gr. word (metanoia, metanoeo),'),
    ('acts', 21, 37, ', the Roman tribune).', 'Gr. chiliarch, the Roman tribune.'),
    ('acts', 24, 25, '," afraid).', 'Gr. emphobos, afraid.'),
    ('romans', 1, 16, ', safety, preservation, healing, and soundness).',
     'Gr. words for salvation imply the ideas of deliverance, safety, preservation, healing, and soundness.'),
    ('romans', 3, 23, ' sin," "sinner," etc).,', 'Gr. words variously rendered "sin," "sinner," etc.,'),
    ('romans', 3, 25, ', "place of propitiation)."', 'Gr. hilasterion, "place of propitiation."'),
    ('romans', 8, 16, ', "one born," a child', 'Gr. teknon, "one born," a child'),
    ('romans', 9, 7, ', child).', 'Gr. teknon, child.'),
    ('romans', 9, 26, ', sons).', 'Gr. huios, sons.'),
    ('romans', 12, 1, ', trans). "divine', 'Gr. latreian, trans. "divine'),
    ('1corinthians', 1, 7, ', unveiling).', 'Gr. apokalupsin, revelation, unveiling.'),
    ('1corinthians', 1, 10, ', a cleft, or rent).', 'Gr. schism, a cleft, or rent.'),
    ('1corinthians', 4, 14, ', child, "born one)."', 'Gr. teknon, child, "born one."'),
    ('1corinthians', 5, 5, ', used elsewhere', 'Gr. olethros, used elsewhere'),
    ('1corinthians', 7, 14, ', born ones).', 'Gr. tekna, born ones.'),
    ('1corinthians', 9, 27, ', "disapproved)."', 'Gr. adokimos, "disapproved."'),
    ('1corinthians', 10, 20, '; 1 Corinthians 10:21,', 'Gr. demon; also v. 21.'),
    ('1corinthians', 14, 20, ', youths).', 'Gr. paidon, youths.'),
    ('1corinthians', 15, 8, ', "before the due time)."', 'Gr. to ektromati, "before the due time."'),
    ('1corinthians', 16, 17, ', personal presence).', 'Gr. parousia, personal presence.'),
    ('2corinthians', 5, 9, ').', 'Gr. are ambitious.'),
    ('2corinthians', 6, 16, '," the sanctuary itself).', 'Gr. naos, the sanctuary itself.'),
    ('galatians', 3, 25, ', "child-conductor)."', 'Gr. paidagogos, "child-conductor."'),
    ('galatians', 3, 26, ' = sons).', 'Gr. huioi = sons.'),
    ('galatians', 6, 11, ')...mine own hand."', 'Gr. "with how large letters ... mine own hand."'),
    ('philippians', 2, 6, ', the form by which a person or thing strikes the vision, the external appearance)."',
     'Gr. en morphe, "the form by which a person or thing strikes the vision, the external appearance."'),
    ('1thessalonians', 5, 23, '), and the use of "soul" in the O).T.', '(Gr. psuche), and the use of "soul" in the O.T.'),
    ('titus', 1, 5, '," "to elect," "to designate with the hand,") by an apostle; e).g.',
     '(Gr. cheirotoneo, "to elect," "to designate with the hand") by an apostle; e.g.'),
    ('hebrews', 2, 17, ', propitiation).', 'Gr. hilaskomai, propitiation.'),
    ('hebrews', 6, 4, '," going along with).', 'Gr. metochous, going along with.'),
    ('hebrews', 8, 12, ').', 'Gr. hileos, propitious.'),
    ('hebrews', 9, 5, ', place of propitation).', 'Gr. hilasterion, place of propitiation.'),
    ('james', 1, 26, ' = outwardly religious).', 'Gr. threskos = outwardly religious.'),
    ('1john', 2, 2, ', that which propitiates).', 'Gr. hilasmos, that which propitiates.'),
    ('1john', 4, 10, ').', 'Gr. hilasmos.'),
]

# (book, chapter, verse, the digital text, the printed text)
TEXT = [
    ('genesis', 1, 11, " Typist's Note: THE GAP THEORY]]", ''),
    ('genesis', 14, 18, 'the nationsthat is, Gentiles]', 'the nations [i.e. Gentiles]'),
    ('leviticus', 4, 12, 'sanctify separate, or set apart for God]', 'sanctify [separate, or set apart for God]'),
    ('leviticus', 4, 12, "with or 'through' His", "with [or 'through'] His"),
    ('leviticus', 4, 12, 'without the gate" temple gate', 'without the gate" [temple gate'),
    ('leviticus', 4, 12, 'without the camp Judaism t', 'without the camp [Judaism t'),
    ('psalms', 51, 7, 'for it redemption by "blood, "hyssop,"', 'for it [redemption by blood, "hyssop,"'),
    ('daniel', 4, 34, 'God of gods one amongst', 'God of gods [one amongst'),
    ('daniel', 4, 34, 'a Lord Adonai=Master of kings', 'a Lord [Adonai = Master] of kings'),
    ('matthew', 2, 4, '"spherim,"', '"sopherim,"'),
    ('matthew', 4, 21, "\"of i.e. 'son' or 'brother' as is has", "\"of [i.e. 'son' or 'brother' as it has"),
    ('matthew', 16, 18, 'church 2 Gr.', 'church Gr.'),
    ('matthew', 21, 44, 'crushed together i.e. the Jews', 'crushed together [i.e. the Jews'),
    ('matthew', 21, 44, '1:23 ]', '1:23]'),
    ('luke', 16, 23, 'between death and resurrection).', 'between death and resurrection.'),
    ('acts', 9, 7, '"Saul, Saul," etc).', '"Saul, Saul," etc.'),
    ('acts', 17, 30, 'the N).T.', 'the N.T.'),
]

# a note whose Greek could not be read in the scans and which says nothing else ("cheerful")
DROP = [('2corinthians', 9, 7)]


def correct(data):
    """Apply the corrections to {book: {chapter: {verse: text}}}."""
    for b, ch, v, after, printed in GREEK:
        vs = data[b][str(ch)]
        pat = r'\(+Greek - ?"?[^\s,();"]+"?' + re.escape(after)
        vs[str(v)], n = re.subn(pat, lambda m: printed, vs[str(v)], count=1)
        if n != 1:
            raise SystemExit(f'scofield: no match for the Greek at {b} {ch}:{v} ({printed})')
    for b, ch, v, old, new in TEXT:
        vs = data[b][str(ch)]
        if vs[str(v)].count(old) != 1:
            raise SystemExit(f'scofield: no match at {b} {ch}:{v}: {old}')
        vs[str(v)] = vs[str(v)].replace(old, new)
    for b, ch, v in DROP:
        del data[b][str(ch)][str(v)]
    # three introductions stand twice in the digital text. Matthew's second copy is cut off by read errors
    t = data['matthew']['1']['1']
    data['matthew']['1']['1'] = t[:t.index('Error reading ulCompOffset')].strip()
    for b, start in (('jonah', 'Book Introduction -'), ('nehemiah', 'The Book of Nehemiah')):
        t = data[b]['1']['1']
        data[b]['1']['1'] = ('' if start.startswith('Book') else 'Book Introduction - Nehemiah ') + t[t.rindex(start):]
    left = [(b, c, v) for b in data for c in data[b] for v, t in data[b][c].items()
            if re.search(r'Greek -|See Topic|Typist|Error reading|Scofield', t)]
    if left:
        raise SystemExit(f'scofield: compiler text left at {left[:10]}')
    return data
