# The five "alones" of the Reformation: a Protestant summary, each with the Catholic and the Orthodox answer in their own terms.
# Teaching drawings survey item 6, framed as N - theology asked (2026-12-22).
ORDER = 67
BLURB = "Scripture, grace, faith, Christ, God's glory: the Reformation's five \"alones\", a Protestant summary, with the Catholic and Orthodox answer to each."

DIAGRAM = cards(
    "five-solas", "The five \"alones\" of the Reformation",
    "The Reformers of the sixteenth century summed up their teaching in short Latin phrases with sola, \"alone\". Grouped as five, they became a "
    "common Protestant summary in the twentieth century. They are a Protestant summary, not the whole gospel in every church's words: on "
    "each card the Catholic and Orthodox answers stand beside the Protestant one, in their own terms. On some points all three agree.",
    [
        (None, None, [
            card("book", "Scripture alone", "All Scripture is God-breathed", "2 Timothy 3:16",
                 [("Protestant", "Scripture is the only rule that rules all teaching; tradition and councils are judged by it"),
                  ("Catholic", "Scripture and Tradition together, interpreted by the Church's teaching office (Dei Verbum 9-10), citing \"cling to the traditions we taught you, whether by speech or by letter\" (2 Thessalonians 2:15)"),
                  ("Orthodox", "Scripture is the heart of Holy Tradition, read within the Church's life, worship and councils")], tone="a"),
            card("water", "Grace alone", "it is by grace you have been saved through faith", "Ephesians 2:8",
                 [("Protestant", "salvation is wholly God's gift, from first to last"),
                  ("Catholic", "agrees that nothing before justification earns it (Council of Trent, session 6, chapter 8); grace then works with the free will it renews"),
                  ("Orthodox", "salvation is by grace, with the free response of the person working with it (synergy)")], tone="a"),
            card("scales", "Faith alone", "a man is justified by faith apart from works of the law", "Romans 3:28",
                 [("Protestant", "justified through faith alone, a faith that is never alone but bears fruit"),
                  ("Catholic", "rejects \"faith alone\" in that sense (Trent, session 6, canon 9): faith working through love, with hope"),
                  ("Orthodox", "faith working through love (Confession of Dositheus, decree 13)")], tone="a"),
            card("cross", "Christ alone", "there is no other name under heaven given to men by which we must be saved", "Acts 4:12",
                 [("Protestant", "Christ is the only mediator; no saint's or priest's work adds to His"),
                  ("Catholic", "agrees Christ is the one mediator (1 Timothy 2:5); the prayers of Mary and the saints share in His work and depend on it (Catechism 970)"),
                  ("Orthodox", "Christ alone saves; the saints pray for us as members of His body")], tone="a"),
            card("star", "To God alone be the glory", "To Him be the glory forever! Amen.", "Romans 11:36",
                 [("All three", "agree: \"whatever you do, do it all to the glory of God\" (1 Corinthians 10:31)"),
                  ("Protestant stress", "no glory to any creature in our salvation")], tone="a"),
        ]),
    ],
    numbered=True,
    views=[{"title": "Where the phrases come from",
            "text": "Each phrase is found in the Reformers' writings, and \"faith alone\" goes back further: Luther defended it from Romans 3:28, "
                    "and some of the early Fathers used it too. They were not listed together as five until the twentieth century. Lutheran and "
                    "Reformed confessions teach all five in substance, in their own words."}],
    refs=["Romans 3:21-31", "Ephesians 2:8-10", "2 Timothy 3:14-17", "Romans 11:33-36"],
    links=[{"label": "Justification: three traditions side by side", "href": "biblepedia/?cat=diagrams#diagram-justification-views"}],
    articles=["grace"],
    first_on=[],
    members=["faith", "scripture", "tradition", "justification"],
)
