"""Build data/library/docs/orange-529.json: the Second Council of Orange (529), complete.

    python -I scripts/build-orange-529.py

A new English translation made for this site from the Latin printed in William Bright, Select Anti-Pelagian
Treatises of St. Augustine and the Acts of the Second Council of Orange (Oxford, 1880), pp. 384-392, read beside
F. H. Woods, Canons of the Second Council of Orange (Oxford, 1882). Canons 1-8 and the Definition were compared
with J. C. Ayer, A Source Book for Ancient Church History (1913). Scripture is translated as the council's Latin
quotes it, so it can differ from modern Bibles; references follow English verse numbering.
In the text below [[Ref|Label]] becomes a verse link.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PREFACE = ["""By God’s mercy and at his own invitation we had come together for the dedication of the basilica which our son, the most illustrious prefect and patrician Liberius, built with most faithful devotion in the city of Orange. A spiritual conversation arose among us about matters that belong to the rule of the Church, and it came to our notice that there are some who, in their simplicity, wish to think about grace and free will with too little care, and not according to the rule of the catholic faith.""",
"""So, following the counsel and authority of the Apostolic See, it seemed right and reasonable to us to put forward a few articles for all to observe, and to sign them with our own hands. They were sent to us by the Apostolic See, and were gathered by the ancient Fathers from the books of the holy Scriptures for this question above all, in order to teach those who think otherwise than they should. When he has read them, let anyone who until now has not believed as he ought about grace and free will turn his mind without delay to what agrees with the catholic faith."""]

CANONS = [
("That Adam’s sin harmed not only the body but the soul also",
 """If anyone says that through the offense of Adam’s transgression the human being was not changed for the worse as a whole, that is, in body and in soul, but believes that the freedom of the soul remained unharmed and only the body was made subject to decay, he is deceived by the error of Pelagius and opposes the Scripture which says, “The soul that sins shall itself die” ([[Ezekiel 18:20|Ezek. 18:20]]); and, “Do you not know that when you offer yourselves to someone as slaves to obey him, you are slaves of the one you obey?” ([[Romans 6:16|Rom. 6:16]]); and, “By whatever anyone is overcome, to that he is also given over as a slave” ([[2 Peter 2:19|2 Pet. 2:19]])."""),
("That Adam’s sin did not harm him alone, but passed to his descendants also",
 """If anyone asserts that Adam’s transgression injured himself alone and not his offspring also; or declares that bodily death alone, sin’s penalty, and not sin as well, the death of the soul, has come through one man upon all humankind, he charges God with injustice. He contradicts the Apostle, who says, “Through one man sin entered the world, and through sin death, and so death passed to all men, in whom all have sinned” ([[Romans 5:12|Rom. 5:12]])."""),
("That the grace of God is not given because we call for it, but itself makes us call for it",
 """If anyone says that the grace of God can be given in answer to a human call, and not that grace itself brings it about that we call for it, he contradicts the prophet Isaiah, and the Apostle who says the same: “I was found by those who were not seeking me; I appeared openly to those who were not asking for me” ([[Isaiah 65:1|Isa. 65:1]]; [[Romans 10:20|Rom. 10:20]])."""),
("That to cleanse us from sin God does not wait for our will, but prepares it",
 """If anyone maintains that God waits for our will before we are cleansed from sin, and does not confess that even our wish to be cleansed is brought about in us as the Holy Spirit is poured in and works, he sets himself against that same Holy Spirit, who tells us through Solomon, “The will is made ready by the Lord” ([[Proverbs 8:35|Prov. 8:35]], in the Greek version), and the Apostle’s saving message, “It is God who works in you both to will and to accomplish, for his good will” ([[Philippians 2:13|Phil. 2:13]])."""),
("That the beginning of faith is not from ourselves, but from the grace of God",
 """If anyone says that the beginning of faith, like its increase, and the very inclination to believe, by which we believe in him who justifies the ungodly and come to the new birth of holy baptism, belongs to us naturally, and does not come by grace’s gift (that is, by the Holy Spirit’s inspiration, setting our will right, from unbelief to faith and from ungodliness to godliness), he is shown to be an opponent of the Apostle’s teaching. For blessed Paul says, “We are confident that he who began a good work in you will complete it until the day of our Lord Jesus Christ” ([[Philippians 1:6|Phil. 1:6]]); and, “To you it has been given for Christ’s sake not only to believe in him, but also to suffer for him” ([[Philippians 1:29|Phil. 1:29]]); and, “By grace you have been saved through faith, and this not from yourselves, for it is the gift of God” ([[Ephesians 2:8|Eph. 2:8]]). Those who say that the faith by which we believe in God is natural make all who are strangers to the Church of Christ in some sense believers."""),
("That mercy is not given to us for believing and asking without God’s grace, since grace itself makes us believe and ask",
 """If anyone says that mercy is given to us by God when, without the grace of God, we believe, will, desire, strive, labor, keep watch, study, ask, seek and knock, and does not confess that it comes about in us through the inpouring and inspiration of the Holy Spirit that we believe, will, or are able to do all these things as we ought; and if he makes the help of grace follow upon human humility or obedience, and will not grant that our being obedient and humble is itself grace’s own gift, he resists the Apostle, who says, “What do you have that you did not receive?” ([[1 Corinthians 4:7|1 Cor. 4:7]]), and, “By the grace of God I am what I am” ([[1 Corinthians 15:10|1 Cor. 15:10]])."""),
("That by the powers of nature, without grace, we cannot think or choose any good that belongs to salvation",
 """If anyone asserts that by the strength of nature we can think as we should of any good that belongs to the salvation of eternal life, or choose it, or assent to the saving message, that is, the preaching of the gospel, without the light and inspiration of the Holy Spirit, who gives to all the sweetness of agreeing to the truth and believing it, he is deceived by a heretical spirit. He does not understand the voice of God saying in the Gospel, “Without me you can do nothing” ([[John 15:5|John 15:5]]), nor the word of the Apostle, “Not that we are fit to think anything from ourselves, as though it came from us, but our sufficiency is from God” ([[2 Corinthians 3:5|2 Cor. 3:5]])."""),
("That no one can come to the grace of baptism through free will",
 """If anyone maintains that mercy brings some to the grace of baptism, but that others can reach it through free will, which is plainly damaged in all who are born from the transgression of the first man, he is proved a stranger to the true faith. For he is asserting that the free will of all was not weakened by the sin of the first man, or at least he supposes it was hurt only in such a way that some are still able, without God’s revelation, to gain the mystery of eternal salvation by themselves. How contrary this is the Lord himself proves, for he testifies not that some, but that no one can come to him unless the Father draws him ([[John 6:44|John 6:44]]). So too he says to Peter, “Blessed are you, Simon Bar-Jonah, for flesh and blood has not revealed this to you, but my Father who is in heaven” ([[Matthew 16:17|Matt. 16:17]]), and the Apostle says, “No one can say Jesus is Lord except in the Holy Spirit” ([[1 Corinthians 12:3|1 Cor. 12:3]])."""),
("On the help of God, by which we do good works",
 """It is God’s gift when we think rightly and keep our feet from falsehood and unrighteousness; for as often as we do good, God works in us and with us so that we may work."""),
("That God’s help is always to be implored by all",
 """The help of God must always be implored even by the reborn and the holy, so that they may come to a good end, or be able to persevere in good work."""),
("On the obligation of vows",
 """No one would rightly vow anything to the Lord unless he had received from him what he vows. As we read, “What we have received from your hand we give to you” ([[1 Chronicles 29:14|1 Chron. 29:14]])."""),
("What we are like when God loves us",
 """God loves us as we shall be by his gift, not as we are by our own merit."""),
("On the restoring of free will",
 """The will’s power to choose, weakened in the first man, cannot be repaired except through the grace of baptism. What was lost cannot be given back except by him who was able to give it. So the Truth himself says, “If the Son sets you free, then you will be truly free” ([[John 8:36|John 8:36]])."""),
("That God’s mercy goes before us to free us from misery",
 """No one in misery is freed from any misery at all unless God’s mercy goes before him. As the Psalmist says, “Let your mercies come quickly to meet us, O Lord” ([[Psalms 79:8|Ps. 79:8]]); and, “My God, his mercy will go before me” ([[Psalms 59:10|Ps. 59:10]])."""),
("That by the grace of God the believer is changed for the better",
 """Adam was changed from what God had formed, but for the worse, by his own iniquity. The believer is changed from what iniquity has done, but for the better, by the grace of God. The one change was the first transgressor’s; the other, in the Psalmist’s words, is “the change of the right hand of the Most High” ([[Psalms 77:10|Ps. 77:10]])."""),
("That we must not boast of what we have, since it is from God",
 """Let no one boast of what he seems to have as though he had not received it, or think he has received it merely because the letter appeared outwardly to be read, or sounded to be heard. For as the Apostle says, “If righteousness comes through the law, then Christ died for nothing” ([[Galatians 2:21|Gal. 2:21]]). “Ascending on high, he led captivity captive; he gave gifts to men” ([[Ephesians 4:8|Eph. 4:8]]; compare [[Psalms 68:18|Ps. 68:18]]). Whoever has anything has it from there. But whoever denies that he has it from there either does not truly have it, or what he has is taken from him."""),
("On Christian courage",
 """Worldly desire makes the courage of the pagans; the courage of Christians is made by the love of God, which is poured out in our hearts, not through the will’s own choice, which is from us, but through the Holy Spirit who has been given to us ([[Romans 5:5|Rom. 5:5]])."""),
("That no merits come before grace",
 """No merits come before grace. A reward is owed to good works if they are done; but grace, which is not owed, goes before them so that they may be done."""),
("That no one is saved unless God has mercy",
 """Even if human nature had remained in the wholeness in which it was created, it could in no way preserve itself without its Creator’s help. Since, then, without God’s grace it cannot keep the salvation it received, how will it be able without God’s grace to repair what it has lost?"""),
("That no one can do any good without God",
 """God does many good things in a person that the person does not do; but a person does no good thing that God does not enable him to do."""),
("On nature and grace",
 """To those who wished to be justified by the law and so fell from grace, the Apostle says most truly, “If righteousness is from the law, then Christ died for nothing” ([[Galatians 2:21|Gal. 2:21]]; compare [[Galatians 5:4|Gal. 5:4]]). In the same way it is most truly said to those who think that the grace which faith in Christ commends and receives is nature: if righteousness comes through nature, then Christ died for nothing. For the law was already here, and it did not justify; nature too was already here, and it did not justify. So Christ did not die for nothing, but in order that the law might be fulfilled through him who said, “I have not come to abolish the law but to fulfill it” ([[Matthew 5:17|Matt. 5:17]]), and that nature, lost through Adam, might be restored through him who said that he had come “to seek and to save what was lost” ([[Luke 19:10|Luke 19:10]])."""),
("On what is our own",
 """No one has anything of his own but falsehood and sin. If a person has any truth and righteousness, it is from that fountain for which we ought to thirst in this desert, so that, sprinkled as it were with some drops from it, we may not faint on the way."""),
("On God’s will and man’s will",
 """People do their own will, not God’s, when they do what displeases God. But when they do what they will in order to serve the will of God, then, although they do willingly what they do, it is still the will of him by whom what they will is both prepared and commanded."""),
("On the branches of the vine",
 """The branches are in the vine in such a way that they give nothing to the vine, but receive from it the means to live; and the vine is in the branches in such a way that it supplies them with life-giving food and does not take it from them. So to have Christ remaining in them, and to remain in Christ, are both a benefit to the disciples, not to Christ. For when a branch is cut off, another can sprout from the living root; but the branch that has been cut off cannot live without the root (compare [[John 15:1-6|John 15:1–6]])."""),
("On the love with which we love God",
 """To love God is wholly the gift of God. He who loves without being loved has himself granted that he should be loved. We were loved when we were displeasing, so that there might come to be in us something by which we could please him. For the Spirit of the Father and the Son, whom we love together with the Father and the Son, pours out love in our hearts (compare [[Romans 5:5|Rom. 5:5]])."""),
]

DEFINITION = [
"""And so, according to the sentences of holy Scripture written above and the definitions of the ancient Fathers, we ought by God’s mercy both to preach and to believe this: that through the sin of the first man free will was so bent and weakened that no one since has been able to love God as he ought, or to believe in God, or to do for God’s sake what is good, unless the grace of divine mercy has gone before him.""",
"""We believe, therefore, that the splendid faith of righteous Abel, of Noah, Abraham, Isaac and Jacob, and of the whole multitude of the saints of old, which the apostle Paul proclaims in their praise ([[Hebrews 11:1-40|Heb. 11]]), was given to them not through the good of nature, which had first been given in Adam, but through the grace of God.""",
"""We know and also believe that even after the coming of the Lord this grace, for all who desire to be baptized, is not held in the power of free will but is bestowed by the generosity of Christ. As has been said often already, and as the apostle Paul proclaims, “To you it has been given for Christ’s sake not only to believe in him, but also to suffer for him” ([[Philippians 1:29|Phil. 1:29]]); and, “God, who began a good work in you, will complete it until the day of our Lord Jesus Christ” ([[Philippians 1:6|Phil. 1:6]]); and, “By grace you have been saved through faith, and this not from yourselves, for it is the gift of God” ([[Ephesians 2:8|Eph. 2:8]]). The Apostle says of himself, “I have obtained mercy so that I might be faithful” ([[1 Corinthians 7:25|1 Cor. 7:25]]; compare [[1 Timothy 1:13|1 Tim. 1:13]]); he did not say “because I was,” but “so that I might be.” And again, “What do you have that you did not receive?” ([[1 Corinthians 4:7|1 Cor. 4:7]]); and, “Every good gift and every perfect gift is from above, coming down from the Father of lights” ([[James 1:17|James 1:17]]); and, “No one has anything good unless it has been given to him from above” ([[John 3:27|John 3:27]]). Countless testimonies of holy Scripture could be brought forward to prove grace, but they have been passed over for the sake of brevity; for indeed, more will not help the person for whom a few are not enough.""",
"""This too we believe according to the catholic faith: that once grace has been received through baptism, all the baptized, with Christ helping and working with them, can and ought to fulfill what belongs to the salvation of the soul, if they are willing to labor faithfully.""",
"""But that some have been predestined to evil by the power of God we not only do not believe, but if there are any who wish to believe so great an evil, we say anathema to them with all abhorrence.""",
"""This too we confess and believe for our salvation: that in every good work it is not we who begin and are afterward helped by the mercy of God; but he himself, with no good merits of ours going before, first breathes into us both faith in him and love for him, so that we may faithfully seek the sacrament of baptism, and after baptism be able, with his help, to do what pleases him. It must therefore be believed most plainly that the wonderful faith of the thief whom the Lord called back to the homeland of paradise ([[Luke 23:43|Luke 23:43]]), of Cornelius the centurion, to whom an angel of the Lord was sent ([[Acts 10:3|Acts 10:3]]), and of Zacchaeus, who was counted worthy to receive the Lord himself ([[Luke 19:6|Luke 19:6]]), did not come from nature, but was a gift of God’s generosity.""",
"""And because we desire and long for this definition, which is the ancient Fathers’ and ours, to be a remedy not only for the clergy and religious but also for the laity, it was agreed that the illustrious and distinguished men who gathered with us for this festival should also sign it with their own hand.""",
"""<em>Signed by Caesarius of Arles and thirteen other bishops on 3 July 529, and then by the prefect and patrician Liberius and seven other laymen of rank.</em>"""]

NOTE = ("A provincial council of fourteen bishops under Caesarius of Arles, held at the dedication of a church in Orange, in southern Gaul, "
        "and confirmed by Pope Boniface II in 531. It answered the view, later called Semi-Pelagian, that the first step of faith is "
        "ours and grace comes after. Canons 1–8 match chapters in the collection of Gennadius of Marseille; most of the rest are sentences that Prosper of Aquitaine "
        "drew from Augustine.")
CREDIT = ("New translation for this site from the Latin in W. Bright, <em>Select Anti-Pelagian Treatises of St. Augustine</em> (1880), "
          "read beside F. H. Woods’s edition (1882). Scripture is translated as the council quotes it in Latin, so it can differ from modern Bibles.")


def html(t):
    return re.sub(r"\[\[([^|\]]+)\|([^\]]+)\]\]", r'<a class="ref" data-ref="\1">\2</a>', t)


def canon(n, title, text):
    return (f'<div class="lib-article" id="canon{n}">\n<h3>Canon {n} — {title}</h3>\n<p>{html(text)}</p>\n</div>\n')


def main():
    secs = [
        ("preface", "Preface", f"\n<h2>Preface</h2>\n<div class=\"lib-article\">\n<p><em>{NOTE}</em></p>\n<p><em>{CREDIT}</em></p>\n"
                               + "".join(f"<p>{html(p)}</p>\n" for p in PREFACE) + "</div>\n"),
        ("canons1", "Canons 1–8 — Sin, Grace and the Beginning of Faith", "\n<h2>Canons 1–8 — Sin, Grace and the Beginning of Faith</h2>\n"
                               + "".join(canon(i + 1, *c) for i, c in enumerate(CANONS[:8]))),
        ("canons2", "Canons 9–25 — Sentences from the Fathers on Grace", "\n<h2>Canons 9–25 — Sentences from the Fathers on Grace</h2>\n"
                               + "".join(canon(i + 9, *c) for i, c in enumerate(CANONS[8:]))),
        ("conclusion", "The Council’s Definition of Faith", "\n<h2>The Council’s Definition of Faith</h2>\n<div class=\"lib-article\">\n"
                               + "".join(f"<p>{html(p)}</p>\n" for p in DEFINITION) + "</div>\n"),
    ]
    assert len(CANONS) == 25
    doc = {"id": "orange-529", "abbrev": "Org529", "title": "Council of Orange II", "year": 529, "type": "council",
           "totalSections": len(secs), "sections": [{"ref": r, "heading": h, "html": b} for r, h, b in secs]}
    p = os.path.join(ROOT, "data", "library", "docs", "orange-529.json")
    with open(p, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print("orange-529:", len(secs), "sections", sum(len(re.sub("<[^>]+>", " ", b).split()) for _, _, b in secs), "words")


if __name__ == "__main__":
    main()
